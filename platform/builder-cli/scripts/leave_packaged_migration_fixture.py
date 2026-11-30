"""One-use local proof for the packaged People and Leave migration jobs."""

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
from importlib.machinery import all_suffixes
from importlib import metadata
from ipaddress import IPv4Network
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import stat
import subprocess
import sys
import time
from types import SimpleNamespace
from urllib.request import ProxyHandler, build_opener


ENTRY = Path(__file__).resolve()
ROOT = ENTRY.parents[3]
FRAME = ROOT / '.local/e1-d5-packaged-20261125.fGVFUA'
PACKETS = FRAME / 'hosted-migration-packets'
BUNDLE = FRAME / 'access-build-source/services/access/runtime-bundle'
PYTHON = BUNDLE / 'python/bin/python3.15'
SITE = BUNDLE / 'site-packages'
DEPLOYMENT = ROOT / 'platform/deployment'
HOSTED_ADAPTER_HASH = '332c8cdc7aeff645165a7fd6b8d3d905987a7ec3e6ac152d7d86c452d61e21f3'
FROZEN = ROOT / 'apps/scribeswell/.local/shared-adoption-identity30'
QUALIFIER = FROZEN / 'services/access/tests/qualify_hosted_e1.py'
ROLE_SCRIPTS = {
    'people': ROOT / 'services/people/tools/prepare_roles.sql',
    'leave': ROOT / 'apps/leave/api/tools/prepare_roles.sql',
}
ROLE_SCRIPT_HASHES = {
    'people': '36e5b8feea521c1020c21a84c48ee8fa491851220e2d7494102a47f185ed33ca',
    'leave': 'ade3e47e5a9ae3407422317ce087109d73a4b34acd555bfc52acb44c2d93224e',
}
INVENTORY = FRAME / 'local-image-inventory.json'
INVENTORY_HASH = '19ff300968585028657122f2845bd1e0d531330d046f4586cf2c40656a4be3e9'
PROVENANCE_HASH = '4d963edd3273165abd352a9f62295545816a454039965f3909751521176dc776'
DOCKER = Path('/usr/bin/docker')
IP = Path('/usr/bin/ip')
SOCKET = Path('/run/docker.sock')
DISKS = (FRAME, Path('/var/lib/docker'), Path('/var/lib/containerd'), Path('/mnt/c'))
SCOPE = 'leave-e1-local-packaged-hosted-migrations-only'
PLATFORM = 'linux/amd64'
DOCKER_VERSION = '29.9.1'
POSTGRES = 'sha256:81c6dd7dfc77117c0932097c0c1aef887991035c963ee9b5cb4d08a51caf566a'
AUTH = 'sha256:1181bff5ba4ce440013a63cef9f4cf13024c432d705c9b1fbc9e5b949e852f48'
NONCE = r'[0-9a-f]{32}'
DIGEST = r'[0-9a-f]{64}'
HEADS = {'people': '0002_employment', 'leave': '0006_draft_input_version'}
TABLES = {'people': 'people.employment', 'leave': 'leave.draft',
          'identity': 'identity.users', 'access': 'access.applications'}
RESOURCE_LABEL = 'io.agriplatform.leave.packaged-migration'
NETWORK_SUBNET = '10.250.241.16/28'
OWNER_ENTRYPOINT = ['/opt/python/bin/python3.15', '/srv/migrate.py']
MIGRATION_FAILURE = b'owned_migration_failed_requires_reconciliation'
PROCESS_OUTPUT_LIMIT = 64 * 1024
HOSTED_RECEIPT_LIMIT = 1024**2
BOUNDS = {
    'minimum_free_bytes': 3 * 1024**3, 'run_seconds': 900,
    'constructor_seconds': 480, 'readiness_seconds': 45, 'job_seconds': 45,
    'command_seconds': 15, 'stop_seconds': 8, 'cleanup_seconds': 600,
    'cpu': 1, 'postgres_memory_mib': 512, 'other_memory_mib': 256,
    'pids': 128, 'log_max_bytes': 1024**2, 'people_leave_database_credential_minutes': 20,
}
POSTGRES_COMMAND = ('postgres', '-D', '/etc/postgresql',
                    '-c', 'log_connections=on', '-c', 'log_destination=stderr',
                    '-c', 'logging_collector=off', '-c', 'log_min_messages=warning',
                    '-c', 'log_line_prefix=le1-pg [%p] ',
                    '-c', 'log_statement=none', '-c', 'log_duration=off',
                    '-c', 'log_min_duration_statement=-1', '-c', 'log_min_duration_sample=-1',
                    '-c', 'log_transaction_sample_rate=0', '-c', 'log_min_error_statement=panic',
                    '-c', 'log_parameter_max_length=0', '-c', 'log_parameter_max_length_on_error=0')
# These programs run only in the pinned Leave migration image, with no network
# and only its individual job directory mounted. The writer is the image entrypoint.
REPORT_INITIALIZER_CAPS = ('CHOWN', 'DAC_OVERRIDE')
REPORT_READER_CAPS = ('DAC_OVERRIDE',)
REPORT_SETUP = 'import os; os.chown("/evidence", 65532, 65532)'
REPORT_READ = '''
import os, stat, sys
fd = os.open("/evidence/migrations.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
with os.fdopen(fd, "rb") as report:
    info = os.fstat(report.fileno())
    if not (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
            and (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) == (65532, 65532, 0o600)
            and 0 < info.st_size <= 4096
            and not os.path.lexists("/evidence/migrations.tmp")):
        sys.exit(1)
    sys.stdout.buffer.write(report.read(4097))
'''
INSPECT = ('{"id":{{json .Id}},"image":{{json .Image}},"labels":{{json .Config.Labels}},'
           '"network":{{json .HostConfig.NetworkMode}},"ports":{{json .NetworkSettings.Ports}},'
           '"running":{{json .State.Running}},"exit_code":{{json .State.ExitCode}},'
           '"oom_killed":{{json .State.OOMKilled}},"user":{{json .Config.User}},'
           '"path":{{json .Path}},"args":{{json .Args}},"mounts":{{json .Mounts}},'
           '"networks":{{json .NetworkSettings.Networks}}}')
IMAGE_INSPECT = ('{"id":{{json .Id}},"os":{{json .Os}},"arch":{{json .Architecture}},'
                 '"user":{{json (index .Config "User")}},"labels":{{json (index .Config "Labels")}},'
                 '"entrypoint":{{json (index .Config "Entrypoint")}},'
                 '"volumes":{{json (index .Config "Volumes")}}}')


class Refusal(RuntimeError):
    pass


class MigrationRejected(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise Refusal(message)


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def closed_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'duplicate evidence key')
            result[key] = value
        return result

    def reject_constant(_):
        raise Refusal('invalid evidence value')

    try:
        return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject_constant)
    except (ValueError, UnicodeError) as error:
        raise Refusal('invalid JSON evidence') from error


@contextmanager
def regular(path):
    require(path.resolve(strict=True) == path, 'bound path is not canonical')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as handle:
        require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode), 'bound input is not regular')
        yield handle


def file_binding(path, handle=None):
    if handle is None:
        with regular(path) as opened:
            return file_binding(path, opened)
    return {'path': str(path), 'sha256': hashlib.file_digest(handle, 'sha256').hexdigest(),
            'mode': stat.S_IMODE(os.fstat(handle.fileno()).st_mode)}


def private_dir(path):
    info = path.lstat()
    require(path.resolve(strict=True) == path and stat.S_ISDIR(info.st_mode)
            and info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700,
            'private packet directory required')


def private_read(path, maximum=256 * 1024):
    with regular(path) as handle:
        info = os.fstat(handle.fileno())
        require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o600
                and info.st_nlink == 1 and info.st_size <= maximum, 'private regular evidence required')
        raw = handle.read(maximum + 1)
    require(len(raw) <= maximum, 'private evidence too large')
    return raw


def write_once(path, value, *, raw=False):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags, 0o600), 'wb') as handle:
        handle.write(value if raw else canonical(value))
        handle.flush()
        os.fsync(handle.fileno())
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def module_at(name, path, expected):
    with regular(path) as source:
        raw = source.read()
    require(sha(raw) == expected, 'bound executable source changed')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec', dont_inherit=True), module.__dict__)
    return module


