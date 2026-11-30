"""Guard the first private KDG upstream deployment on the existing production host."""
import argparse
from hashlib import sha256
import http.client
from ipaddress import ip_address
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parent))
import host_preflight as preflight
from host_preflight import host_preflight_locked
from prepare_upstreams import INGRESS, PROJECT, compose_upstreams, unique_object


PENDING = 'upstreams-pending.json'
VERIFIED = 'upstreams-verified.json'
OP_LABEL = 'agriplatform.kdg.upstream-operation'
DOCKER = ('docker', '--host', 'unix:///var/run/docker.sock')
ROLES = {'api', 'web'}
HEX = r'[a-f0-9]{64}'
REQUEST_FIELDS = {
    'schema_version', 'operation', 'binding', 'compose_sha256', 'org', 'carrier', 'network',
    'shared_release', 'owner_ca_sha256', 'postgres_ca_sha256', 'api_bundle_sha256',
    'frontend_manifest_sha256', 'frontend_index_sha256',
}
MARKER_FIELDS = {'schema_version', 'operation', 'packet_sha256', 'baseline', 'phase', 'ingress_id'}
UNCERTAIN = {'creating_ingress', 'starting_compose'}
PHASES = UNCERTAIN | {'prepared', 'ingress_created', 'compose_returned_failure', 'probing', 'withdrawing'}


def require(condition, code='kdg_upstream_request_invalid'):
    if not condition:
        raise ValueError(code)


def json_bytes(value):
    return (json.dumps(value, indent=2) + '\n').encode()


def load_request(path, digest, *, hosted=False):
    if hosted:
        payload = preflight.checked_file(path, {0o600})
    else:
        with path.open('rb') as stream:
            payload = stream.read(16385)
    require(0 < len(payload) <= 16384 and re.fullmatch(HEX, digest) and sha256(payload).hexdigest() == digest)
    value = json.loads(payload, object_pairs_hook=unique_object)
    require(isinstance(value, dict) and value.keys() == REQUEST_FIELDS
            and type(value['schema_version']) is int and value['schema_version'] == 1)
    for name in ('operation', 'org'):
        identifier = UUID(value[name])
        require(identifier.int and str(identifier) == value[name])
    for name in REQUEST_FIELDS - {'schema_version', 'operation', 'binding', 'org'}:
        pattern = r'[a-f0-9]{40}' if name == 'shared_release' else HEX
        require(re.fullmatch(pattern, value[name]))
    require(sha256(json_bytes(compose_upstreams(value['binding']))).hexdigest() == value['compose_sha256'])
    return value


def docker(*args, timeout=12):
    return subprocess.run([*DOCKER, *map(str, args)], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, timeout=timeout, text=True).stdout.strip()


def inspect(kind, identity, fields):
    expression = '[' + ','.join('{{json .' + field + '}}' for field in fields) + ']'
    values = json.loads(docker(kind, 'inspect', '--format', expression, identity))
    return dict(zip(fields, values, strict=True))


def sync_parent(path):
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def save(path, payload):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(pending, path)
            sync_parent(path)
        finally:
            pending.unlink(missing_ok=True)


def read_record(path, *, maximum=16384):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_nlink == 1
                and stat.S_IMODE(info.st_mode) == 0o600, 'kdg_upstream_record_custody_invalid')
        payload = stream.read(maximum + 1)
    require(0 < len(payload) <= maximum, 'kdg_upstream_record_custody_invalid')
    return json.loads(payload, object_pairs_hook=unique_object)


