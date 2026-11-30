"""One-use local qualification of the default packaged Access, People and Leave APIs."""

import argparse
from base64 import urlsafe_b64decode
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
from ipaddress import IPv4Address, IPv4Network
import json
import os
from pathlib import Path
import re
import secrets
import select
import signal
import subprocess
import sys
import time
from types import ModuleType
from urllib.parse import urlsplit
from uuid import UUID, uuid4


ENTRY = Path(__file__).resolve()
GUARD = ENTRY.with_name('leave_packaged_migration_fixture.py')
GUARD_SHA = '1ea55565402ad3f96423b88f98da22a845ec0b4f3f07a01cea76bc2a131eaea0'
# The migration allocator is imported only from its reviewed preimage.
with os.fdopen(os.open(GUARD, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
    guard_raw = source.read(128 * 1024)
if hashlib.sha256(guard_raw).hexdigest() != GUARD_SHA:
    raise RuntimeError('packaged migration allocator changed')
guard = ModuleType('_packaged_http_migration_guard')
guard.__file__ = str(GUARD)
sys.modules[guard.__name__] = guard
exec(compile(guard_raw, str(GUARD), 'exec', dont_inherit=True), guard.__dict__)
del guard_raw
require, write_once = guard.require, guard.write_once
FRAME = guard.FRAME
PACKETS = FRAME / 'packaged-http-packets'
SCOPE = 'leave-e1-local-packaged-hosted-http-only'
ORACLE = guard.ROOT / 'services/access/tests/qualify_capabilities.py'
ACCESS_OWNER = guard.QUALIFIER.parents[1]
PEOPLE_OWNER = FRAME / 'people-build-source/services/people'
PEOPLE_MODULES = ('caller_context.py', 'contracts.py', 'outbound_http.py', 'access_client.py', 'people_operator.py')
ACCEPTED = guard.ROOT / '.local/e1-access-own-context-owner-20261122/native/proof.json'
DEFAULTS = FRAME / 'packaged-http-image-defaults.json'
READ = 'leave.request.own.read'
MANAGE = 'leave.request.own.manage'
SUBJECTS = ('reader', 'both', 'manager', 'ungranted', 'draft')
RUNTIME_USER = '65532:65532'
PYTHON = '/opt/python/bin/python3.15'
HEALTH = ['CMD', PYTHON, '-c',
          "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=1)"]
RUNTIME_IMAGES = {
    'access': {'image': 'sha256:bfb3fc32a5c4a46f35d9de056455b51de2851f93572f420ddedf64a5b80e0146',
               'cmd': [PYTHON, '-m', 'uvicorn', 'main:app', '--host', '0.0.0.0', '--port', '8000',
                       '--no-access-log', '--log-level', 'critical', '--timeout-graceful-shutdown', '20']},
    'people': {'image': 'sha256:e79b6d479ccddf642b0f661ade0da227452b3660b8007a09dd34bd0bd8099b87',
               'cmd': [PYTHON, '/srv/start.py', '--container']},
    'leave': {'image': 'sha256:e3d4c796ea84610fe49afde2b22336e01119a70eaf89f705d4c69395479651cd',
              'cmd': [PYTHON, '/srv/start.py', '--container']},
}
HOSTED_ROLES = ('access_runtime', 'access_operator', 'identity_operator',
                'identity_current_session_runtime', 'identity_preferences_runtime',
                'identity_people_setup_runtime', 'people_operator')
ARTIFACTS = ('target.json', 'preflight.json', 'owner-heads.json', 'packaged-targets.json',
             'owner-sql-roles.json', 'synthetic-identities.json', 'Access.journal.jsonl',
             'Access-result.json', 'people-result.json', 'draft-result.json')
DEADLINE_SIGNAL = signal.SIGUSR1


class WorkloadExpired(BaseException):
    pass


RELAY_PORT = 18081
ACTUAL_COMMAND = ('-I', '-S', '-B', '-c')
# One provider path and one People dependency path. Both relays bind loopback in
# their consumer's namespace and use the already observed literal peer address.
RELAY = '''
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
import signal
import sys

def stop(_signal, _frame):
    raise SystemExit(0)

def expire(_signal, _frame):
    raise TimeoutError()

host, port, mode = sys.argv[1:]
routes = {
    'provider': ('GET', '/auth/v1/user', '/user'),
    'people': ('POST', '/v2/identity/organization-context', '/v2/identity/organization-context'),
}

class Relay(BaseHTTPRequestHandler):
    timeout = 3

    def log_message(self, *_):
        pass

    def handle(self):
        # The socket timeout bounds an idle read and the timer bounds a
        # slow client that continues to send small fragments.
        signal.setitimer(signal.ITIMER_REAL, self.timeout)
        try:
            super().handle()
        except OSError:
            pass
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)

    def do_GET(self):
        self.forward()

    def do_POST(self):
        self.forward()

    def forward(self):
        method, incoming, outgoing = routes[mode]
        if self.command != method or self.path != incoming:
            self.send_error(404)
            return
        upstream = HTTPConnection(host, int(port), timeout=3)
        try:
            lengths = self.headers.get_all('Content-Length', [])
            length = int(lengths[0]) if lengths else 0
            if len(lengths) > 1 or not 0 <= length <= 4096 or self.headers.get('Transfer-Encoding'):
                raise ValueError()
            names = ('Authorization', 'apikey', 'X-Service-Key', 'Content-Type')
            headers = {}
            for name in names:
                supplied = self.headers.get_all(name, [])
                if len(supplied) > 1:
                    raise ValueError()
                if supplied:
                    headers[name] = supplied[0]
            headers['Accept-Encoding'] = 'identity'
            body = self.rfile.read(length) if length else b''
            if len(body) != length:
                raise ValueError()
            upstream.request(method, outgoing, body if length else None, headers)
            response = upstream.getresponse()
            body = response.read(65537)
            if len(body) > 65536 or 300 <= response.status < 400:
                raise ValueError()
            status = response.status
            cache = response.getheader('Cache-Control')
        except (OSError, ValueError, HTTPException):
            self.send_error(502)
            return
        finally:
            upstream.close()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        if cache:
            self.send_header('Cache-Control', cache)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGALRM, expire)
with HTTPServer(('127.0.0.1', 18081), Relay) as server:
    server.serve_forever()
'''


def packet_path(nonce):
    require(re.fullmatch(guard.NONCE, nonce), 'invalid packet nonce')
    guard.private_dir(FRAME)
    return PACKETS / nonce


def packet_manifest(nonce, packet):
    baseline = guard.packet_manifest(nonce, packet)
    baseline['inputs'].update({
        'entrypoint': guard.file_binding(ENTRY), 'migration_guard': guard.file_binding(GUARD),
        'Access_response_oracle': guard.file_binding(ORACLE),
        'Access_oracle_imports': {name: guard.file_binding(path) for name, path in {
            'identity_native_guard': ORACLE.with_name('identity_native_guard.py'),
            'dev': guard.DEPLOYMENT / 'dev.py', 'native_cli': guard.DEPLOYMENT / 'native_cli.py',
        }.items()},
        'accepted_Access_result': guard.file_binding(ACCEPTED),
        'reviewed_runtime_defaults': guard.file_binding(DEFAULTS),
        'People_operator_sources': {name: guard.file_binding(PEOPLE_OWNER / name) for name in PEOPLE_MODULES},
    })
    recorded = guard.closed_json(guard.private_read(DEFAULTS))
    inherited_images = baseline['inputs']['owner_images']['images']
    for owner, expected in RUNTIME_IMAGES.items():
        key = owner + '-runtime'
        found = recorded['images'][key]
        require(found['id'] == inherited_images[key]['image_id'] == expected['image']
                and found['cmd'] == expected['cmd'] and found['uid_gid'] == RUNTIME_USER
                and found['health'] == HEALTH and not found['entrypoint'] and not found['volumes'],
                'reviewed runtime defaults differ from the cached inventory')
    baseline.update(scope=SCOPE, jobs={'heads': guard.HEADS, 'entrypoint': guard.OWNER_ENTRYPOINT,
                                      'cases': ['upgrade'], 'user': RUNTIME_USER})
    baseline['target'].update(runtimes=RUNTIME_IMAGES, runtime_health=HEALTH,
                              runtime_publish='127.0.0.1::8000 for each default runtime',
                              relay_addresses={'provider': '127.0.0.1:18081 to owned GoTrue:9999 in Access namespace',
                                               'people': '127.0.0.1:18081 to owned Access:8000 in People namespace'},
                              relay_sha256=guard.sha(RELAY.encode()))
    baseline['authorization']['scope'] = SCOPE
    baseline['credentials'] = ('Fresh scoped service keys, provider sessions and independent SQL role logins. '
                               'Retain fixture credentials privately on failures.')
    baseline['run_command'][4] = str(ENTRY)
    baseline['workload'] = {
        'Access': '24 accepted combined-route and restricted SQL steps', 'subjects': list(SUBJECTS),
        'People': 'scoped owner setup with one current employment and current authorized read',
        'Leave': 'start, read, Save, identical replay, operation outcome, logout others, denied read, survivor reload',
        'terminal_artifacts': list(ARTIFACTS),
    }
    return baseline


def prepare():
    nonce = secrets.token_hex(16)
    packet = packet_path(nonce)
    PACKETS.mkdir(mode=0o700, exist_ok=True)
    guard.private_dir(PACKETS)
    manifest = packet_manifest(nonce, packet)
    packet.mkdir(mode=0o700)
    write_once(packet / 'manifest.json', manifest)
    return nonce, guard.sha(guard.canonical(manifest))


def load_packet(nonce, digest):
    require(re.fullmatch(guard.DIGEST, digest), 'invalid packet digest')
    packet = packet_path(nonce)
    guard.private_dir(PACKETS)
    guard.private_dir(packet)
    raw = guard.private_read(packet / 'manifest.json')
    require(secrets.compare_digest(guard.sha(raw), digest), 'packet digest mismatch')
    manifest = guard.closed_json(raw)
    require(type(manifest) is dict and manifest.get('nonce') == nonce and manifest.get('scope') == SCOPE,
            'packet identity mismatch')
    return packet, manifest


def verify_packet(packet, manifest):
    require(guard.canonical(packet_manifest(manifest['nonce'], packet)) == guard.canonical(manifest),
            'bound packet inputs or executable plan changed')


def read_approval(packet, nonce, digest):
    try:
        approval = guard.closed_json(guard.private_read(packet / 'approval.json'))
    except FileNotFoundError as error:
        raise guard.Refusal('scoped approval is absent') from error
    require(type(approval) is dict and set(approval) == {'scope', 'packet_sha256', 'nonce', 'authority'}
            and approval['scope'] == SCOPE and approval['packet_sha256'] == digest
            and approval['nonce'] == nonce and type(approval['authority']) is str
            and 0 < len(approval['authority'].strip()) <= 250, 'scoped approval mismatch')
    return approval


def inspect_images(docker):
    fields = ('{"id":{{json .Id}},"user":{{json .Config.User}},'
              '"entrypoint":{{json (index .Config "Entrypoint")}},"cmd":{{json .Config.Cmd}},'
              '"volumes":{{json (index .Config "Volumes")}},"health":{{json .Config.Healthcheck.Test}},'
              '"exposed":{{json .Config.ExposedPorts}}}')
    observations = {}
    for role, expected in RUNTIME_IMAGES.items():
        docker.image(expected['image'])
        seen = guard.closed_json(docker.call('image', 'inspect', '--format', fields, expected['image']).stdout)
        require(seen == {'id': expected['image'], 'user': RUNTIME_USER, 'entrypoint': None,
                         'cmd': expected['cmd'], 'volumes': None, 'health': HEALTH,
                         'exposed': {'8000/tcp': {}}}, 'cached default metadata changed: ' + role)
        observations[role] = seen
    return observations


def bridge_peer(state, target):
    networks = state['networks']
    require(type(networks) is dict and set(networks) == {target.network_name}
            and networks[target.network_name]['NetworkID'] == target.network, 'fixture bridge changed')
    peer = networks[target.network_name]
    require(IPv4Address(peer['IPAddress']) in IPv4Network(guard.NETWORK_SUBNET),
            'container address falls outside the approved fixture bridge')
    return peer


def verify_runtime(state, target, role, expected_id):
    image = RUNTIME_IMAGES[role]
    require(state['id'] == expected_id and state['image'] == image['image']
            and state['running'] is True and state['oom_killed'] is False
            and state['network'] == target.network_name and state['user'] == RUNTIME_USER
            and [state['path'], *state['args']] == image['cmd'] and not state['mounts']
            and all((state['labels'] or {}).get(name) == value
                    for name, value in guard.labels(target.nonce, role).items()),
            'packaged runtime identity or default command changed: ' + role)
    peer = bridge_peer(state, target)
    require(role in (peer.get('Aliases') or ()), 'owning runtime bridge alias changed')
    ports = state['ports']
    require(type(ports) is dict and set(ports) == {'8000/tcp'}, 'packaged publication changed')
    bindings = ports['8000/tcp']
    require(type(bindings) is list and len(bindings) == 1 and type(bindings[0]) is dict,
            'one loopback binding required')
    publication = bindings[0]
    value = publication.get('HostPort')
    require(set(publication) == {'HostIp', 'HostPort'} and publication['HostIp'] == '127.0.0.1'
            and type(value) is str and re.fullmatch(r'[0-9]{1,5}', value)
            and 1024 <= int(value) <= 65535 and int(value) not in (target.postgres_port, target.auth_port),
            'packaged runtime port is not exclusively loopback')
    return peer['IPAddress'], int(value)


def check_sql_url(url, database, target, trusted, role=None):
    parsed = urlsplit(url)
    require(parsed.scheme == 'postgresql' and parsed.hostname == '127.0.0.1'
            and parsed.port == target.postgres_port and parsed.path == '/' + database
            and parsed.username in trusted and parsed.password and trusted[parsed.username] == url
            and not parsed.query and not parsed.fragment
            and (role is None or parsed.username == role), 'packaged fixture database URL mismatch')
    return url


def verify_artifacts(packet, bindings):
    for name, digest in bindings.items():
        require(name in ARTIFACTS and guard.sha(guard.private_read(packet / name, guard.HOSTED_RECEIPT_LIMIT))
                == digest, 'terminal observation digest changed')


class RuntimeTargets:
    def __init__(self, resources, target, client, transport_error):
        self.resources = resources
        self.target = target
        self.client = client
        self.client_error = transport_error
        self.docker = resources.docker
        self.runtimes = {}
        self.relays = {}
        self.peers = {}
        self.environment_digests = {}
        self.provider = next(item for item in resources.items.values() if item.role == 'gotrue')
        self.postgres_address = self.verify_provider()

    def verify_provider(self):
        target = self.target
        postgres = self.docker.inspect(target.container)
        guard.verify_target(target, postgres)
        require(postgres['path'] == 'docker-entrypoint.sh' and postgres['args'] == list(guard.POSTGRES_COMMAND)
                and not postgres['mounts'] and not postgres['oom_killed'],
                'packaged PostgreSQL command or mount changed')
        current = self.resources.inspect(self.provider)
        saved = guard.closed_json(guard.private_read(self.docker.packet / 'target.json'))['gotrue']
        guard.expect_namespace(current, target, running=True)
        require(current == saved and current['path'] == 'auth' and not current['args']
                and current['user'] == 'supabase' and not current['mounts'] and not current['oom_killed'],
                'provider command, image, or namespace changed')
        return bridge_peer(postgres, target)['IPAddress']

    def origin(self, owner):
        port = self.target.auth_port if owner == 'provider' else self.peers[owner][1]
        return 'http://127.0.0.1:' + str(port)

    def verify_environment(self, resource, wanted):
        values = self.docker.call('container', 'inspect', '--format', '{{json .Config.Env}}', resource.id)
        actual = {}
        for value in guard.closed_json(values.stdout):
            key, sep, item = value.partition('=')
            require(sep and key not in actual, 'packaged environment is ambiguous')
            actual[key] = item
        matched = {name: actual.get(name) for name in wanted}
        require(matched == wanted, 'packaged dependency or SQL credential environment changed')
        return guard.sha(guard.canonical(matched))

    def start(self, role, environment):
        self.resources.verify_network()
        require(self.verify_provider() == self.postgres_address, 'fixture database address changed')
        guard.disk_guard()
        config = guard.env_file(self.docker.packet, role, environment)
        resource = self.resources.container(role, RUNTIME_IMAGES[role]['image'], self.target.network_name,
                                            '--network-alias', role, '--publish', '127.0.0.1::8000',
                                            '--env-file', str(config))
        self.environment_digests[role] = self.verify_environment(resource, environment)
        self.resources.start(resource)
        self.runtimes[role] = resource
        state = self.resources.inspect(resource)
        peer = verify_runtime(state, self.target, role, resource.id)
        require(peer[1] not in {bound[1] for bound in self.peers.values()}
                and peer[0] not in {self.postgres_address, *(bound[0] for bound in self.peers.values())},
                'owner endpoint overlaps an existing fixture listener')
        self.peers[role] = peer

        def ready(budget):
            require(verify_runtime(self.resources.inspect(resource), self.target, role, resource.id) == peer,
                    'packaged endpoint changed during startup')
            response = self.client.get(self.origin(role) + '/health', timeout=min(budget, 1))
            status = 'running' if role == 'access' else 'ok'
            return response.status_code == 200 and response.json() == {'status': status}

        guard.wait_ready(ready, self.docker.deadline, self.client_error, 'packaged runtime health failed: ' + role)
        fields = '{{json .Config.Healthcheck.Test}}'
        require(guard.closed_json(self.docker.call('container', 'inspect', '--format', fields, resource.id).stdout)
                == HEALTH, 'packaged runtime health command changed')

    def start_relay(self, role, consumer, destination, port):
        command = (*ACTUAL_COMMAND, RELAY, destination, str(port), role)
        resource = self.resources.container(role + '-relay', RUNTIME_IMAGES[consumer]['image'],
                                            'container:' + self.runtimes[consumer].id,
                                            '--entrypoint', PYTHON, command=command)
        self.resources.start(resource)
        self.relays[role] = (resource, consumer, command)
        self.verify_relay(role)
        probe = ('import socket; socket.create_connection(("127.0.0.1", 18081), timeout=1).close()')
        guard.wait_ready(
            lambda _: self.docker.call('container', 'exec', resource.id, PYTHON, *ACTUAL_COMMAND,
                                       probe, seconds=3, check=False).returncode == 0,
            self.docker.deadline, OSError, 'loopback relay did not become ready: ' + role)

    def verify_relay(self, role):
        resource, consumer, command = self.relays[role]
        state = self.resources.inspect(resource)
        require(state['network'] == 'container:' + self.runtimes[consumer].id
                and state['running'] is True and not state['oom_killed'] and state['ports'] in ({}, None)
                and not state['mounts'] and state['user'] == RUNTIME_USER
                and (state['path'], *state['args']) == (PYTHON, *command),
                'loopback relay identity or destination changed: ' + role)
        return state

    def verify(self):
        target = self.target
        bridge = self.resources.verify_network()
        require(self.verify_provider() == self.postgres_address, 'fixture database address changed')
        runtimes = {role: self.resources.inspect(resource) for role, resource in self.runtimes.items()}
        require(set(runtimes) == set(RUNTIME_IMAGES) and set(self.relays) == {'provider', 'people'},
                'packaged owner inventory is incomplete')
        for role, state in runtimes.items():
            require(verify_runtime(state, target, role, self.runtimes[role].id) == self.peers[role],
                    'packaged runtime endpoint changed: ' + role)
        observed = guard.closed_json(self.docker.call('network', 'inspect', '--format',
                                                      '{{json .Containers}}', target.network).stdout)
        require(set(observed) == {target.container, *(owner.id for owner in self.runtimes.values())},
                'unexpected peer on the private fixture bridge')
        # Observe the actual DNS results inside Leave before letting it forward
        # credentials to either dependency alias.
        addresses = self.docker.call(
            'container', 'exec', self.runtimes['leave'].id, PYTHON, *ACTUAL_COMMAND,
            'import json,socket; print(json.dumps({host: sorted({ip[4][0] for ip in '
            'socket.getaddrinfo(host,8000,socket.AF_INET,socket.SOCK_STREAM)}) for host in ("access","people")}))',
        )
        require(guard.closed_json(addresses.stdout) ==
                {owner: [self.peers[owner][0]] for owner in ('access', 'people')},
                'Leave private dependency names resolve outside their bound listeners')
        return {'bridge': bridge, 'postgres_address': self.postgres_address, 'runtimes': runtimes,
                'publications': {role: self.origin(role) for role in self.runtimes},
                'environment_sha256': self.environment_digests,
                'provider_origin': self.origin('provider'),
                'provider_issuer': self.origin('provider') + '/auth/v1',
                'relays': {name: self.verify_relay(name) for name in self.relays}}


def runtime_environments(db, routes, keys, allowed_org):
    packaged = lambda role, driver='postgresql': db.url(role, driver=driver, host=routes.postgres_address)
    relay = 'http://127.0.0.1:' + str(RELAY_PORT)
    return {
        'access': {
            'ACCESS_DATABASE_URL': packaged('access_runtime', 'postgresql+psycopg'),
            'CAPABILITY_ACCESS_DATABASE_URL': packaged('access_runtime'),
            'LEAVE_SERVICE_KEY': keys['access'], 'LEAVE_CURRENT_SESSION_SERVICE_KEY': keys['session'],
            'IDENTITY_PREFERENCES_SERVICE_KEY': keys['preferences'],
            'IDENTITY_PREFERENCES_DATABASE_URL': packaged('identity_preferences_runtime'),
            'PEOPLE_SERVICE_KEY': keys['people_access'], 'PEOPLE_SETUP_SERVICE_KEY': keys['people_setup'],
            'PEOPLE_SETUP_ORG_IDS': allowed_org, 'PEOPLE_SETUP_DATABASE_URL': packaged('identity_people_setup_runtime'),
            'SUPABASE_URL': relay, 'SUPABASE_ANON_KEY': 'synthetic-fixture-go-true-only',
            'IDENTITY_CURRENT_SESSION_AUTH_URL': relay + '/auth/v1',
            'IDENTITY_CURRENT_SESSION_ISSUER': routes.origin('provider') + '/auth/v1',
            'IDENTITY_CURRENT_SESSION_DATABASE_URL': packaged('identity_current_session_runtime'),
            'IDENTITY_CURRENT_SESSION_AUDIENCE': 'authenticated',
            'IDENTITY_CURRENT_SESSION_POLICY': 'supabase-auth-2.197.0-default',
        },
        'people': {
            'PEOPLE_DATABASE_URL': packaged('people_runtime', 'postgresql+psycopg'),
            'PEOPLE_ACCESS_ORIGIN': relay, 'PEOPLE_ACCESS_SERVICE_KEY': keys['people_access'],
            'PEOPLE_LEAVE_SERVICE_KEY': keys['people_leave'], 'PEOPLE_LEAVE_ORG_IDS': allowed_org,
        },
        'leave': {
            'LEAVE_DATABASE_URL': packaged('leave_runtime', 'postgresql+psycopg'),
            'LEAVE_ACCESS_ORIGIN': 'http://access:8000', 'LEAVE_SERVICE_KEY': keys['access'],
            'LEAVE_CURRENT_SESSION_SERVICE_KEY': keys['session'], 'LEAVE_PREFERENCES_SERVICE_KEY': keys['preferences'],
            'LEAVE_PEOPLE_ORIGIN': 'http://people:8000', 'LEAVE_PEOPLE_SERVICE_KEY': keys['people_leave'],
        },
    }


class FixtureDatabase(guard.Database):
    def __init__(self, psycopg, docker, target, admin, managed):
        super().__init__(psycopg, docker, target, admin)
        self.managed = managed

    def url(self, role, *, driver='postgresql', host='127.0.0.1'):
        port = self.target.postgres_port if host == '127.0.0.1' else 5432
        return f'{driver}://{role}:{self.secrets[role]}@{host}:{port}/postgres'

    def runtime_logins(self):
        self.verify()
        expiry = datetime.now(timezone.utc) + timedelta(minutes=guard.BOUNDS['people_leave_database_credential_minutes'])
        for target, roles in ((self.managed, HOSTED_ROLES[:-1]), (self.admin, ('people_operator',))):
            self.configure_logins(target, roles, expiry)
        roles = tuple(sorted(self.secrets))
        with self.connect(self.admin) as connection:
            catalog = connection.execute(
                'SELECT rolname,rolcanlogin,rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls,rolinherit '
                'FROM pg_roles WHERE rolname=ANY(%s) ORDER BY rolname', (list(roles),)).fetchall()
        require(catalog == [(role, True, False, False, False, False, False, False) for role in roles],
                'restricted fixture SQL roles differ from reviewed owner roles')
        for role in roles:
            with self.connect(self.url(role)) as connection:
                require(connection.execute('SELECT session_user,current_user,current_database()').fetchone()
                        == (role, role, 'postgres'), 'actual fixture SQL login differs from assigned role')
        write_once(self.docker.packet / 'owner-sql-roles.json',
                   {'postgres_id': self.target.container, 'database': 'postgres',
                    'actual_restricted_logins': list(roles), 'catalog': catalog})

    def configure_logins(self, url, roles, expiry):
        sql = self.psycopg.sql
        with self.connect(url) as connection:
            for role in roles:
                secret = self.secrets[role] = secrets.token_urlsafe(36)
                # ALTER ROLE's VALID UNTIL expects a string literal. The
                # psycopg datetime literal adds an explicit SQL type cast.
                connection.execute(sql.SQL('ALTER ROLE {} PASSWORD {} VALID UNTIL {}').format(
                    sql.Identifier(role), sql.Literal(secret), sql.Literal(expiry.isoformat())))

    def owner_connection(self, owner):
        if owner == 'people':
            return self.connect(self.admin)
        native = guard.closed_json(guard.private_read(self.docker.packet / 'native-connections.json'))
        role = owner + '_migrator'
        url = native[role + '_url'].replace('postgresql+psycopg://', 'postgresql://', 1)
        check_sql_url(url, 'postgres', self.target, {role: url}, role)
        conn = self.connect(url)
        try:
            require(conn.execute('SELECT session_user,current_user').fetchone() == (role, role),
                    'fixture owner seed connection differs from constructor role')
        except BaseException:
            conn.close()
            raise
        return conn

    def draft_snapshot(self, draft):
        with self.connect(self.admin) as conn:
            conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            row = conn.execute(
                'SELECT org_id::text,employment_id::text,state,revision::text,input,created_by::text,'
                'updated_by::text,to_jsonb(d) FROM leave.draft d WHERE id=%s', (draft,)).fetchone()
            receipts = conn.execute(
                'SELECT org_id::text,actor_id::text,created_by::text,draft_id::text,employment_id::text,'
                'operation_id::text,committed_revision::text,result,observation,command,to_jsonb(r) '
                'FROM leave.operation_receipt r WHERE draft_id=%s AND command=%s', (draft, 'save')).fetchall()
        return row, receipts


def owner_modules(manifest):
    # The frozen constructor runs in another process; imports here are the
    # operator clients of that exact hosted profile. People runs separately.
    inputs = manifest['inputs']
    require(guard.frozen_import_binding(ACCESS_OWNER) == inputs['frozen_imports'],
            'Access operator import closure changed')
    sys.path[:0] = [str(ACCESS_OWNER), str(ACCESS_OWNER / 'hosted'), str(ORACLE.parent),
                    str(guard.DEPLOYMENT)]
    import access_operator
    import identity_operator
    from sqlalchemy import create_engine

    oracle = guard.module_at('_packaged_http_access_oracle', ORACLE, inputs['Access_response_oracle']['sha256'])
    engine_args = {'hide_parameters': True, 'connect_args': {
        'connect_timeout': 3, 'sslmode': 'disable',
        'options': '-c statement_timeout=5000 -c lock_timeout=1000',
    }}
    return oracle, {'access': access_operator, 'identity': identity_operator}, create_engine, engine_args


def command_document(name, payload, nonce, org=None):
    scope = {'kind': 'organization', 'org_id': org} if org else {'kind': 'platform'}
    return {'schema_version': 1, 'operation_id': str(uuid4()), 'command': name, 'scope': scope,
            'payload': payload, 'reason_code': 'synthetic_fixture', 'evidence_ref': 'fixture:packaged-http:' + nonce}


class Operators:
    def __init__(self, database, modules, create_engine, engine_args, stack):
        self.db, self.modules = database, modules
        self.engines = {}
        for owner in modules:
            engine = create_engine(database.url(owner + '_operator', driver='postgresql+psycopg'), **engine_args)
            self.engines[owner] = engine
            stack.callback(engine.dispose)

    def execute(self, owner, name, payload, org=None):
        body = command_document(name, payload, self.db.target.nonce, org)
        with self.engines[owner].connect() as connection:
            return self.modules[owner].execute(connection, guard.canonical(body)).result

    def transition(self, owner, label, name, payload, org=None, changed='changed', coverage=()):
        # Reuse the owner parser and argument binding from the accepted Access
        # schedule. Qualification executes the resulting restricted owner call.
        body = command_document(name, payload, self.db.target.nonce, org)
        module = self.modules[owner]
        captured = []
        original = module._run
        try:
            module._run = lambda *args: captured.append(args)
            module.execute(None, guard.canonical(body))
        finally:
            module._run = original
        require(len(captured) == 1, 'owner transition SQL binding is ambiguous')
        _, _, statement, parameters, *_ = captured[0]
        parameters['canonical'] = parameters['canonical'].hex()
        statement = statement.replace(':canonical', "decode(:canonical,'hex')")
        statement = statement.replace('SELECT * FROM', "SELECT result->>'disposition' FROM", 1)
        statement = re.sub(r'(?<!:):([a-z_]+)', r'%(\1)s', statement)
        return {'name': label, 'coverage': list(coverage), 'sql': {
            'database_url': self.db.url(owner + '_operator'), 'statement': statement, 'parameters': parameters,
            'expected_rows': [[changed]],
        }}


def access_steps(operators, oracle, org, lifecycle_org, wrong_org, seeded):
    bindings, lifecycle, grants, app_revision, org_revision = seeded
    found = []

    def request(label, token='both', scope=org, status=200, manage=True, cover=False):
        expected = {'status': status}
        if status == 200:
            binding = (lifecycle if scope == lifecycle_org else bindings[token])
            common = {**binding, 'authorization_scope': {'kind': 'organization', 'org_id': str(scope)},
                      'resource_scope': {'kind': 'own', 'person_id': binding['person_id']}}
            expected['fields'] = {'read': {**common, 'permission': READ},
                                  'manage': {**common, 'permission': MANAGE} if manage else None}
        else:
            expected['error_id'] = 'access_denied'
        found.append({'name': label, 'coverage': [label] if cover else [], 'expected': expected,
                      'request': {'caller': 'leave', 'token': token, 'path': oracle.LEAVE_OWN_PATH,
                                  'body': {'org_id': str(scope)}}})

    request('leave-own-read-only', 'reader', manage=False, cover=True)
    request('leave-own-both', cover=True)
    request('leave-own-manage-only', 'manager', status=403, cover=True)
    request('leave-own-neither', 'ungranted', status=403, cover=True)
    request('leave-own-wrong-org', scope=wrong_org, status=403, cover=True)
    for owner_scope, command, revision, denial in (
        (None, 'application.set_enabled', app_revision, 'leave-own-app-disabled'),
        (org, 'organization_application.configure', org_revision, 'leave-own-org-app-disabled'),
    ):
        found.append(operators.transition('access', denial+'-sql', command,
                                {'app_id': 'leave', 'enabled': False, 'expected_revision': revision}, owner_scope))
        request(denial, status=403, cover=True)
        found.append(operators.transition('access', denial+'-restore-sql', command,
                                {'app_id': 'leave', 'enabled': True, 'expected_revision': str(int(revision)+1)}, owner_scope))
        request(denial+'-restored')
    member = lifecycle['membership_id']
    reader = lifecycle['account_id']
    request('before-membership-end', 'reader', lifecycle_org, manage=False)
    found.append(operators.transition('identity', 'retire-membership-sql', 'membership.retire',
                            {'account_id': reader, 'membership_id': member, 'expected_revision': '1'}, lifecycle_org))
    request('leave-own-membership-ended', 'reader', lifecycle_org, status=403, cover=True)
    found.append(operators.transition('identity', 'rejoin-membership-sql', 'membership.join',
                            {'account_id': reader, 'expected_previous_membership_id': member}, lifecycle_org,
                            changed='created'))
    request('leave-own-membership-rejoined', 'reader', lifecycle_org, status=403, cover=True)
    for permission, name, status in ((MANAGE, 'leave-own-manage-revoked', 200), (READ, 'leave-own-read-revoked', 403)):
        prior = grants['both', permission]
        label = name+'-sql'
        found.append(operators.transition('access', label, 'grant.revoke',
                                {'account_id': prior.target.account_id, 'membership_id': prior.target.membership_id,
                                 'grant_id': prior.target.grant_id, 'permission': permission,
                                 'expected_revision': prior.revision}, org, coverage=[label]))
        request(name, status=status, manage=False, cover=True)
    for label, statement in (
        ('leave-own-restricted-read', 'SELECT account_id FROM identity.account_actor'),
        ('leave-own-restricted-write', 'UPDATE access.grants SET revoked_at=revoked_at WHERE FALSE'),
    ):
        found.append({'name': label, 'coverage': [label], 'sql': {'database_url': operators.db.url('access_runtime'),
                      'statement': statement, 'expected_sqlstate': '42501'}})
    return found



def add_authority(db, connection, owner, executor, command, org=None, app=None, account=None):
    statement = db.psycopg.sql.SQL(
        'INSERT INTO {}.operator_authorities '
        '(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) '
        'VALUES(%s,%s,%s,%s,%s,%s,%s,true,%s,%s)'
    ).format(db.psycopg.sql.Identifier(owner))
    connection.execute(statement, (uuid4(), owner + '_operator', command, 'organization' if org else 'platform',
                                   org, app, account, executor, executor))


def seed_owners(db, operators, accounts, org, lifecycle_org, principal):
    with db.owner_connection('identity') as connection:
        connection.execute(
            "INSERT INTO identity.actor(id,kind,display_name,actor_key,created_by,updated_by) "
            "VALUES(%s,'service','Synthetic packaged HTTP executor',%s,%s,%s)",
            (principal, 'packaged-http.' + db.target.nonce, principal, principal))
        connection.execute(
            'INSERT INTO identity.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by) '
            "VALUES('identity_operator',%s,true,%s,%s)", (principal, principal, principal))
        for position, scope in enumerate((org, lifecycle_org)):
            connection.execute(
                "INSERT INTO identity.org(id,name,slug,settings,created_by,updated_by) "
                "VALUES(%s,'Synthetic packaged HTTP organization',%s,'{}',%s,%s)",
                (scope, 'packaged-http-' + db.target.nonce + '-' + str(position), accounts['draft'], accounts['draft']))
        add_authority(db, connection, 'identity', principal, 'person.create')
        for account in accounts.values():
            require(connection.execute('SELECT EXISTS(SELECT FROM identity.users WHERE id=%s)', (account,)).fetchone()
                    == (True,), 'GoTrue signup did not create its real Identity profile')
            for command in ('account_actor.ensure', 'account.link_person'):
                add_authority(db, connection, 'identity', principal, command, account=account)
            add_authority(db, connection, 'identity', principal, 'membership.join', org, account=account)
        for command in ('membership.join', 'membership.retire'):
            add_authority(db, connection, 'identity', principal, command, lifecycle_org, account=accounts['reader'])

    bindings = {}
    operate = operators.execute
    for label, account in accounts.items():
        actor = str(uuid4())
        person = str(uuid4())
        operate('identity', 'account_actor.ensure',
                {'account_id': account, 'actor_id': actor, 'expected_absent': True,
                 'display_name': 'Synthetic packaged HTTP subject'})
        operate('identity', 'person.create', {'person_id': person, 'expected_absent': True})
        operate('identity', 'account.link_person',
                {'account_id': account, 'actor_id': actor, 'person_id': person, 'expected_absent': True})
        joined = operate('identity', 'membership.join',
                         {'account_id': account, 'expected_previous_membership_id': None}, org)
        bindings[label] = {'account_id': account, 'actor_id': actor, 'person_id': person,
                           'membership_id': joined.target.membership_id}
    reader = accounts['reader']
    joined = operate('identity', 'membership.join',
                     {'account_id': reader, 'expected_previous_membership_id': None}, lifecycle_org)
    lifecycle = {**bindings['reader'], 'membership_id': joined.target.membership_id}

    grants_by_subject = {'both': (READ, MANAGE), 'reader': (READ,), 'manager': (MANAGE,), 'draft': (READ, MANAGE)}
    with db.owner_connection('access') as connection:
        connection.execute(
            'INSERT INTO access.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by) '
            "VALUES('access_operator',%s,true,%s,%s)", (principal, principal, principal))
        for command in ('application.register', 'application.set_enabled', 'permission.register', 'entry_permission.register'):
            add_authority(db, connection, 'access', principal, command, app='leave')
        for scope in (org, lifecycle_org):
            add_authority(db, connection, 'access', principal, 'organization_application.configure', scope, 'leave')
        for label in grants_by_subject:
            add_authority(db, connection, 'access', principal, 'grant.assign', org, 'leave', accounts[label])
        add_authority(db, connection, 'access', principal, 'grant.revoke', org, 'leave', accounts['both'])
        add_authority(db, connection, 'access', principal, 'grant.assign', lifecycle_org, 'leave', reader)
        require(connection.execute("SELECT EXISTS(SELECT FROM access.applications WHERE app_id='leave')").fetchone()
                == (False,), 'fresh hosted fixture already has a Leave application')

    application = operate('access', 'application.register', {'app_id': 'leave', 'expected_absent': True})
    for permission in (READ, MANAGE):
        operate('access', 'permission.register', {'app_id': 'leave', 'permission': permission,
                                                 'scope_kind': 'organization', 'expected_absent': True})
    operate('access', 'entry_permission.register', {'app_id': 'leave', 'permission': READ, 'expected_absent': True})
    enabled = operate('access', 'application.set_enabled',
                      {'app_id': 'leave', 'enabled': True, 'expected_revision': application.revision})
    org_revisions = {scope: operate('access', 'organization_application.configure',
                                    {'app_id': 'leave', 'enabled': True, 'expected_absent': True}, scope).revision
                     for scope in (org, lifecycle_org)}
    grants = {}
    for label, permissions in grants_by_subject.items():
        binding = bindings[label]
        for permission in permissions:
            grants[label, permission] = operate('access', 'grant.assign', {
                'account_id': binding['account_id'], 'membership_id': binding['membership_id'],
                'permission': permission, 'expected_absent': True}, org)
    lifecycle_grant = operate('access', 'grant.assign', {
        'account_id': reader, 'membership_id': lifecycle['membership_id'],
        'permission': READ, 'expected_absent': True}, lifecycle_org)
    seed_evidence = {'principal': principal, 'organization': org, 'lifecycle_organization': lifecycle_org,
                     'lifecycle_binding': lifecycle, 'lifecycle_read_grant': lifecycle_grant.target.grant_id,
                     'subjects': bindings,
                     'grants': {label: {permission: grants[label, permission].target.grant_id
                                        for permission in permissions}
                                for label, permissions in grants_by_subject.items()}}
    return (bindings, lifecycle, grants, enabled.revision, org_revisions[org]), seed_evidence


def claim_session(token, account, issuer):
    parts = token.split('.')
    require(len(parts) == 3, 'GoTrue token shape differs')
    encoded = parts[1]
    claims = guard.closed_json(urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))
    require(claims['sub'] == account and claims['iss'] == issuer and claims['aud'] == 'authenticated',
            'GoTrue token account, issuer or audience differs')
    session = UUID(claims['session_id'])
    require(session.int != 0, 'GoTrue session identity is invalid')
    return str(session)


def headers(token=None, key=None):
    result = {}
    if token is not None:
        result['Authorization'] = 'Bearer ' + token
    if key is not None:
        result['X-Service-Key'] = key
    return result


def sign_in(routes, label):
    email = 'packaged-http-' + label + '-' + uuid4().hex + '@example.invalid'
    password = secrets.token_urlsafe(36)
    base = routes.origin('provider')
    client = routes.client
    signup = client.post(base + '/signup', json={'email': email, 'password': password})
    require(signup.status_code in (200, 201), 'GoTrue synthetic signup failed: ' + label)
    account = str(UUID(signup.json()['user']['id']))
    require(signup.json()['user']['email'] == email, 'GoTrue signup returned a different subject')

    def login():
        response = client.post(base + '/token?grant_type=password', json={'email': email, 'password': password})
        require(response.status_code == 200, 'GoTrue synthetic sign-in failed: ' + label)
        body = response.json()
        require(body['user']['id'] == account and body['user']['email'] == email,
                'GoTrue sign-in returned a different subject')
        token = body['access_token']
        session = claim_session(token, account, base + '/auth/v1')
        user = client.get(base + '/user', headers=headers(token))
        require(user.status_code == 200 and user.json()['id'] == account, 'GoTrue session subject differs')
        return token, session

    return account, login(), login() if label == 'draft' else None


def assert_sessions(db, account, original, survivor, expected):
    with db.connect(db.url('identity_current_session_runtime')) as connection:
        observed = connection.execute('SELECT identity.current_session(%s,%s),identity.current_session(%s,%s)',
                                      (account, original, account, survivor)).fetchone()
    require(observed == expected, 'restricted current-session observer differs')


PEOPLE_PROVISION = '''
import asyncio, json, sys
from hashlib import sha256
from pathlib import Path
from types import ModuleType

root = Path(sys.argv[1])
expected = json.loads(sys.argv[4])
if {path.name for path in root.iterdir()} != set(expected):
    raise SystemExit(3)
sources = {}
for name, digest in expected.items():
    path = root / name
    if path.resolve(strict=True) != path:
        raise SystemExit(3)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise SystemExit(3)
    sources[path] = raw

sys.path.insert(0, sys.argv[2])
sys.pycache_prefix = str(Path(sys.argv[3]).with_name('unused-bytecode'))
import psycopg
for path, raw in sources.items():
    module = ModuleType(path.stem)
    module.__file__ = str(path)
    sys.modules[path.stem] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True), module.__dict__)
from people_operator import execute
from access_client import AccessClient

with Path(sys.argv[3]).open() as stream:
    inputs = json.load(stream)

async def provision():
    client = AccessClient(inputs['origin'], inputs['key'])
    async with await psycopg.AsyncConnection.connect(inputs['database'], connect_timeout=3) as conn:
        if conn.info.user != 'people_operator' or conn.info.dbname != 'postgres':
            raise SystemExit(2)
        receipts = [await execute(conn, json.dumps(body).encode(), client) for body in inputs['commands']]
        for receipt in receipts:
            print(json.dumps(receipt, default=str))

asyncio.run(provision())
'''


def stage_people_sources(packet, bindings):
    require(set(bindings) == set(PEOPLE_MODULES), 'People operator source inventory changed')
    root = packet / 'people-operator-sources'
    root.mkdir(mode=0o700)
    guard.private_dir(root)
    for name in PEOPLE_MODULES:
        source = PEOPLE_OWNER / name
        with guard.regular(source) as handle:
            require(guard.file_binding(source, handle) == bindings[name], 'People operator source changed')
            handle.seek(0)
            raw = handle.read()
        require(guard.sha(raw) == bindings[name]['sha256'], 'People operator source changed during read')
        write_once(root / name, raw, raw=True)
    return root


def provision_people(db, routes, org, person, principal, setup_key, manifest):
    db.verify()
    require(routes.verify()['publications']['access'] == routes.origin('access'),
            'People operator reference destination changed')
    bindings = manifest['inputs']['People_operator_sources']
    packet = db.docker.packet
    sources = stage_people_sources(packet, bindings)
    employment, period = str(uuid4()), str(uuid4())
    with db.owner_connection('people') as connection:
        connection.execute("INSERT INTO people.operator_principal(login_name,executor_actor_id) VALUES('people_operator',%s)",
                           (principal,))
        for name in ('employment.create', 'employment.period_add'):
            connection.execute('INSERT INTO people.operator_authority(id,login_name,command,org_id,person_id) '
                               "VALUES(%s,'people_operator',%s,%s,%s)", (uuid4(), name, org, person))
    commands = [
        command_document('employment.create', {'employment_id': employment, 'person_id': person, 'expected_absent': True},
                         db.target.nonce, org),
        command_document('employment.period_add', {'employment_id': employment, 'period_id': period,
                                                   'start_date': '2020-01-01', 'end_date': None, 'expected_revision': '1'},
                         db.target.nonce, org),
    ]
    path = packet / 'people-commands-private.json'
    write_once(path, {'origin': routes.origin('access'), 'key': setup_key,
                      'database': db.url('people_operator'), 'commands': commands})
    result = subprocess.run(
        [str(guard.PYTHON), '-I', '-S', '-B', '-c', PEOPLE_PROVISION, str(sources), str(guard.SITE), str(path),
         json.dumps({name: bindings[name]['sha256'] for name in PEOPLE_MODULES})],
        capture_output=True, stdin=subprocess.DEVNULL, cwd=packet,
        env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'PSYCOPG_IMPL': 'binary', 'PGSSLMODE': 'disable'},
        timeout=guard.remaining(db.docker.deadline, 25),
    )
    require(result.returncode == 0 and len(result.stdout) <= guard.PROCESS_OUTPUT_LIMIT,
            'People owner setup command failed')
    receipts = [guard.closed_json(line) for line in result.stdout.splitlines()]
    require(len(receipts) == 2 and all(isinstance(receipt, dict) for receipt in receipts),
            'People owner setup command receipts were incomplete')
    return employment, period, receipts


