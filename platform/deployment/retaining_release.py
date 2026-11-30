"""Installed host entry point for compatible shared production runtime releases."""
from contextlib import nullcontext
from copy import deepcopy
import fcntl
import hashlib
import http.client
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import socket
import ssl
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import unquote, urlsplit

# -I drops the script directory. Import only siblings of the installed entry point.
HERE = Path(__file__).resolve().parent
INSTALL = Path('/opt/agriplatform-operations/retaining-release')
if __name__ == '__main__' and HERE != INSTALL:
    raise SystemExit('Installed shared release coordinator required')
sys.path.insert(0, str(HERE))
from release import HOSTED_RUNTIMES
from render_gateway import KDG_INGRESS, KDG_NETWORK, kdg_route, origin, require_compose, valid_kdg_frontend
from target_contract import database_url
from tls import renew as tls


def installed_module(filename, directory=HERE):
    spec = importlib.util.spec_from_file_location(filename.removesuffix('.py'), directory / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


host = installed_module('host-release.py')
registry = installed_module('registry-deploy.py')
CONFIG = Path('/etc/agriplatform/production.json')
PROJECT = 'agriplatform-production'
SERVICES = HOSTED_RUNTIMES | {'gateway'}
ROUTES = {'directory', 'leave', 'pts', 'pts-file-session', 'pts-file-read', 'scribeswell',
          'scribeswell-studies', 'kdg-api', 'kdg-web'}
LEDGERS = ('access', 'content', 'identity', 'leave', 'people', 'pts', 'scribeswell_studies')
BLOCKERS = ('tls-pending.json', 'maintenance-pending.json', 'maintenance-forward-pending.json',
            'forward-pending.json')
KIND = 'shared-retaining-runtime-v1'
REQUEST_LIMIT = 16384
SHA = re.compile(r'[0-9a-f]{40}')
DIGEST = re.compile(r'[0-9a-f]{64}')
IMAGE = re.compile(r'[a-z0-9][a-z0-9._:/-]*@sha256:[0-9a-f]{64}')
REPOSITORY = re.compile(r'ghcr\.io/[a-z0-9-]+/[a-z0-9_.-]+')
REVISION = re.compile(r'[a-zA-Z0-9_]{1,64}')
PUBLIC_TARGET = ('site', 'api', 'supabase_url', 'pts_file_origin')


class Refusal(ValueError):
    """A code which can be returned to the caller without printing private inputs."""


def require(condition, code):
    if not condition:
        raise Refusal(code)


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def fields(value, required, optional=()):
    return isinstance(value, dict) and set(required) <= value.keys() <= set(required) | set(optional)


def parse(data):
    return json.loads(data, object_pairs_hook=tls.unique_json_object)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def binding(value):
    return digest(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def release_selection(value):
    return (fields(value, ('sha', 'images')) and matches(SHA, value['sha'])
            and fields(value['images'], HOSTED_RUNTIMES)
            and all(matches(IMAGE, image) for image in value['images'].values()))


def admit(command, payload, *, operator=False):
    if not operator and command == 'retaining-release-probe':
        require(not payload, 'invalid_release_request')
        return None
    require(command == 'retaining-release', 'unsupported_release_command')
    require(len(payload) <= REQUEST_LIMIT, 'invalid_release_request')
    try:
        request = parse(payload)
    except (ValueError, TypeError):
        raise Refusal('invalid_release_request') from None
    require(isinstance(request, dict) and type(request.get('schema_version')) is int
            and request['schema_version'] == 1, 'invalid_release_request')
    action = request.get('action')
    common = ('schema_version', 'action')
    if action == 'deploy':
        require(fields(request, (*common, 'release'), ('registry', 'public_target'))
                and release_selection(request['release']), 'invalid_release_request')
        target = request.get('public_target')
        if not operator or 'public_target' in request:
            require(fields(target, PUBLIC_TARGET)
                    and all(isinstance(value, str) and value for value in target.values()),
                    'invalid_public_target')
    elif action == 'rollback' and operator:
        require(fields(request, (*common, 'release_sha'), ('registry',))
                and matches(SHA, request['release_sha']), 'invalid_release_request')
    elif action == 'reconcile' and operator:
        require(fields(request, (*common, 'release_sha', 'daemon_settled', 'target'), ('registry',))
                and matches(SHA, request['release_sha']) and request['daemon_settled'] is True
                and request['target'] in ('candidate', 'predecessor'), 'invalid_release_request')
    elif action == 'inspect' and operator:
        require(fields(request, common), 'invalid_release_request')
    else:
        raise Refusal('unsupported_release_action')
    if 'registry' in request:
        credential = request['registry']
        require(fields(credential, ('actor', 'token')), 'invalid_registry_inputs')
        registry.validate_credentials(credential['actor'], credential['token'])
    return request


def protected(path, *, directory=False):
    require(path.is_absolute() and path.resolve() == path, 'host_custody_invalid')
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        expected = stat.S_ISDIR if part != path or directory else stat.S_ISREG
        require(expected(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022,
                'host_custody_invalid')
    return info


def read(path, limit=1024 * 1024, *, private=False):
    info = protected(path)
    require(not private or not info.st_mode & 0o077, 'host_custody_invalid')
    with path.open('rb') as stream:
        value = stream.read(limit + 1)
    require(len(value) <= limit, 'host_input_too_large')
    return value


def host_config(path):
    data = read(path, 64 * 1024, private=True)
    config = parse(data)
    require(isinstance(config, dict), 'retaining_host_unconfigured')
    protocol = config.get('shared_release_protocol')
    selection = config.get('retaining_release')
    require(config.get('environment') == 'production' and 'bootstrap_evidence' not in config
            and fields(protocol, ('version', 'bootstrap_evidence')) and protocol['version'] == 'kdg-gateway-v1'
            and fields(selection, ('version', 'approval_dir', 'ledger_credentials', 'ledger_ca',
                                   'ledger_ca_sha256', 'repository'))
            and type(selection['version']) is int and selection['version'] == 1
            and isinstance(selection['ledger_ca'], str) and matches(DIGEST, selection['ledger_ca_sha256'])
            and matches(REPOSITORY, selection['repository']), 'retaining_host_unconfigured')
    return config, digest(data)


def approval_for(config, release_sha, config_digest):
    selection = config['retaining_release']
    path = Path(selection['approval_dir']) / (release_sha + '.json')
    raw = read(path, 64 * 1024, private=True)
    approved = parse(raw)
    require(fields(approved, ('schema_version', 'environment', 'host_config_sha256', 'predecessor',
                              'candidate', 'model_sha256', 'routes_sha256', 'kdg_frontend_sha256',
                              'ledgers', 'evidence'))
            and type(approved['schema_version']) is int and approved['schema_version'] == 1
            and approved['environment'] == 'production' and approved['host_config_sha256'] == config_digest
            and release_selection(approved['predecessor']) and release_selection(approved['candidate'])
            and approved['candidate']['sha'] == release_sha != approved['predecessor']['sha']
            and all(matches(DIGEST, approved[key])
                    for key in ('model_sha256', 'routes_sha256', 'kdg_frontend_sha256')), 'approval_invalid')
    require(approved['candidate']['images'] != approved['predecessor']['images']
            and all(image.startswith(f"{selection['repository']}/{name}@sha256:")
                    for name, image in approved['candidate']['images'].items()), 'candidate_images_invalid')
    require(valid_ledgers(approved['ledgers'])
            and fields(approved['evidence'], ('candidate_compatibility', 'predecessor_compatibility',
                                             'owner_migration_readback'))
            and all(matches(DIGEST, value) for value in approved['evidence'].values()), 'compatibility_evidence_invalid')
    for reference in approved['evidence'].values():
        evidence = path.parent / 'evidence' / (reference + '.json')
        require(digest(read(evidence, private=True)) == reference, 'compatibility_evidence_changed')
    return approved, digest(raw)


def valid_ledgers(ledgers):
    if not fields(ledgers, (*LEDGERS, 'scribeswell')):
        return False
    legacy = ledgers['scribeswell']
    return (fields(legacy, ('legacy_catalogue_sha256',))
            and matches(DIGEST, legacy['legacy_catalogue_sha256'])
            and all(isinstance(heads, list) and 0 < len(heads) <= 8
                    and all(matches(REVISION, head) for head in heads) and heads == sorted(set(heads))
                    for heads in (ledgers[name] for name in LEDGERS)))


def legacy_catalogue_sql():
    if HERE == INSTALL:
        directory = HERE
        protected(directory / 'catalogue.py')
    else:
        directory = HERE.parents[1] / 'apps/scribeswell/migrations'
    catalogue = installed_module('catalogue.py', directory)
    queries = {**catalogue.QUERIES, 'functions': catalogue.HEAD_FUNCTIONS}
    metadata = ','.join(f"'{name}', (SELECT json_agg(entry) FROM ({query}) AS entry)"
                        for name, query in queries.items())
    # The reader sees the catalog, with no grants on the public corpus schema.
    return f"""CASE WHEN EXISTS (
        SELECT 1 FROM pg_namespace WHERE nspname = 'scribeswell'
    ) AND NOT EXISTS (
        SELECT 1 FROM pg_class JOIN pg_namespace ON relnamespace = pg_namespace.oid
        WHERE nspname = 'scribeswell' AND relname = 'alembic_version'
    ) THEN jsonb_build_object('legacy_catalogue_sha256',
        encode(sha256(convert_to(json_build_object({metadata})::text, 'UTF8')), 'hex')) END"""


def owner_ledgers(config):
    settings = config['retaining_release']
    ca_bytes = read(Path(settings['ledger_ca']), 64 * 1024)
    require(digest(ca_bytes) == settings['ledger_ca_sha256'], 'ledger_ca_unverified')
    path = Path(settings['ledger_credentials'])
    value = read(path, 4096, private=True).decode().removesuffix('\n')
    require('\n' not in value and '\r' not in value, 'ledger_credentials_invalid')
    selected = urlsplit(database_url(value, config['supabase_url'], 'shared_release_ledger_reader'))
    require(selected.query == 'sslmode=verify-full', 'ledger_credentials_invalid')
    env = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'PGHOST': selected.hostname,
           'PGPORT': str(selected.port or 5432), 'PGDATABASE': 'postgres',
           'PGUSER': unquote(selected.username), 'PGPASSWORD': unquote(selected.password),
           'PGSSLMODE': 'verify-full', 'PGGSSENCMODE': 'disable',
           'PGCONNECT_TIMEOUT': '8', 'PGAPPNAME': KIND,
           'PGOPTIONS': '-c search_path=pg_catalog -c default_transaction_read_only=on '
                        '-c statement_timeout=5000 -c lock_timeout=2000'}
    statement = f"""BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
        SELECT jsonb_build_object('managed_ledgers', (
            SELECT jsonb_object_agg(owner_name, heads) FROM (
                SELECT owner_name, jsonb_agg(version_num ORDER BY version_num) AS heads
                FROM release_verification.ledger_versions GROUP BY owner_name
            ) AS grouped
        ), 'scribeswell', {legacy_catalogue_sql()});
        COMMIT;"""
    # libpq opens the CA itself. Give it the exact bytes checked above even if
    # the configured file is replaced during a credential or CA rotation.
    with tempfile.NamedTemporaryFile(prefix='agriplatform-ledger-ca-', suffix='.crt') as ca:
        ca.write(ca_bytes)
        ca.flush()
        env['PGSSLROOTCERT'] = ca.name
        result = host.execute(['psql', '-X', '-qAt', '--no-password', '-v', 'ON_ERROR_STOP=1', '-c', statement],
                              env=env, timeout=15, stdout=subprocess.PIPE).stdout
    observed = parse(result)
    require(fields(observed, ('managed_ledgers', 'scribeswell'))
            and fields(observed['managed_ledgers'], LEDGERS), 'owner_ledger_unverified')
    ledgers = {**observed['managed_ledgers'], 'scribeswell': observed['scribeswell']}
    require(valid_ledgers(ledgers), 'owner_ledger_unverified')
    return ledgers


def project(compose, images):
    require(fields(compose['services'], SERVICES) and fields(images, HOSTED_RUNTIMES)
            and all(matches(IMAGE, image) for image in images.values()), 'runtime_inventory_mismatch')
    projected = deepcopy(compose)
    for service, image in images.items():
        projected['services'][service]['image'] = image
    return projected


def model_inputs(path, pointer):
    read(path)
    compose, binds, routing = tls.gateway_release_inputs(path)
    require(compose.get('name') == PROJECT and fields(compose['services'], SERVICES)
            and set(compose['networks']) == {'default', KDG_INGRESS}
            and compose['networks'][KDG_INGRESS] == KDG_NETWORK, 'retained_model_invalid')
    services = compose['services']
    require(services['gateway']['networks'] == ['default', KDG_INGRESS]
            and all(not service.get('networks') or set(service['networks']) == {'default'}
                    for name, service in services.items() if name != 'gateway'), 'retained_model_invalid')
    images = {name: services[name]['image'] for name in HOSTED_RUNTIMES}
    require(release_selection({'sha': pointer['sha'], 'images': images})
            and matches(IMAGE, services['gateway']['image'])
            and all(pointer['images'].get(name) == image for name, image in images.items()), 'retained_images_invalid')
    # The recorded hosted model uses absolute files. Moving the Compose document may
    # not introduce a different env file, relative bind, or implicit override.
    require(not set(compose) - {'name', 'services', 'networks', 'volumes'}
            and all('build' not in service and 'extends' not in service and 'profiles' not in service
                    for service in services.values()), 'retained_model_invalid')
    model = deepcopy(compose)
    runtime_files = {}
    for name, service in model['services'].items():
        absolute = deepcopy(service.get('volumes', []))
        tls.retain_relative_gateway_binds(absolute, path.parent)
        require(absolute == service.get('volumes', []), 'retained_model_relative_input')
        for item in service.get('env_file', []):
            require(isinstance(item, dict) and item.get('format') == 'raw', 'retained_model_relative_input')
            runtime_path = Path(item['path'])
            runtime_files[str(runtime_path)] = digest(read(runtime_path, private=True))
        if name != 'gateway':
            del service['image']
    for name, (index, _) in binds.items():
        # Renewal may relocate these two mounts. Candidate Compose retains their exact current paths.
        model['services']['gateway']['volumes'][index] = name
    require(valid_kdg_frontend(pointer.get('kdg_frontend'))
            and {entry['id'] for entry in routing['routes']} == ROUTES
            and len(routing['routes']) == len(ROUTES), 'retained_routes_invalid')
    # Routing and APISIX settings remain bound across TLS renewal. Key material is
    # compared separately with the installed and serving pairs on every invocation.
    routes = {'routing': {**routing, 'ssls': [
        {key: value for key, value in entry.items() if key not in ('cert', 'key')}
        for entry in routing['ssls']]},
              'gateway_config_sha256': digest(read(binds['config.yaml'][1]))}
    policy_mounts = [mount for mount in services['content'].get('volumes', [])
                     if isinstance(mount, dict) and mount.get('target') == '/run/secrets/content-service-policy.json']
    require(len(policy_mounts) == 1 and policy_mounts[0].get('read_only') is True, 'content_policy_mount_invalid')
    policy = Path(policy_mounts[0]['source'])
    protected(policy.parent, directory=True)
    host.validate_content_policy(policy.parent, {'CONTENT_SERVICE_POLICY_FILE': policy_mounts[0]['target']})
    require(policy.name == 'content-service-policy.json', 'content_policy_mount_invalid')
    runtime_files[str(policy)] = digest(policy.read_bytes())
    return compose, binds, routing, images, binding({'model': model, 'runtime_files': runtime_files}), binding(routes)


def compose_command(compose_path, project=PROJECT):
    return ['docker', 'compose', '--env-file', '/dev/null', '-p', project, '-f', str(compose_path)]


def activate(compose_path, services, *, project=PROJECT):
    require(services and set(services) <= HOSTED_RUNTIMES, 'invalid_activation_selection')
    host.execute([*compose_command(compose_path, project), 'up', '-d', '--wait',
                  '--wait-timeout', '120', '--no-deps', '--pull', 'never', '--no-build', '--force-recreate',
                  *sorted(services)], timeout=240, start_new_session=True)


def docker_read(args):
    return host.execute(['docker', *args], timeout=15, stdout=subprocess.PIPE).stdout


def image_id(image):
    output = docker_read(['image', 'inspect', '--format', '{{.Id}}', image]).decode().strip()
    require(output.startswith('sha256:') and matches(DIGEST, output[7:]), 'docker_image_unverified')
    return output


def observe(compose, binds, allowed, *, recovering=False):
    ids = docker_read(['ps', '-aq', '--no-trunc', '--filter', f'label=com.docker.compose.project={PROJECT}']).decode().split()
    require(len(ids) <= len(SERVICES) and len(set(ids)) == len(ids)
            and all(matches(DIGEST, identity) for identity in ids), 'live_inventory_mismatch')
    selectors = ('Id', 'Config.Labels', 'Config.Image', 'Image', 'State.Status', 'State.StartedAt',
                 'State.OOMKilled', 'NetworkSettings.Networks', 'NetworkSettings.Ports', 'Mounts')
    expressions = ['{{json .' + key + '}}' for key in selectors]
    expressions.insert(7, '{{with index .State "Health"}}{{json .Status}}{{else}}null{{end}}')
    template = '[' + ','.join(expressions) + ']'
    rows = docker_read(['container', 'inspect', '--format', template, *ids]).splitlines() if ids else []
    require(len(rows) == len(ids), 'live_inventory_mismatch')
    observed = {}
    gateway = None
    for row in rows:
        identity, labels, image, actual, status, started, oom, health, networks, ports, mounts = parse(row)
        name = labels.get('com.docker.compose.service')
        require(identity in ids and name in SERVICES and name not in observed
                and labels.get('com.docker.compose.project') == PROJECT
                and labels.get('com.docker.compose.oneoff') == 'False', 'live_inventory_mismatch')
        choices = {compose['services']['gateway']['image']} if name == 'gateway' else allowed[name]
        require(image in choices and actual == image_id(image), 'live_image_mismatch')
        ok = (status == 'running' and oom is False
              and (name == 'gateway' or health == 'healthy'))
        require(ok or (recovering and name != 'gateway' and len(choices) > 1), 'live_health_unverified')
        if name == 'gateway':
            for filename, (_, source) in binds.items():
                target = '/usr/local/apisix/conf/' + filename
                selected = [entry for entry in mounts if entry['Destination'] == target]
                require(len(selected) == 1 and selected[0]['Source'] == str(source)
                        and selected[0]['Type'] == 'bind' and selected[0]['RW'] is False,
                        'live_gateway_mount_changed')
            published = {key: items for key, items in ports.items() if items}
            require(set(published) == {'9443/tcp'}
                    and sorted((item['HostIp'], item['HostPort']) for item in published['9443/tcp'])
                    == [('0.0.0.0', '443'), ('::', '443')],
                    'live_gateway_ports_changed')
            gateway = {'id': identity, 'started': started, 'ports': published, 'networks': networks}
        else:
            require(not any((ports or {}).values())
                    and (set(networks) == {PROJECT + '_default'} or not ok and not networks),
                    'live_runtime_network_changed')
        observed[name] = {'id': identity, 'started': started, 'image': image, 'healthy': ok}
    missing = SERVICES - observed.keys()
    require(not missing or recovering and missing <= {name for name, images in allowed.items() if len(images) > 1},
            'live_inventory_mismatch')
    for name in missing:
        observed[name] = {'id': None, 'started': None, 'image': None, 'healthy': False}
    ingress = host.validate_kdg_ingress()
    require(matches(DIGEST, ingress['network']) and ingress['gateway'] == gateway['id']
            and all(matches(DIGEST, ingress[name]) for name in ('api', 'web')), 'live_ingress_unverified')
    return observed, {'gateway': gateway, 'ingress': ingress}


def probe_route(api, fingerprint, path, budget, *, cors=None, method='GET', status=401,
                cache='private, no-store'):
    target = origin(api)
    request = (f'{method} {path} HTTP/1.1\r\nHost: {target.netloc}\r\nConnection: close\r\n'
               + (f'Origin: {cors}\r\n' if cors else '') + '\r\n').encode('ascii')
    context = ssl.create_default_context()
    with socket.create_connection(('127.0.0.1', target.port or 443), timeout=budget.timeout(5)) as tcp:
        tcp.settimeout(budget.timeout(5))
        with context.wrap_socket(tcp, server_hostname=target.hostname) as connection:
            require(digest(connection.getpeercert(binary_form=True)) == fingerprint, 'served_fingerprint')
            connection.settimeout(budget.timeout(5))
            connection.sendall(request)
            with http.client.HTTPResponse(tls.ProbeReader(connection, budget)) as response:
                response.begin()
                length = response.length
                data = response.read(65537)
                require(response.status == status and len(data) <= 65536
                        and (length is None or len(data) == length)
                        and (cache is None or response.getheader('Cache-Control') == cache)
                        and response.getheader('Set-Cookie') is None
                        and (cors is None or response.getheader('Access-Control-Allow-Origin') == cors),
                        'retained_private_route_unverified')
                body = parse(data)
                if status == 200:
                    require(isinstance(body, dict) and isinstance(body.get('data'), list)
                            and bool(body['data']) and body.get('total') == len(body['data']),
                            'retained_public_route_unverified')
                else:
                    require(isinstance(body, dict), 'retained_private_route_unverified')
                    detail = body.get('detail')
                    code = body.get('error_id') or body.get('code')
                    require(code == 'authentication_required' or isinstance(detail, dict)
                            and detail.get('code') == 'authentication_required',
                            'retained_private_route_unverified')


def verify_serving(config, pointer, routing, *, shared_routes=True):
    file_target = config['file_origins']['pts']
    targets = {'api': (config['api'], config), 'pts-files': (file_target['origin'], file_target),
               'kdg': ('https://' + tls.KDG_HOST, tls.certificate_settings(config, 'kdg'))}
    require(len(routing['ssls']) == len(targets)
            and {certificate['id'] for certificate in routing['ssls']} == set(targets)
            and sum(kdg_route(route) for route in routing['routes']) == 2, 'retained_tls_invalid')
    budget = tls.Budget(seconds=60)
    fingerprints = {}
    for name, (url, installed) in targets.items():
        hostname = origin(url).hostname
        certificate = tls.gateway_certificate(routing, hostname, name)
        paths = {field: Path(installed[field]) for field in ('cert', 'key')}
        for field, path in paths.items():
            require(read(path, 128 * 1024) == certificate[field].encode(), 'installed_tls_changed')
        fingerprints[name] = tls.validate(paths['cert'], paths['key'], hostname, budget)
    host.verify_kdg_gateway(fingerprints['kdg'], pointer['kdg_frontend'])
    if shared_routes:
        budget = tls.Budget(seconds=60)
        api, files = config['api'], file_target['origin']
        tls.verify_retry(api, fingerprints['api'], budget)
        probe_route(api, fingerprints['api'], '/leave/api/v1/me/organizations', budget,
                    cors='https://leave.machon.io')
        probe_route(api, fingerprints['api'], '/scribeswell/api/studies', budget)
        probe_route(api, fingerprints['api'], '/scribeswell/api/bible/books', budget, status=200, cache=None)
        probe_route(api, fingerprints['api'], '/pts/api/poetry', budget, cors=config['site'], cache='no-store')
        probe_route(files, fingerprints['pts-files'], '/api/file-session/prepare', budget,
                    cors=file_target['frontend_origin'], method='POST')
        probe_route(files, fingerprints['pts-files'], '/api/files/00000000-0000-0000-0000-000000000000', budget,
                    cors=file_target['frontend_origin'])


def compose_inventory(path, compose):
    result = host.execute([*compose_command(path), 'config', '--format', 'json', '--no-env-resolution'],
                          stdout=subprocess.PIPE, timeout=20).stdout
    effective = parse(result)
    require(effective.get('name') == PROJECT and fields(effective['services'], SERVICES)
            and all(effective['services'][name].get('image') == service['image']
                    for name, service in compose['services'].items()), 'compose_inventory_mismatch')


def checkpoint(control):
    require(not control.cancelled, 'release_interrupted')


def prepare_images(selections, credential, control):
    references = sorted(set(selections))
    missing = []
    for image in references:
        checkpoint(control)
        try:
            image_id(image)
        except subprocess.CalledProcessError:
            missing.append(image)
    if not missing:
        return
    require(credential is not None, 'required_images_missing_locally')
    with registry.registry_session(credential['actor'], credential['token'], control) as environment:
        for image in missing:
            checkpoint(control)
            host.execute(['docker', 'pull', image], env=environment, timeout=300, start_new_session=True)
            image_id(image)


def operation_state(state, release_sha):
    root = state / 'retaining-releases'
    root.mkdir(mode=0o700, exist_ok=True)
    protected(root, directory=True)
    attempt = root / release_sha
    attempt.mkdir(mode=0o700, exist_ok=True)
    protected(attempt, directory=True)
    return attempt


def selected_record(pointer, runtime_images):
    return {'sha': pointer['sha'], 'images': runtime_images}


def pointer_for(template, selection, compose_path, evidence, approved_sha, release_sha):
    pointer = {**template, **selection, 'compose': str(compose_path), 'evidence': str(evidence)}
    if selection['sha'] == release_sha:
        pointer['retaining_release'] = {'candidate_sha': release_sha, 'approval_sha256': approved_sha}
    return pointer


def safe_failure(error):
    if isinstance(error, (Refusal, tls.Failure)):
        return str(error)
    if isinstance(error, subprocess.TimeoutExpired):
        return 'command_timeout'
    return 'retaining_operation_failed'


def read_optional(path):
    if path.exists() or path.is_symlink():
        value = parse(read(path))
        require(isinstance(value, dict), 'host_operation_record_invalid')
        return value
    return None


def lock_release(state):
    path = state / 'release.lock'
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o640)
    stream = os.fdopen(fd, 'r+b')
    try:
        protected(path)
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        stream.close()
        raise Refusal('release_busy') from None
    except BaseException:
        stream.close()
        raise
    return stream


def operate(request, control, *, config_path=CONFIG):
    config, config_digest = host_config(config_path)
    state = Path(config['state_dir'])
    protected(state, directory=True)
    with lock_release(state):
        require(host_config(config_path)[1] == config_digest, 'host_config_changed')
        return run_locked(request, control, config, config_path, config_digest, state)


def run_locked(request, control, config, config_path, config_digest, state):
    action = request['action']
    if 'public_target' in request:
        target = {key: config[key] for key in ('site', 'api', 'supabase_url')}
        target['pts_file_origin'] = config['file_origins']['pts']['origin']
        require(request['public_target'] == target, 'public_target_mismatch')
    pending_path, current_path = state / 'release-pending.json', state / 'current.json'
    require(not any((state / name).exists() or (state / name).is_symlink() for name in BLOCKERS),
            'other_shared_operation_pending')
    pending = read_optional(pending_path)
    if action == 'reconcile':
        require(isinstance(pending, dict) and pending.get('kind') == KIND
                and pending.get('release_sha') == request['release_sha'], 'foreign_pending_operation')
    else:
        require(pending is None, 'shared_release_pending')
    checkpoint(control)
    require_compose()
    current = parse(read(current_path))
    source_path = Path(current['compose'])
    compose, binds, routing, images, model_sha, routes_sha = model_inputs(source_path, current)
    compose_inventory(source_path, compose)
    live_selection = selected_record(current, images)
    frontend_sha = binding(current['kdg_frontend'])
    if action == 'inspect':
        observed, ingress = observe(compose, binds, {name: {image} for name, image in images.items()})
        verify_serving(config, current, routing)
        return {'status': 'retained_baseline_verified', 'predecessor': live_selection,
                'host_config_sha256': config_digest, 'model_sha256': model_sha, 'routes_sha256': routes_sha,
                'kdg_frontend_sha256': frontend_sha, 'ledgers': owner_ledgers(config),
                'services': observed, 'ingress': ingress['ingress']}

    release_sha = request['release']['sha'] if action == 'deploy' else request['release_sha']
    approval, approval_sha = approval_for(config, release_sha, config_digest)
    require((approval['model_sha256'], approval['routes_sha256'], approval['kdg_frontend_sha256'])
            == (model_sha, routes_sha, frontend_sha), 'retaining_approval_stale')
    candidate, predecessor = approval['candidate'], approval['predecessor']
    attempt = state / 'retaining-releases' / release_sha
    deploy_receipt = read_optional(attempt / 'deploy.json')
    if action == 'deploy':
        require(request['release'] == candidate and live_selection == predecessor and deploy_receipt is None,
                'deploy_selection_unapproved_or_used')
        original, prior, target = 'deploy', current, 'candidate'
    elif action == 'rollback':
        require(deploy_receipt is not None and deploy_receipt['approval_sha256'] == approval_sha
                and deploy_receipt['selection'] == 'candidate' and live_selection == candidate
                and current.get('retaining_release') == {'candidate_sha': release_sha, 'approval_sha256': approval_sha},
                'rollback_selection_unapproved')
        original, prior, target = 'rollback', deploy_receipt['predecessor_pointer'], 'predecessor'
    else:
        require(pending['approval_sha256'] == approval_sha and live_selection in (candidate, predecessor)
                and pending['operation'] in ('deploy', 'rollback'), 'recovery_selection_unapproved')
        original, prior, target = pending['operation'], pending['predecessor_pointer'], request['target']

    selected = approval[target]
    allowed = {name: ({candidate['images'][name], predecessor['images'][name]} if pending
                      else {images[name]}) for name in HOSTED_RUNTIMES}
    before, retained = observe(compose, binds, allowed, recovering=pending is not None)
    retain_services = SERVICES - {name for name in HOSTED_RUNTIMES
                                  if candidate['images'][name] != predecessor['images'][name]}
    retained_services = {name: before[name] for name in retain_services}
    if pending:
        require(pending['retained'] == retained and pending['retained_services'] == retained_services,
                'retained_gateway_or_service_changed')
    require(owner_ledgers(config) == approval['ledgers'], 'owner_ledger_approval_stale')
    verify_serving(config, current, routing, shared_routes=pending is None)
    projected = project(compose, selected['images'])
    attempt = operation_state(state, release_sha)
    generated = attempt / (original + '-' + target + '-compose.json')
    evidence = attempt / (original + '.json')
    tls.save(generated, projected)
    compose_inventory(generated, projected)
    prepare_images((*candidate['images'].values(), *predecessor['images'].values()), request.get('registry'), control)

    # Pulls and the upstream checks can take time. Check the approved inputs and
    # topology again before writing durable intent and issuing a Compose command.
    require(host_config(config_path)[1] == config_digest and parse(read(current_path)) == current
            and approval_for(config, release_sha, config_digest)[1] == approval_sha
            and model_inputs(source_path, current) == (compose, binds, routing, images, model_sha, routes_sha),
            'retained_preimage_changed')
    require(observe(compose, binds, allowed, recovering=pending is not None) == (before, retained),
            'retained_preimage_changed')
    require(owner_ledgers(config) == approval['ledgers'], 'owner_ledger_approval_stale')
    checkpoint(control)

    result = pointer_for(current if target == 'candidate' else prior, selected, generated,
                         evidence, approval_sha, release_sha)
    journal = {'kind': KIND, 'operation': original, 'release_sha': release_sha,
               'approval_sha256': approval_sha, 'phase': 'activating', 'selection': target,
               'retained': retained, 'retained_services': retained_services,
               'predecessor_pointer': prior, 'current_pointer': current,
               'target_pointer': result, 'ledgers': approval['ledgers']}
    if pending:
        prior_attempt = {key: pending[key] for key in ('phase', 'selection', 'failure', 'supervisor', 'finished_at')
                         if key in pending}
        journal['attempt_history'] = [*pending.get('attempt_history', []), prior_attempt]
    changed = [name for name in HOSTED_RUNTIMES if before[name]['image'] != selected['images'][name]
               or not before[name]['healthy']]
    tls.save(pending_path, journal)
    try:
        if changed:
            started = int(time.time())
            try:
                activate(generated, changed)
            finally:
                journal['supervisor'] = host.supervisor_events('production', started,
                                                               [before[name]['id'] for name in changed if before[name]['id'] is not None])
        journal['phase'] = 'verifying'
        tls.save(pending_path, journal)
        checkpoint(control)
        expected = {name: {image} for name, image in selected['images'].items()}
        after, actual_retained = observe(projected, binds, expected)
        require(actual_retained == retained
                and all(after[name] == before[name] for name in SERVICES - set(changed)), 'retained_container_changed')
        verify_serving(config, result, routing)
        require(observe(projected, binds, expected) == (after, retained), 'live_inventory_changed_during_verification')
        require(owner_ledgers(config) == approval['ledgers'], 'owner_ledger_changed_during_release')
        require(host_config(config_path)[1] == config_digest and parse(read(current_path)) == current
                and approval_for(config, release_sha, config_digest)[1] == approval_sha
                and model_inputs(generated, result) == (projected, binds, routing, selected['images'], model_sha, routes_sha),
                'retained_preimage_changed')
        checkpoint(control)
        journal.update(phase='settled', services=after, finished_at=int(time.time()))
        tls.save(evidence, journal)
        tls.save(current_path, result)
        tls.durable_unlink(pending_path)
    except BaseException as error:
        journal['failure'] = safe_failure(error)
        tls.save(pending_path, journal)
        raise
    return {'status': 'retaining_release_settled', 'operation': original,
            'selection': target, 'sha': result['sha']}


def frame_timeout(signum, frame):
    raise Refusal('release_request_timeout')


def main():
    try:
        require(os.geteuid() == 0, 'installed_root_release_required')
        protected(HERE, directory=True)
        command = os.environ.get('SSH_ORIGINAL_COMMAND')
        operator = sys.argv[1:] == ['request'] and command is None
        require(operator or sys.argv[1:] == [], 'unsupported_release_command')
        command = 'retaining-release' if operator else command
        require(command in ('retaining-release', 'retaining-release-probe'), 'unsupported_release_command')
        os.environ.clear()
        os.environ.update(PATH='/usr/sbin:/usr/bin:/sbin:/bin', HOME='/root', LC_ALL='C.UTF-8',
                          DOCKER_HOST='unix:///var/run/docker.sock')
        os.umask(0o077)
        control = registry.Control()
        for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            signal.signal(signum, control.stop)
        if command == 'retaining-release-probe':
            host_config(CONFIG)
            report = {'status': 'retaining_release_ready'}
        else:
            signal.signal(signal.SIGALRM, frame_timeout)
            signal.alarm(15)
            try:
                request = admit(command, sys.stdin.buffer.read(REQUEST_LIMIT + 1), operator=operator)
            finally:
                signal.alarm(0)
            report = operate(request, control)
        print(json.dumps(report, sort_keys=True))
        return 0
    except Exception as error:
        print(json.dumps({'error': safe_failure(error)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
