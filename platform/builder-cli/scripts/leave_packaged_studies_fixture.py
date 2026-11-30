"""One-use local qualification for the exact default Access and Scribeswell images."""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
from ipaddress import IPv4Address, IPv4Network
import json
import os
from pathlib import Path
import re
import secrets
import signal
import subprocess
import sys
import time
from types import ModuleType
from urllib.parse import urlsplit
from uuid import UUID, uuid4

ENTRY = Path(__file__).resolve()
SOURCE_ENTRY = ENTRY.with_name('leave_hosted_studies_fixture.py')
SOURCE_ENTRY_SHA = 'ffab966aad96f13de39902ddc2b1f9cb951656f4f4e1c7b377e3832703a813ca'
raw = SOURCE_ENTRY.read_bytes()
if SOURCE_ENTRY.resolve(strict=True) != SOURCE_ENTRY or sha256(raw).hexdigest() != SOURCE_ENTRY_SHA:
    raise RuntimeError('reviewed source qualification entrypoint changed')
# Reuse the exact source implementation, including its pinned workstation guard.
source = ModuleType('_leave_packaged_studies_source_implementation')
source.__file__ = str(SOURCE_ENTRY)
sys.modules[source.__name__] = source
exec(compile(raw, str(SOURCE_ENTRY), 'exec', dont_inherit=True), source.__dict__)
del raw

guard = source.guard
Refusal, require = guard.Refusal, guard.require
canonical, closed_json, file_binding = guard.canonical, guard.closed_json, guard.file_binding
private_dir, private_read, write_once, sha = guard.private_dir, guard.private_read, guard.write_once, guard.sha
FRAME = source.FRAME
PACKETS = FRAME / 'packaged-studies-packets'
QUALIFIED = source.PACKETS / '19c70be730071c812156808d0844f795'
QUALIFICATION_SHA = 'dfdefaab00b9652605c322a254be65d5eb88f5044ffc98434f619cd487c644ca'
RETAINED_FILES = {
    'completion.json': 'e2f47c26bec769bafd301e4dd808dc1b85f8f2d520e5558129b2b32b30445e84',
    'independent-reconciliation.json': '9184a00c3900268169541274b519722071d7a17b3fc7d2e34f967a2c911f6481',
    'qualification.json': QUALIFICATION_SHA,
    'prepared-artifact.json': 'd97afd3541759e2e4e5ba4472b31a025a809ed8df1173adcbf647ca673d4cab1',
    'pre-disposal.json': 'ec914b7282fed0f60d8a0d2cd97d2353db563be6ab130cec1af9975c837d2696',
    'result.json': '4cb1a858615e3942520b7d97f0952e735d230f41c65f7eebed3425c5940cb2d1',
}
DRIVER_SHA = '7176d05c429305c04e115204b2370751a92617c721c41904df2e71fbfaf32b0d'
CUSTODY = FRAME / 'retained-scribeswell-custody.json'
CUSTODY_SHA = '8125b99ecd4307c7a9b1fe3d05186de9b4f205bbd2d31b6192b0eb1c116cf31c'
SCRIBE_IMAGE = 'sha256:618ba7e655ff2202161de3ac7bccf9557eeb98ac04ab63c132631f40422e9cb3'
SCRIBE_USER = '10001:10001'
SCRIBE_COMMAND = ('uvicorn', 'main:app', '--app-dir', 'apps/scribeswell/backend', '--host',
                  '0.0.0.0', '--port', '8000', '--no-access-log', '--log-level', 'critical',
                  '--timeout-graceful-shutdown', '20')
ACCESS_IMAGE = 'sha256:bfb3fc32a5c4a46f35d9de056455b51de2851f93572f420ddedf64a5b80e0146'
ACCESS_USER = '65532:65532'
ACCESS_COMMAND = ('/opt/python/bin/python3.15', '-m', 'uvicorn', 'main:app', '--host',
                  '0.0.0.0', '--port', '8000', '--no-access-log', '--log-level', 'critical',
                  '--timeout-graceful-shutdown', '20')
ACCESS_HEALTH = ('CMD', '/opt/python/bin/python3.15', '-c',
                 "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=1)")
SCRIBE_HEALTH = ('CMD-SHELL', 'python -c "import urllib.request; '
                 'urllib.request.urlopen(\'http://127.0.0.1:8000/health\', timeout=3)"')
PUBLIC_SEED = 'apps/scribeswell/supabase/migrations/20260614000000_scribeswell_create_schema.sql'
PUBLIC_ROLE = 'scribeswell_runtime'
PRIVATE_ROLE = 'scribeswell_studies_runtime'
TLS_ROLES = (PUBLIC_ROLE, PRIVATE_ROLE)
PUBLIC_BOOK = "INSERT INTO scribeswell.book VALUES(1,'Gen','Genesis','בראשית','old','torah',1)"
OPENSSL = Path('/usr/bin/openssl')
OPENSSL_SHA = 'b4f547c0f16272d1cc7f870330a6f2c243710c335e7a99c734ff7a0c6fdb2503'
HBA = '/etc/postgresql/pg_hba.conf'
CERT_DIR = '/etc/postgresql/leave-studies-tls'
POSTGRES_TLS_INSTALL = '''
directory=$1
hba=$2
test -f "$hba"
test ! -L "$hba"
chown postgres:postgres "$directory" "$directory/server.key" "$directory/server.crt"
chmod 600 "$directory/server.key"
chmod 644 "$directory/server.crt"
{
    printf '%s\n' 'hostnossl postgres scribeswell_runtime,scribeswell_studies_runtime all reject'
    cat "$hba"
} > "$hba.leave-studies"
cat "$hba.leave-studies" > "$hba"
rm "$hba.leave-studies"
'''
SCOPE = 'leave-e1-local-packaged-hosted-studies-only'
NETWORK_SUBNET = '10.250.241.64/28'
PROVIDER_PORT = 18081
PROVIDER_RELAY = '''
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
import signal

def stop(_signum, _frame):
    raise SystemExit(0)

class ProviderRelay(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path != '/auth/v1/user':
            self.send_error(404)
            return
        upstream = HTTPConnection('127.0.0.1', 9999, timeout=1)
        try:
            headers = {name: self.headers[name] for name in ('Authorization', 'apikey') if name in self.headers}
            headers['Accept-Encoding'] = 'identity'
            upstream.request('GET', '/user', headers=headers)
            response = upstream.getresponse()
            body = response.read(65537)
            if len(body) > 65536 or 300 <= response.status < 400:
                raise ValueError()
            status = response.status
        except (OSError, ValueError, HTTPException):
            self.send_error(502)
            return
        finally:
            upstream.close()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

signal.signal(signal.SIGTERM, stop)
with HTTPServer(('127.0.0.1', 18081), ProviderRelay) as server:
    server.serve_forever()
'''
PTS_PERMISSION = 'pts.poetry.read'
DEADLINE_SIGNAL = signal.SIGUSR1


class WorkloadExpired(BaseException):
    """Let the absolute deadline escape owner handlers that catch Exception."""


