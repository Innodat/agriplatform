"""Activate or restore only the first KDG gateway on the existing production host."""
import argparse
from hashlib import sha256
import http.client
import json
import os
from pathlib import Path
import re
import socket
import ssl
import stat
import subprocess
import sys
import tempfile
from time import monotonic
from types import ModuleType
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare_gateway_cutover import (
    BASELINE_FIELDS, DEPLOYMENT, MAX_DOCUMENT_BYTES, HOST, project_gateway, unique_object,
)
from render_gateway import KDG_NETWORK, valid_kdg_frontend
import stage_upstreams as stage
import gateway_drain as drain
from tls import renew as tls


BASE = stage.preflight
PROJECT = 'agriplatform-production'
SHARED_TLS = Path('/opt/agriplatform-operations/tls/renew.py')
LINEAGE = Path('/etc/letsencrypt/live') / HOST
PENDING = 'release-pending.json'
OWNER = 'kdg_first_gateway'
BLOCKERS = ('tls-pending.json', 'maintenance-pending.json', 'maintenance-forward-pending.json', 'forward-pending.json')
UNCERTAIN = {'replacing', 'restoring'}
PHASES = UNCERTAIN | {'draining', 'probing', 'restoration_probing'}
MAX_JOURNAL_BYTES = 128 * 1024
FIELDS = {
    'schema_version', 'operation', 'baseline', 'projected_compose_sha256', 'projected_apisix_structure_sha256',
    'frontend', 'frontend_manifest_sha256', 'compatibility', 'owner_network_id', 'shared_network_id',
    'shared_tls_sha256', 'kdg_probe_sha256',
}
FINGERPRINTS = {'schema_fingerprint', 'migration_compatibility_fingerprint'}
SERVER_NAMES = {'api': 'api.scribeswell.com', 'pts': 'files.scribeswell.com'}
SHARED_SERVICES = {'access', 'content', 'directory', 'pts', 'scribeswell'}
CURRENT_SHARED_SERVICES = SHARED_SERVICES | {'leave', 'people'}
SPLIT_LAYOUT_FIELDS = {'gateway_mount_directory', 'private_stage_pointer_sha256'}
LEAVE_ORIGIN = 'https://leave.machon.io'


def require(condition, code):
    if not condition:
        raise ValueError(code)


def digest(payload):
    return sha256(payload).hexdigest()


def hash_value(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value)


def parse(payload):
    return json.loads(payload, object_pairs_hook=unique_object)


def read_bound(path, expected, maximum=MAX_DOCUMENT_BYTES):
    with path.open('rb') as stream:
        contents = stream.read(maximum + 1)
    require(len(contents) <= maximum and digest(contents) == expected, 'kdg_gateway_bound_file_changed')
    return contents