def seed_profile(db, org, principal):
    profile = str(uuid4())
    with db.connect(db.admin) as connection:
        connection.execute("SELECT set_config('app.actor_id',%s,true)", (principal,))
        connection.execute("INSERT INTO leave.work_profile(id,org_id,display_name) VALUES(%s,%s,'Synthetic work profile')",
                           (profile, org))
        connection.execute(
            'INSERT INTO leave.work_profile_version(id,org_id,profile_id,effective_from,work_timezone) '
            "VALUES(%s,%s,%s,'2020-01-01T00:00:00Z','Africa/Johannesburg')",
            (uuid4(), org, profile))
        connection.execute('INSERT INTO leave.organization_settings(org_id,default_profile_id) VALUES(%s,%s)', (org, profile))
    return profile


def verify_route(response, status, label):
    require(response.status_code == status,
            label + ' returned status ' + str(response.status_code) + ', expected ' + str(status))
    require(response.headers.get('cache-control') == 'private, no-store',
            label + ' private cache policy changed')
    payload = response.json()
    require(type(payload) is dict, label + ' response is not an object')
    return payload


def prove_access(db, routes, oracle, operators, seeded, evidence, tokens, key):
    org, lifecycle_org, wrong_org = (evidence[name] for name in
                                    ('organization', 'lifecycle_organization', 'wrong_organization'))
    steps = access_steps(operators, oracle, org, lifecycle_org, wrong_org, seeded)
    accepted = guard.closed_json(guard.private_read(ACCEPTED))
    names = [step['name'] for step in steps]
    require(accepted['status'] == 'passed' and names == accepted['checks'] and len(names) == 24,
            'accepted Access step order changed')
    approved_roles = {role: db.url(role) for role in ('access_runtime', 'access_operator', 'identity_operator')}

    def sql_binding(url, database, role=None):
        return check_sql_url(url, database, db.target, approved_roles, role)

    fixture = {'service_keys': {'leave': key}, 'tokens': {label: tokens[label] for label in SUBJECTS[:-1]},
               'database': 'postgres', 'runtime_database_url': db.url('access_runtime'),
               'api_url': routes.origin('access'), 'steps': steps}
    for step in steps:
        if 'sql' in step:
            sql_binding(step['sql']['database_url'], fixture['database'])
        else:
            oracle.validate_http_case(step, fixture)
    oracle.validate_leave_own_coverage(steps, fixture, verify_database_url=sql_binding)
    journal = db.docker.packet / 'Access.journal.jsonl'
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(journal, flags, 0o600), 'w') as stream:
        checks = oracle.Qualification(fixture, stream, verify_database_url=sql_binding).run()
    require(checks == names, 'Access proof stopped short of the accepted schedule')
    result = {'checks': checks, 'access_runtime_id': routes.runtimes['access'].id,
              'access_url': routes.origin('access'), 'postgres_id': db.target.container,
              'journal_sha256': guard.sha(guard.private_read(journal)),
              'restricted_refusals': [step['name'] for step in steps
                                      if step.get('sql', {}).get('expected_sqlstate') == '42501']}
    write_once(db.docker.packet / 'Access-result.json', result)