def retained_binding():
    private_dir(QUALIFIED)
    files = {}
    for name, expected in RETAINED_FILES.items():
        path = QUALIFIED / name
        raw = private_read(path, maximum=guard.HOSTED_RECEIPT_LIMIT)
        require(sha(raw) == expected, 'retained source qualification evidence changed: ' + name)
        files[name] = closed_json(raw)
    qualification, completion = files['qualification.json'], files['completion.json']
    independent, result = files['independent-reconciliation.json'], files['result.json']
    expected_links = {
        'qualification_sha256': QUALIFICATION_SHA, 'artifact_sha256': RETAINED_FILES['prepared-artifact.json'],
        'schema_version': 5, 'profile': 'hosted-e1-v1', 'nonce': QUALIFIED.name,
    }
    require(all(completion.get(key) == independent.get(key) == value for key, value in expected_links.items())
            and completion.get('status') == 'passed' and independent.get('status') == 'independently-verified'
            and result.get('status') == 'ready-for-completion'
            and result['packet_sha256'] == completion['packet_sha256'] == independent['packet_sha256']
            and result['custody']['confirmed'] is True and result['custody']['credentials_removed'] is True
            and independent.get('credentials_removed') is True
            and independent.get('stage_files') == len(source.STAGE_FILES)
            and independent.get('source_paths') == source.SOURCE_COUNT
            and completion['terminal_result_sha256'] == RETAINED_FILES['result.json']
            and completion['pre_disposal_sha256'] == RETAINED_FILES['pre-disposal.json']
            and completion['source_map_sha256'] == source.SOURCE_DIGEST
            and completion['driver_sha256'] == DRIVER_SHA == qualification['driver_sha256']
            and completion['proof_sha256'] == qualification['proof_sha256']
            and qualification['sources'] == source.source_record(),
            'source qualification custody did not reconcile')
    source.verify_evidence_files(QUALIFIED, QUALIFICATION_SHA, expected_links['artifact_sha256'],
                                 completion['proof_sha256'])
    evidence = {name: file_binding(QUALIFIED / name)
                for name in (*RETAINED_FILES, *source.STAGE_FILES)}
    require({name: entry['sha256'] for name, entry in evidence.items()}
            == RETAINED_FILES | qualification['proof_sha256'],
            'retained evidence changed while binding')
    return qualification, evidence


def packet_path(nonce):
    require(isinstance(nonce, str) and re.fullmatch(guard.NONCE, nonce), 'invalid packet nonce')
    private_dir(FRAME)
    return PACKETS / nonce


def packet_manifest(nonce, packet):
    require(packet == packet_path(nonce), 'packet receipt path changed')
    guard.NETWORK_SUBNET = NETWORK_SUBNET
    workstation = guard.packet_manifest(nonce, packet)
    owner_images = workstation['inputs']['owner_images']
    custody_raw = private_read(CUSTODY)
    custody = file_binding(CUSTODY)
    openssl = file_binding(OPENSSL)
    driver = file_binding(source.DRIVER)
    require(sha(custody_raw) == custody['sha256'] == CUSTODY_SHA and openssl['sha256'] == OPENSSL_SHA
            and driver['sha256'] == DRIVER_SHA and file_binding(SOURCE_ENTRY)['sha256'] == SOURCE_ENTRY_SHA,
            'reviewed custody or executable changed')
    published = closed_json(custody_raw)
    access = owner_images['images']['access-runtime']
    require((access['image_id'], access['user']) == (ACCESS_IMAGE, ACCESS_USER)
            and (published['config_id'], published['configured_user']) == (SCRIBE_IMAGE, SCRIBE_USER),
            'exact retained owner image binding changed')
    _, evidence = retained_binding()
    inputs = workstation['inputs'] | {
        'entrypoint': file_binding(ENTRY), 'workstation_guard': file_binding(source.MIGRATION),
        'source_entrypoint': file_binding(SOURCE_ENTRY), 'source_driver': driver,
        'candidate': source.candidate_binding(), 'retained_source': evidence,
        'retained_scribeswell': custody, 'openssl': openssl,
    }
    return {
        'schema_version': 1, 'scope': SCOPE, 'nonce': nonce, 'inputs': inputs,
        'target': workstation['target'] | {
            'access': {'image': ACCESS_IMAGE, 'user': ACCESS_USER, 'cmd': ACCESS_COMMAND,
                       'health': ACCESS_HEALTH},
            'scribeswell': {'image': SCRIBE_IMAGE, 'user': SCRIBE_USER, 'cmd': SCRIBE_COMMAND,
                            'health': SCRIBE_HEALTH,
                            'published': published['published_image']},
            'runtime_publish': ['127.0.0.1::8000 for Scribeswell'],
            'access_namespace': 'container:<observed PostgreSQL ID>',
            'provider_relay': {'loopback_port': PROVIDER_PORT, 'source_sha256': sha(PROVIDER_RELAY.encode())},
            'postgres_tls': {'wire_policy': 'require', 'plaintext_rejected_for': TLS_ROLES,
                             'hba': HBA, 'certificate_dir': CERT_DIR,
                             'install_program_sha256': sha(POSTGRES_TLS_INSTALL.encode())},
        },
        'bounds': workstation['bounds'], 'disks': workstation['disks'],
        'constructor_receipt_max_bytes': workstation['constructor_receipt_max_bytes'],
        'container_logging': workstation['container_logging'],
        'workload': {'profile': 'hosted-e1-v1', 'fresh_provider_accounts': 2, 'selected_accounts': 1,
                     'identity_head': 'identity_0031_e1_hosted', 'access_head': 'access_0020_hosted',
                     'studies_head': 'scribeswell_studies_0009', 'pts_capability': PTS_PERMISSION,
                     'public_books': 1, 'private_note_saves': 1,
                     'steps': ['owner preparation', 'bounded default pair', 'Save and reload',
                               'current denials', 'Access outage', 'forward recovery']},
        'cleanup': 'Stop and inspect exact owned resources. Record successful terminal states before '
                   'verified removal. Preserve failed fixture evidence and private credentials.',
        'authorization': {'file': 'approval.json', 'claim': 'invocation.json',
                          'fields': ['scope', 'packet_sha256', 'nonce', 'authority'],
                          'authority': source.STANDING_AUTHORITY},
        'run_command': [str(guard.PYTHON), '-I', '-S', '-B', str(ENTRY), 'run',
                        '--nonce', nonce, '--digest', '<verified manifest SHA-256>'],
        'receipt_root': str(packet),
    }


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
    require(isinstance(digest, str) and re.fullmatch(guard.DIGEST, digest), 'invalid packet digest')
    packet = packet_path(nonce)
    private_dir(PACKETS)
    private_dir(packet)
    raw = private_read(packet / 'manifest.json')
    require(secrets.compare_digest(sha(raw), digest), 'packet digest mismatch')
    manifest = closed_json(raw)
    require(type(manifest) is dict and manifest.get('scope') == SCOPE and manifest.get('nonce') == nonce,
            'packet identity mismatch')
    return packet, manifest


def verify_packet(packet, manifest):
    require(canonical(packet_manifest(manifest['nonce'], packet)) == canonical(manifest),
            'bound packet inputs or executable plan changed')