def frozen_import_binding(owner_root):
    """Bind executable files under the frozen owner's normal Python import roots."""
    require(owner_root.is_dir() and owner_root.resolve(strict=True) == owner_root,
            'frozen owner import root changed')
    suffixes = tuple(all_suffixes())
    files = {}
    for root, dirs, names in os.walk(owner_root):
        path = Path(root)
        dirs[:] = [name for name in dirs if not name.startswith('.')
                   and name not in ('__pycache__', 'runtime-bundle')]
        require(not any((path / name).is_symlink() for name in dirs), 'frozen import directory symlink')
        for name in names:
            if name.endswith(suffixes):
                source = path / name
                files[source.relative_to(owner_root).as_posix()] = file_binding(source)['sha256']
    return {'root': str(owner_root), 'files': len(files), 'sha256': sha(canonical(files))}


def inventory_binding():
    binding = file_binding(INVENTORY)
    require(binding['sha256'] == INVENTORY_HASH, 'local image inventory changed')
    value = closed_json(INVENTORY.read_bytes())
    images = {entry['name']: entry for entry in value['images']}
    require(len(value['images']) == len(images) and set(images) == {
        'access-runtime', 'people-runtime', 'people-migrations', 'leave-runtime', 'leave-migrations'
    }, 'five verified owner images required')
    return {'evidence': binding, 'base': value['base_image_id'], 'images': images}


def package_binding(expected_versions):
    provenance = BUNDLE / 'provenance.json'
    binding = file_binding(provenance)
    require(binding['sha256'] == PROVENANCE_HASH, 'Access bundle provenance changed')
    inventory = closed_json(provenance.read_bytes())
    require(inventory['python_version'] == '3.15.0', 'Access bundle interpreter version changed')
    required = {name: entry for name, entry in inventory['files'].items()
                if name.startswith(('python/', 'site-packages/'))}
    observed = {path.relative_to(BUNDLE).as_posix()
                for prefix in ('python', 'site-packages')
                for path in (BUNDLE / prefix).rglob('*') if path.is_symlink() or not path.is_dir()}
    require(observed == set(required), 'Access bundle executable or dependency inventory changed')
    for name, entry in required.items():
        path = BUNDLE / name
        if 'link' in entry:
            require(path.is_symlink() and str(path.readlink()) == entry['link']
                    and path.resolve(strict=True).is_relative_to(BUNDLE), 'Access bundle symlink changed')
        else:
            require(file_binding(path)['sha256'] == entry['sha256'], 'Access bundle content changed')
    versions = {item.metadata['Name'].casefold(): item.version
                for item in metadata.distributions(path=[str(SITE)])}
    require(all(versions.get(name.casefold()) == value for name, value in expected_versions.items()),
            'Access bundle package versions changed')
    return {'provenance': binding, 'file_count': len(required), 'site_packages': str(SITE),
            'versions': versions, 'interpreter': file_binding(PYTHON)}


def packet_manifest(nonce, packet):
    adapter_path = DEPLOYMENT / 'leave_hosted.py'
    adapter = module_at('_packaged_packet_hosted_adapter', adapter_path, HOSTED_ADAPTER_HASH)
    adapter_binding = file_binding(adapter_path)
    require(adapter_binding['sha256'] == HOSTED_ADAPTER_HASH, 'hosted adapter changed during verification')
    owner = adapter.owner_binding()
    sources = {name: file_binding(path) for name, path in ROLE_SCRIPTS.items()}
    require({name: info['sha256'] for name, info in sources.items()} == ROLE_SCRIPT_HASHES,
            'reviewed owner role script changed')
    return {
        'schema_version': 1, 'scope': SCOPE, 'nonce': nonce,
        'inputs': {'entrypoint': file_binding(ENTRY), 'Docker': file_binding(DOCKER), 'ip': file_binding(IP),
                   'coordinator': file_binding(DEPLOYMENT / 'release.py'),
                   'hosted_adapter': adapter_binding,
                   'owner_pins': file_binding(DEPLOYMENT / 'leave-hosted-owner-pins.json'),
                   'owner_constructor': file_binding(QUALIFIER), 'owner_role_scripts': sources,
                   'frozen_owner': {key: value for key, value in owner.items() if key != 'sources'},
                   'frozen_source_count': len(owner['sources']),
                   'frozen_imports': frozen_import_binding(QUALIFIER.parents[1]),
                   'Access_bundle': package_binding(adapter.PACKAGES),
                   'owner_images': inventory_binding()},
        'target': {'docker_socket': str(SOCKET), 'server_version': DOCKER_VERSION,
                   'platform': PLATFORM, 'network': name_for(nonce, 'network'),
                   'network_driver': 'bridge', 'network_masquerade': False, 'network_subnet': NETWORK_SUBNET,
                   'postgres': POSTGRES, 'gotrue': AUTH, 'postgres_version': 170006,
                   'postgres_command': POSTGRES_COMMAND,
                   'publish': ['127.0.0.1::5432', '127.0.0.1::9999'],
                   'recipient_namespace': 'container:<observed Postgres ID>',
                   'pull': 'never'},
        'bounds': BOUNDS, 'disks': [str(path) for path in DISKS],
        'constructor_receipt_max_bytes': HOSTED_RECEIPT_LIMIT,
        'container_logging': {'driver': 'local', 'files': 1, 'compression': False},
        'jobs': {'heads': HEADS, 'entrypoint': OWNER_ENTRYPOINT, 'user': '65532:65532',
                 'cases': ['upgrade', 'repeat', 'runtime-refusal', 'reconciled-repeat'],
                 'runtime_refusal_login': 'one successful Postgres authorization per job nonce marker',
                 'leave_report': 'one isolated directory per job; final UID/GID 65532 and mode 0600',
                 'report_helpers': {'network': 'none', 'user': '0:0', 'read_only': True,
                                    'initializer_capabilities': REPORT_INITIALIZER_CAPS,
                                    'reader_capabilities': REPORT_READER_CAPS}},
        'credentials': 'People and Leave migrator and runtime logins expire after 20 minutes. Other '
                       'generated credentials are scoped to fixture lifetime by shutdown/disposition. '
                       'Retain generated credentials privately on failure.',
        'cleanup': 'Stop and inspect each exact owned container independently. Synchronize proof and '
                   'terminal observations to pre-disposal.json before removing successful resources. '
                   'Retain failed or unresolved resources and record disposition in result.json.',
        'authorization': {'scope': SCOPE, 'file': 'approval.json', 'claim': 'invocation.json',
                          'fields': ['scope', 'packet_sha256', 'nonce', 'authority']},
        'run_command': [str(PYTHON), '-I', '-S', '-B', str(ENTRY), 'run',
                        '--nonce', nonce, '--digest', '<verified manifest SHA-256>'],
        'receipt_root': str(packet),
    }


def packet_path(nonce):
    require(re.fullmatch(NONCE, nonce) is not None, 'invalid packet nonce')
    private_dir(FRAME)
    return PACKETS / nonce


def prepare():
    nonce = secrets.token_hex(16)
    packet = packet_path(nonce)
    PACKETS.mkdir(mode=0o700, exist_ok=True)
    private_dir(PACKETS)
    manifest = packet_manifest(nonce, packet)
    packet.mkdir(mode=0o700)
    write_once(packet / 'manifest.json', manifest)
    return nonce, sha(canonical(manifest))


def load_packet(nonce, digest):
    require(re.fullmatch(DIGEST, digest) is not None, 'invalid packet digest')
    packet = packet_path(nonce)
    private_dir(PACKETS)
    private_dir(packet)
    raw = private_read(packet / 'manifest.json')
    require(secrets.compare_digest(sha(raw), digest), 'packet digest mismatch')
    manifest = closed_json(raw)
    require(type(manifest) is dict and manifest.get('nonce') == nonce
            and manifest.get('scope') == SCOPE, 'packet identity mismatch')
    return packet, manifest


def verify_packet(packet, manifest):
    require(canonical(packet_manifest(manifest['nonce'], packet)) == canonical(manifest),
            'bound packet inputs or executable plan changed')