def prove_people(routes, org, binding, employment, period, token, key):
    as_of = datetime.now(timezone.utc).date().isoformat()
    path = '/v1/organizations/' + org + '/employment/me'
    response = routes.client.get(routes.origin('people') + path, params={'as_of_date': as_of},
                                 headers=headers(token, key))
    observed = verify_route(response, 200, 'People effective employment')
    require({field: observed.get(field) for field in (
        'org_id', 'person_id', 'employment_id', 'status', 'employment_state', 'as_of_date', 'revision', 'period'
    )} == {
        'org_id': org, 'person_id': binding['person_id'], 'employment_id': employment,
        'status': 'effective', 'employment_state': 'current', 'as_of_date': as_of, 'revision': '2',
        'period': {'period_id': period, 'start_date': '2020-01-01', 'end_date': None},
    }, 'People effective employment did not bind the current draft subject')
    return observed


def verify_draft_snapshot(snapshot, *, org, actor, account, membership, person, employment, draft, operation,
                          revised, value, result):
    row, receipts = snapshot
    require(row is not None and row[:7] == (org, employment, 'active', revised, value, actor, actor),
            'durable Leave draft does not match acknowledged Save')
    require(len(receipts) == 1, 'Leave Save did not commit exactly one receipt')
    item = receipts[0]
    require(item[:8] == (org, actor, actor, draft, employment, operation, revised, result) and item[9] == 'save',
            'Leave Save receipt does not bind exact operation, draft and actor')
    observation = item[8]
    require({name: observation.get(name) for name in ('org_id', 'account_id', 'person_id', 'membership_id', 'employment_id')}
            == {'org_id': org, 'account_id': account, 'person_id': person,
                'membership_id': membership, 'employment_id': employment},
            'Save receipt evidence does not bind current Access and People context')
    require(not {'input', 'note'}.intersection(observation), 'Save receipt retains copied draft input')