def verify_artifact(artifact, qualification, account, actor):
    for value in (account, actor):
        require(str(UUID(value)) == value and UUID(value).int != 0, 'invalid fresh artifact subject')
    expected = {key: value for key, value in qualification.items() if key not in ('sources', 'cases')}
    expected.update(account_id=account, service_actor_id=actor,
                    qualified_account_id=qualification['account_id'],
                    qualified_service_actor_id=qualification['service_actor_id'],
                    qualification_sha256=QUALIFICATION_SHA, sources_sha256=source.SOURCE_DIGEST)
    require(account != qualification['account_id'] and actor != qualification['service_actor_id']
            and canonical(artifact) == canonical(expected), 'fresh artifact target or retained proof differs')


def configure_tls(docker, target, admin, psycopg, openssl_binding):
    guard.verify_target(target, docker.inspect(target.container))
    tls = docker.packet / 'tls'
    tls.mkdir(mode=0o700)
    with guard.regular(OPENSSL) as executable:
        require(file_binding(OPENSSL, executable) == openssl_binding, 'OpenSSL executable changed')
        process = subprocess.run(
            [str(OPENSSL), 'req', '-x509', '-newkey', 'rsa:2048', '-noenc', '-days', '1',
             '-subj', '/CN=leave-studies-' + target.nonce,
             '-keyout', str(tls / 'server.key'), '-out', str(tls / 'server.crt')],
            executable=f'/proc/self/fd/{executable.fileno()}', pass_fds=(executable.fileno(),),
            stdin=subprocess.DEVNULL, capture_output=True, cwd=tls,
            env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8'},
            timeout=guard.remaining(docker.deadline, guard.BOUNDS['command_seconds']))
    require(process.returncode == 0, 'fixture TLS certificate generation failed')
    private_read(tls / 'server.key', maximum=8192)
    private_read(tls / 'server.crt', maximum=8192)
    with psycopg.connect(admin, connect_timeout=2, autocommit=True,
                         options='-c statement_timeout=5000') as conn:
        require(conn.execute('SHOW hba_file').fetchone() == (HBA,), 'PostgreSQL HBA path changed')
        docker.call('container', 'cp', str(tls), target.container + ':' + CERT_DIR)
        docker.call('container', 'exec', '--user', '0:0', target.container, '/bin/sh', '-ec',
                    POSTGRES_TLS_INSTALL, 'install-fixture-tls', CERT_DIR, HBA)
        conn.execute("ALTER SYSTEM SET ssl_cert_file = '" + CERT_DIR + "/server.crt'")
        conn.execute("ALTER SYSTEM SET ssl_key_file = '" + CERT_DIR + "/server.key'")
        conn.execute('ALTER SYSTEM SET ssl = on')
        require(conn.execute('SELECT pg_reload_conf()').fetchone() == (True,), 'PostgreSQL TLS reload refused')

        def server_tls_ready(_budget):
            with psycopg.connect(admin, sslmode='require', connect_timeout=2,
                                 options='-c statement_timeout=1000') as probe:
                return probe.execute('SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()').fetchone() == (True,)

        guard.wait_ready(server_tls_ready, docker.deadline, psycopg.Error, 'PostgreSQL TLS did not become ready')
        rule = conn.execute('SELECT type,database,user_name,address,auth_method,error '
                            'FROM pg_hba_file_rules ORDER BY rule_number NULLS LAST LIMIT 1').fetchone()
        require(rule == ('hostnossl', ['postgres'], list(TLS_ROLES), 'all', 'reject', None),
                'plaintext refusal rule did not bind both runtime logins')
        require(conn.execute("SELECT count(*) FROM pg_hba_file_rules WHERE error IS NOT NULL").fetchone() == (0,),
                'fixture HBA contains an invalid rule')
    return file_binding(tls / 'server.crt')['sha256']


def verify_plaintext_refusal(role, message):
    require(role in TLS_ROLES and re.search(
        r'pg_hba\.conf rejects connection for host "[^"\r\n]+", user "'
        + re.escape(role) + r'", database "postgres", no encryption(?:\r?$)', message, re.MULTILINE),
        'plaintext probe did not receive its role-specific PostgreSQL refusal')


def observe_tls_admission(db, psycopg, certificate_sha):
    observed = {}
    for role in TLS_ROLES:
        pg_url = db.urls[role].set(drivername='postgresql').render_as_string(hide_password=False)
        try:
            with psycopg.connect(pg_url, sslmode='disable', connect_timeout=2):
                raise Refusal('plaintext PostgreSQL login unexpectedly succeeded')
        except psycopg.OperationalError as error:
            verify_plaintext_refusal(role, str(error))
        with psycopg.connect(pg_url, sslmode='require', connect_timeout=2,
                             options='-c statement_timeout=2000') as conn:
            row = conn.execute('SELECT session_user,current_user,s.ssl,s.version,pg_backend_pid() '
                               'FROM pg_stat_ssl s WHERE s.pid=pg_backend_pid()').fetchone()
        require(row is not None and row[:3] == (role, role, True) and row[3] in ('TLSv1.2', 'TLSv1.3'),
                'restricted login did not negotiate PostgreSQL TLS')
        observed[role] = {'role': role, 'protocol': row[3], 'backend_pid': row[4],
                          'plaintext_rejected': True}
    result = {'certificate_sha256': certificate_sha, 'login_admission': observed}
    write_once(db.packet / 'tls-admission.json', result)
    return result


def prepare_public_and_pts(db, driver, selected, principal):
    with db.engine('postgres').begin() as connection:
        connection.exec_driver_sql('CREATE ROLE scribeswell_runtime LOGIN NOINHERIT')
        schema = source.SOURCE / PUBLIC_SEED
        with guard.regular(schema) as file:
            sql = file.read()
        require(sha(sql) == source.source_record()[PUBLIC_SEED], 'public corpus schema source changed')
        connection.exec_driver_sql(sql.decode(), execution_options={'no_parameters': True})
        connection.exec_driver_sql(PUBLIC_BOOK)
        connection.exec_driver_sql(
            'GRANT USAGE ON SCHEMA scribeswell TO scribeswell_runtime; '
            'GRANT SELECT ON ALL TABLES IN SCHEMA scribeswell TO scribeswell_runtime; '
            'CREATE POLICY studies_c_previous_reader ON scribeswell.book '
            'FOR SELECT TO scribeswell_runtime USING(true)')
    db.configure_passwords((PUBLIC_ROLE, 'access_runtime', 'identity_current_session_runtime'))
    with db.engine('access_migrator').begin() as connection:
        for command in ('application.register', 'application.set_enabled',
                        'permission.register', 'account_grant.assign'):
            connection.execute(db.deps.text(
                'INSERT INTO access.operator_authorities'
                '(id,database_login,command,scope_kind,application_id,target_account_id,enabled,created_by,updated_by) '
                "VALUES(:id,'access_operator',:command,'platform','pts',:account,true,:actor,:actor)"),
                {'id': uuid4(), 'command': command, 'actor': UUID(principal),
                 'account': UUID(selected.account) if command == 'account_grant.assign' else None})
    engine, execute = db.engine('access_operator'), db.deps.access_operator.execute
    driver.operator_command(engine, execute, 'application.register',
                            {'app_id': 'pts', 'expected_absent': True}, 'created')
    driver.operator_command(engine, execute, 'permission.register',
                            {'app_id': 'pts', 'permission': PTS_PERMISSION, 'scope_kind': 'account',
                             'expected_absent': True}, 'created')
    with db.engine('access_migrator').connect() as connection:
        revision = connection.exec_driver_sql("SELECT revision FROM access.applications WHERE app_id='pts'").scalar_one()
    driver.operator_command(engine, execute, 'application.set_enabled',
                            {'app_id': 'pts', 'enabled': True, 'expected_revision': str(revision)}, 'changed')
    driver.operator_command(engine, execute, 'account_grant.assign',
                            {'account_id': selected.account, 'permission': PTS_PERMISSION,
                             'expected_absent': True}, 'created')