def read_approval(packet, nonce, digest):
    try:
        approval = closed_json(private_read(packet / 'approval.json'))
    except FileNotFoundError as error:
        raise Refusal('scoped approval is absent') from error
    require(type(approval) is dict and set(approval) == {'scope', 'packet_sha256', 'nonce', 'authority'}
            and approval['scope'] == SCOPE and approval['packet_sha256'] == digest
            and approval['nonce'] == nonce and type(approval['authority']) is str
            and 0 < len(approval['authority'].strip()) <= 250, 'scoped approval mismatch')
    return approval


def run(nonce, digest):
    packet, manifest = load_packet(nonce, digest)
    require(not os.path.lexists(packet / 'invocation.json'), 'packet nonce already consumed')
    approval = read_approval(packet, nonce, digest)
    verify_packet(packet, manifest)
    with regular(DOCKER) as docker:
        require(file_binding(DOCKER, docker) == manifest['inputs']['Docker'], 'Docker executable changed')
        return run_claimed(packet, manifest, approval, docker.fileno())


def name_for(nonce, role):
    return 'le1-migration-' + nonce + '-' + role


def labels(nonce, role):
    result = {RESOURCE_LABEL: nonce, RESOURCE_LABEL + '.role': role}
    if role == 'postgres':
        result |= {'agriplatform.fixture': 'hosted-e1-20261101',
                   'agriplatform.attempt': name_for(nonce, role),
                   'agriplatform.nonce': witness(nonce)}
    return result


def witness(nonce):
    return sha((SCOPE + ':' + nonce).encode())


@dataclass(frozen=True)
class Target:
    container: str
    nonce: str
    postgres_port: int
    auth_port: int
    network: str

    @property
    def network_name(self):
        return name_for(self.nonce, 'network')


def required_ports(info):
    ports = info['ports']
    keys = ('5432/tcp', '9999/tcp')
    require(type(ports) is dict and set(ports) == set(keys), 'fixture port bindings changed')
    result = []
    for key in keys:
        value = ports[key]
        require(type(value) is list and len(value) == 1 and type(value[0]) is dict
                and set(value[0]) == {'HostIp', 'HostPort'} and value[0]['HostIp'] == '127.0.0.1'
                and type(value[0]['HostPort']) is str and re.fullmatch(r'[0-9]{1,5}', value[0]['HostPort']),
                'fixture port is not exclusively loopback')
        port = int(value[0]['HostPort'])
        require(1024 <= port <= 65535 and port not in result, 'fixture ports invalid')
        result.append(port)
    return tuple(result)


def verify_target(target, info):
    require(info['id'] == target.container and info['image'] == POSTGRES
            and info['running'] is True and info['network'] == target.network_name
            and all((info['labels'] or {}).get(key) == value for key, value in
                    labels(target.nonce, 'postgres').items()),
            'running Postgres fixture identity changed')
    require(required_ports(info) == (target.postgres_port, target.auth_port),
            'fixture port identity changed')
    networks = info['networks']
    require(type(networks) is dict and set(networks) == {target.network_name}
            and networks[target.network_name]['NetworkID'] == target.network,
            'fixture bridge identity changed')


def verify_leave_report(report, before, exit_code):
    require(exit_code in (0, 1), 'unexpected job exit')
    good = exit_code == 0
    expected = {'complete': good, 'outcome_requires_reconciliation': not good,
                'owners': {'leave': {'status': 'succeeded' if good else 'failed',
                                    'before': before if good else None,
                                    'revision': HEADS['leave'] if good else None}}}
    require(canonical(report) == canonical(expected), 'Leave final migration report mismatch')


def verify_refusal_login(raw, role, marker):
    pattern = re.compile(rb'le1-pg \[([1-9][0-9]*)\] LOG:\s+connection authorized: '
                         rb'user=([a-z_]+) database=([a-z_]+) application_name=([a-z0-9-]+)')
    records = []
    for line in raw.splitlines():
        match = pattern.fullmatch(line)
        if match and match[4] == marker.encode():
            records.append((int(match[1]), match[2], match[3]))
    require(len(records) == 1 and records[0][1:] == (role.encode(), b'postgres'),
            'exact restricted job login was not authorized by PostgreSQL')
    return {'role': role, 'database': 'postgres', 'marker': marker, 'backend_pid': records[0][0]}


def exercise_migrations(ledger, job, deny, restrict, coordinate):
    observations = {}

    def observe(owner, case, before, expected):
        require(ledger(owner) == before, 'owner migration before ledger mismatch')
        result = job(owner, case, before, expected)
        require(result['exit_code'] == expected, 'owned migration exit mismatch')
        after = ledger(owner)
        require(after == ([HEADS[owner]] if expected == 0 else before),
                'owner migration committed ledger mismatch')
        observations[owner + '-' + case] = {'before': before, 'after': after, **result}
        return result

    for owner in HEADS:
        observe(owner, 'upgrade', [], 0)
    restrict()
    for owner, head in HEADS.items():
        observe(owner, 'repeat', [head], 0)

    denials = {}
    for owner in HEADS:
        for other, table in TABLES.items():
            if other != owner:
                denials[owner + ':' + table] = deny(owner, table)
    observe('people', 'runtime-refusal', [HEADS['people']], 1)

    activation_calls = []

    def migrate(owner):
        observe(owner, 'runtime-refusal', [HEADS[owner]], 1)
        raise MigrationRejected()

    # The real blocked job is invoked by the coordinator. A generic failure in
    # the adapter is insufficient: require its verified refusal observation.
    blocked = coordinate(['leave', 'people'], migrate, lambda: activation_calls.append(True))
    require('leave-runtime-refusal' in observations and not activation_calls
            and blocked == {'owners': {'leave': {'status': 'failed',
                                                 'outcome_requires_reconciliation': True},
                                        'people': {'status': 'not_attempted'}},
                            'activated': False, 'code': 'migration_failed'},
            'coordinator did not block activation on actual migration refusal')
    require(all(ledger(owner) == [head] for owner, head in HEADS.items()),
            'owner ledgers changed after refusal')
    for owner, head in HEADS.items():
        observe(owner, 'reconciled-repeat', [head], 0)
    return {'jobs': observations, 'sql_denials': denials, 'coordinator': blocked}


def shutdown(resources, stop, inspect):
    result = {}
    for resource in reversed(resources):
        entry = result[resource] = {'confirmed': False}
        try:
            stop(resource)
        except Exception as error:
            entry['stop_error'] = type(error).__name__
        try:
            state = inspect(resource)
            entry['state'] = state
            entry['confirmed'] = ('stop_error' not in entry and state['running'] is False
                                  and state['oom_killed'] is False and state['exit_code'] != 137)
        except Exception as error:
            entry['inspect_error'] = type(error).__name__
    return result


def remaining(deadline, seconds):
    value = min(deadline - time.monotonic(), seconds)
    require(value > 0, 'fixture deadline exceeded')
    return value


def disk_guard():
    require('microsoft' in os.uname().release.lower() and os.path.ismount(DISKS[-1]),
            'expected WSL Windows backing mount unavailable')
    free = {str(path): shutil.disk_usage(path).free for path in DISKS}
    require(min(free.values()) >= BOUNDS['minimum_free_bytes'], '3 GiB per disk admission floor failed')
    return free


def socket_identity():
    info = SOCKET.lstat()
    require(stat.S_ISSOCK(info.st_mode) and SOCKET.resolve(strict=True) == SOCKET,
            'expected pinned local Docker Unix socket unavailable')
    return info.st_dev, info.st_ino


def verify_host_routes(routes):
    subnet = IPv4Network(NETWORK_SUBNET)
    for route in routes:
        destination = route.get('dst', 'default')
        if destination != 'default':
            require(not subnet.overlaps(IPv4Network(destination, strict=False)),
                    'fixture subnet overlaps an existing host route')


