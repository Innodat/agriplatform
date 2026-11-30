"""Read-only check of the installed private production bindings for KDG Capture."""
import argparse
from contextlib import contextmanager
import fcntl
from hashlib import sha256
from hmac import compare_digest
from ipaddress import ip_address
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from urllib.parse import parse_qsl, unquote, urlsplit
from uuid import UUID


STATE = Path('/srv/agriplatform/state/production')
STAGE = Path('/srv/agriplatform/private/kdg-capture')
HOST_CONFIG = Path('/etc/agriplatform/production.json')
PROJECT = 'https://gjbsnxmbhxsvcblzgfts.supabase.co'
TARGET = 'db.gjbsnxmbhxsvcblzgfts.supabase.co'
CARRIER = 'kdg-production-owner'
NETWORK = 'kdg-production-owners'
ALIAS = 'kdg-owner.internal'
ACCESS_URL = f'https://{ALIAS}:8443'
OWNER_CA = '/run/kdg/owner-ca.pem'
POSTGRES_CA = '/run/kdg/postgres-ca.pem'
OWNER_KEYS = {'KDG_SERVICE_KEY', 'KDG_ACTOR_DISPLAY_SERVICE_KEY'}
CLIENT_FIELDS = {'KDG_ORG_ID', 'KDG_ACCESS_URL', 'KDG_IDENTITY_URL', 'KDG_ACCESS_TLS_CA_FILE',
                 'KDG_IDENTITY_TLS_CA_FILE', *OWNER_KEYS}
DATABASE_FIELDS = {'KDG_OWN_DATABASE_URL', 'KDG_ADMIN_READ_DATABASE_URL'}


class PreflightFailure(ValueError):
    """Fixed error identifiers only. Runtime configuration stays on the host."""


def require(condition, error):
    if not condition:
        raise PreflightFailure(error)


def checked_file(path, modes):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and info.st_nlink == 1
                and stat.S_IMODE(info.st_mode) in modes, 'kdg_staged_file_custody_invalid')
        payload = stream.read(65537)
    require(0 < len(payload) <= 65536, 'kdg_staged_file_size_invalid')
    return payload


def parse_fragment(text, fields):
    result = {}
    for line in text.removesuffix('\n').split('\n'):
        key, separator, value = line.partition('=')
        require(separator and key in fields and key not in result and value
                and value.isascii() and all(33 <= ord(char) <= 126 for char in value),
                'kdg_runtime_fragment_invalid')
        result[key] = value
    require(result.keys() == fields, 'kdg_runtime_fragment_invalid')
    return result


def verify_runtime_bindings(client, database, org):
    require(client.keys() == CLIENT_FIELDS and database.keys() == DATABASE_FIELDS,
            'kdg_runtime_binding_inventory_invalid')
    require(client['KDG_ORG_ID'] == org
            and client['KDG_ACCESS_URL'] == client['KDG_IDENTITY_URL'] == ACCESS_URL
            and client['KDG_ACCESS_TLS_CA_FILE'] == client['KDG_IDENTITY_TLS_CA_FILE'] == OWNER_CA,
            'kdg_owner_origin_or_scope_invalid')
    require(all(32 <= len(client[name]) <= 256 for name in OWNER_KEYS)
            and not compare_digest(client['KDG_SERVICE_KEY'], client['KDG_ACTOR_DISPLAY_SERVICE_KEY']),
            'kdg_owner_keys_invalid')
    raw = database['KDG_OWN_DATABASE_URL']
    require(raw == database['KDG_ADMIN_READ_DATABASE_URL'], 'kdg_runtime_pools_disagree')
    try:
        url = urlsplit(raw)
        options = parse_qsl(url.query, strict_parsing=True, keep_blank_values=True, max_num_fields=3)
        tls = dict(options)
        password = unquote(url.password or '', errors='strict')
        address = ip_address(tls['hostaddr'])
        valid = (
            (url.scheme, url.hostname, url.port, url.path, url.username) ==
            ('postgresql+psycopg', TARGET, 5432, '/postgres', 'kdg_capture_runtime')
            and '#' not in raw and raw.count('@') == 1 and not re.search(r'%(?![0-9a-fA-F]{2})', raw)
            and password and '\x00' not in password
            and tls.keys() == {'hostaddr', 'sslmode', 'sslrootcert'}
            and tls['sslmode'] == 'verify-full' and tls['sslrootcert'] == POSTGRES_CA
            and '%' not in tls['hostaddr'] and address.is_global and not address.is_multicast
        )
    except (ValueError, KeyError):
        valid = False
    require(valid, 'kdg_runtime_database_target_invalid')
    return address