def prepare_artifact(db, driver, qualification, selected, principal):
    observed = []
    readiness = db.deps.readiness

    def read_only(connection, _cursor, statement, *_):
        if statement.strip().upper() == 'SET TRANSACTION READ ONLY':
            with connection.connection.driver_connection.cursor() as probe:
                probe.execute("SELECT session_user,current_user,current_setting('transaction_read_only'),pg_backend_pid()")
                observed.append(probe.fetchone())

    tables = driver.OWNER_TABLES + driver.STORAGE_TABLES + ('access.account_grants',)
    before = db.snapshot(tables)
    db.deps.event.listen(db.deps.Engine, 'after_cursor_execute', read_only)
    try:
        artifact = readiness.prepare(db.raw('identity_migrator'), db.raw('access_migrator'),
                                     QUALIFIED / 'qualification.json', qualification['release_id'],
                                     profile=readiness.HOSTED_PROFILE, account_id=selected.account)
    finally:
        db.deps.event.remove(db.deps.Engine, 'after_cursor_execute', read_only)
    require([row[:3] for row in observed] == [(role, role, 'on') for role in driver.OWNER_ROLES.values()]
            and len({row[3] for row in observed}) == 2, 'real preparer did not use independent read-only owner transactions')
    require(db.snapshot(tables) == before, 'real read-only preparer changed fixture state')
    verify_artifact(artifact, qualification, selected.account, principal)
    # The Docker environment value is a single line. Preserve the identical
    # bytes in the retained artifact, including the exact qualification links.
    artifact_raw = json.dumps(artifact, sort_keys=True, separators=(',', ':')).encode()
    require(readiness.validate_artifact(artifact_raw.decode()) == artifact, 'owner artifact validation changed')
    write_once(db.packet / 'prepared-artifact.json', artifact_raw, raw=True)
    receipt = {'artifact_sha256': sha(artifact_raw), 'qualification_sha256': QUALIFICATION_SHA,
               'qualified_proof_sha256': artifact['proof_sha256'],
               'owner_sessions': [{'role': row[0], 'backend_pid': row[3], 'read_only': True} for row in observed],
               'target_is_fresh': True, 'owner_rows_unchanged': True}
    write_once(db.packet / 'owner-preparation.json', receipt)
    return artifact_raw, receipt


def inspect_default_images(docker, manifest):
    expression = ('{"id":{{json .Id}},"user":{{json .Config.User}},'
                  '"entrypoint":{{json (index .Config "Entrypoint")}},"cmd":{{json .Config.Cmd}},'
                  '"volumes":{{json (index .Config "Volumes")}},"repo_digests":{{json .RepoDigests}},'
                  '"health":{{json .Config.Healthcheck.Test}}}')
    images = {}
    for owner in ('access', 'scribeswell'):
        expected = manifest['target'][owner]
        docker.image(expected['image'])
        found = closed_json(docker.call('image', 'inspect', '--format', expression, expected['image']).stdout)
        require(found['id'] == expected['image'] and found['user'] == expected['user']
                and not found['entrypoint'] and found['cmd'] == list(expected['cmd'])
                and not found['volumes'] and found['health'] == list(expected['health']),
                'exact packaged image defaults changed: ' + owner)
        if owner == 'scribeswell':
            require(expected['published'] in found['repo_digests'], 'retained image publication digest changed')
        images[owner] = found
    return images


def bridge_address(state, target):
    networks = state['networks']
    require(type(networks) is dict and set(networks) == {target.network_name}
            and networks[target.network_name]['NetworkID'] == target.network,
            'packaged peer bridge differs from fresh fixture')
    address = networks[target.network_name]['IPAddress']
    require(IPv4Address(address) in IPv4Network(NETWORK_SUBNET), 'fixture bridge address escaped subnet')
    return address


def checked_runtime(state, target, role, image, user, command):
    require(state['id'] and state['image'] == image
            and state['running'] is True and state['user'] == user and not state['mounts']
            and (state['path'], *state['args']) == command
            and all((state['labels'] or {}).get(key) == value
                    for key, value in guard.labels(target.nonce, role).items()),
            'running packaged identity or default command changed: ' + role)
    if role.startswith('access'):
        guard.expect_namespace(state, target, running=True)
        return None
    require(state['network'] == target.network_name, 'packaged Scribeswell namespace changed')
    address = bridge_address(state, target)
    binding = state['ports']
    require(type(binding) is dict and set(binding) == {'8000/tcp'}
            and type(binding['8000/tcp']) is list and len(binding['8000/tcp']) == 1,
            'packaged Scribeswell publication changed')
    published = binding['8000/tcp'][0]
    require(set(published) == {'HostIp', 'HostPort'} and published['HostIp'] == '127.0.0.1'
            and re.fullmatch('[0-9]{1,5}', published['HostPort'])
            and 1024 <= int(published['HostPort']) <= 65535
            and int(published['HostPort']) not in (target.postgres_port, target.auth_port),
            'packaged Scribeswell port is not exclusively loopback')
    return address, int(published['HostPort'])


def packaged_tls_sessions(raw, address, roles=TLS_ROLES):
    require(roles and set(roles) <= set(TLS_ROLES), 'unexpected packaged TLS witness role')
    received = re.compile(rb'le1-pg \[([1-9][0-9]*)\] LOG:\s+connection received: host=(\S+) port=\d+')
    authorized = re.compile(
        rb'le1-pg \[([1-9][0-9]*)\] LOG:\s+connection authorized: user=([a-z_]+) database=postgres'
        rb'(?: application_name=[a-zA-Z0-9_-]+)? SSL enabled \(protocol=(TLSv1\.[23]), [^\r\n]+\)')
    endpoints, observations = {}, {}
    for line in raw.splitlines():
        match = received.fullmatch(line)
        if match:
            endpoints[match[1]] = match[2].decode()
        match = authorized.fullmatch(line)
        if match:
            pid, role, protocol = match.groups()
            role = role.decode()
            if role in roles and endpoints.get(pid) == address:
                observations[role] = {'backend_pid': int(pid), 'client_address': address,
                                      'protocol': protocol.decode(), 'role': role}
    require(set(observations) == set(roles), 'packaged Scribeswell TLS login was not observed: ' + ', '.join(roles))
    return observations


def read_packaged_tls(docker, target, address, role, *, since=None):
    options = ('--since', since) if since is not None else ()
    result = docker.call('container', 'logs', '--tail', '120', *options, target.container)
    return packaged_tls_sessions(result.stdout + result.stderr, address, (role,))