class Docker:
    def __init__(self, packet, nonce, deadline, executable_fd):
        self.socket = socket_identity()
        self.packet, self.nonce, self.deadline, self.fd = packet, nonce, deadline, executable_fd
        self.config = packet / 'docker-config'
        self.config.mkdir(mode=0o700)
        write_once(self.config / 'config.json', {})

    def call(self, *args, seconds=None, check=True):
        require(socket_identity() == self.socket, 'local Docker socket changed')
        result = subprocess.run(
            [str(DOCKER), '--config', str(self.config), '--host', 'unix://' + str(SOCKET), *args],
            executable='/proc/self/fd/' + str(self.fd), pass_fds=(self.fd,),
            stdin=subprocess.DEVNULL, capture_output=True, cwd=self.packet,
            env={'HOME': str(self.config), 'DOCKER_CONFIG': str(self.config), 'LANG': 'C.UTF-8'},
            timeout=remaining(self.deadline, seconds or BOUNDS['command_seconds']),
        )
        require(max(len(result.stdout), len(result.stderr)) <= PROCESS_OUTPUT_LIMIT,
                'Docker output exceeds limit')
        if check:
            require(result.returncode == 0, 'Docker ' + args[0] + ' failed')
        return result

    def inspect(self, selected):
        return closed_json(self.call('container', 'inspect', '--format', INSPECT, selected).stdout)

    def preflight(self, manifest):
        free = disk_guard()
        with regular(IP) as ip:
            require(file_binding(IP, ip) == manifest['inputs']['ip'], 'route inspection executable changed')
            routes = subprocess.run(
                [str(IP), '-j', '-4', 'route', 'show', 'table', 'all'],
                executable=f'/proc/self/fd/{ip.fileno()}', pass_fds=(ip.fileno(),),
                stdin=subprocess.DEVNULL, capture_output=True, env={'LANG': 'C.UTF-8'},
                timeout=remaining(self.deadline, BOUNDS['command_seconds']), check=True,
            )
        require(len(routes.stdout) <= PROCESS_OUTPUT_LIMIT, 'host routes exceed inspection limit')
        verify_host_routes(closed_json(routes.stdout))
        version = closed_json(self.call('version', '--format', '{{json .Server}}').stdout)
        require(version['Version'] == DOCKER_VERSION and version['Os'] + '/' + version['Arch'] == PLATFORM,
                'Docker server version or platform changed')
        capabilities = {'storage': '{{json .DockerRootDir}}', 'memory': '{{json .MemoryLimit}}',
                        'swap': '{{json .SwapLimit}}', 'cpu_quota': '{{json .CPUCfsQuota}}',
                        'pids': '{{json .PidsLimit}}'}
        fields = '{' + ','.join(json.dumps(key) + ':' + value for key, value in capabilities.items()) + '}'
        info = closed_json(self.call('info', '--format', fields).stdout)
        require(info == {'storage': '/var/lib/docker', 'memory': True, 'swap': True,
                         'cpu_quota': True, 'pids': True}, 'required Docker daemon bounds unavailable')
        inputs = manifest['inputs']['owner_images']
        inspected = {}
        for name, resource in inputs['images'].items():
            image = self.image(resource['image_id'])
            require((image['labels'] or {}).get('io.agriplatform.leave.e1.image-packet')
                    == resource['packet_nonce'] and image['user'] == '65532:65532',
                    'packaged owner image metadata changed')
            if name.endswith('-migrations'):
                require(image['entrypoint'] == OWNER_ENTRYPOINT and image['volumes'] is None,
                        'migration entrypoint or mount inventory changed')
            inspected[name] = image['id']
        # The base only needs immutable identity and platform. Some daemon
        # versions omit Config for an imported base.
        fields = '{"id":{{json .Id}},"os":{{json .Os}},"arch":{{json .Architecture}}}'
        base = closed_json(self.call('image', 'inspect', '--format', fields, inputs['base']).stdout)
        require(base == {'id': inputs['base'], 'os': 'linux', 'arch': 'amd64'}, 'cached base changed')
        for name, image_id in (('postgres', POSTGRES), ('gotrue', AUTH)):
            image = self.image(image_id)
            require(image['volumes'] is None, 'allocator image mount inventory changed')
            inspected[name] = image['id']
        return {'images': inspected, 'base': base['id'], 'disks': free, 'daemon': info,
                'server_version': version['Version'], 'socket_device_inode': self.socket}

    def image(self, image_id):
        info = closed_json(self.call('image', 'inspect', '--format', IMAGE_INSPECT, image_id).stdout)
        require(info['id'] == image_id and info['os'] + '/' + info['arch'] == PLATFORM,
                'cached image identity or platform changed')
        return info


@dataclass
class Resource:
    role: str
    name: str
    image: str
    id: str | None = None
    completed: bool = False


class Resources:
    def __init__(self, docker):
        self.docker = docker
        self.items = {}
        self.network_name = name_for(docker.nonce, 'network')
        self.network_id = None
        self.network_planned = False

    def network(self):
        docker = self.docker
        require(not docker.call('network', 'ls', '--no-trunc', '--quiet',
                                '--filter', 'name=^' + self.network_name + '$').stdout.strip(),
                'fixture network name collision')
        write_once(docker.packet / 'owned-network.json', {'name': self.network_name,
                                                          'subnet': NETWORK_SUBNET,
                                                          'labels': labels(docker.nonce, 'network')})
        self.network_planned = True
        created = docker.call(
            'network', 'create', '--driver', 'bridge', '--subnet', NETWORK_SUBNET,
            '--opt', 'com.docker.network.bridge.enable_ip_masquerade=false',
            '--label', RESOURCE_LABEL + '=' + docker.nonce,
            '--label', RESOURCE_LABEL + '.role=network', self.network_name, check=False)
        if created.returncode:
            detail = created.stderr.lower()
            require(b'fully subnetted' not in detail, 'Docker bridge address pool exhausted')
            require(b'pool overlaps' not in detail, 'Docker fixture subnet overlaps an existing pool')
            raise Refusal('Docker fixture bridge creation failed')
        self.network_id = self.identifier(created.stdout)
        self.verify_network()
        return self.network_id

    def verify_network(self):
        fields = ('{"id":{{json .Id}},"name":{{json .Name}},"labels":{{json .Labels}},'
                  '"driver":{{json .Driver}},"options":{{json .Options}},"ipam":{{json .IPAM.Config}}}')
        observed = closed_json(self.docker.call('network', 'inspect', '--format', fields,
                                                self.network_id).stdout)
        pools = observed.pop('ipam')
        require(observed == {'id': self.network_id, 'name': self.network_name,
                             'labels': labels(self.docker.nonce, 'network'), 'driver': 'bridge',
                             'options': {'com.docker.network.bridge.enable_ip_masquerade': 'false'}}
                and isinstance(pools, list) and len(pools) == 1 and pools[0]['Subnet'] == NETWORK_SUBNET,
                'owned Docker network identity changed')
        return observed

    @staticmethod
    def identifier(raw):
        value = raw.decode().strip()
        require(re.fullmatch(DIGEST, value) is not None, 'unrecognized Docker resource identity')
        return value

    def container(self, role, image, network, *args, read_only=True, command=()):
        docker = self.docker
        name = name_for(docker.nonce, role)
        require(not docker.call('container', 'ls', '--all', '--no-trunc', '--quiet',
                                '--filter', 'name=^/' + name + '$').stdout.strip(),
                'fixture container name collision')
        resource = Resource(role, name, image)
        wanted_labels = labels(docker.nonce, role)
        write_once(docker.packet / ('owned-' + role + '.json'),
                   {'name': name, 'image': image, 'labels': wanted_labels, 'namespace': network})
        self.items[name] = resource
        memory = BOUNDS['postgres_memory_mib' if role == 'postgres' else 'other_memory_mib']
        flags = [
            '--network', network, '--pull', 'never', '--platform', PLATFORM,
            '--cpus', str(BOUNDS['cpu']), '--memory', str(memory) + 'm',
            '--memory-swap', str(memory) + 'm', '--pids-limit', str(BOUNDS['pids']),
            '--log-driver', 'local', '--log-opt', 'max-size=' + str(BOUNDS['log_max_bytes']),
            '--log-opt', 'max-file=1', '--log-opt', 'compress=false',
        ]
        if read_only:
            flags += ['--read-only', '--tmpfs', '/tmp:rw,noexec,nosuid,nodev,size=16m',
                      '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges:true']
        for label, value in wanted_labels.items():
            flags += ['--label', label + '=' + value]
        resource.id = self.identifier(docker.call('container', 'create', '--name', name,
                                                  *flags, *args, image, *command).stdout)
        write_once(docker.packet / ('allocated-' + role + '.json'), {'id': resource.id})
        return resource

    def inspect(self, resource):
        state = self.docker.inspect(resource.id)
        require(state['id'] == resource.id and state['image'] == resource.image
                and all((state['labels'] or {}).get(key) == value for key, value in
                        labels(self.docker.nonce, resource.role).items()),
                'owned container identity changed')
        return state

    def start(self, resource):
        self.inspect(resource)
        self.docker.call('container', 'start', resource.id)

    def exit(self, resource):
        result = self.docker.call('container', 'wait', resource.id, seconds=BOUNDS['job_seconds'])
        state = self.inspect(resource)
        require(state['running'] is False and state['oom_killed'] is False
                and type(state['exit_code']) is int and result.stdout.decode().strip() == str(state['exit_code'])
                and state['exit_code'] != 137, 'container exit or OOM witness invalid')
        write_once(self.docker.packet / ('exit-' + resource.role + '.json'), state)
        resource.completed = True
        return state

    def reconcile(self):
        """Look up create attempts whose client timed out before returning an ID."""
        errors = {}
        for resource in self.items.values():
            if resource.id:
                continue
            try:
                value = self.docker.call('container', 'ls', '--all', '--no-trunc', '--quiet',
                                         '--filter', 'name=^/' + resource.name + '$').stdout
                if value.strip():
                    resource.id = self.identifier(value)
                    self.inspect(resource)
                else:
                    errors[resource.name] = 'allocation_unresolved_without_verified_id'
            except Exception as error:
                errors[resource.name] = type(error).__name__
        if self.network_planned and not self.network_id:
            try:
                value = self.docker.call('network', 'ls', '--no-trunc', '--quiet',
                                         '--filter', 'name=^' + self.network_name + '$').stdout
                if value.strip():
                    self.network_id = self.identifier(value)
                    self.verify_network()
                else:
                    errors[self.network_name] = 'allocation_unresolved_without_verified_id'
            except Exception as error:
                errors[self.network_name] = type(error).__name__
        return errors

    def finish(self, proof, packet_sha256):
        docker = self.docker
        docker.deadline = time.monotonic() + BOUNDS['cleanup_seconds']
        errors = self.reconcile()
        found = {name: item for name, item in self.items.items() if item.id and name not in errors}

        def stop(name):
            state = self.inspect(found[name])
            if state['running']:
                docker.call('container', 'stop', '--time', str(BOUNDS['stop_seconds']), found[name].id)

        stop_order = sorted(found, key=lambda name: not found[name].completed)
        terminal = shutdown(stop_order, stop, lambda name: self.inspect(found[name]))
        confirmed = not errors and all(value['confirmed'] for value in terminal.values())
        custody = {'shutdown': terminal, 'network_id': self.network_id,
                   'allocation_attempts': {name: item.id for name, item in self.items.items()}}
        removed = []
        if proof is not None and confirmed:
            try:
                network = self.verify_network() if self.network_id else None
                receipt = {'nonce': docker.nonce, 'packet_sha256': packet_sha256,
                           'proof': proof, 'custody': custody, 'network': network}
                write_once(docker.packet / 'pre-disposal.json', receipt)
                custody = {**custody, 'pre_disposal_sha256': sha(canonical(receipt))}
            except Exception as error:
                errors['pre-disposal'] = type(error).__name__
        if 'pre_disposal_sha256' in custody:
            for name in reversed(found):
                try:
                    self.inspect(found[name])
                    docker.call('container', 'rm', found[name].id)
                    removed.append(name)
                except Exception as error:
                    errors[name] = type(error).__name__
            if not errors and self.network_id:
                try:
                    self.verify_network()
                    docker.call('network', 'rm', self.network_id)
                    removed.append(self.network_name)
                except Exception as error:
                    errors[self.network_name] = type(error).__name__
            try:
                remaining_owned = docker.call('container', 'ls', '--all', '--no-trunc', '--quiet',
                                              '--filter', 'label=' + RESOURCE_LABEL + '=' + docker.nonce)
                require(not remaining_owned.stdout.strip(), 'owned containers remain after removal')
                remaining_network = docker.call('network', 'ls', '--no-trunc', '--quiet',
                                                '--filter', 'label=' + RESOURCE_LABEL + '=' + docker.nonce)
                require(not remaining_network.stdout.strip(), 'owned bridge remains after removal')
            except Exception as error:
                errors['disposal-verification'] = type(error).__name__
        return {**custody, 'confirmed': confirmed and not errors, 'errors': errors, 'removed': removed}