def load_request(path, expected, *, hosted=False):
    raw = BASE.checked_file(path, {0o600}) if hosted else read_bound(path, expected, 65536)
    require(hash_value(expected) and digest(raw) == expected, 'kdg_gateway_request_digest_changed')
    value = parse(raw)
    require(isinstance(value, dict) and type(value.get('schema_version')) is int
            and value['schema_version'] in (1, 2, 3), 'kdg_gateway_request_invalid')
    guarded = value['schema_version'] == 3
    require(value.keys() == (FIELDS | {'drain_addresses'} if guarded else FIELDS), 'kdg_gateway_request_invalid')
    if guarded:
        addresses = value['drain_addresses']
        require(isinstance(addresses, list) and all(isinstance(item, dict)
                and item.keys() == {'interface', 'address', 'family'} and type(item['family']) is int
                for item in addresses), 'kdg_gateway_request_invalid')
        require({family for _, _, family in drain.network.address_rows(addresses)} == {4, 6},
                'kdg_gateway_request_invalid')
    identity = UUID(value['operation'])
    require(identity.int and str(identity) == value['operation']
            and valid_kdg_frontend(value['frontend']), 'kdg_gateway_request_invalid')
    require(value['compatibility'].keys() == FINGERPRINTS
            and all(hash_value(item) for item in value['compatibility'].values()), 'kdg_gateway_request_invalid')
    for key in ('projected_compose_sha256', 'projected_apisix_structure_sha256',
                'frontend_manifest_sha256', 'owner_network_id', 'shared_network_id',
                'shared_tls_sha256', 'kdg_probe_sha256'):
        require(hash_value(value[key]), 'kdg_gateway_request_invalid')
    baseline = value['baseline']
    split_layout = value['schema_version'] >= 2
    shared_services = CURRENT_SHARED_SERVICES if split_layout else SHARED_SERVICES
    require(set(baseline['shared_services']) == shared_services and set(baseline['upstreams']) == {'api', 'web'}
            and re.fullmatch(r'[a-f0-9]{40}', baseline['shared_release']), 'kdg_gateway_request_invalid')
    require(baseline.keys() & SPLIT_LAYOUT_FIELDS == (SPLIT_LAYOUT_FIELDS if split_layout else set()),
            'kdg_gateway_request_invalid')
    if split_layout:
        mounted = Path(baseline['gateway_mount_directory'])
        require(mounted.is_absolute() and '..' not in mounted.parts
                and str(mounted) == baseline['gateway_mount_directory']
                and hash_value(baseline['private_stage_pointer_sha256']), 'kdg_gateway_request_invalid')
    for key in (*BASELINE_FIELDS.values(), 'pointer_sha256', 'private_stage_receipt_sha256',
                'private_stage_request_sha256', 'ingress_id'):
        require(hash_value(baseline[key]), 'kdg_gateway_request_invalid')
    return value


def require_hosted_drain(action, request):
    require(action == 'check' or request['schema_version'] == 3, 'kdg_gateway_drain_required')


def check_frontend(path, request):
    manifest = parse(read_bound(path, request['frontend_manifest_sha256'], 65536))
    require(manifest['artifacts'] == request['frontend'], 'kdg_gateway_frontend_manifest_changed')


def verify_staged_frontend_image(request):
    image = request['baseline']['upstreams']['web']['image']
    record = stage.inspect('image', image, ('Id', 'Config.Labels'))
    require(record['Id'] == image
            and record['Config.Labels']['agriplatform.kdg.frontend-sha256'] == request['frontend_manifest_sha256'],
            'kdg_gateway_frontend_image_changed')


def protected_directory(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022
            and path.resolve() == path, 'kdg_gateway_custody_invalid')


def read_config():
    contents = BASE.checked_file(BASE.HOST_CONFIG, {0o600, 0o640})
    config = parse(contents)
    require(config['environment'] == 'production' and Path(config['state_dir']) == BASE.STATE
            and config['supabase_url'] == BASE.PROJECT and config['api'] == 'https://' + SERVER_NAMES['api']
            and config['file_origins']['pts']['origin'] == 'https://' + SERVER_NAMES['pts'],
            'kdg_gateway_wrong_host')
    return config, digest(contents)