def baseline(value, *, exact_release=True):
    config = json.loads(preflight.HOST_CONFIG.read_bytes())
    require(config['environment'] == 'production' and Path(config['state_dir']) == preflight.STATE
            and config['supabase_url'] == preflight.PROJECT, 'kdg_wrong_production_host')
    require(not any((preflight.STATE / name).exists() for name in (
        'release-pending.json', 'tls-pending.json', 'maintenance-pending.json',
        'maintenance-forward-pending.json', 'forward-pending.json')), 'kdg_production_change_pending')
    pointer = (preflight.STATE / 'current.json').read_bytes()
    current = json.loads(pointer)
    require(re.fullmatch(r'[a-f0-9]{40}', current['sha']) and 'kdg_frontend' not in current
            and (not exact_release or current['sha'] == value['shared_release']),
            'kdg_upstream_shared_release_changed')
    carrier = inspect('container', preflight.CARRIER,
                      ('Id', 'State.Running', 'State.Pid', 'State.StartedAt', 'State.Health.Status',
                       'State.OOMKilled', 'NetworkSettings.Networks', 'NetworkSettings.Ports'))
    network = inspect('network', preflight.NETWORK, ('Id', 'Name', 'Driver', 'EnableIPv6', 'Internal'))
    require(carrier['Id'] == value['carrier'] and network['Id'] == value['network']
            and carrier['State.Running'] and not carrier['State.OOMKilled']
            and carrier['State.Health.Status'] == 'healthy'
            and set(carrier['NetworkSettings.Networks']) == {preflight.NETWORK}
            and not any((carrier['NetworkSettings.Ports'] or {}).values())
            and network['Name'] == preflight.NETWORK and network['Driver'] == 'bridge'
            and network['EnableIPv6'] and not network['Internal'], 'kdg_upstream_carrier_changed')
    return {'pointer_sha256': sha256(pointer).hexdigest(), 'carrier_id': carrier['Id'],
            'carrier_started_at': carrier['State.StartedAt'], 'carrier_pid': carrier['State.Pid']}


def check_images(value):
    for role, label, field in (
        ('api', 'agriplatform.kdg.bundle-sha256', 'api_bundle_sha256'),
        ('web', 'agriplatform.kdg.frontend-sha256', 'frontend_manifest_sha256'),
    ):
        identity = value['binding'][role + '_image']
        image = inspect('image', identity, ('Id', 'Os', 'Architecture', 'Config.User', 'Config.Labels'))
        require(image['Id'] == identity and image['Os'] == 'linux' and image['Architecture'] == 'amd64'
                and image['Config.User'] == '65532:65532' and image['Config.Labels'][label] == value[field],
                'kdg_upstream_image_unverified')


def inventory():
    ids = docker('network', 'ls', '-q', '--no-trunc', '--filter', 'name=^' + INGRESS + '$').split()
    require(len(ids) <= 1, 'kdg_upstream_ingress_ambiguous')
    network = inspect('network', ids[0], ('Id', 'Name', 'Internal', 'Driver', 'Labels', 'Containers')) if ids else None
    containers = {}
    ids = docker('ps', '--all', '--quiet', '--no-trunc', '--filter', 'label=com.docker.compose.project=' + PROJECT).split()
    for identity in ids:
        item = inspect('container', identity, ('Id', 'Image', 'Config.Labels', 'Config.User', 'State',
                                               'HostConfig.ReadonlyRootfs', 'HostConfig.CapDrop',
                                               'NetworkSettings.Networks', 'NetworkSettings.Ports'))
        role = item['Config.Labels']['com.docker.compose.service']
        require(role in ROLES and role not in containers, 'kdg_upstream_unexpected_service')
        containers[role] = item
    return network, containers


def require_owned(value, network, containers):
    for role, item in containers.items():
        require(item['Config.Labels'].get(OP_LABEL) == value['operation']
                and item['Image'] == value['binding'][role + '_image'], 'kdg_upstream_foreign_service')
    if network:
        require(network['Internal'] and network['Driver'] == 'bridge'
                and network['Labels'].get(OP_LABEL) == value['operation'], 'kdg_upstream_foreign_ingress')
        require(set(network['Containers'] or {}) <= {item['Id'] for item in containers.values()},
                'kdg_upstream_foreign_member')
        require(network['Name'] == INGRESS, 'kdg_upstream_foreign_ingress')