class RuntimePair:
    def __init__(self, resources, db, target, images):
        self.resources, self.db, self.target, self.images = resources, db, target, images
        self.docker = resources.docker
        self.client = db.stack.enter_context(db.deps.httpx.Client(timeout=6, trust_env=False))
        source.verify_fixture(self.docker, target)
        resources.verify_network()
        postgres = self.docker.inspect(target.container)
        guard.verify_target(target, postgres)
        self.address = bridge_address(postgres, target)
        self.access_base = 'http://' + self.address + ':8000'
        self.namespace = 'container:' + target.container
        self.pts_key, self.studies_key = secrets.token_urlsafe(36), secrets.token_urlsafe(36)

    def relay(self):
        relay = self.resources.container('provider-relay', ACCESS_IMAGE, self.namespace,
                                         '--entrypoint', ACCESS_COMMAND[0],
                                         command=('-I', '-S', '-B', '-c', PROVIDER_RELAY))
        self.resources.start(relay)
        state = self.resources.inspect(relay)
        guard.expect_namespace(state, self.target, running=True)
        require(state['user'] == ACCESS_USER and not state['mounts']
                and (state['path'], *state['args']) == (ACCESS_COMMAND[0], '-I', '-S', '-B', '-c', PROVIDER_RELAY),
                'provider relay executable or namespace changed')
        probe = ('import urllib.request, urllib.error; '
                 'request=urllib.request.build_opener(urllib.request.ProxyHandler({})); '
                 'url="http://127.0.0.1:18081/auth/v1/user"; '
                 '\ntry: request.open(url, timeout=1)\n'
                 'except urllib.error.HTTPError as error: raise SystemExit(0 if error.code == 401 else 1)\n'
                 'raise SystemExit(1)')
        guard.wait_ready(
            lambda _: self.docker.call('container', 'exec', relay.id, ACCESS_COMMAND[0],
                                       '-I', '-S', '-B', '-c', probe, seconds=3, check=False).returncode == 0,
            self.docker.deadline, OSError, 'direct local GoTrue relay was not ready')
        write_once(self.docker.packet / 'running-provider-relay.json', state)
        return relay

    def sql_url(self, role, *, packaged=False, access_namespace=True):
        url = self.db.urls[role]
        require(url.username == role and url.host == '127.0.0.1' and url.port == self.target.postgres_port
                and url.database == 'postgres' and url.password and not url.query,
                'fixture runtime PostgreSQL URL does not bind its restricted login')
        host = '127.0.0.1' if access_namespace else self.address
        return url.set(drivername='postgresql+psycopg' if packaged else 'postgresql', host=host,
                       port=5432).update_query_dict({'sslmode': 'require'}).render_as_string(hide_password=False)

    def start(self, owner, role, environment, *, args=()):
        self.resources.verify_network()
        source.verify_fixture(self.docker, self.target)
        postgres = self.docker.inspect(self.target.container)
        guard.verify_target(self.target, postgres)
        require(bridge_address(postgres, self.target) == self.address, 'PostgreSQL bridge IP changed')
        image = self.images[owner]
        file = guard.env_file(self.docker.packet, role, environment)
        network = self.namespace if owner == 'access' else self.target.network_name
        resource = self.resources.container(role, image['id'], network, '--env-file', str(file), *args)
        self.resources.start(resource)
        state = self.resources.inspect(resource)
        peer = checked_runtime(state, self.target, role, image['id'], image['user'], tuple(image['cmd']))
        hosts = closed_json(self.docker.call('container', 'inspect', '--format',
                                            '{{json (index .HostConfig "ExtraHosts")}}', resource.id).stdout)
        expected_hosts = ['access:' + self.address] if role == 'scribeswell-private' else []
        require((hosts or []) == expected_hosts, 'packaged dependency host binding changed')
        base = self.access_base if peer is None else 'http://127.0.0.1:' + str(peer[1])

        def ready(budget):
            state = self.resources.inspect(resource)
            require(checked_runtime(state, self.target, role, image['id'], image['user'],
                                    tuple(image['cmd'])) == peer, 'packaged endpoint changed during startup')
            response = self.client.get(base + '/health', timeout=min(budget, 1))
            return response.status_code == 200

        guard.wait_ready(ready, self.docker.deadline, self.db.deps.httpx.TransportError,
                         'default packaged endpoint did not become ready: ' + role)
        health = closed_json(self.docker.call('container', 'inspect', '--format',
                                             '{{json .Config.Healthcheck.Test}}', resource.id).stdout)
        require(health == image['health'], 'packaged default health command changed')
        write_once(self.docker.packet / ('running-' + role + '.json'), state)
        return resource, base, peer

    def access(self, role, artifact_raw=None, account=None):
        environment = {
            'ACCESS_DATABASE_URL': self.sql_url('access_runtime', packaged=True),
            'CAPABILITY_ACCESS_DATABASE_URL': self.sql_url('access_runtime'),
            'PTS_SERVICE_KEY': self.pts_key,
            'SUPABASE_ANON_KEY': 'synthetic-fixture-go-true-only',
            'SUPABASE_URL': f'http://127.0.0.1:{PROVIDER_PORT}',
            'PTS_CURRENT_SESSION_SERVICE_KEY': secrets.token_urlsafe(36),
            'IDENTITY_CURRENT_SESSION_DATABASE_URL': self.sql_url('identity_current_session_runtime'),
            'IDENTITY_CURRENT_SESSION_AUTH_URL': f'http://127.0.0.1:{PROVIDER_PORT}/auth/v1',
            'IDENTITY_CURRENT_SESSION_ISSUER': f'http://127.0.0.1:{self.target.auth_port}/auth/v1',
            'IDENTITY_CURRENT_SESSION_AUDIENCE': 'authenticated',
            'IDENTITY_CURRENT_SESSION_POLICY': 'supabase-auth-2.197.0-default',
        }
        if artifact_raw is not None:
            require(closed_json(artifact_raw)['account_id'] == account, 'bounded Access account differs')
            environment |= {
                'SCRIBESWELL_SERVICE_KEY': self.studies_key,
                'STUDIES_ACCESS_DATABASE_URL': self.sql_url('access_studies_runtime'),
                'STUDIES_IDENTITY_DATABASE_URL': self.sql_url('identity_studies_reader_runtime'),
                'STUDIES_IDENTITY_SETUP_DATABASE_URL': self.sql_url('identity_studies_setup_runtime'),
                'STUDIES_READINESS_JSON': artifact_raw.decode(),
                'STUDIES_ACCESS_MODE': self.db.deps.readiness.BOUNDED_MODE,
                'STUDIES_ALLOWED_ACCOUNT_ID': account, 'STUDIES_ENROLLMENT_ENABLED': 'false',
            }
        return self.start('access', role, environment)[0]

    def scribe(self, role, account=None):
        environment = {
            'APP_ENV': 'production',
            'SCRIBESWELL_DATABASE_URL': self.sql_url(PUBLIC_ROLE, access_namespace=False),
            'SCRIBESWELL_STUDIES_ENABLED': 'false' if account is None else 'true',
        }
        args = ['--publish', '127.0.0.1::8000']
        if account is not None:
            args += ['--add-host', 'access:' + self.address]
            environment |= {
                'SCRIBESWELL_STUDIES_ACCESS_URL': 'http://access:8000',
                'SCRIBESWELL_STUDIES_DATABASE_URL': self.sql_url(PRIVATE_ROLE, access_namespace=False),
                'SCRIBESWELL_STUDIES_SERVICE_KEY': self.studies_key,
                'SCRIBESWELL_STUDIES_ACCOUNT_ID': account,
            }
        return self.start('scribeswell', role, environment, args=args)

    def stop(self, resource):
        self.resources.inspect(resource)
        self.docker.call('container', 'stop', '--time', str(guard.BOUNDS['stop_seconds']), resource.id)
        state = self.resources.exit(resource)
        require(state['exit_code'] in (0, 143), 'packaged service did not shut down cleanly')

    def response(self, method, base, path, status, *, subject=None, body=None, service_key=None, private=False):
        budget = guard.remaining(self.docker.deadline, 6)
        endpoint = urlsplit(base)
        require(endpoint.scheme == 'http' and endpoint.hostname in ('127.0.0.1', self.address)
                and endpoint.port and not endpoint.path and not endpoint.query
                and path.startswith('/') and not path.startswith('//'), 'unexpected HTTP fixture target')
        headers = {} if subject is None else {'Authorization': 'Bearer ' + subject.token}
        if service_key is not None:
            headers['X-Service-Key'] = service_key
        response = self.client.request(method, base + path, headers=headers, json=body, timeout=budget)
        guard.remaining(self.docker.deadline, 1)
        require(response.status_code == status,
                method + ' ' + path.split('/')[1] + ' returned unexpected status ' + str(response.status_code))
        if private:
            require(response.headers.get('cache-control') == 'private, no-store', 'private route cache policy changed')
        payload = response.json()
        guard.remaining(self.docker.deadline, 1)
        return payload

    def pts(self, subject):
        reply = self.response('POST', self.access_base, '/v2/check', 200, subject=subject,
                              body={'permission': PTS_PERMISSION, 'authorization_scope': {'kind': 'account'}},
                              service_key=self.pts_key, private=True)
        require(reply['account_id'] == reply['actor_id'] == subject.account and reply['permission'] == PTS_PERMISSION
                and reply['authorization_scope'] == {'kind': 'account'} and UUID(reply['decision_id']).int,
                'existing PtS account decision did not bind the current subject')
        return {'result': 200, 'permission': PTS_PERMISSION, 'typed_current_decision': True}