def read_command(*command, pass_fds=()):
    return subprocess.run(command, capture_output=True, check=True, timeout=8, pass_fds=pass_fds).stdout


def verify_server_certificate(ca, leaf):
    # Give OpenSSL the bytes used for digest and mount comparison, even if a
    # staging path is replaced between checks. Anonymous files stay in memory.
    with (os.fdopen(os.memfd_create('kdg-owner-ca'), 'wb') as ca_file,
          os.fdopen(os.memfd_create('kdg-owner-leaf'), 'wb') as leaf_file):
        ca_file.write(ca)
        ca_file.flush()
        leaf_file.write(leaf)
        leaf_file.flush()
        ca_fd, leaf_fd = ca_file.fileno(), leaf_file.fileno()
        ca_path, leaf_path = f'/proc/self/fd/{ca_fd}', f'/proc/self/fd/{leaf_fd}'
        read_command('openssl', 'verify', '-trusted', ca_path, '-no-CAfile', '-no-CApath', '-no-CAstore',
                     '-purpose', 'sslserver', '-verify_hostname', ALIAS, leaf_path, pass_fds=(ca_fd, leaf_fd))
        read_command('openssl', 'x509', '-in', leaf_path, '-noout', '-checkend', '86400', pass_fds=(leaf_fd,))