def approved_certificate(config, config_hash, request, inputs):
    require(inputs['host_config_sha256'] == config_hash and 'bootstrap_evidence' not in config,
            'kdg_gateway_host_config_changed')
    protocol = config['shared_release_protocol']
    evidence = Path(protocol['bootstrap_evidence'])
    require(set(protocol) == {'version', 'bootstrap_evidence'} and protocol['version'] == 'kdg-gateway-v1'
            and evidence.is_absolute(), 'kdg_gateway_release_protocol_missing')
    raw = BASE.checked_file(evidence, {0o600, 0o640})
    record = parse(raw)
    require(digest(raw) == inputs['approval_sha256'] and record['environment'] == 'production'
            and record['supabase_url'] == config['supabase_url']
            and all(record[key] == item for key, item in request['compatibility'].items())
            and all(record.get(key) is True for key in (
                'initial_schema_verified', 'previous_version_compatible', 'recovery_verified', 'auth_storage_verified'))
            and isinstance(record.get('approval_reference'), str) and record['approval_reference'].strip(),
            'kdg_gateway_compatibility_unapproved')
    selected = tls.certificate_settings(config, 'kdg')
    cert = (LINEAGE / 'fullchain.pem').read_bytes()
    key = (LINEAGE / 'privkey.pem').read_bytes()
    require(digest(cert) == inputs['certificate_sha256']
            and cert == BASE.checked_file(Path(selected['cert']), {0o600, 0o640, 0o644})
            and key == BASE.checked_file(Path(selected['key']), {0o600, 0o640}),
            'kdg_gateway_certificate_changed')
    with tempfile.TemporaryDirectory(prefix='kdg-gateway-tls-', dir=BASE.STAGE) as scratch:
        paths = Path(scratch) / 'cert', Path(scratch) / 'key'
        stage.save(paths[0], cert)
        stage.save(paths[1], key)
        fingerprint = tls.validate(*paths, HOST, tls.Budget(seconds=25))
    return {'id': 'kdg', 'snis': [HOST], 'cert': cert.decode(), 'key': key.decode()}, fingerprint


def load_shared_verifier(expected):
    raw = read_bound(SHARED_TLS, expected, 65536)
    module = ModuleType('kdg_installed_shared_tls')
    exec(compile(raw, str(SHARED_TLS), 'exec'), module.__dict__)
    return module


def verify_leave_origin(host, fingerprint, budget):
    path = '/leave/api/v1/me/organizations'
    request = (f'GET {path} HTTP/1.1\r\nHost: {host}\r\nOrigin: {LEAVE_ORIGIN}\r\n'
               'Connection: close\r\n\r\n').encode('ascii')
    context = ssl.create_default_context()
    with socket.create_connection(('127.0.0.1', 443), timeout=budget.timeout(5)) as connection:
        connection.settimeout(budget.timeout(5))
        with context.wrap_socket(connection, server_hostname=host) as stream:
            require(digest(stream.getpeercert(binary_form=True)) == fingerprint, 'kdg_gateway_leave_probe_invalid')
            stream.settimeout(budget.timeout(5))
            stream.sendall(request)
            response = http.client.HTTPResponse(tls.ProbeReader(stream, budget))
            try:
                response.begin()
                require(response.status == 401 and response.getheader('Access-Control-Allow-Origin') == LEAVE_ORIGIN
                        and response.getheader('Cache-Control') == 'private, no-store'
                        and response.getheader('Set-Cookie') is None, 'kdg_gateway_leave_probe_invalid')
                limit = 65536
                size = response.length
                payload = response.read(limit + 1)
                require(len(payload) <= limit and (size is None or len(payload) == size)
                        and isinstance(body := parse(payload), dict)
                        and body.get('error_id') == 'authentication_required', 'kdg_gateway_leave_probe_invalid')
            except http.client.HTTPException:
                raise ValueError('kdg_gateway_leave_probe_invalid') from None
            finally:
                response.close()
    budget.check()


def verify_shared(verifier, apisix, split_layout=False):
    budget = verifier.Budget(seconds=55)
    with tempfile.TemporaryDirectory(prefix='kdg-shared-tls-', dir=BASE.STAGE) as scratch:
        for owner, hostname in SERVER_NAMES.items():
            cert = verifier.selected_certificate(apisix, hostname, owner)
            path = Path(scratch) / owner
            stage.save(path, cert['cert'].encode())
            leaf = verifier.leaf_fingerprint(path, budget)
            if owner == 'api':
                verifier.verify_retry('https://' + hostname, leaf, budget)
                if split_layout:
                    verify_leave_origin(hostname, leaf, budget)
            else:
                verifier.verify_retry('https://' + hostname, leaf, budget, owner=owner)