def verify_revoked_denial(payload):
    require(payload == {'error_id': 'authentication_required', 'error': 'Request could not be completed',
                        'details': {}}, 'Leave revoked session did not return its canonical denial')


def prove_leave(db, routes, org, binding, employment, active, survivor, key):
    client = routes.client
    token, original_session = active
    current, retained_session = survivor
    account, actor = binding['account_id'], binding['actor_id']
    require(original_session != retained_session, 'the draft subject needs two distinct provider sessions')
    assert_sessions(db, account, original_session, retained_session, (True, True))
    session = verify_route(client.post(routes.origin('access') + '/v2/identity/current-session',
                                       headers=headers(token, key)), 200, 'Access current session')
    require(session['account_id'] == account and session['session_id'] == original_session,
            'Access current session does not bind the observed draft subject')

    base = routes.origin('leave') + '/v1/organizations/' + org
    observed_routes = []

    def request(method, path, label, *, status=200, body=None, user=token):
        response = client.request(method, base + path, json=body, headers=headers(user))
        payload = verify_route(response, status, label)
        observed_routes.append({'case': label, 'status': status, 'cache_control': 'private, no-store'})
        return payload

    context = request('GET', '/me/draft-context', 'Leave authorized draft context')
    require(context == {'status': 'ready', 'org_id': org, 'employment_id': employment,
                        'editability': {'status': 'editable'}, 'setup_notices': []},
            'Leave prepared context did not bind current employment')
    start_id = str(uuid4())
    start = request('POST', '/me/draft/start', 'Leave start', body={
        'operation_id': start_id, 'expected_scope_generation': '0',
    })
    draft = str(UUID(start['result']['draft_id']))
    require(start['operation_id'] == start_id and start['status'] == 'committed'
            and start['result'] == {'command': 'start', 'draft_id': draft, 'revision': '1',
                                    'scope_generation': '0', 'disposition': 'created'},
            'Leave draft start did not commit a new draft')
    path = '/drafts/' + draft
    baseline = request('GET', path, 'Leave initial read')
    require(baseline['revision'] == '1' and baseline['draft_id'] == draft, 'initial draft identity differs')
    value = deepcopy(baseline['input'])
    value['note'] = ' Synthetic draft e\u0301 😀\n '
    value['duration_mode'] = 'hours'
    value['hours']['date']['text'] = '31/02/2026'
    value['hours']['duration']['text'] = ' 1,5 '
    operation = str(uuid4())
    command = {'operation_id': operation, 'expected_revision': baseline['revision'], 'input': value}
    save = request('PUT', path + '/input', 'Leave Save', body=command)
    revised = str(int(baseline['revision']) + 1)
    require(save == {'operation_id': operation, 'status': 'committed',
                     'result': {'command': 'save', 'draft_id': draft, 'revision': revised,
                                'scope_generation': '0', 'disposition': 'saved'}}, 'Leave Save acknowledgement differs')
    before = db.draft_snapshot(draft)
    verify_draft_snapshot(before, org=org, actor=actor, account=account, membership=binding['membership_id'],
                          person=binding['person_id'], employment=employment, draft=draft, operation=operation,
                          revised=revised, value=value, result=save['result'])

    replay = request('PUT', path + '/input', 'Leave identical replay', body=command)
    require(db.draft_snapshot(draft) == before, 'identical Leave replay changed the acknowledged draft or receipt')
    lookup = request('GET', '/operations/' + operation, 'Leave operation outcome')
    saved = request('GET', path, 'Leave acknowledged reload')
    require(replay == lookup == save and
            saved == {**baseline, 'input': value, 'revision': revised, 'updated_at': saved['updated_at']},
            'Leave replay, operation outcome or exact input reload differs')
    # GoTrue v2.197.0 logout scope=others preserves the caller's current session.
    response = client.post(routes.origin('provider') + '/logout?scope=others', headers=headers(current))
    require(response.status_code == 204, 'GoTrue other-session sign-out did not complete')
    assert_sessions(db, account, original_session, retained_session, (False, True))
    denied = request('GET', path, 'Leave denied revoked session', status=401)
    verify_revoked_denial(denied)
    persisted = request('GET', path, 'Leave surviving session reload', user=current)
    require(persisted == saved and db.draft_snapshot(draft) == before,
            'revoked session or surviving reload changed the acknowledged draft')
    return {'routes': observed_routes, 'provider_logout_status': 204, 'draft_id': draft,
            'account_id': account, 'actor_id': actor, 'org_id': org, 'employment_id': employment,
            'operation_id': operation, 'revision': revised, 'authorized_session_id': original_session,
            'surviving_session_id': retained_session, 'save_receipt_count': len(before[1]),
            'save_result': save['result'], 'input_sha256': guard.sha(guard.canonical(value)),
            'acknowledged_input_preserved_after_revocation': True}