@contextmanager
def release_lock(*, exclusive=False):
    with os.fdopen(os.open(STATE / 'release.lock', os.O_RDONLY | os.O_NOFOLLOW), 'rb') as stream:
        fcntl.flock(stream, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        yield


def host_preflight_locked(inputs, *, docker_prefix=('docker',)):
    config = json.loads(HOST_CONFIG.read_bytes())
    require(config['environment'] == 'production' and config['supabase_url'] == PROJECT
            and Path(config['state_dir']) == STATE, 'kdg_wrong_production_host')
    owner = STAGE / ('https-' + str(inputs.owner_install))
    database = STAGE / str(inputs.database_stage)
    owner_ca = owner / 'tls/owner-ca.pem'
    owner_leaf = owner / 'tls/owner.pem'
    database_ca = database / 'postgres-ca.pem'
    require(not any((STATE / name).exists() for name in ('release-pending.json', 'tls-pending.json',
                'maintenance-pending.json', 'maintenance-forward-pending.json', 'forward-pending.json')),
            'kdg_production_change_pending')
    pointer = (STATE / 'current.json').read_bytes()
    current_sha = json.loads(pointer)['sha']
    require(re.fullmatch(r'[a-f0-9]{40}', current_sha), 'kdg_production_release_invalid')
    client = parse_fragment(checked_file(owner / 'kdg-owner-client.env', {0o600}).decode(), CLIENT_FIELDS)
    pools = parse_fragment(checked_file(database / 'runtime-database.env', {0o600}).decode(), DATABASE_FIELDS)
    address = verify_runtime_bindings(client, pools, str(inputs.org))
    target_addresses = {ip_address(row.split()[0]) for row in
                        read_command('getent', 'ahosts', TARGET).decode('ascii').splitlines()}
    require(address in target_addresses, 'kdg_staged_postgres_address_no_longer_resolves')
    ca_bytes = checked_file(owner_ca, {0o644})
    leaf_bytes = checked_file(owner_leaf, {0o644})
    owner_digest = sha256(ca_bytes).hexdigest()
    postgres_digest = sha256(checked_file(database_ca, {0o644})).hexdigest()
    require(owner_digest == inputs.owner_ca_sha256 and postgres_digest == inputs.postgres_ca_sha256,
            'kdg_trust_anchor_mismatch')
    leaf_digest = sha256(leaf_bytes).hexdigest()
    verify_server_certificate(ca_bytes, leaf_bytes)

    carrier, = json.loads(read_command(*docker_prefix, 'container', 'inspect', CARRIER))
    network, = json.loads(read_command(*docker_prefix, 'network', 'inspect', NETWORK))
    status = carrier['State']
    host = carrier['HostConfig']
    endpoint = carrier['NetworkSettings']
    require(carrier['Id'] == inputs.carrier and network['Id'] == inputs.network
            and network['Driver'] == 'bridge' and network['EnableIPv6']
            and set(endpoint['Networks']) == {NETWORK} and set(network['Containers']) == {carrier['Id']}
            and ALIAS in endpoint['Networks'][NETWORK]['Aliases']
            and status['Running'] and not status['OOMKilled'] and status['Health']['Status'] == 'healthy'
            and carrier['Config']['User'] == '65532:65532' and host['ReadonlyRootfs']
            and host['RestartPolicy']['Name'] == 'unless-stopped' and not host['PortBindings']
            and not any((endpoint['Ports'] or {}).values()), 'kdg_installed_carrier_changed')
    require(type(status['Pid']) is int and status['Pid'] > 0, 'kdg_installed_carrier_changed')
    container_root = Path(f"/proc/{status['Pid']}/root")
    mounted = {item['Destination']: item for item in carrier['Mounts']}
    for target, source, digest in ((OWNER_CA, owner_ca, owner_digest),
                                   ('/run/kdg/owner.pem', owner_leaf, leaf_digest)):
        require(mounted[target]['Type'] == 'bind' and not mounted[target]['RW']
                and mounted[target]['Source'] == str(source), 'kdg_installed_tls_mount_changed')
        require(sha256(checked_file(container_root / target.lstrip('/'), {0o644})).hexdigest() == digest,
                'kdg_installed_tls_bytes_changed')
    carrier_env = dict(line.split('=', 1) for line in carrier['Config']['Env'])
    require(all(compare_digest(carrier_env[name], client[name]) for name in OWNER_KEYS)
            and carrier_env['KDG_ORG_ID'] == carrier_env['KDG_ACTOR_DISPLAY_ORG_ID'] == str(inputs.org),
            'kdg_installed_owner_policy_changed')
    running = json.loads(read_command(*docker_prefix, 'container', 'inspect', '--format',
        '[{{json .Id}},{{json .State.Pid}},{{json .State.StartedAt}},{{json .State.Health.Status}}]', CARRIER))
    require(running == [carrier['Id'], status['Pid'], status['StartedAt'], 'healthy'],
            'kdg_installed_carrier_changed')
    require((STATE / 'current.json').read_bytes() == pointer, 'kdg_production_release_changed')
    return {'status': 'staged_runtime_bindings_verified', 'current_shared_release': current_sha,
            'organization_id': str(inputs.org), 'carrier_id': carrier['Id'], 'network_id': network['Id'],
            'owner_ca_sha256': owner_digest, 'postgres_ca_sha256': postgres_digest, 'owner_leaf_sha256': leaf_digest}


def host_preflight(inputs):
    with release_lock():
        return host_preflight_locked(inputs)


def sha256_argument(value):
    if not re.fullmatch(r'[a-f0-9]{64}', value):
        raise argparse.ArgumentTypeError('expected a lowercase SHA-256 identity')
    return value


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('owner-install', 'database-stage', 'org'):
        parser.add_argument('--' + field, required=True, type=UUID)
    for field in ('carrier', 'network', 'owner-ca-sha256', 'postgres-ca-sha256'):
        parser.add_argument('--' + field, required=True, type=sha256_argument)
    try:
        print(json.dumps(host_preflight(parser.parse_args()), sort_keys=True))
    except PreflightFailure as error:
        raise SystemExit(str(error)) from None
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        raise SystemExit('kdg_read_only_host_preflight_failed') from None