def load_kdg_verifier(expected):
    script = DEPLOYMENT.parents[2] / 'platform/deployment/host-release.py'
    raw = read_bound(script, expected, 131072)
    module = ModuleType('kdg_shared_runner_probes')
    module.__file__ = str(script)
    exec(compile(raw, str(script), 'exec'), module.__dict__)
    require(callable(getattr(module, 'verify_kdg_gateway', None)), 'kdg_gateway_probe_unavailable')
    return module.verify_kdg_gateway


def compose_gateway(path, project_directory):
    stage.docker('compose', '--env-file', '/dev/null', '--project-directory', project_directory,
                 '-p', PROJECT, '-f', path, 'up', '-d', '--no-deps', '--force-recreate', '--pull', 'never', '--no-build',
                 'gateway', timeout=72)


def gateway_public_binding(gateway):
    bindings = gateway['HostConfig.PortBindings']
    require(set(bindings) == {'9443/tcp'} and bindings['9443/tcp']
            and all(item['HostPort'] == '443' for item in bindings['9443/tcp']),
            'kdg_gateway_public_binding_changed')
    return bindings


def snapshot(expected, name):
    item = stage.inspect('container', name, (
        'Id', 'Image', 'State.StartedAt', 'State.Running', 'State.Health.Status',
        'State.OOMKilled', 'NetworkSettings.Networks', 'HostConfig.PortBindings',
    ))
    require((item['Id'], item['Image'], item['State.StartedAt'], sorted(item['NetworkSettings.Networks']))
            == (expected['id'], expected['image'], expected['started_at'], expected['networks'])
            and item['State.Running'] and not item['State.OOMKilled'] and item['State.Health.Status'] == 'healthy',
            'kdg_gateway_preserved_service_changed')
    return item


def gateway_observation(base, prior, candidate=None, *, allow_absent=False):
    gateway = base['gateway']
    ids = stage.docker('ps', '--all', '--quiet', '--no-trunc',
                       '--filter', 'label=com.docker.compose.project=' + PROJECT,
                       '--filter', 'label=com.docker.compose.service=gateway').split()
    require(len(ids) <= 1, 'kdg_gateway_foreign_container')
    if not ids:
        require(allow_absent, 'kdg_gateway_missing_container')
        return None, None
    item = stage.inspect('container', ids[0], (
        'Id', 'Image', 'State.StartedAt', 'State.Running', 'State.OOMKilled',
        'NetworkSettings.Networks', 'HostConfig.PortBindings', 'Mounts',
    ))
    managed = [mount for mount in item['Mounts'] if mount['Destination'] in (
        '/usr/local/apisix/conf/config.yaml', '/usr/local/apisix/conf/apisix.yaml')]
    require(item['Id'] == ids[0] and item['Image'] == gateway['image_id'] and len(managed) == 2,
            'kdg_gateway_foreign_container')
    for directory in (prior, candidate):
        if directory and all(mount['Type'] == 'bind' and not mount['RW']
                             and mount['Source'] == str(directory / Path(mount['Destination']).name)
                             for mount in managed):
            return item, directory
    raise ValueError('kdg_gateway_foreign_container')