def stop_cleanly(resources):
    stop_order = ('people-relay', 'provider-relay', 'leave', 'people', 'access', 'gotrue', 'postgres')
    by_role = {resource.role: resource for resource in resources.items.values()}
    for role in stop_order:
        resource = by_role[role]
        resources.inspect(resource)
        resources.docker.call('container', 'stop', '--time', str(guard.BOUNDS['stop_seconds']), resource.id)
        state = resources.exit(resource)
        require(state['exit_code'] == 0, 'fixture service did not exit cleanly: ' + role)


def migrate_owners(resources, db, images):
    migrations = {}
    for owner, expected in guard.HEADS.items():
        before = db.ledger(owner)
        require(before == [], 'fresh packaged owner ledger already exists')
        migrations[owner] = guard.run_job(resources, db, images, owner, 'upgrade', before, 0)
        require(db.ledger(owner) == [expected], 'packaged migration ledger changed: ' + owner)
    db.end_upgrade_authority()
    return migrations


def execute(resources, manifest, state):
    docker = resources.docker
    packet = docker.packet
    state['phase'] = 'native preflight'
    preflight = docker.preflight(manifest)
    write_once(packet / 'preflight.json', preflight | {'runtime_defaults': inspect_images(docker)})
    no_cache = packet / 'unused-bytecode'
    require(not os.path.lexists(no_cache), 'unused bytecode path must remain absent')
    sys.pycache_prefix = str(no_cache)
    sys.path.insert(0, str(guard.SITE))
    import httpx
    import psycopg

    require(psycopg.pq.__impl__ == 'binary', 'pinned bundled PostgreSQL driver unavailable')
    state['phase'] = 'fresh PostgreSQL and GoTrue'
    guard.disk_guard()
    target, admin, managed = guard.allocate(resources, psycopg)
    db = FixtureDatabase(psycopg, docker, target, admin, managed)
    db.verify()
    state['phase'] = 'true hosted owner constructor'
    guard.disk_guard()
    reference = guard.construct_hosted(docker, target, admin, managed, manifest['inputs'])
    hosted = db.hosted_heads(reference)
    state['phase'] = 'packaged People and Leave migrations'
    db.setup_roles()
    db.verify_hosted_reference(managed, manifest['inputs']['frozen_imports'])
    migrations = migrate_owners(resources, db, manifest['inputs']['owner_images']['images'])
    heads = hosted | guard.HEADS
    require(all(db.ledger(owner) == [head] for owner, head in heads.items()), 'owner ledgers did not jointly reconcile')
    write_once(packet / 'owner-heads.json', {'heads': heads, 'migrations': migrations, 'hosted': reference})

    state['phase'] = 'restricted SQL logins and owner listeners'
    db.runtime_logins()
    org, lifecycle_org, wrong_org = (str(uuid4()) for _ in range(3))
    keys = {capability: secrets.token_urlsafe(36) for capability in
            ('access', 'session', 'preferences', 'people_access', 'people_setup', 'people_leave')}
    with ExitStack() as stack:
        client = stack.enter_context(httpx.Client(timeout=6, follow_redirects=False, trust_env=False))
        routes = RuntimeTargets(resources, target, client, httpx.TransportError)
        configured = runtime_environments(db, routes, keys, org)
        routes.start('access', configured['access'])
        routes.start_relay('provider', 'access', routes.postgres_address, 9999)
        routes.start('people', configured['people'])
        routes.start_relay('people', 'people', routes.peers['access'][0], 8000)
        routes.start('leave', configured['leave'])
        targets = routes.verify()
        write_once(packet / 'packaged-targets.json', targets)
        verify_packet(packet, manifest)
        db.verify()

        state['phase'] = 'fresh GoTrue subjects and explicit organization grants'
        subjects = {label: sign_in(routes, label) for label in SUBJECTS}
        accounts = {label: record[0] for label, record in subjects.items()}
        require(len(set(accounts.values())) == len(SUBJECTS), 'GoTrue fixture accounts are not distinct')
        sessions = {label: record[1][1] for label, record in subjects.items()}
        sessions['draft_survivor'] = subjects['draft'][2][1]
        require(len(set(sessions.values())) == len(sessions), 'GoTrue fixture sessions are not distinct')
        tokens = {label: record[1][0] for label, record in subjects.items()}
        oracle, modules, create_engine, engine_args = owner_modules(manifest)
        operators = Operators(db, modules, create_engine, engine_args, stack)
        principal = str(uuid4())
        seeded, evidence = seed_owners(db, operators, accounts, org, lifecycle_org, principal)
        evidence.update(sessions=sessions, wrong_organization=wrong_org)
        write_once(packet / 'synthetic-identities.json', evidence)

        state['phase'] = 'combined Access authorization transitions'
        require(routes.verify() == targets, 'packaged route identities changed before Access proof')
        prove_access(db, routes, oracle, operators, seeded, evidence, tokens, keys['access'])

        state['phase'] = 'scoped People setup and effective employment'
        binding = seeded[0]['draft']
        employment, period, receipts = provision_people(db, routes, org, binding['person_id'], principal,
                                                        keys['people_setup'], manifest)
        profile = seed_profile(db, org, principal)
        people = prove_people(routes, org, binding, employment, period, tokens['draft'], keys['people_leave'])
        write_once(packet / 'people-result.json', {'employment': people, 'profile_id': profile,
                                                  'People_operator_receipts': receipts})
        state['phase'] = 'Leave Save, identical replay and provider current-session denial'
        draft = prove_leave(db, routes, org, binding, employment, subjects['draft'][1],
                            subjects['draft'][2], keys['session'])
        write_once(packet / 'draft-result.json', draft)

        state['phase'] = 'terminal source, ledger and target reconciliation'
        require(routes.verify() == targets, 'packaged route identities changed during qualification')
        require(all(db.ledger(owner) == [head] for owner, head in heads.items()), 'owner ledgers changed during HTTP proof')
        verify_packet(packet, manifest)
    artifacts = {name: guard.sha(guard.private_read(packet / name, guard.HOSTED_RECEIPT_LIMIT))
                 for name in ARTIFACTS}
    free = guard.disk_guard()
    state['phase'] = 'clean owner shutdown'
    stop_cleanly(resources)
    return {'heads': heads, 'runtime_ids': {role: value['id'] for role, value in targets['runtimes'].items()},
            'artifact_sha256': artifacts, 'final_free_bytes': free}


