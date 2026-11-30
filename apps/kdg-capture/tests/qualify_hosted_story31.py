"""Run the KDG Story 3.1 HTTP consumer against a fresh hosted-e1-v1 fixture."""
import base64
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import hmac
import importlib.util
from ipaddress import IPv4Network, ip_network
import json
import os
from pathlib import Path
import re
import secrets
import signal
import socket
import subprocess
import sys
import time
from uuid import uuid4

import httpx
import psycopg
from psycopg import sql
from sqlalchemy import URL, create_engine, make_url, text

ROOT = Path(__file__).resolve().parents[3]
APP = ROOT / 'apps/kdg-capture'
OUT = ROOT / '.local/kdg-hosted-story31'
TEMPLATE = ROOT / 'platform/deployment/fixtures/email-code-v1/sign-in.html'
GATEWAY = Path(__file__).with_name('hosted_story31_auth_gateway.py')
BROWSER = APP / 'web/tests/hosted-story31-browser.mjs'
NODE = ROOT / 'platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node'
ACCESS = 'ghcr.io/innodat/agriplatform/access@sha256:2969b1e16999cff6dbe1651cbd06be8e784965aa1ae87ab6696979b20c4ff44e'
ACCESS_CONFIG_ID = 'sha256:a5f191ae82526f2b59341c2af20ecd4a5e6c85cf817a909eb6d15b91f2f75a9a'
CARRIER = 'python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e'
MAIL = 'public.ecr.aws/supabase/mailpit@sha256:ed9b00c609e77e99c79b93f1178255ebc271868920f2c69a8d166bd5634ed10d'
KDG_HEAD = '0003_kdg_provision_eligibility'
KDG_PERMISSIONS = ('capture.read.own', 'capture.read.all', 'capture.create.all')
INSPECTION = '{"id":{{json .Id}},"image":{{json .Image}},"labels":{{json .Config.Labels}},"ports":{{json .NetworkSettings.Ports}},"network":{{json .HostConfig.NetworkMode}},"state":{{json .State}}}'
ENV = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'PYTHONDONTWRITEBYTECODE': '1'}


def require(condition, code):
    if not condition:
        raise RuntimeError(code)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, default=str) + '\n')


def raw(url):
    return url.replace('postgresql+psycopg:', 'postgresql:', 1)


def key(secret, role):
    def encode(value):
        return base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip('=')
    signed = encode({'alg': 'HS256', 'typ': 'JWT'}) + '.' + encode(
        {'role': role, 'aud': 'authenticated', 'exp': int(time.time()) + 3600})
    digest = hmac.digest(secret.encode(), signed.encode(), 'sha256')
    return signed + '.' + base64.urlsafe_b64encode(digest).decode().rstrip('=')


def await_ready(check, code):
    expires = time.monotonic() + 35
    while time.monotonic() < expires:
        try:
            if check():
                return
        except (httpx.HTTPError, psycopg.OperationalError):
            pass
        time.sleep(.2)
    raise RuntimeError(code)


def source_binding():
    paths = [Path(__file__), GATEWAY, BROWSER, TEMPLATE, APP / 'alembic.ini',
             APP / 'migrations/env.py', APP / 'migrations/policy.py',
             APP / 'database-tools/owned_migration.py']
    for relative in ('api', 'write-candidate', 'write-tools', 'migrations/versions', 'migrations/candidates'):
        paths.extend((APP / relative).glob('*.py'))
    return {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in sorted(set(paths))}