def observe_retained(request, gateway, shared_id=None, *, active=False, settling=False):
    base = request['baseline']
    shared = base['shared_services']
    upstreams = base['upstreams']
    carrier = base['carrier']
    observed = [snapshot(peer, PROJECT + '-' + service + '-1')['Id'] for service, peer in shared.items()]
    for peer in [carrier, *upstreams.values()]:
        require(not snapshot(peer, peer['id'])['HostConfig.PortBindings'], 'kdg_gateway_private_port_exposed')
    edge = stage.inspect('network', PROJECT + '_default', ('Id', 'Containers'))
    ingress = stage.inspect('network', KDG_NETWORK['name'], ('Id', 'Driver', 'Internal', 'Containers'))
    owner = stage.inspect('network', BASE.NETWORK, ('Id', 'Containers'))
    gid = gateway['Id'] if gateway else None
    ingress_peers = {item['id'] for item in upstreams.values()}
    edge_peers = set(observed)
    if gateway and gateway['State.Running'] and PROJECT + '_default' in gateway['NetworkSettings.Networks']:
        edge_peers.add(gid)
    if gateway and gateway['State.Running'] and KDG_NETWORK['name'] in gateway['NetworkSettings.Networks']:
        ingress_peers.add(gid)
    require((shared_id is None or shared_id == edge['Id'])
            and ingress['Id'] == base['ingress_id'] and ingress['Internal'] and ingress['Driver'] == 'bridge'
            and owner['Id'] == request['owner_network_id']
            and set(owner['Containers']) == {carrier['id'], upstreams['api']['id']}
            and set(edge['Containers'] or {}) == edge_peers
            and set(ingress['Containers'] or {}) == ingress_peers, 'kdg_gateway_preserved_network_changed')
    if settling:
        require(not gateway or set(gateway['NetworkSettings.Networks']) <= {PROJECT + '_default', KDG_NETWORK['name']},
                'kdg_gateway_foreign_network')
    else:
        networks = {PROJECT + '_default'} | ({KDG_NETWORK['name']} if active else set())
        require(gateway and gateway['State.Running'] and not gateway['State.OOMKilled']
                and set(gateway['NetworkSettings.Networks']) == networks, 'kdg_gateway_runtime_unverified')
    return edge['Id']


def prior_inputs(request, compose_directory, mount_directory):
    base = request['baseline']
    files = {name: read_bound((compose_directory if name == 'compose.json' else mount_directory) / name,
                              base[field]) for name, field in BASELINE_FIELDS.items()}
    routes = files['apisix.yaml'].decode()
    require(routes.endswith('\n#END\n'), 'kdg_gateway_previous_routes_invalid')
    compose = parse(files['compose.json'])
    require(set(compose['services']) == {'gateway', *base['shared_services']}
            and compose['services']['gateway']['image'] == base['gateway']['compose_image'],
            'kdg_gateway_projection_invalid')
    return compose, parse(routes.removesuffix('\n#END\n')), files['config.yaml']


def projected_documents(request, compose, apisix, prior, directory, certificate):
    projected, routing = project_gateway(compose, apisix, prior, directory, certificate)
    structure = {**routing, 'ssls': [{key: value for key, value in entry.items() if key not in ('cert', 'key')}
                                    for entry in routing['ssls']]}
    compose_bytes = stage.json_bytes(projected)
    require(digest(compose_bytes) == request['projected_compose_sha256']
            and digest(json.dumps(structure, sort_keys=True).encode()) == request['projected_apisix_structure_sha256'],
            'kdg_gateway_projection_changed')
    return compose_bytes, stage.json_bytes(routing) + b'#END\n'


def persist_candidate(directory, documents):
    if directory.exists():
        protected_directory(directory)
        require(set(entry.name for entry in directory.iterdir()) <= documents.keys(), 'kdg_gateway_operation_used')
    else:
        directory.mkdir(mode=0o700)
    for name, body in documents.items():
        file = directory / name
        if file.exists():
            read_bound(file, digest(body))
        else:
            stage.save(file, body)
    (directory / 'config.yaml').chmod(0o644)
    tls.protect_gateway(directory)


def save_journal(path, journal):
    body = stage.json_bytes(journal)
    require(len(body) <= MAX_JOURNAL_BYTES, 'kdg_gateway_journal_too_large')
    stage.save(path, body)