class CustodyDocker(guard.Docker):
    disposal_guard = None

    def call(self, *args, **options):
        if self.disposal_guard is not None and args[:2] in (('container', 'rm'), ('network', 'rm')):
            self.disposal_guard()
            self.disposal_guard = None
        return super().call(*args, **options)


def finish(packet, resources, state, record_interrupt=None):
    if record_interrupt is not None:
        record_interrupt()
    proof = state.get('proof') if state['status'] == 'observed' else None
    if proof is not None:
        try:
            require(set(proof['artifact_sha256']) == set(ARTIFACTS), 'terminal observation inventory changed')
            verify_artifacts(packet, proof['artifact_sha256'])
        except BaseException:
            state['custody'] = resources.finish(None, state['packet_sha256'])
            raise
    if proof is not None and record_interrupt is not None:
        record_interrupt()
        if state['status'] == 'observed':
            def admit_disposal():
                record_interrupt()
                require(state['status'] == 'observed', 'execution interrupted before disposal')

            # The inherited allocator performs read-only custody checks after
            # this handoff. Keep recording until its first removal is admitted.
            resources.docker.disposal_guard = admit_disposal
        else:
            proof = None
    state['custody'] = resources.finish(proof, state['packet_sha256'])
    require(state['custody']['confirmed'], 'owned terminal custody remains unresolved')
    if proof is not None:
        guard.dispose_credentials(packet, state['nonce'])
        (packet / 'people-commands-private.json').unlink()
        state['custody']['credentials_removed'] = True
        state['status'] = 'passed'