def probe(address, path, host):
    target = ip_address(address)
    require(target.version == 4 and target.is_private, 'kdg_upstream_ingress_address_invalid')
    connection = http.client.HTTPConnection(str(target), 8000, timeout=4)
    try:
        connection.request('GET', path, headers={'Host': host, 'Connection': 'close'})
        response = connection.getresponse()
        return response.status, response.getheader('Cache-Control'), response.read(1048577)
    finally:
        connection.close()


API_TLS = """from hashlib import sha256
import os, socket, ssl, struct, sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
def verified_ca(path, expected):
    material = Path(path).read_bytes()
    if sha256(material).hexdigest() != expected:
        raise RuntimeError('kdg_upstream_mounted_ca_mismatch')
    return ssl.create_default_context(cadata=material.decode('ascii'))
owner = verified_ca('/run/kdg/owner-ca.pem', sys.argv[1])
trust = verified_ca('/run/kdg/postgres-ca.pem', sys.argv[2])
# Match libpq's verify-full policy for the pinned PostgreSQL CA, which lacks KeyUsage.
trust.verify_flags &= ~ssl.VERIFY_X509_STRICT
with socket.create_connection(('kdg-owner.internal',8443),timeout=3) as connection:
    with owner.wrap_socket(connection,server_hostname='kdg-owner.internal'):
        pass
database = urlsplit(os.environ['KDG_OWN_DATABASE_URL'])
address = parse_qs(database.query,strict_parsing=True)['hostaddr'][0]
with socket.create_connection((address,5432),timeout=3) as connection:
    connection.sendall(struct.pack('!II',8,80877103))
    if connection.recv(1) != b'S':
        raise RuntimeError('postgres_tls_refused')
    with trust.wrap_socket(connection,server_hostname=database.hostname):
        pass
"""


def verify_running(value, network, containers, ingress_id):
    require_owned(value, network, containers)
    require(network and network['Id'] == ingress_id and containers.keys() == ROLES
            and set(network['Containers']) == {item['Id'] for item in containers.values()},
            'kdg_upstream_topology_unverified')
    owner = inspect('network', preflight.NETWORK, ('Id', 'Containers'))
    require(owner['Id'] == value['network'] and set(owner['Containers']) == {value['carrier'], containers['api']['Id']},
            'kdg_upstream_owner_membership_changed')
    for role, item in containers.items():
        networks = item['NetworkSettings.Networks']
        expected = {INGRESS, preflight.NETWORK} if role == 'api' else {INGRESS}
        require(set(networks) == expected and 'kdg-' + role in networks[INGRESS]['Aliases']
                and item['State']['Running'] and not item['State']['OOMKilled']
                and item['State']['Health']['Status'] == 'healthy' and item['Config.User'] == '65532:65532'
                and item['HostConfig.ReadonlyRootfs'] and item['HostConfig.CapDrop'] == ['ALL']
                and not any((item['NetworkSettings.Ports'] or {}).values()), 'kdg_upstream_runtime_unverified')
        address = networks[INGRESS]['IPAddress']
        if role == 'web':
            status, cache, body = probe(address, '/', 'kdg.machon.io')
            require(status == 200 and cache == 'no-store' and len(body) <= 1048576
                    and sha256(body).hexdigest() == value['frontend_index_sha256'], 'kdg_upstream_web_unverified')
        else:
            status, cache, body = probe(address, '/api/v1/context', 'kdg-api')
            require(status == 401 and cache == 'private, no-store'
                    and json.loads(body)['error_id'] == 'authentication_required', 'kdg_upstream_api_unverified')
            docker('exec', item['Id'], '/opt/python/bin/python3.15', '-I', '-B', '-c', API_TLS,
                   value['owner_ca_sha256'], value['postgres_ca_sha256'], timeout=18)