def note_content(text):
    return {'document': {'version': 1, 'blocks': [{
        'type': 'paragraph', 'direction': 'ltr',
        'content': [{'type': 'text', 'text': text, 'marks': []}],
    }]}, 'connections': [], 'highlights': []}


def create_save_reload(pair, base, selected):
    def request(method, path, body=None):
        return pair.response(method, base, path, 200, body=body, subject=selected, private=True)

    study = request('POST', '/api/studies', {'operation_id': str(uuid4()), 'title': 'Synthetic packaged Studies'})
    study_path = '/api/studies/' + str(UUID(study['study_id']))
    note = request('POST', study_path + '/notes',
                   {'operation_id': str(uuid4()), 'value': note_content('Synthetic beginning')})
    note_path = study_path + '/notes/' + str(UUID(note['note_id']))
    operation = str(uuid4())
    value = note_content('Synthetic saved input')
    saved = request('PUT', note_path, {'operation_id': operation, 'expected_revision': note['revision'], 'value': value})
    read = request('GET', note_path)
    receipt = request('GET', '/api/operations/' + operation + '?command=note.replace')
    require(note['revision'] == '1' and saved == {
        'operation_id': operation, 'command': 'note.replace',
        'study_id': study['study_id'], 'note_id': note['note_id'], 'revision': '2',
    } and read['id'] == note['note_id'] and read['revision'] == saved['revision'] and read['value'] == value
        and read['owner_account_id'] == read['updated_by_actor_id'] == selected.account
        and receipt == {'status': 'committed', 'outcome': saved}, 'packaged note Save or reload binding changed')
    return note_path


def revoke_studies(db, selected, principal):
    with db.engine('access_migrator').begin() as connection:
        connection.execute(db.deps.text(
            "SELECT pg_advisory_xact_lock(hashtextextended('access:studies-account:v1:'||:account,0))"),
            {'account': selected.account})
        rows = connection.execute(db.deps.text(
            'UPDATE access.studies_account_grant SET revoked_at=statement_timestamp(),revoked_by=:actor,'
            'revocation_operation_id=:operation WHERE account_id=:account AND revoked_at IS NULL'),
            {'account': UUID(selected.account), 'actor': UUID(principal), 'operation': uuid4()}).rowcount
    require(rows == 1, 'packaged revocation did not address the selected fresh grant')