def watchdog(deadline, signum):
    pidfd = os.pidfd_open(os.getpid())
    try:
        reader, writer = os.pipe()
        try:
            try:
                worker = os.fork()
                if worker == 0:
                    try:
                        os.close(reader)
                        signal.pidfd_send_signal(pidfd, 0)
                        os.write(writer, b'1')
                        os.close(writer)
                        time.sleep(max(0, deadline - time.monotonic()))
                        signal.pidfd_send_signal(pidfd, signum)
                    except BaseException:
                        os._exit(1)
                    os._exit(0)
            finally:
                os.close(writer)
            try:
                readable, _, _ = select.select([reader], [], [],
                                               guard.remaining(deadline, guard.BOUNDS['command_seconds']))
                require(readable and os.read(reader, 1) == b'1', 'workload watchdog could not signal launcher')
            except BaseException:
                stop_watchdog(worker)
                raise
        finally:
            os.close(reader)
        return worker
    finally:
        os.close(pidfd)


def stop_watchdog(worker):
    try:
        stopped, _ = os.waitpid(worker, os.WNOHANG)
        if stopped:
            return False
        try:
            os.kill(worker, signal.SIGKILL)
        except ProcessLookupError:
            pass
        _, status = os.waitpid(worker, 0)
        return os.waitstatus_to_exitcode(status) == -signal.SIGKILL
    except OSError:
        return False