def recover(value, digest, root, marker, original, write_phase, *, daemon_settled):
    require(marker['phase'] not in UNCERTAIN or daemon_settled, 'kdg_upstream_daemon_settlement_required')
    network, containers = inventory()
    require_owned(value, network, containers)
    if marker['phase'] == 'creating_ingress' and network:
        marker['ingress_id'] = network['Id']
    require(network is None or network['Id'] == marker['ingress_id'], 'kdg_upstream_ingress_identity_changed')
    require(not containers or network, 'kdg_upstream_topology_unverified')
    write_phase('withdrawing')
    terminal_path = root / ('upstreams-' + value['operation']) / 'terminal.json'
    terminal = read_record(terminal_path) if terminal_path.exists() else {}
    for role, item in containers.items():
        identity = item['Id']
        if item['State']['Running']:
            docker('stop', '--time', '25', identity, timeout=32)
        state = inspect('container', identity, ('State',))['State']
        require(not state['Running'], 'kdg_upstream_container_still_running')
        terminal[role] = {key: state[key] for key in ('ExitCode', 'OOMKilled')}
        save(terminal_path, json_bytes(terminal))
        docker('rm', identity)
    if network:
        current, residual = inventory()
        require_owned(value, current, residual)
        require(current and current['Id'] == network['Id'] and not residual and not current['Containers'],
                'kdg_upstream_ingress_not_empty')
        docker('network', 'rm', network['Id'])
    require(inventory() == (None, {}) and baseline(value, exact_release=False) == original,
            'kdg_upstream_recovery_unverified')
    owner = inspect('network', preflight.NETWORK, ('Id', 'Containers'))
    require(owner['Id'] == value['network'] and set(owner['Containers']) == {value['carrier']},
            'kdg_upstream_owner_membership_changed')
    return {'status': 'kdg_upstreams_recovered', 'packet_sha256': digest, 'terminal': terminal}