def run_pair(db, driver, resources, target, images, artifact_raw, selected, foreign, principal):
    pair = RuntimePair(resources, db, target, images)
    relay = pair.relay()
    private_access = pair.access('access-private', artifact_raw, selected.account)
    private_scribe, base, (scribe_ip, _) = pair.scribe('scribeswell-private', selected.account)
    require(pair.response('GET', base, '/api/bible/books', 200)['total'] == 1, 'public corpus seed changed')
    public_tls = read_packaged_tls(pair.docker, target, scribe_ip, PUBLIC_ROLE)
    write_once(db.packet / 'packaged-public-tls-session.json', public_tls)
    pts_before = pair.pts(selected)
    before = db.snapshot(driver.STORAGE_TABLES)
    note_path = create_save_reload(pair, base, selected)
    saved = db.snapshot(driver.STORAGE_TABLES)
    require(saved != before, 'acknowledged Save did not change storage')
    private_tls = read_packaged_tls(pair.docker, target, scribe_ip, PRIVATE_ROLE)
    tls = public_tls | private_tls
    write_once(db.packet / 'packaged-tls-sessions.json', tls)
    write_once(db.packet / 'packaged-save.json', {'saved_private_rows_sha256': saved,
                                                  'revision': '2', 'reload_and_committed_receipt': True,
                                                  'private_no_store': True, 'pts_before': pts_before})
    denied = pair.response('GET', base, note_path, 401, private=True)
    require(denied['code'] == 'authentication_required', 'anonymous denial code changed')
    denied = pair.response('GET', base, note_path, 403, subject=foreign, private=True)
    require(denied['code'] == 'studies_access_denied', 'foreign account denial code changed')
    for subject in (selected, foreign):
        refused = pair.response('POST', base, '/api/studies/enrollment', 403, subject=subject,
                                body={'operation_id': str(uuid4())}, private=True)
        require(refused['code'] == 'studies_access_denied', 'bounded enrollment denial code changed')
    require(db.snapshot(driver.STORAGE_TABLES) == saved, 'private denial changed acknowledged rows')
    revoke_studies(db, selected, principal)
    denied = pair.response('GET', base, note_path, 403, subject=selected, private=True)
    require(denied['code'] == 'studies_access_denied' and db.snapshot(driver.STORAGE_TABLES) == saved,
            'revoked access did not preserve saved private rows')
    write_once(db.packet / 'packaged-denials.json', {'anonymous': 401, 'foreign': 403, 'revoked': 403,
                                                     'enrollment': 403, 'private_no_store': True})
    pair.stop(private_access)
    require(pair.response('GET', base, '/api/bible/books', 200)['total'] == 1,
            'public corpus was unavailable during Access outage')
    unavailable = pair.response('GET', base, note_path, 503, subject=selected, private=True)
    require(unavailable['code'] == 'studies_access_unavailable' and db.snapshot(driver.STORAGE_TABLES) == saved,
            'Access outage did not fail closed with saved private rows intact')
    pair.stop(private_scribe)
    recovery_access = pair.access('access-recovery')
    recovery_logs_since = datetime.now(timezone.utc).isoformat(timespec='microseconds')
    recovery_scribe, recovery, (recovery_ip, _) = pair.scribe('scribeswell-recovery')
    require(pair.response('GET', recovery, '/api/bible/books', 200)['total'] == 1,
            'compatible forward public recovery failed')
    recovery_tls = read_packaged_tls(pair.docker, target, recovery_ip, PUBLIC_ROLE, since=recovery_logs_since)
    require(recovery_tls[PUBLIC_ROLE]['backend_pid'] != public_tls[PUBLIC_ROLE]['backend_pid'],
            'public recovery did not witness a fresh packaged PostgreSQL session')
    pair.response('GET', recovery, '/api/studies', 404, subject=selected)
    pair.response('GET', recovery, note_path, 404, subject=selected)
    pts_after = pair.pts(selected)
    with db.engine('postgres').connect() as connection:
        storage_head, no_public_migration = connection.exec_driver_sql(
            "SELECT (SELECT version_num FROM scribeswell_studies.alembic_version),"
            "to_regclass('scribeswell.alembic_version') IS NULL").one()
    require(db.snapshot(driver.STORAGE_TABLES) == saved and storage_head == 'scribeswell_studies_0009'
            and no_public_migration is True, 'forward public recovery changed private rows or owner ledgers')
    pair.stop(recovery_scribe)
    pair.stop(recovery_access)
    pair.stop(relay)
    proof = {'public_books_during_access_outage': 1, 'private_access_outage': 503,
             'public_books_after_recovery': 1, 'private_routes_absent': 404, 'pts_after_recovery': pts_after,
             'saved_private_rows_sha256': saved, 'storage_head': storage_head,
             'packaged_tls_sessions': tls, 'recovery_public_tls_session': recovery_tls[PUBLIC_ROLE],
             'recovery_tls_logs_since': recovery_logs_since,
             'default_packaged_images': {owner: image['id'] for owner, image in images.items()}}
    write_once(db.packet / 'packaged-recovery.json', proof)
    return proof


def load_driver():
    # The sealed driver imports its original entrypoint name. Scope that alias
    # to import so both standalone packet implementations remain independent.
    prior = sys.modules.get(SOURCE_ENTRY.stem)
    sys.modules[SOURCE_ENTRY.stem] = source
    try:
        return guard.module_at('_packaged_studies_owner_inputs', source.DRIVER, DRIVER_SHA)
    finally:
        if prior is None:
            del sys.modules[SOURCE_ENTRY.stem]
        else:
            sys.modules[SOURCE_ENTRY.stem] = prior


def stop_fixture_owners(resources, target):
    postgres = resources.items[guard.name_for(target.nonce, 'postgres')]
    gotrue = resources.items[guard.name_for(target.nonce, 'gotrue')]
    guard.verify_target(target, resources.inspect(postgres))
    guard.expect_namespace(resources.inspect(gotrue), target, running=True)
    for member in (gotrue, postgres):
        resources.docker.call('container', 'stop', '--time', str(guard.BOUNDS['stop_seconds']), member.id)
        state = resources.exit(member)
        require(state['exit_code'] == 0 and state['oom_killed'] is False,
                member.role + ' fixture service did not exit cleanly')


def execute(resources, manifest):
    docker = resources.docker
    packet = docker.packet
    preflight = docker.preflight(manifest)
    images = inspect_default_images(docker, manifest)
    write_once(packet / 'preflight.json', preflight | {'defaults': images})
    no_cache = packet / 'unused-bytecode'
    require(not os.path.lexists(no_cache), 'unexpected bytecode cache')
    sys.pycache_prefix = str(no_cache)
    sys.path.insert(0, str(guard.SITE))
    import psycopg
    require(psycopg.pq.__impl__ == 'binary', 'pinned bundled PostgreSQL driver unavailable')
    guard.disk_guard()
    target, admin, managed = guard.allocate(resources, psycopg)
    database = guard.Database(psycopg, docker, target, admin)
    database.verify()
    guard.disk_guard()
    reference = guard.construct_hosted(docker, target, admin, managed, manifest['inputs'])
    heads = database.hosted_heads(reference)
    require(heads == {owner: manifest['workload'][owner + '_head'] for owner in ('identity', 'access')},
            'true hosted owner heads changed')
    guard.disk_guard()
    verify_packet(packet, manifest)
    source.verify_fixture(docker, target)
    driver = load_driver()
    deps = driver.load_dependencies()
    qualification, _ = retained_binding()
    require(deps.readiness.hosted_source_hashes() == qualification['sources'], 'owner source qualification differs')
    deps.readiness.validate_hosted_qualification(qualification, QUALIFIED)
    with ExitStack() as stack:
        db = driver.FixtureDatabase(deps, packet, target, stack)
        origin = 'http://127.0.0.1:' + str(target.auth_port)
        selected, foreign = subjects = driver.signup(deps.httpx, origin)
        principal = str(uuid4())
        driver.provision_owner_authority(db, subjects, principal)
        prepare_public_and_pts(db, driver, selected, principal)
        provider = driver.observe_provider(db, origin, subjects)
        require(all(provider.values()), 'genuine GoTrue and isolated owner subjects did not reconcile')
        write_once(packet / 'fresh-provider.json', provider)
        db.migrate_storage()
        artifact, preparation = prepare_artifact(db, driver, qualification, selected, principal)
        tls = observe_tls_admission(db, psycopg,
                                    configure_tls(docker, target, admin, psycopg, manifest['inputs']['openssl']))
        recovery = run_pair(db, driver, resources, target, images, artifact, selected, foreign, principal)
    verify_packet(packet, manifest)
    require(private_read(packet / 'prepared-artifact.json') == artifact
            and database.hosted_heads(reference) == heads, 'terminal artifact or hosted ledgers changed')
    stop_fixture_owners(resources, target)
    return {'heads': heads, 'preparation': preparation, 'provider': provider, 'tls': tls, 'recovery': recovery,
            'final_free_bytes': guard.disk_guard()}


def finish_run(packet, resources, state):
    proof = state.get('proof') if state['status'] == 'observed' else None
    custody = resources.finish(proof, state['packet_sha256'])
    state['custody'] = custody
    require(custody['confirmed'], 'owned resource custody requires reconciliation')
    if proof is not None:
        guard.dispose_credentials(packet, state['nonce'])
        tls = packet / 'tls'
        private_dir(tls)
        for name in ('server.key', 'server.crt'):
            (tls / name).unlink()
        tls.rmdir()
        custody['credentials_removed'] = True
        state['status'] = 'ready-for-completion'