def env_file(packet, scope, values):
    require(all(re.fullmatch(r'[A-Z0-9_]+', key) and not any(c in value for c in '\n\r\0')
                for key, value in values.items()), 'fixture environment is malformed')
    path = packet / (scope + '.env')
    write_once(path, ''.join(key + '=' + value + '\n' for key, value in values.items()).encode(), raw=True)
    return path


def fixture_url(role, secret, port, *, packaged=False):
    prefix = 'postgresql+psycopg' if packaged else 'postgresql'
    return f'{prefix}://{role}:{secret}@127.0.0.1:{port}/postgres'


def wait_ready(check, deadline, error_type, message):
    deadline = min(deadline, time.monotonic() + BOUNDS['readiness_seconds'])

    def expire(_signum, _frame):
        raise Refusal(message)

    now = time.monotonic()
    require(now < deadline, message)
    # The native runner is the sole owner of the process timer. Socket timeouts
    # alone do not bound repeated reads or a probe that succeeds after cutoff.
    handler = signal.signal(signal.SIGALRM, expire)
    try:
        signal.setitimer(signal.ITIMER_REAL, deadline - now)
        while (now := time.monotonic()) < deadline:
            try:
                if check(deadline - now):
                    require(time.monotonic() < deadline, message)
                    return
            except error_type:
                pass
            time.sleep(min(.2, max(0, deadline - time.monotonic())))
        raise Refusal(message)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, handler)


def expect_namespace(state, target, *, running):
    require(state['network'] == 'container:' + target.container and state['running'] is running
            and state['ports'] in ({}, None), 'fixture job network namespace changed')


def allocate(resources, psycopg):
    docker = resources.docker
    network_id = resources.network()
    password = secrets.token_urlsafe(36)
    postgres_env = env_file(docker.packet, 'postgres', {'POSTGRES_PASSWORD': password})
    postgres = resources.container('postgres', POSTGRES, resources.network_name,
                                   '--env-file', str(postgres_env), '--publish', '127.0.0.1::5432',
                                   '--publish', '127.0.0.1::9999', read_only=False,
                                   command=POSTGRES_COMMAND)
    resources.start(postgres)
    initial = resources.inspect(postgres)
    ports = required_ports(initial)
    target = Target(postgres.id, docker.nonce, *ports, network_id)
    verify_target(target, initial)
    require(not initial['mounts'], 'unexpected Postgres fixture mounts')
    admin = fixture_url('supabase_admin', password, target.postgres_port)
    managed = fixture_url('postgres', password, target.postgres_port)

    def sql_ready(budget):
        milliseconds = max(1, int(min(budget, 2) * 1000))
        with psycopg.connect(admin, connect_timeout=2,
                             options=f'-c statement_timeout={milliseconds}') as conn:
            return conn.execute("SELECT current_setting('server_version_num')::integer").fetchone() == (170006,)

    wait_ready(sql_ready, docker.deadline, psycopg.Error, 'pinned fixture Postgres did not become ready')
    auth_password = secrets.token_urlsafe(36)
    with psycopg.connect(admin, connect_timeout=2, options='-c statement_timeout=5000') as conn:
        conn.execute('CREATE SCHEMA hosted_source_fixture; '
                     'CREATE TABLE hosted_source_fixture.identity(nonce text PRIMARY KEY); '
                     'REVOKE ALL ON SCHEMA hosted_source_fixture FROM PUBLIC,anon,authenticated,service_role; '
                     'REVOKE ALL ON hosted_source_fixture.identity FROM PUBLIC,anon,authenticated,service_role')
        conn.execute('INSERT INTO hosted_source_fixture.identity VALUES (%s)', (witness(target.nonce),))
        conn.execute(psycopg.sql.SQL('ALTER ROLE supabase_auth_admin PASSWORD {}').format(
            psycopg.sql.Literal(auth_password)))
    origin = 'http://127.0.0.1:' + str(target.auth_port)
    auth_env = env_file(docker.packet, 'auth', {
        'API_EXTERNAL_URL': origin, 'GOTRUE_API_HOST': '0.0.0.0', 'GOTRUE_API_PORT': '9999',
        'GOTRUE_DB_DRIVER': 'postgres', 'GOTRUE_DB_DATABASE_URL':
        fixture_url('supabase_auth_admin', auth_password, 5432).replace('postgresql:', 'postgres:', 1),
        'GOTRUE_SITE_URL': 'http://localhost', 'GOTRUE_JWT_SECRET': secrets.token_urlsafe(48),
        'GOTRUE_JWT_ISSUER': origin + '/auth/v1', 'GOTRUE_JWT_AUD': 'authenticated',
        'GOTRUE_DISABLE_SIGNUP': 'false', 'GOTRUE_EXTERNAL_EMAIL_ENABLED': 'true',
        'GOTRUE_MAILER_AUTOCONFIRM': 'true',
    })
    auth = resources.container('gotrue', AUTH, 'container:' + target.container,
                               '--env-file', str(auth_env))
    resources.start(auth)
    auth_state = resources.inspect(auth)
    expect_namespace(auth_state, target, running=True)
    require(not auth_state['mounts'], 'unexpected GoTrue fixture mounts')
    opener = build_opener(ProxyHandler({}))

    def auth_ready(budget):
        with opener.open(origin + '/health', timeout=min(1, budget)) as response:
            return response.status == 200

    wait_ready(auth_ready, docker.deadline, OSError, 'pinned GoTrue fixture did not become ready')
    write_once(docker.packet / 'target.json', {'postgres': initial, 'gotrue': auth_state,
                                              'network_id': network_id, 'witness': witness(target.nonce)})
    return target, admin, managed