class Fixture:
    def __init__(self):
        self.attempt = 'kdg-hosted-' + uuid4().hex
        self.nonce = secrets.token_hex(32)
        self.path = OUT / self.attempt
        require(not OUT.is_symlink(), 'fixture_output_symlink')
        self.path.mkdir(mode=0o700, parents=True)
        self.containers = {}
        self.expected_containers = {}
        self.network_name = self.attempt + '-network'
        self.network_created = False
        self.stopping = False
        self.steps = []
        self.api = None
        self.stage = 'preflight'
        self.source = source_binding()
        save(self.path / 'source-binding.json', self.source)
        print(self.path, flush=True)

    def command(self, args, code, *, env=None, timeout=90):
        result = subprocess.run(args, capture_output=True, timeout=timeout, cwd=ROOT, env=env)
        if code != 'inspect':
            (self.path / (code + '.log')).write_bytes(result.stdout + result.stderr)
        require(result.returncode == 0, code)
        return result.stdout.decode().strip()

    def inspect(self, resource):
        return json.loads(self.command(['docker', 'inspect', '--format', INSPECTION, resource], 'inspect'))

    def image(self, reference):
        return self.command(['docker', 'image', 'inspect', '--format', '{{.Id}}', reference], 'cached-image')

    def create_network(self):
        networks = self.command(['docker', 'network', 'ls', '-q'], 'network-list').splitlines()
        ranges = self.command(['docker', 'network', 'inspect', '--format',
                               '{{range .IPAM.Config}}{{println .Subnet}}{{end}}', *networks], 'network-ranges')
        existing = [ip_network(value) for value in ranges.split()]
        subnet = next((candidate for candidate in IPv4Network('10.253.245.0/24').subnets(new_prefix=28)
                       if not any(candidate.overlaps(network) for network in existing)), None)
        require(subnet is not None, 'fixture_private_subnet_exhausted')
        self.network_created = True
        self.command(['docker', 'network', 'create', '--subnet', str(subnet),
                      '--opt', 'com.docker.network.bridge.enable_ip_masquerade=false', '--label', 'agriplatform.nonce=' + self.nonce,
                      '--label', 'agriplatform.attempt=' + self.attempt, self.network_name], 'network-start')
        network = self.network()
        require(network['Driver'] == 'bridge' and not network['Containers']
                and network['Options']['com.docker.network.bridge.enable_ip_masquerade'] == 'false', 'fixture_network_binding')

    def network(self):
        result = json.loads(self.command(['docker', 'network', 'inspect', self.network_name], 'inspect'))[0]
        require(result['Name'] == self.network_name and result['Labels'].get('agriplatform.nonce') == self.nonce,
                'network_custody')
        return result

    def start(self, kind, reference, args, env=None, command=()):
        expected_image = self.image(reference)
        settings = []
        if env:
            path = self.path / (kind + '.env')
            path.write_text(''.join(name + '=' + value + '\n' for name, value in env.items()))
            settings = ['--env-file', str(path)]
        limit = '1024m' if kind == 'db' else '384m'
        name = self.attempt + '-' + kind
        self.expected_containers[kind] = name
        container = self.command(['docker', 'run', '-d', '--pull', 'never', '--name',
                                  name, '--label', 'agriplatform.fixture=hosted-e1-20261101',
                                  '--label', 'agriplatform.attempt=' + self.attempt, '--label',
                                  'agriplatform.nonce=' + self.nonce, '--memory', limit, '--pids-limit', '128',
                                  *settings, *args, reference, *command], kind + '-start')
        self.containers[kind] = container
        inspected = self.inspect(container)
        expected_network = 'container:' + self.containers['db'] if kind != 'db' else self.network_name
        require(inspected['id'] == container and inspected['image'] == expected_image
                and inspected['labels'].get('agriplatform.nonce') == self.nonce
                and inspected['network'] == expected_network, kind + '_identity')
        save(self.path / (kind + '-inspection.json'), inspected)
        return inspected

    def mark(self, stage):
        self.steps.append(stage)
        print(stage, flush=True)

    def browser(self, configuration):
        with (self.path / 'mounted-browser.log').open('wb') as output:
            process = subprocess.Popen([NODE, BROWSER, configuration], cwd=ROOT, env=ENV,
                                       stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                require(process.wait(timeout=115) == 0, 'mounted-browser')
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait(timeout=5)
                        save(self.path / 'browser-interruption.json', {'forced': True, 'exit_code': process.returncode})

    def verify_web_source(self):
        receipt = self.path / 'browser-result.json'
        browser = json.loads(receipt.read_bytes())
        require(len(browser['checks']) == 2 and browser['artifact']['passed'], 'mounted_browser_receipt')
        artifact = browser['artifact']
        build = Path(artifact['proof']) / 'result.json'
        source = json.loads(build.read_bytes())['source_sha256']
        require(bool(source), 'web_source_binding_empty')
        for name, digest in source.items():
            path = Path(name)
            require(name.startswith(('apps/kdg-capture/web/', 'apps/kdg-capture/contracts/'))
                    and '..' not in path.parts and sha256((ROOT / path).read_bytes()).hexdigest() == digest, 'web_source_drift')
        dist = Path(artifact['dist'])
        for name, digest in browser['assetHashes'].items():
            require(sha256((dist / name).read_bytes()).hexdigest() == digest, 'served_web_artifact_drift')
        save(self.path / 'web-custody.json', {'build_receipt_sha256': sha256(build.read_bytes()).hexdigest(),
                                             'browser_receipt_sha256': sha256(receipt.read_bytes()).hexdigest(),
                                             'source_count': len(source), 'asset_count': len(browser['assetHashes'])})

    def stop(self):
        self.stopping = True
        observations = {}
        if self.api is not None:
            if self.api.poll() is None:
                self.api.terminate()
            try:
                observations['api'] = {'exit_code': self.api.wait(timeout=12), 'forced': False}
            except subprocess.TimeoutExpired:
                self.api.kill()
                observations['api'] = {'exit_code': self.api.wait(timeout=5), 'forced': True}
        for kind, name in reversed(self.expected_containers.items()):
            resource = self.containers.get(kind)
            try:
                if resource is None:
                    # Docker may have allocated the exact name before returning its
                    # ID to the launcher. Verify custody before stopping it.
                    for _ in range(3):
                        try:
                            info = self.inspect(name)
                            break
                        except RuntimeError:
                            time.sleep(.35)
                    else:
                        observations[kind] = {'unconfirmed_start': True}
                        continue
                    require(info['labels'].get('agriplatform.attempt') == self.attempt
                            and info['labels'].get('agriplatform.nonce') == self.nonce, 'start_custody')
                    resource = info['id']
                info = self.inspect(resource)
                require(info['id'] == resource and info['labels']['agriplatform.nonce'] == self.nonce, 'stop_custody')
                if info['state']['Running']:
                    self.command(['docker', 'stop', '-t', '12', resource], kind + '-stop', timeout=18)
                finished = self.inspect(resource)
                save(self.path / (kind + '-terminal.json'), finished)
                state = finished['state']
                observations[kind] = {'id': resource, 'image': finished['image'], 'running': state['Running'],
                                      'exit_code': state['ExitCode'], 'oom': state['OOMKilled']}
            except Exception as error:
                observations[kind] = {'termination_error': type(error).__name__}
        if self.network_created:
            try:
                network = self.network()
                save(self.path / 'network-terminal.json', {name: network[name] for name in ('Id', 'Name', 'Internal', 'Options', 'Labels', 'Containers')})
            except Exception as error:
                observations['network'] = {'termination_error': type(error).__name__}
        return observations


def fixture_url(username, password, port, database='postgres'):
    return URL.create('postgresql+psycopg', username, password, '127.0.0.1', port, database).render_as_string(hide_password=False)


def seed_hosted(fixture, auth, auth_secret, admin_url, managed_url):
    from identity_operator import execute as identity_execute
    from access_operator import execute as access_execute

    actor = uuid4()
    org, foreign = str(uuid4()), str(uuid4())
    memberships = {'Capturer': org, 'Reviewer': org, 'Foreign': foreign,
                   'BrowserCapturer': org, 'BrowserReviewer': org}
    accounts = {}
    for name, selected in memberships.items():
        email = name.lower() + '-' + uuid4().hex + '@example.invalid'
        made = httpx.post(auth + '/admin/users', headers={'Authorization': 'Bearer ' + key(auth_secret, 'service_role')},
                          json={'email': email, 'password': secrets.token_urlsafe(36), 'email_confirm': True},
                          timeout=5, trust_env=False)
        require(made.status_code in (200, 201), 'auth_account_create')
        accounts[name] = {'id': made.json()['id'], 'org': selected, 'email': email}

    passwords = {role: secrets.token_urlsafe(36) for role in ('access_runtime', 'access_operator', 'identity_operator')}
    with psycopg.connect(raw(admin_url)) as connection:
        for role, password in passwords.items():
            connection.execute(sql.SQL('ALTER ROLE {} PASSWORD {}').format(sql.Identifier(role), sql.Literal(password)))
        connection.execute('SET LOCAL ROLE identity_migrator')
        connection.execute("""INSERT INTO identity.actor(id,kind,display_name,actor_key,created_by,updated_by)
            VALUES(%s,'system','Synthetic hosted KDG operator','synthetic.kdg.story31',%s,%s)""", (actor, actor, actor))
        connection.execute("""INSERT INTO identity.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by)
            VALUES('identity_operator',%s,true,%s,%s)""", (actor, actor, actor))
        for selected in (org, foreign):
            connection.execute('INSERT INTO identity.org(id,name,slug) VALUES(%s,%s,%s)',
                               (selected, 'Synthetic KDG', 'kdg-' + selected))
        for account in accounts.values():
            for cmd in ('account_actor.ensure', 'membership.join', 'membership.retire'):
                selected = None if cmd == 'account_actor.ensure' else account['org']
                connection.execute("""INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,
                    org_id,target_account_id,enabled,created_by,updated_by)
                    VALUES(%s,'identity_operator',%s,%s,%s,%s,true,%s,%s)""",
                    (uuid4(), cmd, 'organization' if selected else 'platform', selected, account['id'], actor, actor))
        connection.execute('SET LOCAL ROLE access_migrator')
        connection.execute("""INSERT INTO access.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by)
            VALUES('access_operator',%s,true,%s,%s)""", (actor, actor, actor))
        for cmd in ('application.register', 'permission.register', 'entry_permission.register', 'application.set_enabled'):
            connection.execute("""INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,
                application_id,enabled,created_by,updated_by)
                VALUES(%s,'access_operator',%s,'platform','kdg_capture',true,%s,%s)""", (uuid4(), cmd, actor, actor))
        for selected in (org, foreign):
            connection.execute("""INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,
                org_id,application_id,enabled,created_by,updated_by)
                VALUES(%s,'access_operator','organization_application.configure','organization',%s,'kdg_capture',true,%s,%s)""",
                (uuid4(), selected, actor, actor))
        for account in accounts.values():
            for cmd in ('grant.assign', 'grant.revoke'):
                connection.execute("""INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,
                    org_id,application_id,target_account_id,enabled,created_by,updated_by)
                    VALUES(%s,'access_operator',%s,'organization',%s,'kdg_capture',%s,true,%s,%s)""",
                    (uuid4(), cmd, account['org'], account['id'], actor, actor))

    def operate(owner_name, cmd, payload, selected=None):
        document = {'schema_version': 1, 'operation_id': str(uuid4()), 'command': cmd,
                    'scope': {'kind': 'organization', 'org_id': selected} if selected else {'kind': 'platform'},
                    'payload': payload, 'reason_code': 'synthetic_fixture', 'evidence_ref': 'fixture:' + fixture.attempt}
        role = owner_name + '_operator'
        engine = create_engine(make_url(managed_url).set(username=role, password=passwords[role]), hide_parameters=True)
        try:
            with engine.connect() as connection:
                executor = identity_execute if owner_name == 'identity' else access_execute
                receipt = executor(connection, json.dumps(document).encode())
        finally:
            engine.dispose()
        save(fixture.path / (document['operation_id'] + '-owner-command.json'),
             {'command': document, 'receipt': asdict(receipt)})
        return receipt.result

    for name, account in accounts.items():
        account['actor'] = str(operate('identity', 'account_actor.ensure', {
            'account_id': account['id'], 'actor_id': str(uuid4()), 'display_name': 'Synthetic ' + name,
            'expected_absent': True}).target.actor_id)
        membership = operate('identity', 'membership.join', {
            'account_id': account['id'], 'expected_previous_membership_id': None, 'is_owner': False}, account['org'])
        account.update(member=str(membership.target.membership_id), member_revision=str(membership.revision))
    operate('access', 'application.register', {'app_id': 'kdg_capture', 'expected_absent': True})
    for permission in KDG_PERMISSIONS:
        operate('access', 'permission.register', {'app_id': 'kdg_capture', 'permission': 'kdg_capture.' + permission,
                                                  'scope_kind': 'organization', 'expected_absent': True})
    operate('access', 'entry_permission.register', {'app_id': 'kdg_capture', 'permission': 'kdg_capture.capture.read.own', 'expected_absent': True})
    operate('access', 'application.set_enabled', {'app_id': 'kdg_capture', 'enabled': True, 'expected_revision': '1'})
    for selected in (org, foreign):
        operate('access', 'organization_application.configure', {'app_id': 'kdg_capture', 'enabled': True, 'expected_absent': True}, selected)
    own_permissions = ('capture.read.own', 'capture.create.all')
    admin_permissions = ('capture.read.all',)
    for name, permissions in {'Capturer': own_permissions, 'Reviewer': admin_permissions,
                              'Foreign': ('capture.read.own', 'capture.read.all'),
                              'BrowserCapturer': own_permissions, 'BrowserReviewer': admin_permissions}.items():
        account = accounts[name]
        account['grants'] = {permission: operate('access', 'grant.assign', {
            'account_id': account['id'], 'membership_id': account['member'], 'permission': 'kdg_capture.' + permission,
            'expected_absent': True}, account['org']) for permission in permissions}
    return org, foreign, accounts, passwords, operate


def provision_schema(fixture, admin_url, org, actor):
    roles = {kind: secrets.token_urlsafe(36) for kind in ('migrator', 'runtime', 'operator')}
    database = 'kdg_schema_' + uuid4().hex
    with psycopg.connect(raw(admin_url), autocommit=True) as connection:
        for kind, password in roles.items():
            connection.execute(sql.SQL("""CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER NOCREATEDB
                NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}""").format(
                sql.Identifier('kdg_capture_' + kind), sql.Literal(password)))
        connection.execute(sql.SQL('CREATE DATABASE {} TEMPLATE template0').format(sql.Identifier(database)))
        connection.execute(sql.SQL('REVOKE ALL ON DATABASE {} FROM PUBLIC').format(sql.Identifier(database)))
        connection.execute(sql.SQL('GRANT CONNECT ON DATABASE {} TO kdg_capture_migrator,kdg_capture_runtime,kdg_capture_operator')
                           .format(sql.Identifier(database)))
    with psycopg.connect(raw(make_url(admin_url).set(database=database).render_as_string(hide_password=False))) as connection:
        connection.execute("""CREATE SCHEMA kdg_capture AUTHORIZATION kdg_capture_migrator;
            REVOKE ALL ON SCHEMA kdg_capture FROM PUBLIC;
            GRANT USAGE ON SCHEMA kdg_capture TO kdg_capture_runtime,kdg_capture_operator""")
    def url(kind):
        return make_url(admin_url).set(database=database, username='kdg_capture_' + kind,
                                       password=roles[kind]).render_as_string(hide_password=False)
    fixture.command([sys.executable, '-I', '-B', str(Path(__file__)), '--migrate'], 'kdg-migration', env={
        **ENV, 'KDG_MIGRATION_TARGET_ID': 'kdg-story31-synthetic', 'KDG_MIGRATION_ENVIRONMENT_KIND': 'local_disposable',
        'KDG_MIGRATION_SYNTHETIC_PORT': str(make_url(admin_url).port), 'KDG_MIGRATION_DATABASE_URL': url('migrator')})
    sys.path.insert(0, str(APP / 'api'))
    from questionnaire import initial_definition
    questionnaire, version, child = str(uuid4()), str(uuid4()), str(uuid4())
    questions = [str(uuid4()) for _ in range(4)]
    definition = json.dumps(initial_definition(questions).model_dump())
    with psycopg.connect(raw(url('migrator'))) as connection:
        require(connection.execute('SELECT version_num FROM kdg_capture.alembic_version').fetchall() == [(KDG_HEAD,)], 'kdg_head')
    with psycopg.connect(raw(url('runtime'))) as connection:
        try:
            connection.execute('SELECT version_num FROM kdg_capture.alembic_version')
        except psycopg.errors.InsufficientPrivilege:
            connection.rollback()
        else:
            raise RuntimeError('kdg_runtime_ledger_visible')
    # Match the previous synthetic fixture. The forced RLS deliberately denies
    # maintained application and migration logins fixture-only parent inserts.
    fixture_admin_url = make_url(admin_url).set(database=database).render_as_string(hide_password=False)
    with psycopg.connect(raw(fixture_admin_url)) as connection:
        connection.execute('INSERT INTO kdg_capture.questionnaire(id,org_id,created_by) VALUES(%s,%s,%s)', (questionnaire, org, actor))
        connection.execute("""INSERT INTO kdg_capture.questionnaire_version(id,org_id,questionnaire_id,display_version,definition,definition_hash,published_by)
            VALUES(%s,%s,%s,1,%s::jsonb,%s,%s)""", (version, org, questionnaire, definition, sha256(definition.encode()).hexdigest(), actor))
        connection.execute("""INSERT INTO kdg_capture.child(id,org_id,display_name,active,revision,created_by,updated_by)
            VALUES(%s,%s,'Synthetic hosted KDG child',true,1,%s,%s)""", (child, org, actor, actor))
    return url('runtime'), questionnaire, version, child, questions


def migrate():
    from alembic import command
    from alembic.config import Config
    configuration = Config(str(APP / 'alembic.ini'))
    configuration.set_main_option('version_locations', os.pathsep.join(
        str(APP / 'migrations' / name) for name in ('versions', 'candidates')))
    command.upgrade(configuration, 'head')


def serve(config_path, fd):
    import ssl
    import uvicorn
    config = json.loads(Path(config_path).read_bytes())
    tls = ssl.create_default_context(cafile=config.pop('tls_cert'))
    sys.path.insert(0, str(APP / 'api'))
    from runtime import create_app
    class FixtureTLS(httpx.AsyncBaseTransport):
        def __init__(self):
            self.pool = httpx.AsyncHTTPTransport(verify=tls, trust_env=False)

        async def handle_async_request(self, request):
            return await self.pool.handle_async_request(request)

    transport, identity_transport = FixtureTLS(), FixtureTLS()
    app = create_app(config, transport=transport, identity_transport=identity_transport)
    application_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def lifespan(application):
        try:
            async with application_lifespan(application):
                yield
        finally:
            await transport.pool.aclose()
            await identity_transport.pool.aclose()

    app.router.lifespan_context = lifespan
    uvicorn.Server(uvicorn.Config(app, log_level='warning', access_log=False, timeout_graceful_shutdown=6)).run(
        sockets=[socket.socket(fileno=fd)])


def response(call, status, code):
    require(call.status_code == status, f'{code}_http_{call.status_code}')
    return call.json()


def email_session(gateway, mail, email, anon):
    started = response(mail.get('/api/v1/messages'), 200, 'mail_ready')
    seen = {message['ID'] for message in started['messages']}
    headers = {'apikey': anon}
    response(gateway.post('/auth/v1/otp', headers=headers, json={'email': email, 'create_user': False}), 200, 'request_email_code')
    code = None

    def delivered():
        nonlocal code
        messages = response(mail.get('/api/v1/messages'), 200, 'read_mail')['messages']
        for message in messages:
            if message['ID'] in seen or not any(target['Address'] == email for target in message['To']):
                continue
            content = response(mail.get('/api/v1/message/' + message['ID']), 200, 'read_email')
            codes = set(re.findall(r'(?<!\d)\d{6}(?!\d)', content['HTML']))
            require(len(codes) == 1, 'email_code_template')
            code = codes.pop()
            return True
        return False

    await_ready(delivered, 'email_code_not_received')
    result = response(gateway.post('/auth/v1/verify', headers=headers, json={'email': email, 'token': code, 'type': 'email'}),
                      200, 'verify_email_code')
    return result['access_token']


def exercise(fixture, client, gateway, mail, owner, accounts, org, foreign, operate, anon, keys, values):
    session = {name: email_session(gateway, mail, accounts[name]['email'], anon)
               for name in ('Capturer', 'Reviewer', 'Foreign')}
    fixture.mark('fresh_emailed_one_time_codes')
    display_key, service_key = keys
    version, child, questions = values
    capture, operation = str(uuid4()), str(uuid4())
    def request(name, method, path, status=200, body=None):
        result = client.request(method, path, headers={'Authorization': 'Bearer ' + session[name]}, json=body)
        value = response(result, status, name.lower() + '_' + method.lower())
        require(result.headers.get('cache-control') == 'private, no-store', 'protected_response_cache')
        if status == 403:
            require(value.get('error_id') == 'access_denied', 'unexpected_denial_body')
        return value

    for name in ('Foreign', 'Reviewer'):
        request(name, 'GET', '/api/v1/context', 403)
    context = request('Capturer', 'GET', '/api/v1/context')
    require(context['account_id'] == accounts['Capturer']['id'] and context['authorization_scope']['org_id'] == org, 'own_context_binding')
    setup = request('Capturer', 'GET', '/api/v1/provision')
    require(setup['create_state'] == 'ready' and setup['questionnaire']['questionnaire_version_id'] == version
            and len(setup['children']) == 1 and setup['children'][0]['child_id'] == child, 'own_provision_binding')
    fixture.mark('exact_current_own_admission_and_restricted_provision')
    now = datetime.now(timezone.utc)
    date = now.date().isoformat()
    history = '/api/v1/admin/captures?from_date=' + date + '&to_date=' + date + '&limit=10'
    require(request('Reviewer', 'GET', history)['items'] == [], 'initial_admin_history_not_empty')
    request('Capturer', 'GET', history, 403)
    request('Foreign', 'GET', history, 403)
    command = {'operation_id': operation, 'command_version': 1, 'capture_id': capture, 'child_id': child,
               'questionnaire_version_id': version, 'observation_date': date,
               'answers': {questions[0]: {'value': 2}, **{question: {'value': False} for question in questions[1:]}},
               'captured_at': now.isoformat().replace('+00:00', 'Z'),
               'child_eligibility_ref': setup['children'][0]['child_eligibility_ref']}
    original = request('Capturer', 'POST', '/api/v1/captures', body=command)
    repeated = request('Capturer', 'POST', '/api/v1/captures', body=command)
    require(original == repeated, 'original_commit_receipt_changed')
    require(request('Capturer', 'GET', '/api/v1/captures/' + capture)['capture_id'] == capture, 'own_capture_readback')
    require([row['capture_id'] for row in request('Reviewer', 'GET', history)['items']] == [capture], 'admin_capture_history')
    detail_path = '/api/v1/admin/captures/' + capture
    audit_path = detail_path + '/audit-details?limit=1'
    detail = request('Reviewer', 'GET', detail_path)
    require(detail['owner_account_id'] == accounts['Capturer']['id'], 'admin_capture_owner')
    for name in ('Capturer', 'Foreign'):
        request(name, 'GET', detail_path, 403)
        request(name, 'GET', audit_path, 403)
    fixture.mark('same_capture_own_readback_current_admin_history_and_scope_denial')
    actor_id = accounts['Capturer']['actor']
    labels = [{'actor_id': actor_id, 'status': 'resolved', 'display_name': 'Synthetic Capturer'}]
    audit = request('Reviewer', 'GET', audit_path)
    require(audit['audit']['owner_actor_id'] == actor_id and audit['actor_display']['labels'] == labels, 'actor_label_binding')
    for selected, caller in ((foreign, display_key), (org, service_key)):
        response(owner.post('/v2/identity/actor-displays', headers={'X-Service-Key': caller},
                            json={'org_id': selected, 'actor_ids': [actor_id]}), 403, 'display_scope_or_key_denial')
    fixture.mark('native_audit_attribution_dedicated_key_and_wrong_organization_denial')
    fixture.stage = 'mounted_browser'
    browser_config = fixture.path / 'browser-input.json'
    save(browser_config, {'public': {'schema_version': 1, 'environment_kind': 'local_disposable', 'org_id': org,
                                     'auth_url': str(gateway.base_url).rstrip('/'), 'api_origin': str(client.base_url).rstrip('/'),
                                     'auth_public_key': anon}, 'mail': str(mail.base_url).rstrip('/'),
                          'capturer': accounts['BrowserCapturer']['email'], 'reviewer': accounts['BrowserReviewer']['email'],
                          'capture': capture})
    fixture.browser(browser_config)
    fixture.mark('mounted_current_browser_email_code_own_and_admin_journeys')
    fixture.stage = 'current_authority_changes'
    capturer = accounts['Capturer']
    operate('identity', 'membership.retire', {'account_id': capturer['id'], 'membership_id': capturer['member'],
            'expected_revision': capturer['member_revision']}, org)
    request('Capturer', 'GET', '/api/v1/context', 403)
    retained = request('Reviewer', 'GET', audit_path)
    require(retained['actor_display']['labels'] == labels, 'retired_actor_label_lost')
    fixture.mark('same_session_denied_after_membership_retirement_actor_attribution_retained')
    reviewer = accounts['Reviewer']
    grant = reviewer['grants']['capture.read.all']
    operate('access', 'grant.revoke', {'account_id': reviewer['id'], 'membership_id': reviewer['member'],
            'permission': 'kdg_capture.capture.read.all', 'expected_revision': str(grant.revision),
            'grant_id': str(grant.target.grant_id)}, org)
    request('Reviewer', 'GET', history, 403)
    request('Reviewer', 'GET', audit_path, 403)
    fixture.mark('same_session_denied_after_exact_admin_grant_revocation')


def run(fixture, device=None):
    sys.path.insert(0, str(ROOT / 'platform/deployment'))
    import leave_hosted as adapter
    selected = adapter.owner_binding()
    adapter.completion()
    save(fixture.path / 'hosted-profile.json', {name: value for name, value in selected.items() if name != 'sources'})
    access_image = json.loads(fixture.command(['docker', 'image', 'inspect', '--format',
        '{"id":{{json .Id}},"digests":{{json .RepoDigests}},"user":{{json .Config.User}}}', ACCESS], 'pinned-access-image'))
    require(ACCESS in access_image['digests'] and access_image['user'] == '65532:65532'
            and access_image['id'] in (ACCESS_CONFIG_ID, ACCESS.split('@')[1]), 'pinned_access_image_not_verified')
    save(fixture.path / 'access-image.json', {'reference': ACCESS, 'qualified_configuration_id': ACCESS_CONFIG_ID,
                                             'observed_daemon_id': access_image['id'], 'user': access_image['user']})
    frozen = adapter.FROZEN
    owner = frozen / 'services/access'
    sys.path[:0] = [str(owner / 'tests'), str(owner), str(owner / 'hosted'),
                    str(owner / 'tools'), str(owner / 'identity-migrations')]
    q = load_module('_kdg_hosted_owners', owner / 'tests/qualify_hosted_e1.py')
    q.e1.trusted_reference()
    fixture.stage = 'synthetic_services'
    fixture.create_network()
    password, auth_secret = secrets.token_urlsafe(36), secrets.token_urlsafe(48)
    ports = ('5432', '9999', '8080', '8025', '8000')
    db = fixture.start('db', adapter.NATIVE_IMAGE,
                       ['--network', fixture.network_name, *[value for port in ports for value in ('-p', '127.0.0.1::' + port)]],
                       {'POSTGRES_PASSWORD': password})
    published = {}
    for port in ports:
        addresses = db['ports'][port + '/tcp']
        require(len(addresses) == 1 and addresses[0]['HostIp'] == '127.0.0.1', 'non_loopback_fixture_port')
        published[port] = int(addresses[0]['HostPort'])
    network = ['--network', 'container:' + fixture.containers['db']]
    admin_url = fixture_url('supabase_admin', password, published['5432'])
    managed_url = fixture_url('postgres', password, published['5432'])
    def db_ready():
        with psycopg.connect(raw(admin_url), connect_timeout=1) as connection:
            return connection.execute('SELECT 1').fetchone() == (1,)
    await_ready(db_ready, 'native_postgres_not_ready')
    with psycopg.connect(raw(admin_url)) as connection:
        connection.execute(sql.SQL('ALTER ROLE supabase_auth_admin PASSWORD {}').format(sql.Literal(password)))
        connection.execute("""CREATE SCHEMA hosted_source_fixture;
            CREATE TABLE hosted_source_fixture.identity(nonce text PRIMARY KEY);
            REVOKE ALL ON SCHEMA hosted_source_fixture FROM PUBLIC,anon,authenticated,service_role;
            REVOKE ALL ON hosted_source_fixture.identity FROM PUBLIC,anon,authenticated,service_role""")
        connection.execute('INSERT INTO hosted_source_fixture.identity VALUES(%s)', (fixture.nonce,))
    fixture.start('mail', MAIL, network)
    fixture.start('gateway', CARRIER,
                  [*network, '--read-only', '--cap-drop=ALL', '--mount', f'type=bind,src={GATEWAY},dst=/proof/gateway.py,readonly',
                   '--mount', f'type=bind,src={TEMPLATE},dst=/proof/sign-in.html,readonly'],
                  command=['python', '-B', '/proof/gateway.py'])
    auth = 'http://127.0.0.1:' + str(published['9999'])
    gateway = 'http://127.0.0.1:' + str(published['8080'])
    public_auth = device.origin if device else gateway
    fixture.start('auth', adapter.AUTH_IMAGE, network, {
        'API_EXTERNAL_URL': public_auth, 'GOTRUE_API_HOST': '0.0.0.0', 'GOTRUE_API_PORT': '9999',
        'GOTRUE_DB_DRIVER': 'postgres',
        'GOTRUE_DB_DATABASE_URL': 'postgres://supabase_auth_admin:' + password + '@127.0.0.1:5432/postgres',
        'GOTRUE_SITE_URL': device.origin if device else 'http://127.0.0.1', 'GOTRUE_JWT_SECRET': auth_secret,
        'GOTRUE_JWT_ISSUER': public_auth + '/auth/v1', 'GOTRUE_JWT_AUD': 'authenticated',
        'GOTRUE_DISABLE_SIGNUP': 'true', 'GOTRUE_EXTERNAL_EMAIL_ENABLED': 'true', 'GOTRUE_MAILER_AUTOCONFIRM': 'false',
        'GOTRUE_SMTP_HOST': '127.0.0.1', 'GOTRUE_SMTP_PORT': '1025', 'GOTRUE_SMTP_ADMIN_EMAIL': 'signin@example.invalid',
        'GOTRUE_SMTP_SENDER_NAME': 'Synthetic KDG sign-in', 'GOTRUE_SMTP_MAX_FREQUENCY': '60s',
        'GOTRUE_MAILER_TEMPLATES_MAGIC_LINK': 'http://127.0.0.1:8080/sign-in.html',
        'GOTRUE_MAILER_SUBJECTS_MAGIC_LINK': 'Your sign-in code', 'GOTRUE_MAILER_OTP_LENGTH': '6'})
    await_ready(lambda: httpx.get(auth + '/health', timeout=1, trust_env=False).status_code == 200, 'auth_not_ready')

    fixture.stage = 'hosted_owner_preparation'
    envelope_dir = frozen / '.local/hosted-e1' / fixture.attempt
    envelope_dir.mkdir(mode=0o700)
    private = {'schema_version': 1, 'disposable': True, 'kind': 'fresh-supabase17', 'admin_url': admin_url,
               'managed_url': managed_url, 'container_id': fixture.containers['db'], 'native_image_id': adapter.NATIVE_IMAGE,
               'fixture_nonce': fixture.nonce, 'attempt_id': fixture.attempt}
    envelope = envelope_dir / 'private.json'
    save(envelope, private)
    qualifier = q.Qualification(q.load_private(envelope), envelope_dir / 'kdg-owner-setup.json')
    try:
        qualifier.initialize()
        with qualifier.managed.begin() as connection:
            require(q.preparation.apply_preparation(connection) == 'prepared', 'hosted_preparation')
        qualifier.passwords()
        qualifier.migration('kdg-hosted-identity-upgrade')
        qualifier.migration('kdg-hosted-access-repeat', owner='access')
        with qualifier.managed.connect() as connection:
            q.e1.verify(connection, 'head')
            identity = connection.exec_driver_sql('SELECT version_num FROM identity.alembic_version').scalar_one()
            access = connection.exec_driver_sql('SELECT version_num FROM access.alembic_version').scalar_one()
        require((identity, access) == (adapter.IDENTITY, adapter.ACCESS), 'observed_owner_heads')
        display_url = qualifier.private['identity_actor_display_runtime_url']
    finally:
        qualifier.admin.dispose()
        qualifier.managed.dispose()
    save(fixture.path / 'observed-heads.json', {'identity': identity, 'access': access, 'owner_setup': str(qualifier.path)})
    fixture.mark('actual_hosted_owner_heads_and_frozen_reference_verified')
    fixture.stage = 'restricted_kdg_setup'
    org, foreign, accounts, passwords, operate = seed_hosted(fixture, auth, auth_secret, admin_url, managed_url)
    kdg_url, questionnaire, version, child, questions = provision_schema(fixture, admin_url, org, accounts['Reviewer']['actor'])
    fixture.mark('protected_kdg_configuration_and_owned_0003_migration')
    fixture.stage = 'published_access_image'
    cert, tls_key = fixture.path / 'access.crt', fixture.path / 'access.key'
    fixture.command(['/usr/bin/openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                     '-keyout', tls_key, '-out', cert, '-subj', '/CN=127.0.0.1',
                     '-addext', 'subjectAltName=IP:127.0.0.1'], 'loopback-tls')
    for path in (cert, tls_key):
        path.chmod(0o644)  # UID 65532 reads the mounted file. The host directory stays private.
    display_key, service_key = secrets.token_urlsafe(36), secrets.token_urlsafe(36)
    anon = key(auth_secret, 'anon')
    access_url = 'https://127.0.0.1:' + str(published['8000'])
    display_local = make_url(display_url).set(port=5432).render_as_string(hide_password=False)
    auth_local = fixture_url('access_runtime', passwords['access_runtime'], 5432)
    fixture.start('access', ACCESS, [
        *network, '--no-healthcheck', '--mount', f'type=bind,src={cert},dst=/tmp/proof.crt,readonly',
        '--mount', f'type=bind,src={tls_key},dst=/tmp/proof.key,readonly'], {
        'ACCESS_DATABASE_URL': auth_local, 'SUPABASE_URL': 'http://127.0.0.1:8080', 'SUPABASE_ANON_KEY': anon,
        'KDG_SERVICE_KEY': service_key, 'KDG_ORG_ID': org, 'KDG_ACTOR_DISPLAY_SERVICE_KEY': display_key,
        'KDG_ACTOR_DISPLAY_ORG_ID': org, 'IDENTITY_ACTOR_DISPLAY_DATABASE_URL': raw(display_local)},
        command=['/opt/python/bin/python3.15', '-m', 'uvicorn', 'main:app', '--host', '0.0.0.0', '--port', '8000',
                 '--no-access-log', '--log-level', 'critical', '--ssl-certfile', '/tmp/proof.crt', '--ssl-keyfile', '/tmp/proof.key'])
    fixture.stage = 'configured_kdg_api'
    config = fixture.path / 'api.json'
    save(config, {'tls_cert': str(cert), 'KDG_ORG_ID': org, 'KDG_ACCESS_URL': access_url, 'KDG_SERVICE_KEY': service_key,
                  'KDG_ADMIN_READ_DATABASE_URL': kdg_url, 'KDG_IDENTITY_URL': access_url,
                  'KDG_ACTOR_DISPLAY_SERVICE_KEY': display_key, 'KDG_OWN_DATABASE_URL': kdg_url,
                  'KDG_QUESTIONNAIRE_ID': questionnaire})
    with socket.socket() as channel, (fixture.path / 'api.log').open('wb') as output:
        channel.bind(('127.0.0.1', 0))
        channel.listen(32)
        api_origin = 'http://127.0.0.1:' + str(channel.getsockname()[1])
        fixture.api = subprocess.Popen([sys.executable, '-I', '-B', str(Path(__file__)), '--serve', str(config), str(channel.fileno())],
                                       cwd=ROOT, env=ENV, pass_fds=(channel.fileno(),), stdout=output, stderr=subprocess.STDOUT)
    with (httpx.Client(base_url=access_url, verify=str(cert), timeout=1, trust_env=False) as access_client,
          httpx.Client(base_url=api_origin, timeout=10, trust_env=False) as client,
          httpx.Client(base_url=gateway, timeout=5, trust_env=False) as gateway_client,
          httpx.Client(base_url='http://127.0.0.1:' + str(published['8025']), timeout=5, trust_env=False) as mail_client):
        await_ready(lambda: access_client.get('/health').status_code == 200, 'published_access_not_ready')
        await_ready(lambda: client.get('/api/v1/context').status_code == 401, 'kdg_api_not_ready')
        fixture.mark('published_access_image_tls_and_ordinary_kdg_api_ready')
        fixture.stage = 'consuming_http'
        if device:
            device.serve(fixture, api_origin, gateway, mail_client, accounts, org, anon)
        else:
            exercise(fixture, client, gateway_client, mail_client, access_client, accounts, org, foreign, operate, anon,
                     (display_key, service_key), (version, child, questions))
    fixture.stage = 'custody'
    if not device:
        fixture.verify_web_source()
    require(fixture.source == source_binding() and selected == adapter.owner_binding(), 'source_drift')


def main(execute=run):
    os.umask(0o077)
    fixture = Fixture()
    failure = None
    def interrupted(signum, frame):
        if not fixture.stopping:
            raise KeyboardInterrupt()
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    try:
        execute(fixture)
    except (Exception, KeyboardInterrupt) as error:
        failure = {'stage': fixture.stage, 'type': type(error).__name__}
        if type(error) is RuntimeError:
            failure['code'] = str(error)
        sqlstate = getattr(error, 'sqlstate', None) or getattr(getattr(error, 'orig', None), 'sqlstate', None)
        if sqlstate:
            failure['sqlstate'] = sqlstate
        receipt = getattr(error, '__traceback__', None)
        where = []
        while receipt:
            where.append([Path(receipt.tb_frame.f_code.co_filename).name, receipt.tb_lineno])
            receipt = receipt.tb_next
        failure['frames'] = where
        print(json.dumps(failure), flush=True)
    finally:
        stopped = fixture.stop()
        clean = all(not row.get('running') and not row.get('oom') and not row.get('forced')
                    and row.get('exit_code') in (0, 143, -15) for row in stopped.values())
        result = {'passed': failure is None and clean, 'steps': fixture.steps, 'failure': failure, 'terminal': stopped}
        save(fixture.path / 'result.json', result)
        print(json.dumps({'passed': result['passed'], 'proof': str(fixture.path), 'checks': len(fixture.steps)}), flush=True)
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    if sys.argv[1:] == ['--migrate']:
        migrate()
    elif len(sys.argv) == 4 and sys.argv[1] == '--serve':
        serve(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) == 1:
        raise SystemExit(main())
    else:
        raise SystemExit(2)