def replace_gateway(request, pending, journal, gateway, compose, prior, phase, verify_preimage):
    marker = journal['kdg_gateway']
    guarded = request['schema_version'] == 3
    marker['phase'] = 'draining' if guarded else phase
    save_journal(pending, journal)
    if guarded:
        fence = drain.DrainFence(request, marker, lambda: save_journal(pending, journal))
        was_open = fence.status()[0] == 'open'
        deadline = monotonic() + 120
        try:
            fence.close(deadline)
            if gateway and gateway['State.Running']:
                drain.network.wait_for_zero(lambda until: drain.accepted_work_empty(gateway, fence, until), deadline)
            verify_preimage()
        except BaseException:
            if was_open and gateway and gateway['State.Running']:
                verify_preimage()
                fence.open(monotonic() + 25)
            raise
        marker['phase'] = phase
        save_journal(pending, journal)
        if gateway and gateway['State.Running']:
            drain.graceful_stop(gateway, fence, monotonic() + 45)
        fence.require_closed(monotonic() + 18)
    compose_gateway(compose, prior)
    if guarded:
        fence.require_closed(monotonic() + 18)


def release_gateway_ingress(request, pending, journal, gateway):
    if request['schema_version'] == 3:
        fence = drain.DrainFence(request, journal['kdg_gateway'], lambda: save_journal(pending, journal))
        deadline = monotonic() + 25
        drain.gateway_listener_census(gateway, deadline)
        fence.open(deadline)