def bounded_child(work, deadline):
    """Run the frozen owner in a bounded process group, including its Alembic children."""
    pid = os.fork()
    if pid == 0:
        try:
            os.setpgid(0, 0)
            with open(os.devnull, 'wb') as output:
                os.dup2(output.fileno(), 1)
                os.dup2(output.fileno(), 2)
            work()
        except BaseException:
            os._exit(1)
        os._exit(0)

    succeeded = False
    try:
        while True:
            status = os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
            if status is not None:
                require(status.si_code == os.CLD_EXITED and status.si_status == 0,
                        'frozen owner constructor failed')
                succeeded = True
                return
            time.sleep(min(.1, remaining(deadline, .1)))
    finally:
        if not succeeded:
            # Keep the leader's PID reserved until the failed group is killed.
            # A deadline can also arrive before the child creates its group.
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        os.waitpid(pid, 0)


def owner_child_command(command, environment, no_cache):
    allowed = {str(QUALIFIER.parents[1] / ('hosted_e1_' + owner + '-alembic.ini')):
               'HOSTED_E1_' + owner.upper() + '_MIGRATION_DATABASE_URL'
               for owner in ('identity', 'access')}
    require(len(command) == 8 and command[:5] == [str(PYTHON), '-B', '-m', 'alembic', '-c']
            and command[5] in allowed and command[-2:] == ['upgrade', 'head']
            and set(environment) == {'PATH', 'LC_ALL', 'PYTHONDONTWRITEBYTECODE', allowed[command[5]]},
            'unexpected frozen Alembic invocation')
    return ([str(PYTHON), '-P', '-S', '-B', '-X', 'pycache_prefix=' + str(no_cache), *command[2:]],
            {**environment, 'PYTHONPATH': str(SITE), 'PSYCOPG_IMPL': 'binary',
             'PGSSLMODE': 'disable'})


def read_constructor_receipt(path):
    result = closed_json(private_read(path, maximum=HOSTED_RECEIPT_LIMIT))
    require(result['complete'] is True and result['activation_allowed'] is False,
            'frozen hosted constructor evidence is incomplete')
    return {field: result[field] for field in ('profile', 'identity_head', 'access_head', 'reference_sha256')}


def construct_hosted(docker, target, admin, managed, inputs):
    frozen_owner = QUALIFIER.parents[1]
    envelope_root = FROZEN / '.local/hosted-e1'
    private_dir(envelope_root)
    envelope_dir = envelope_root / name_for(target.nonce, 'postgres')
    envelope_dir.mkdir(mode=0o700)
    envelope = envelope_dir / 'private.json'
    write_once(docker.packet / 'frozen-constructor-path.json', {'envelope': str(envelope)})
    write_once(envelope, {'schema_version': 1, 'disposable': True, 'kind': 'fresh-supabase17',
                          'admin_url': admin.replace('postgresql:', 'postgresql+psycopg:', 1),
                          'managed_url': managed.replace('postgresql:', 'postgresql+psycopg:', 1),
                          'container_id': target.container, 'native_image_id': POSTGRES,
                          'fixture_nonce': witness(target.nonce),
                          'attempt_id': envelope_dir.name})
    no_cache = docker.packet / 'unused-bytecode'
    deadline = min(docker.deadline, time.monotonic() + BOUNDS['constructor_seconds'])

    def construct():
        sys.pycache_prefix = str(no_cache)
        sys.path[:0] = [str(frozen_owner / 'tests'), str(SITE)]
        require(frozen_import_binding(frozen_owner) == inputs['frozen_imports'],
                'frozen owner executable imports changed')
        owner = module_at('_packaged_frozen_e1_owner', QUALIFIER, inputs['owner_constructor']['sha256'])

        def inspect(command, *, text):
            require(command == ['docker', 'inspect', target.container] and text is True,
                    'unexpected frozen Docker witness call')
            state = docker.inspect(target.container)
            verify_target(target, state)
            return json.dumps([{'Id': state['id'], 'Image': state['image'],
                                'Config': {'Labels': state['labels']},
                                'State': {'Running': state['running']},
                                'NetworkSettings': {'Ports': state['ports']}}])

        def alembic(command, *, cwd, env, capture_output, timeout):
            require(cwd == FROZEN and capture_output is True, 'unexpected frozen Alembic inputs')
            argv, environment = owner_child_command(command, env, no_cache)
            return subprocess.run(argv, cwd=cwd, env=environment, capture_output=True,
                                  timeout=remaining(deadline, timeout))

        owner.subprocess = SimpleNamespace(check_output=inspect, run=alembic)
        try:
            owner.e1.trusted_reference()
            private = owner.load_private(envelope)
            qualified = owner.Qualification(private, docker.packet / 'hosted-owner.json')
            try:
                qualified.run()
                with qualified.managed.begin() as connection:
                    owner.e1.verify(connection, 'head')
            finally:
                qualified.save()
                qualified.admin.dispose()
                qualified.managed.dispose()
        except BaseException as error:
            write_once(docker.packet / 'frozen-constructor-error.json', {'error_type': type(error).__name__})
            raise

    bounded_child(construct, deadline)
    return read_constructor_receipt(docker.packet / 'hosted-owner.json')