def run_locked(action, value, digest, root, *, daemon_settled=False, withdraw_incomplete=False):
    pending = root / PENDING
    verified = root / VERIFIED
    original = baseline(value, exact_release=action != 'recover')
    if action == 'recover':
        marker = read_record(pending)
        require(marker.keys() == MARKER_FIELDS and marker['schema_version'] == 1
                and marker['operation'] == value['operation'] and marker['packet_sha256'] == digest
                and marker['phase'] in PHASES,
                'kdg_upstream_recovery_binding_changed')
    else:
        require(not verified.exists(), 'kdg_upstream_already_staged')
        require(action == 'stage' and not pending.exists(), 'kdg_upstream_recovery_required')
        require(inventory() == (None, {}), 'kdg_upstream_name_collision')
        inputs = SimpleNamespace(**value, owner_install=value['binding']['owner_install'],
                                 database_stage=value['binding']['database_stage'])
        host_preflight_locked(inputs, docker_prefix=DOCKER)
        check_images(value)
        marker = {'schema_version': 1, 'operation': value['operation'], 'packet_sha256': digest,
                  'baseline': original, 'phase': 'prepared', 'ingress_id': None}

    def phase(name):
        marker['phase'] = name
        save(pending, json_bytes(marker))

    operation = root / ('upstreams-' + value['operation'])
    if action == 'recover':
        if verified.exists():
            result = read_record(verified)
            require(marker['phase'] in {'probing', 'withdrawing'} and result['packet_sha256'] == digest
                    and result['ingress_id'] == marker['ingress_id'] and result['baseline'] == marker['baseline'],
                    'kdg_upstream_recovery_binding_changed')
            if not withdraw_incomplete and marker['phase'] != 'withdrawing':
                network, containers = inventory()
                require(result['containers'] == {role: item['Id'] for role, item in containers.items()},
                        'kdg_upstream_recovery_binding_changed')
                verify_running(value, network, containers, marker['ingress_id'])
                require(baseline(value, exact_release=False) == original, 'kdg_upstream_host_baseline_changed')
        if not verified.exists() or withdraw_incomplete or marker['phase'] == 'withdrawing':
            result = recover(value, digest, root, marker, original, phase, daemon_settled=daemon_settled)
            operation.mkdir(mode=0o700, exist_ok=True)
            save(operation / 'recovery.json', json_bytes(result))
            verified.unlink(missing_ok=True)
    else:
        require(not operation.exists(), 'kdg_upstream_operation_already_recorded')
        phase('prepared')
        operation.mkdir(mode=0o700)
        path = operation / 'compose.json'
        document = compose_upstreams(value['binding'])
        for service in document['services'].values():
            service['labels'] = {OP_LABEL: value['operation']}
        save(path, json_bytes(document))
        command = ('compose', '--env-file', '/dev/null', '-p', PROJECT, '-f', path)
        phase('creating_ingress')
        identity = docker('network', 'create', '--driver', 'bridge', '--internal',
                          '--label', OP_LABEL + '=' + value['operation'], INGRESS)
        require(re.fullmatch(HEX, identity), 'kdg_upstream_ingress_identity_changed')
        marker['ingress_id'] = identity
        phase('ingress_created')
        phase('starting_compose')
        try:
            docker(*command, 'up', '-d', '--no-build', '--pull', 'never', '--wait', '--wait-timeout', '45', timeout=55)
        except subprocess.CalledProcessError as error:
            if error.returncode > 0:
                phase('compose_returned_failure')
            raise
        phase('probing')
        network, containers = inventory()
        verify_running(value, network, containers, identity)
        require(baseline(value) == original, 'kdg_upstream_host_baseline_changed')
        result = {'status': 'kdg_upstreams_staged_privately', 'packet_sha256': digest, 'ingress_id': identity,
                  'containers': {role: item['Id'] for role, item in containers.items()}, 'baseline': original}
        save(verified, json_bytes(result))
    pending.unlink()
    sync_parent(pending)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'stage', 'recover'))
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--daemon-settled', action='store_true',
                        help='recover an uncertain operation after verifying its Docker work has stopped')
    parser.add_argument('--withdraw-incomplete', action='store_true',
                        help='withdraw an incomplete stage instead of finalizing a previously verified result')
    args = parser.parse_args()
    try:
        require(not (args.daemon_settled or args.withdraw_incomplete) or args.action == 'recover')
        value = load_request(args.request, args.sha256, hosted=args.action != 'check')
        if args.action == 'check':
            return {'status': 'kdg_private_upstream_request_checked', 'packet_sha256': args.sha256}
        root = preflight.STAGE
        info = root.lstat()
        require(os.geteuid() == 0 and stat.S_ISDIR(info.st_mode) and info.st_uid == 0
                and not info.st_mode & 0o022 and Path('/var/run/docker.sock').is_socket(),
                'kdg_upstream_host_custody_invalid')
        for name in ('DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_TLS_VERIFY', 'DOCKER_CERT_PATH',
                     'COMPOSE_FILE', 'COMPOSE_ENV_FILES', 'COMPOSE_PROFILES'):
            os.environ.pop(name, None)
        with preflight.release_lock(exclusive=True):
            return run_locked(args.action, value, args.sha256, root, daemon_settled=args.daemon_settled,
                              withdraw_incomplete=args.withdraw_incomplete)
    except (OSError, ValueError, TypeError, AttributeError, KeyError, subprocess.SubprocessError, http.client.HTTPException) as error:
        if type(error) is ValueError and re.fullmatch(r'kdg_[a-z0-9_]+', str(error)):
            raise SystemExit(str(error)) from None
        raise SystemExit('kdg_private_upstream_operation_blocked_or_requires_readback') from None


if __name__ == '__main__':
    print(json.dumps(main(), sort_keys=True))