def start_workload_watchdog(deadline):
    # A separate process keeps the absolute wall clock independent of the
    # readiness helper's SIGALRM and can interrupt blocked owner I/O. The
    # pidfd keeps the destination bound to this launcher for its lifetime.
    guard.remaining(deadline, 1)
    parent = os.pidfd_open(os.getpid())
    try:
        watchdog = os.fork()
        if watchdog == 0:
            try:
                time.sleep(max(0, deadline - time.monotonic()))
                signal.pidfd_send_signal(parent, DEADLINE_SIGNAL)
            except BaseException:
                os._exit(1)
            os._exit(0)
        return watchdog
    finally:
        os.close(parent)


def run_claimed(packet, manifest, approval, docker_fd):
    nonce, started = manifest['nonce'], time.monotonic()
    deadline = started + guard.BOUNDS['run_seconds']
    state = {'status': 'failed', 'nonce': nonce, 'packet_sha256': approval['packet_sha256']}
    original_env, original_path, original_cache = dict(os.environ), sys.path[:], sys.pycache_prefix
    resources, watchdog, claim_mask = None, None, None
    claimed, entering_cleanup, interrupted_by = False, False, None

    def interrupted(number, _frame):
        nonlocal interrupted_by
        interrupted_by = number
        if not entering_cleanup:
            if number == DEADLINE_SIGNAL:
                raise WorkloadExpired()
            raise Refusal('packaged Studies execution interrupted by signal ' + str(number))

    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT, DEADLINE_SIGNAL)}
    try:
        try:
            claim_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set(handlers))
            try:
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                try:
                    claim_fd = os.open(packet / 'invocation.json', flags, 0o600)
                except FileExistsError as error:
                    raise Refusal('packet nonce already consumed') from error
                claimed = True
                with os.fdopen(claim_fd, 'wb') as handle:
                    claim = approval | {'started_at': datetime.now(timezone.utc).isoformat(), 'launcher_pid': os.getpid()}
                    handle.write(canonical(claim))
                    handle.flush()
                    os.fsync(handle.fileno())
                directory = os.open(packet, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
                watchdog = start_workload_watchdog(deadline)
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, claim_mask - {DEADLINE_SIGNAL})
            os.environ.clear()
            os.environ.update({'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8',
                               'PSYCOPG_IMPL': 'binary', 'PGSSLMODE': 'disable'})
            docker = guard.Docker(packet, nonce, deadline, docker_fd)
            resources = guard.Resources(docker)
            state['proof'] = execute(resources, manifest)
            guard.remaining(deadline, 1)
            state['status'] = 'observed'
        finally:
            entering_cleanup = True
    except BaseException as error:
        state['status'] = 'failed'
        if isinstance(error, WorkloadExpired):
            state['failure'] = 'fixture deadline exceeded'
        else:
            state['failure'] = str(error) if isinstance(error, Refusal) else type(error).__name__
        if claimed and not isinstance(error, (Refusal, WorkloadExpired)):
            import traceback
            state['failure_frames'] = [
                {'file': Path(frame.filename).name, 'line': frame.lineno, 'function': frame.name}
                for frame in traceback.extract_tb(error.__traceback__)[-12:]]
    finally:
        mask = signal.pthread_sigmask(signal.SIG_BLOCK, set(handlers))
        try:
            if watchdog is not None:
                try:
                    os.kill(watchdog, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                _, status = os.waitpid(watchdog, 0)
                if os.waitstatus_to_exitcode(status) not in (0, -signal.SIGKILL):
                    state.update(status='failed', failure='workload deadline watchdog failed')
            pending = signal.sigpending() & set(handlers)
            if interrupted_by == DEADLINE_SIGNAL or DEADLINE_SIGNAL in pending:
                state.update(status='failed', failure='fixture deadline exceeded')
            elif interrupted_by is not None or pending:
                state.update(status='failed', failure='execution interrupted by signal ' + str(interrupted_by or min(pending)))
            for sig in handlers:
                signal.signal(sig, signal.SIG_IGN)
            if resources is not None:
                try:
                    finish_run(packet, resources, state)
                except Exception as error:
                    state.update(status='failed', cleanup_error=type(error).__name__)
            if claimed:
                state['elapsed_seconds'] = round(time.monotonic() - started, 3)
                terminal = canonical(state)
                write_once(packet / 'result.json', terminal, raw=True)
                if state['status'] == 'ready-for-completion':
                    require(private_read(packet / 'result.json') == terminal, 'terminal result changed before publication')
                    write_once(packet / 'completion.json', {
                        'status': 'passed', 'nonce': nonce, 'packet_sha256': approval['packet_sha256'],
                        'artifact_sha256': state['proof']['preparation']['artifact_sha256'],
                        'qualification_sha256': QUALIFICATION_SHA,
                        'terminal_result_sha256': sha(terminal),
                        'pre_disposal_sha256': state['custody']['pre_disposal_sha256'],
                        'isolation_cleanup_confirmed': True,
                    })
                    state['status'] = 'passed'
        finally:
            os.environ.clear()
            os.environ.update(original_env)
            sys.path[:], sys.pycache_prefix = original_path, original_cache
            signal.pthread_sigmask(signal.SIG_SETMASK, claim_mask if claim_mask is not None else mask)
            for sig, handler in handlers.items():
                signal.signal(sig, handler)
    require(state['status'] == 'passed', state.get('failure', 'owned resource custody requires reconciliation'))
    return state


def run(nonce, digest):
    packet, manifest = load_packet(nonce, digest)
    require(not os.path.lexists(packet / 'invocation.json'), 'packet nonce already consumed')
    approval = closed_json(private_read(packet / 'approval.json'))
    require(approval == {'scope': SCOPE, 'nonce': nonce, 'packet_sha256': digest,
                         'authority': source.STANDING_AUTHORITY}, 'scoped standing approval mismatch')
    verify_packet(packet, manifest)
    with guard.regular(guard.DOCKER) as docker:
        require(file_binding(guard.DOCKER, docker) == manifest['inputs']['Docker'], 'Docker executable changed')
        return run_claimed(packet, manifest, approval, docker.fileno())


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
        source.interpreter_check()
        if args.action == 'prepare':
            nonce, digest = prepare()
            print(json.dumps({'nonce': nonce, 'packet_sha256': digest,
                              'manifest': str(packet_path(nonce) / 'manifest.json')}))
        elif args.action == 'verify':
            packet, manifest = load_packet(args.nonce, args.digest)
            verify_packet(packet, manifest)
            print(json.dumps({'status': 'verified', 'nonce': args.nonce, 'packet_sha256': args.digest,
                              'manifest': str(packet / 'manifest.json')}))
        else:
            run(args.nonce, args.digest)
            packet = packet_path(args.nonce)
            print(json.dumps({'status': 'passed', 'result': str(packet / 'result.json'),
                              'completion': str(packet / 'completion.json')}))
    except Refusal as error:
        print('Packaged Studies packet refused: ' + str(error), file=sys.stderr)
        return 1
    except Exception as error:
        print('Packaged Studies packet stopped: ' + type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