class Database:
    def __init__(self, psycopg, docker, target, admin):
        self.psycopg, self.docker, self.target, self.admin = psycopg, docker, target, admin
        self.secrets = {}

    def connect(self, url):
        remaining(self.docker.deadline, BOUNDS['command_seconds'])
        return self.psycopg.connect(url, connect_timeout=3, sslmode='disable',
                                    options='-c statement_timeout=5000 -c lock_timeout=3000')

    def verify(self):
        verify_target(self.target, self.docker.inspect(self.target.container))
        with self.connect(self.admin) as conn:
            observed = conn.execute(
                "SELECT current_user, current_setting('server_version_num')::integer, nonce "
                'FROM hosted_source_fixture.identity').fetchall()
        require(observed == [('supabase_admin', 170006, witness(self.target.nonce))],
                'fixture SQL nonce, role or server version changed')

    def ledger(self, owner):
        self.verify()
        sql = self.psycopg.sql
        with self.connect(self.admin) as conn:
            if conn.execute('SELECT to_regclass(%s)', (owner + '.alembic_version',)).fetchone()[0] is None:
                return []
            return [row[0] for row in conn.execute(
                sql.SQL('SELECT version_num FROM {}.alembic_version').format(sql.Identifier(owner)))]

    def hosted_heads(self, reference):
        expected = {'identity': reference['identity_head'], 'access': reference['access_head']}
        require(expected == {'identity': 'identity_0031_e1_hosted', 'access': 'access_0020_hosted'}
                and all(self.ledger(owner) == [revision] for owner, revision in expected.items()),
                'actual hosted owner ledgers changed')
        return expected

    def verify_hosted_reference(self, managed, imports):
        """Verify the selected frozen reference again with owner schemas installed."""
        frozen_owner = QUALIFIER.parents[1]
        require(frozen_import_binding(frozen_owner) == imports, 'frozen owner executable imports changed')
        sys.path[:0] = [str(frozen_owner), str(frozen_owner / 'hosted')]
        import e1_profile as profile
        from sqlalchemy import create_engine
        engine = create_engine(managed.replace('postgresql:', 'postgresql+psycopg:', 1),
                               hide_parameters=True, connect_args={
                                   'connect_timeout': 3, 'sslmode': 'disable',
                                   'options': '-c statement_timeout=5000 -c lock_timeout=3000',
                               })
        try:
            with engine.begin() as conn:
                profile.verify(conn, 'head')
        finally:
            engine.dispose()

    def setup_roles(self):
        self.verify()
        sql = self.psycopg.sql
        expiry = (datetime.now(timezone.utc) + timedelta(
            minutes=BOUNDS['people_leave_database_credential_minutes'])).isoformat()
        create = 'REVOKE CREATE ON SCHEMA public FROM PUBLIC;'
        with self.connect(self.admin) as conn:
            public_create = conn.execute(
                "SELECT EXISTS(SELECT FROM pg_namespace n, LATERAL "
                "aclexplode(coalesce(n.nspacl,acldefault('n',n.nspowner))) a "
                "WHERE n.nspname='public' AND a.grantee=0 AND a.privilege_type='CREATE')"
            ).fetchone()
            require(public_create == (False,), 'hosted public CREATE baseline is unsafe')
            for owner, path in ROLE_SCRIPTS.items():
                raw = path.read_bytes()
                require(sha(raw) == ROLE_SCRIPT_HASHES[owner], 'owner role SQL changed before use')
                script = raw.decode()
                if owner == 'leave':
                    # The hosted pilot leaves the shared PUBLIC ACL unchanged.
                    require(script.count(create) == 1, 'Leave scoped role SQL is ambiguous')
                    script = script.replace(create, '')
                else:
                    # Preserve People statements but keep both owner setups in
                    # this driver's one transaction (the source has BEGIN/COMMIT).
                    require(script.count('\nBEGIN;\n') == 1 and script.endswith('\nCOMMIT;\n'),
                            'People owner SQL transaction wrapper changed')
                    script = script.replace('\nBEGIN;\n', '\n', 1).removesuffix('COMMIT;\n')
                conn.execute(script)
                for kind in ('migrator', 'runtime'):
                    role = owner + '_' + kind
                    secret = self.secrets[role] = secrets.token_urlsafe(36)
                    conn.execute(sql.SQL('ALTER ROLE {} PASSWORD {} VALID UNTIL {}').format(
                        sql.Identifier(role), sql.Literal(secret), sql.Literal(expiry)))
            conn.execute('GRANT USAGE ON SCHEMA public TO leave_owner')
            custody = self.role_custody(conn, command_create=True)
        write_once(self.docker.packet / 'role-custody.json', custody)

    def role_custody(self, conn, *, command_create):
        roles = {'people_migrator': True, 'people_runtime': True, 'people_operator': True,
                 'people_command_owner': False, 'leave_owner': False, 'leave_migrator': True,
                 'leave_runtime': True, 'leave_operator': True, 'leave_command_owner': False}
        observed = conn.execute(
            'SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolreplication, '
            'rolbypassrls, rolinherit FROM pg_roles WHERE rolname=ANY(%s) ORDER BY rolname', (list(roles),)
        ).fetchall()
        require(observed == [(name, roles[name], False, False, False, False, False, False)
                             for name in sorted(roles)], 'owner role flags changed')
        membership = conn.execute(
            'SELECT parent.rolname, member.rolname, am.admin_option, am.inherit_option, am.set_option '
            'FROM pg_auth_members am JOIN pg_roles parent ON parent.oid=am.roleid '
            'JOIN pg_roles member ON member.oid=am.member '
            'WHERE parent.rolname=ANY(%s) OR member.rolname=ANY(%s) ORDER BY 1,2',
            (list(roles), list(roles)),
        ).fetchall()
        require(membership == [('leave_command_owner', 'leave_owner', False, False, True),
                               ('leave_owner', 'leave_migrator', False, False, True),
                               ('people_command_owner', 'people_migrator', False, False, True)],
                'owner role memberships changed')
        privileges = conn.execute(
            "SELECT has_schema_privilege('leave_owner','public','USAGE'),"
            " has_schema_privilege('people_migrator','public','USAGE'),"
            " has_schema_privilege('leave_runtime','public','CREATE'),"
            " has_schema_privilege('people_runtime','public','CREATE'),"
            " has_schema_privilege('leave_command_owner','leave','CREATE'),"
            " has_schema_privilege('people_command_owner','people','CREATE'),"
            " (SELECT extnamespace='public'::regnamespace FROM pg_extension WHERE extname='btree_gist')"
        ).fetchone()
        require(privileges == (True, True, False, False, command_create, False, True),
                'owner public usage, command owner CREATE or btree_gist custody changed')
        return {'roles': observed, 'membership': membership, 'privileges': privileges,
                'command_owner_create_permitted_during_upgrade': command_create}

    def end_upgrade_authority(self):
        self.verify()
        with self.connect(self.admin) as conn:
            conn.execute('REVOKE CREATE ON SCHEMA leave FROM leave_command_owner')
            custody = self.role_custody(conn, command_create=False)
        write_once(self.docker.packet / 'post-upgrade-role-custody.json', custody)
        for owner in HEADS:
            with self.runtime(owner) as conn:
                conn.execute('SELECT 1 FROM ' + TABLES[owner] + ' LIMIT 0')

    def runtime(self, owner):
        role = owner + '_runtime'
        connection = self.connect(fixture_url(role, self.secrets[role], self.target.postgres_port))
        try:
            require(connection.execute('SELECT session_user,current_user').fetchone() == (role, role),
                    'runtime credential did not authenticate as its owner role')
        except BaseException:
            connection.close()
            raise
        return connection

    def deny(self, owner, table):
        self.verify()
        with self.runtime(owner) as conn:
            try:
                conn.execute('SELECT 1 FROM ' + table + ' LIMIT 0')
            except self.psycopg.Error as error:
                require(error.sqlstate == '42501', 'unexpected cross-owner SQL outcome')
                conn.rollback()
                return {'role': owner + '_runtime', 'relation': table, 'sqlstate': error.sqlstate}
        raise Refusal('cross-owner runtime read was allowed')