def run_claimed(packet, manifest, approval, docker_fd):
    nonce, started = manifest['nonce'], time.monotonic()
    deadline = started + guard.BOUNDS['run_seconds']
    state = {'status': 'failed', 'phase': 'one-use claim', 'nonce': nonce, 'packet_sha256': approval['packet_sha256']}
    original_env, original_path, original_cache = dict(os.environ), sys.path[:], sys.pycache_prefix
    resources, watchdog_pid, claim_mask = None, None, None
    claimed, entering_cleanup, interrupted_by = False, False, None

    def interrupted(number, _frame):
        nonlocal interrupted_by
        if interrupted_by != DEADLINE_SIGNAL:
            interrupted_by = number
        if not entering_cleanup:
            if number == DEADLINE_SIGNAL:
                raise WorkloadExpired()
            raise guard.Refusal('packaged HTTP execution interrupted by signal ' + str(number))

    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT, DEADLINE_SIGNAL)}

    def record_interrupt():
        pending = signal.sigpending() & set(handlers)
        if interrupted_by == DEADLINE_SIGNAL or DEADLINE_SIGNAL in pending:
            state.update(status='failed', failure='fixture deadline exceeded', interrupted_by=DEADLINE_SIGNAL)
        elif interrupted_by is not None or pending:
            number = interrupted_by or min(pending)
            state.update(status='failed', failure='execution interrupted by signal ' + str(number), interrupted_by=number)

    try:
        try:
            claim_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set(handlers))
            try:
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                try:
                    claim_fd = os.open(packet / 'invocation.json', flags, 0o600)
                except FileExistsError as error:
                    raise guard.Refusal('packet nonce already consumed') from error
                claimed = True
                with os.fdopen(claim_fd, 'wb') as handle:
                    claim = approval | {'started_at': datetime.now(timezone.utc).isoformat(), 'launcher_pid': os.getpid()}
                    handle.write(guard.canonical(claim))
                    handle.flush()
                    os.fsync(handle.fileno())
                directory = os.open(packet, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
                watchdog_pid = watchdog(deadline, DEADLINE_SIGNAL)
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, claim_mask - {DEADLINE_SIGNAL})
            os.environ.clear()
            os.environ.update({'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8',
                               'PSYCOPG_IMPL': 'binary', 'PGSSLMODE': 'disable'})
            docker = CustodyDocker(packet, nonce, deadline, docker_fd)
            resources = guard.Resources(docker)
            state['proof'] = execute(resources, manifest, state)
            guard.remaining(deadline, 1)
            state['status'] = 'observed'
        finally:
            entering_cleanup = True
    except BaseException as error:
        state['status'] = 'failed'
        if isinstance(error, WorkloadExpired):
            state['failure'] = 'fixture deadline exceeded'
        else:
            state['failure'] = str(error) if isinstance(error, guard.Refusal) else type(error).__name__
        if claimed and not isinstance(error, (guard.Refusal, WorkloadExpired)):
            import traceback
            state['failure_frames'] = [
                {'file': Path(frame.filename).name, 'line': frame.lineno, 'function': frame.name}
                for frame in traceback.extract_tb(error.__traceback__)[-12:]]
    finally:
        try:
            if watchdog_pid is not None and not stop_watchdog(watchdog_pid):
                state.update(status='failed', failure='workload deadline watchdog failed')
            if resources is not None:
                try:
                    finish(packet, resources, state, record_interrupt)
                except Exception as error:
                    state.update(status='failed', custody_failure=str(error) if isinstance(error, guard.Refusal)
                                 else type(error).__name__)
            record_interrupt()
            if claimed:
                state['elapsed_seconds'] = round(time.monotonic() - started, 3)
                write_once(packet / 'result.json', state)
        finally:
            os.environ.clear()
            os.environ.update(original_env)
            sys.path[:], sys.pycache_prefix = original_path, original_cache
            if claim_mask is not None:
                signal.pthread_sigmask(signal.SIG_SETMASK, claim_mask)
            for sig, handler in handlers.items():
                signal.signal(sig, handler)
    require(state['status'] == 'passed', state.get('failure', 'owned resource custody requires reconciliation'))
    return state


def run(nonce, digest):
    packet, manifest = load_packet(nonce, digest)
    require(not os.path.lexists(packet / 'invocation.json'), 'packet nonce already consumed')
    approval = read_approval(packet, nonce, digest)
    verify_packet(packet, manifest)
    with guard.regular(guard.DOCKER) as executable:
        require(guard.file_binding(guard.DOCKER, executable) == manifest['inputs']['Docker'], 'Docker executable changed')
        return run_claimed(packet, manifest, approval, executable.fileno())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('prepare')
    for action in ('verify', 'run'):
        command = actions.add_parser(action)
        command.add_argument('--nonce', required=True)
        command.add_argument('--digest', required=True)
    options = parser.parse_args()
    try:
        os.umask(0o077)
        require(Path(sys.executable).resolve() == guard.PYTHON and sys.version_info[:3] == (3, 15, 0)
                and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and not sys.flags.optimize, 'use selected Access bundle Python 3.15.0 with -I -S -B')
        if options.action == 'prepare':
            nonce, digest = prepare()
            print(json.dumps({'nonce': nonce, 'packet_sha256': digest, 'manifest': str(packet_path(nonce) / 'manifest.json')}))
        elif options.action == 'verify':
            packet, manifest = load_packet(options.nonce, options.digest)
            verify_packet(packet, manifest)
            print(json.dumps({'status': 'verified', 'nonce': options.nonce, 'packet_sha256': options.digest,
                              'manifest': str(packet / 'manifest.json')}))
        else:
            run(options.nonce, options.digest)
            print(json.dumps({'status': 'passed', 'result': str(packet_path(options.nonce) / 'result.json')}))
    except WorkloadExpired:
        print('packaged HTTP packet stopped at its deadline', file=sys.stderr)
        return 1
    except guard.Refusal as error:
        print('packaged HTTP packet refused: ' + str(error), file=sys.stderr)
        return 1
    except Exception as error:
        print('packaged HTTP packet stopped: ' + type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