def run_locked(action, request, request_hash, *, inputs=None, daemon_settled=False):
    base = request['baseline']
    state, root = BASE.STATE, BASE.STAGE
    pending = state / PENDING
    current = state / 'current.json'
    directory = root / ('gateway-' + request['operation'])
    private = root / stage.VERIFIED
    require(not any((state / name).exists() for name in BLOCKERS)
            and not (root / stage.PENDING).exists(), 'kdg_gateway_other_operation_pending')
    split_layout = request['schema_version'] >= 2
    stage_pointer = base['private_stage_pointer_sha256'] if split_layout else base['pointer_sha256']
    stage_record = parse(read_bound(private, base['private_stage_receipt_sha256'], 16384))
    require(stage_record['status'] == 'kdg_upstreams_staged_privately'
            and stage_record['packet_sha256'] == base['private_stage_request_sha256']
            and stage_record['baseline']['pointer_sha256'] == stage_pointer
            and stage_record['ingress_id'] == base['ingress_id']
            and stage_record['containers'] == {role: item['id'] for role, item in base['upstreams'].items()},
            'kdg_gateway_private_stage_changed')
    prior = Path(base['gateway_source_directory'])
    mounted = Path(base['gateway_mount_directory']) if split_layout else prior
    protected_directory(prior)
    if mounted != prior:
        protected_directory(mounted)
    compose, apisix, config_bytes = prior_inputs(request, prior, mounted)
    config, config_hash = read_config()
    verifier = load_shared_verifier(request['shared_tls_sha256'])
    verified = directory / 'activation.json'
    previous_file = directory / 'previous.json'
    restored = directory / 'withdrawal.json'
    current_bytes = current.read_bytes()

    def verify_replacement_preimage(expected, location, shared_id):
        actual, actual_location = gateway_observation(base, mounted, directory, allow_absent=True)
        require((actual, actual_location) == (expected, location) and current.read_bytes() == current_bytes,
                'kdg_gateway_release_changed')
        observe_retained(request, actual, shared_id, settling=True)

    if action == 'activate':
        require(not pending.exists() and not verified.exists() and not restored.exists(),
                'kdg_gateway_operation_used')
        require(digest(current_bytes) == base['pointer_sha256'], 'kdg_gateway_release_changed')
        verify_kdg = load_kdg_verifier(request['kdg_probe_sha256'])
        previous = parse(current_bytes)
        require(previous['sha'] == base['shared_release'] and Path(previous['compose']) == prior / 'compose.json'
                and 'kdg_frontend' not in previous, 'kdg_gateway_release_changed')
        gateway, _ = gateway_observation(base, mounted)
        require(gateway['Id'] == base['gateway']['id'] and gateway['State.StartedAt'] == base['gateway']['started_at'],
                'kdg_gateway_release_changed')
        network = observe_retained(request, gateway, request['shared_network_id'])
        ports = gateway_public_binding(gateway)
        require(ports == base['gateway']['ports'], 'kdg_gateway_public_binding_changed')
        verify_staged_frontend_image(request)
        verify_shared(verifier, apisix, split_layout)
        certificate, fingerprint = approved_certificate(config, config_hash, request, inputs)
        candidate_compose, candidate_apisix = projected_documents(request, compose, apisix, mounted, directory,
                                                                certificate)
        persist_candidate(directory, {'compose.json': candidate_compose, 'apisix.yaml': candidate_apisix,
                                      'config.yaml': config_bytes, 'previous.json': current_bytes})
        candidate = {**previous, 'compose': str(directory / 'compose.json'), 'kdg_frontend': request['frontend']}
        marker = {'owner': OWNER, 'operation': request['operation'], 'request_sha256': request_hash,
                  'shared_network_id': network, 'gateway_ports': ports, 'apisix_sha256': digest(candidate_apisix),
                  'host_inputs': inputs, 'phase': 'replacing'}
        if request['schema_version'] == 3:
            marker['fence'] = {'state': 'open', 'handles': None}
        journal = {'environment': 'production', 'candidate': candidate, 'previous': previous, 'kdg_gateway': marker}
        replace_gateway(request, pending, journal, gateway, directory / 'compose.json', prior, 'replacing',
                        lambda: verify_replacement_preimage(gateway, mounted, network))
        marker['phase'] = 'probing'
        save_journal(pending, journal)
        actual, location = gateway_observation(base, mounted, directory)
        require(location == directory and actual['Id'] != gateway['Id']
                and gateway_public_binding(actual) == ports, 'kdg_gateway_runtime_unverified')
        observe_retained(request, actual, network, active=True)
        verify_shared(verifier, apisix, split_layout)
        verify_kdg(fingerprint, request['frontend'])
        final, final_location = gateway_observation(base, mounted, directory)
        require(final_location == directory and final == actual and current.read_bytes() == current_bytes
                and read_config()[1] == config_hash, 'kdg_gateway_release_changed')
        observe_retained(request, final, network, active=True)
        release_gateway_ingress(request, pending, journal, final)
        save_journal(verified, journal)
        stage.save(current, stage.json_bytes(candidate))
        tls.durable_unlink(pending)
        return {'status': 'kdg_gateway_activated', 'request_sha256': request_hash, 'gateway': actual['Id']}

    if action == 'recover':
        require(pending.exists(), 'kdg_gateway_no_pending_operation')
        journal = stage.read_record(pending, maximum=MAX_JOURNAL_BYTES)
    else:
        require(action == 'withdraw' and not pending.exists() and verified.exists() and not restored.exists(),
                'kdg_gateway_no_active_operation')
        journal = stage.read_record(verified, maximum=MAX_JOURNAL_BYTES)
    marker = journal['kdg_gateway']
    require(journal['environment'] == 'production' and marker['owner'] == OWNER
            and marker['operation'] == request['operation'] and marker['request_sha256'] == request_hash
            and marker['phase'] in PHASES and marker['shared_network_id'] == request['shared_network_id']
            and marker['gateway_ports'] == base['gateway']['ports'],
            'kdg_gateway_recovery_binding_changed')
    require(marker['phase'] not in UNCERTAIN or daemon_settled, 'kdg_gateway_daemon_settlement_required')
    protected_directory(directory)
    previous_bytes = read_bound(previous_file, base['pointer_sha256'])
    previous = parse(previous_bytes)
    require(journal['previous'] == previous and journal['candidate'] == {
        **previous, 'compose': str(directory / 'compose.json'), 'kdg_frontend': request['frontend']},
        'kdg_gateway_recovery_binding_changed')
    promoted = stage.json_bytes(journal['candidate'])
    require(current_bytes == promoted or (action == 'recover' and current_bytes == previous_bytes),
            'kdg_gateway_release_changed')
    read_bound(directory / 'compose.json', request['projected_compose_sha256'])
    read_bound(directory / 'apisix.yaml', marker['apisix_sha256'])
    read_bound(directory / 'config.yaml', base['gateway_config_sha256'])
    found, location = gateway_observation(base, mounted, directory, allow_absent=True)
    require(action == 'recover' or location in (None, directory), 'kdg_gateway_runtime_unverified')
    if found:
        require(gateway_public_binding(found) == marker['gateway_ports'], 'kdg_gateway_public_binding_changed')
    observe_retained(request, found, marker['shared_network_id'], settling=True)
    if (location != mounted or not found['State.Running'] or found['State.OOMKilled']
            or set(found['NetworkSettings.Networks']) != {PROJECT + '_default'}):
        replace_gateway(request, pending, journal, found, prior / 'compose.json', prior, 'restoring',
                        lambda: verify_replacement_preimage(found, location, marker['shared_network_id']))
    marker['phase'] = 'restoration_probing'
    save_journal(pending, journal)
    actual, location = gateway_observation(base, mounted, directory)
    require(location == mounted and gateway_public_binding(actual) == marker['gateway_ports'],
            'kdg_gateway_recovery_unverified')
    observe_retained(request, actual, marker['shared_network_id'])
    verify_shared(verifier, apisix, split_layout)
    final, final_location = gateway_observation(base, mounted, directory)
    require(final_location == mounted and final == actual and current.read_bytes() == current_bytes,
            'kdg_gateway_recovery_unverified')
    observe_retained(request, final, marker['shared_network_id'])
    release_gateway_ingress(request, pending, journal, final)
    stage.save(current, previous_bytes)
    result = {'status': 'kdg_gateway_restored', 'request_sha256': request_hash, 'gateway': actual['Id']}
    stage.save(restored, stage.json_bytes(result))
    tls.durable_unlink(pending)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'activate', 'recover', 'withdraw'))
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--frontend-manifest', type=Path)
    for name in ('host-config-sha256', 'approval-sha256', 'certificate-sha256'):
        parser.add_argument('--' + name)
    parser.add_argument('--daemon-settled', action='store_true')
    args = parser.parse_args()
    try:
        names = ('host_config_sha256', 'approval_sha256', 'certificate_sha256')
        inputs = {name: getattr(args, name) for name in names}
        require((all(hash_value(value) for value in inputs.values()) if args.action == 'activate'
                 else not any(inputs.values())) and (not args.daemon_settled or args.action == 'recover'),
                'kdg_gateway_invocation_invalid')
        request = load_request(args.request, args.sha256, hosted=args.action != 'check')
        require_hosted_drain(args.action, request)
        if args.action in ('check', 'activate'):
            require(args.frontend_manifest is not None, 'kdg_gateway_frontend_manifest_required')
            check_frontend(args.frontend_manifest, request)
        if args.action == 'check':
            return {'status': 'kdg_gateway_request_checked', 'request_sha256': args.sha256}
        require(os.geteuid() == 0 and Path('/var/run/docker.sock').is_socket(), 'kdg_gateway_custody_invalid')
        for directory in (BASE.STATE, BASE.STAGE):
            protected_directory(directory)
        for name in list(os.environ):
            if name.startswith(('DOCKER_', 'COMPOSE_')):
                del os.environ[name]
        with BASE.release_lock(exclusive=True):
            return run_locked(args.action, request, args.sha256, inputs=inputs, daemon_settled=args.daemon_settled)
    except (OSError, AttributeError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        if type(error) is ValueError and re.fullmatch(r'kdg_[a-z0-9_]+', str(error)):
            raise SystemExit(str(error)) from None
        raise SystemExit('kdg_gateway_operation_blocked_or_requires_readback') from None


if __name__ == '__main__':
    print(json.dumps(main(), sort_keys=True))