def run_job(resources, database, images, owner, case, before, expected):
    docker = resources.docker
    role = owner + '-' + case
    connection_role = owner + ('_runtime' if expected else '_migrator')
    image = images[owner + '-migrations']['image_id']
    database.verify()
    before_disk = disk_guard()
    values = {
        owner.upper() + '_MIGRATION_DATABASE_URL':
            fixture_url(connection_role, database.secrets[connection_role], 5432, packaged=True),
    }
    if expected:
        marker = 'le1-' + database.target.nonce + '-' + owner + '-refusal'
        values.update(PGAPPNAME=marker, PGSSLMODE='disable')
    args = ['--env-file', str(env_file(docker.packet, role, values))]
    if owner == 'leave':
        directory = docker.packet / (role + '-report')
        directory.mkdir(mode=0o700)
        mount = 'type=bind,src=' + str(directory) + ',dst=/evidence'
        report_helper(resources, role + '-custody', image, mount, REPORT_INITIALIZER_CAPS, REPORT_SETUP)
        info = directory.lstat()
        require(stat.S_ISDIR(info.st_mode) and (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode))
                == (65532, 65532, 0o700), 'private Leave report directory custody changed')
        args += ['--mount', mount]
    resource = resources.container(role, image, 'container:' + database.target.container, *args)
    initial = resources.inspect(resource)
    expect_namespace(initial, database.target, running=False)
    require(initial['user'] == '65532:65532'
            and [initial['path'], *initial['args']] == OWNER_ENTRYPOINT,
            'original migration entrypoint or UID changed')
    mounts = initial['mounts']
    if owner == 'leave':
        require(len(mounts) == 1 and mounts[0]['Type'] == 'bind'
                and mounts[0]['Source'] == str(directory) and mounts[0]['Destination'] == '/evidence'
                and mounts[0]['RW'] is True, 'Leave report mount changed')
    else:
        require(not mounts, 'unexpected People migration mounts')
    resources.start(resource)
    state = resources.exit(resource)
    require(state['exit_code'] == expected, 'unexpected packaged migration exit')
    receipt = {'exit_code': state['exit_code'], 'id': resource.id, 'image': image,
               'user': state['user'], 'login': connection_role, 'disks_before_bytes': before_disk}
    if expected:
        log = docker.call('container', 'logs', '--tail', '10', resource.id)
        require(MIGRATION_FAILURE in (log.stdout + log.stderr).splitlines(),
                'actual entrypoint migration refusal was absent')
        receipt['sanitized_failure_code'] = MIGRATION_FAILURE.decode()
        server = docker.call('container', 'logs', '--tail', '80', database.target.container)
        receipt['authorized_login'] = verify_refusal_login(
            server.stdout + server.stderr, connection_role, marker)
        write_once(docker.packet / (role + '-login.json'), {
            'job_id': resource.id, 'postgres_id': database.target.container,
            'login': receipt['authorized_login'],
        })
    if owner == 'leave':
        reader = report_helper(resources, role + '-reader', image, mount + ',readonly',
                               REPORT_READER_CAPS, REPORT_READ)
        payload = docker.call('container', 'logs', '--tail', '5', reader.id).stdout
        require(0 < len(payload) <= 4096, 'Leave migration report size invalid')
        report = closed_json(payload)
        verify_leave_report(report, before, expected)
        write_once(docker.packet / (role + '-report.json'), {
            'job_id': resource.id, 'reader_id': reader.id, 'image': image,
            'payload_sha256': sha(payload), 'payload': report,
            'private_owner': {'uid': 65532, 'gid': 65532, 'mode': '0600'},
        })
        receipt['leave_report_sha256'] = sha(payload)
    receipt['disks_after_bytes'] = disk_guard()
    return receipt


def report_helper(resources, role, image, mount, capabilities, program):
    flags = [flag for cap in capabilities for flag in ('--cap-add', cap)]
    resource = resources.container(role, image, 'none', '--user', '0:0',
                                   *flags, '--mount', mount,
                                   '--entrypoint', OWNER_ENTRYPOINT[0],
                                   command=('-I', '-S', '-B', '-c', program))
    initial = resources.inspect(resource)
    require(initial['network'] == 'none' and initial['user'] == '0:0'
            and len(initial['mounts']) == 1 and initial['mounts'][0]['Destination'] == '/evidence',
            'report helper isolation changed')
    resources.start(resource)
    require(resources.exit(resource)['exit_code'] == 0, 'Leave migration report custody helper failed')
    return resource


def execute_fixture(docker, resources, manifest):
    before = docker.preflight(manifest)
    write_once(docker.packet / 'preflight.json', before)
    no_cache = docker.packet / 'unused-bytecode'
    require(not os.path.lexists(no_cache), 'unused bytecode path must remain absent')
    sys.pycache_prefix = str(no_cache)
    sys.path.insert(0, str(SITE))
    import psycopg
    require(psycopg.pq.__impl__ == 'binary', 'pinned Access binary PostgreSQL driver unavailable')
    disk_guard()
    target, admin, managed = allocate(resources, psycopg)
    database = Database(psycopg, docker, target, admin)
    database.verify()
    disk_guard()
    inputs = manifest['inputs']
    reference = construct_hosted(docker, target, admin, managed, inputs)
    disk_guard()
    hosted = database.hosted_heads(reference)
    database.setup_roles()
    database.verify_hosted_reference(managed, inputs['frozen_imports'])
    images = inputs['owner_images']['images']
    coordinator = module_at('_packaged_proof_coordinator', DEPLOYMENT / 'release.py',
                            inputs['coordinator']['sha256'])
    result = exercise_migrations(
        database.ledger,
        lambda owner, case, prior, expected: run_job(
            resources, database, images, owner, case, prior, expected),
        database.deny, database.end_upgrade_authority, coordinator.coordinate,
    )
    require(database.hosted_heads(reference) == hosted, 'hosted owner ledgers drifted')
    database.verify_hosted_reference(managed, inputs['frozen_imports'])
    verify_packet(docker.packet, manifest)
    return {'hosted': reference, 'observations': result, 'final_free_bytes': disk_guard()}


def dispose_credentials(packet, nonce):
    for path in sorted(packet.glob('*.env')):
        path.unlink()
    (packet / 'native-connections.json').unlink()
    envelope = FROZEN / '.local/hosted-e1' / name_for(nonce, 'postgres')
    private_dir(envelope)
    (envelope / 'private.json').unlink()
    envelope.rmdir()


def run_claimed(packet, manifest, approval, docker_fd):
    start = time.monotonic()
    original_env = os.environ.copy()
    state = {'status': 'failed', 'nonce': manifest['nonce'], 'packet_sha256': approval['packet_sha256']}
    resources = None
    claimed = False

    def interrupted(signum, _frame):
        raise Refusal('execution interrupted by signal ' + str(signum))

    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        # Block signals only across the atomic one-use claim and its in-process
        # witness so interrupted invocations still produce a terminal receipt.
        mask = signal.pthread_sigmask(signal.SIG_BLOCK, set(handlers))
        try:
            write_once(packet / 'invocation.json',
                       {**approval, 'started_at': datetime.now(timezone.utc).isoformat()})
            claimed = True
        except FileExistsError as error:
            raise Refusal('packet nonce already consumed') from error
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        os.environ.clear()
        os.environ.update({'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8',
                           'PSYCOPG_IMPL': 'binary', 'PGSSLMODE': 'disable'})
        docker = Docker(packet, manifest['nonce'], start + BOUNDS['run_seconds'], docker_fd)
        resources = Resources(docker)
        state['proof'] = execute_fixture(docker, resources, manifest)
        state['status'] = 'passed'
    except BaseException as error:
        state['failure'] = str(error) if isinstance(error, Refusal) else type(error).__name__
        raise
    finally:
        for sig in handlers:
            signal.signal(sig, signal.SIG_IGN)
        try:
            if resources is not None:
                try:
                    state['custody'] = resources.finish(state.get('proof'), state['packet_sha256'])
                    if not state['custody']['confirmed']:
                        state['status'] = 'failed'
                        state['custody_failure'] = 'owned resource shutdown or removal requires reconciliation'
                    if state['status'] == 'passed':
                        dispose_credentials(packet, manifest['nonce'])
                        state['custody']['credentials_removed'] = True
                except Exception as error:
                    state['status'] = 'failed'
                    state['cleanup_error'] = type(error).__name__
            state['elapsed_seconds'] = round(time.monotonic() - start, 3)
            if claimed:
                write_once(packet / 'result.json', state)
        finally:
            os.environ.clear()
            os.environ.update(original_env)
            for sig, handler in handlers.items():
                signal.signal(sig, handler)
    require(state['status'] == 'passed', 'owned resource custody requires reconciliation')
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('prepare')
    for action in ('verify', 'run'):
        command = actions.add_parser(action)
        command.add_argument('--nonce', required=True)
        command.add_argument('--digest', required=True)
    args = parser.parse_args()
    try:
        os.umask(0o077)
        require(Path(sys.executable).resolve() == PYTHON and sys.version_info[:3] == (3, 15, 0)
                and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and not sys.flags.optimize, 'use selected Access bundle Python 3.15.0 with -I -S -B')
        if args.action == 'prepare':
            nonce, digest = prepare()
            print(json.dumps({'nonce': nonce, 'packet_sha256': digest,
                              'manifest': str(packet_path(nonce) / 'manifest.json')}))
        elif args.action == 'verify':
            packet, manifest = load_packet(args.nonce, args.digest)
            verify_packet(packet, manifest)
            print(json.dumps({'status': 'verified', 'nonce': args.nonce,
                              'packet_sha256': args.digest, 'manifest': str(packet / 'manifest.json')}))
        else:
            run(args.nonce, args.digest)
            print(json.dumps({'status': 'passed', 'result': str(packet_path(args.nonce) / 'result.json')}))
    except Refusal as error:
        print('packaged migration packet refused: ' + str(error), file=sys.stderr)
        return 1
    except Exception as error:
        print('packaged migration packet stopped: ' + type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
