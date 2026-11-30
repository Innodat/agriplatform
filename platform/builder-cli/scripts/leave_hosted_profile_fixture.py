"""Fresh hosted31/20 + actual Leave/Access HTTP qualification.

Runs only a NEW nonce-bound local Supabase17 container. Frozen references and
positive fixtures are read-only. Auth uses the pinned local GoTrue provider with
uniquely owned synthetic accounts; never Microsoft/production/device evidence.
Use the selected Access venv (Python3.15 with its pinned dependencies).
"""
import argparse
import base64
from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import version
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
import threading
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'platform/deployment'))
import leave_hosted as adapter


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def ref(path):
    return {'path': str(path), 'sha256': adapter.digest(path)}


def cleanup_owned(processes, provider, thread, containers, command, inspect, output):
    """Attempt every owned cleanup independently and always retain safe results."""
    shutdown = []
    def record(kind, identity, action, operation):
        entry = {'kind': kind, 'identity': identity, 'action': action, 'status': 'failed'}
        shutdown.append(entry)
        try:
            operation(); entry['status'] = 'succeeded'
        except BaseException as error:
            entry['error_type'] = type(error).__name__
        return entry
    for process, log in reversed(processes):
        record('process', process.pid, 'terminate', process.terminate)
        observed = {'forced': False}
        def wait(process=process):
            try: process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                observed['forced'] = True
                process.kill(); process.wait(timeout=5)
                raise RuntimeError('forced_shutdown_requires_investigation') from None
        entry = record('process', process.pid, 'wait', wait)
        entry.update(observed, exit_code=process.returncode)
        record('process', process.pid, 'close_log', log.close)
    if provider:
        record('provider', 'auth-prefix-proxy', 'shutdown', provider.shutdown)
        record('provider', 'auth-prefix-proxy', 'server_close', provider.server_close)
    if thread:
        def join():
            thread.join(timeout=3)
            if thread.is_alive(): raise RuntimeError('proxy_thread_shutdown_unconfirmed')
        record('thread', 'auth-prefix-proxy', 'join', join)
    for selected, label in containers:
        if not selected: continue
        record('container', selected, 'stop', lambda selected=selected, label=label:
               command(['docker', 'stop', '--time', '20', selected], 'stop-'+label+'-fixture'))
        observation = {}
        def observe(selected=selected, label=label):
            observed = inspect(selected, 'stopped-'+label+'-inspection')
            state = observed['State']
            observation.update(running=state['Running'], exit_code=state['ExitCode'], oom_killed=state['OOMKilled'])
            if state['Running'] is not False or state['ExitCode'] == 137 or state['OOMKilled'] is not False:
                raise RuntimeError('container_shutdown_unconfirmed')
        entry = record('container', selected, 'inspect', observe)
        entry.update(observation)
    adapter.save(output/'shutdown.json', shutdown)
    return all(entry['status'] == 'succeeded' for entry in shutdown)


def main(output):
    if sys.flags.optimize: raise RuntimeError('optimized_execution_refused')
    os.umask(0o077)
    if sys.version_info[:3] != (3, 15, 0): raise RuntimeError('selected_python315_required')
    if {name: version(name) for name in adapter.PACKAGES} != adapter.PACKAGES: raise RuntimeError('selected_package_versions_required')
    adapter.owner_binding()
    frozen = adapter.FROZEN
    output = Path(output).resolve()
    if not output.is_relative_to(ROOT/'.local/e1-a1-hosted-profile-qualification'): raise RuntimeError('private_fixture_output_required')
    output.mkdir(mode=0o700, exist_ok=False)
    run_id = 'leave-hosted-'+uuid4().hex; nonce = secrets.token_hex(32)
    owner = frozen/'services/access'
    sys.path[:0] = [str(owner/'tests'), str(owner), str(owner/'hosted'), str(owner/'tools'), str(owner/'identity-migrations')]
    q = load('_leave_hosted_owner_fixture', owner/'tests/qualify_hosted_e1.py')
    q.e1.trusted_reference()
    import httpx
    import psycopg
    from psycopg import sql
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url
    import identity_operator, access_operator
    processes = []; container = None; auth_container = None; provider = None; thread = None; receipts = []
    source_before = adapter.consumer_sources(); stages = {}
    def command(argv, label, env=None, expected=0, cwd=ROOT):
        result = subprocess.run([str(v) for v in argv], capture_output=True, timeout=180,
                                cwd=cwd, env=env)
        log = output/(label+'.log'); log.write_bytes(result.stdout+result.stderr); log.chmod(0o600)
        receipt = output/(label+'.json')
        adapter.save(receipt, {'argv': [str(v) for v in argv], 'exit_code': result.returncode,
                               'output_sha256': adapter.digest(log)})
        assert result.returncode == expected, label+'_failed'
        return result
    def wait(origin):
        for _ in range(100):
            try:
                if httpx.get(origin+'/health', timeout=.5, trust_env=False).status_code == 200: return
            except httpx.HTTPError: pass
            time.sleep(.1)
        raise RuntimeError('fixture_start_failed')
    def inspect(selected, label):
        # Docker's full Config.Env contains credentials. Persist only selected
        # identity, loopback port custody and safe completion fields.
        template = '{"Id":{{json .Id}},"Image":{{json .Image}},"NetworkMode":{{json .HostConfig.NetworkMode}},"NetworkSettings":{"Ports":{{json .NetworkSettings.Ports}}},"State":{"Running":{{json .State.Running}},"ExitCode":{{json .State.ExitCode}},"OOMKilled":{{json .State.OOMKilled}}}}'
        return json.loads(command(['docker', 'inspect', '--format', template, selected], label).stdout)
    def start(path, values, label):
        with socket.socket() as sock: sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]
        log = open(output/(label+'.log'), 'xb')
        process = subprocess.Popen([sys.executable, '-B', '-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', str(port), '--no-access-log', '--log-level', 'warning'], cwd=path,
                                   env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', **values}, stdout=log, stderr=log)
        processes.append((process, log)); origin = 'http://127.0.0.1:'+str(port); wait(origin); return origin
    def stage(name, evidence):
        path = output/(name+'.json')
        adapter.save(path, {'stage': name, 'status': 'passed', 'fixture': target,
                           'execution_tools': ref(output/'execution-tools.json'),
                           'consumer_sources_sha256': adapter.binding(source_before),
                           'observations': adapter.OBSERVATIONS[name], 'evidence': evidence})
        stages[name] = ref(path)
    try:
        password = secrets.token_urlsafe(36)
        env_path = output/'postgres.env'; adapter.save(env_path, 'POSTGRES_PASSWORD='+password+'\n')
        result = command(['docker', 'run', '-d', '--name', run_id, '--label', 'agriplatform.fixture=hosted-e1-20261101', '--label', 'agriplatform.attempt='+run_id,
                          '--label', 'agriplatform.nonce='+nonce, '--env-file', env_path,
                          '-p', '127.0.0.1::5432', '-p', '127.0.0.1::9999', '--pull', 'never', adapter.NATIVE_IMAGE], 'create-native-fixture')
        container = result.stdout.decode().strip()
        inspection = inspect(container, 'native-inspection')
        assert inspection['Id'] == container and inspection['Image'] == adapter.NATIVE_IMAGE
        port = int(inspection['NetworkSettings']['Ports']['5432/tcp'][0]['HostPort'])
        target = {'run_id': run_id, 'container_id': container, 'native_image_id': adapter.NATIVE_IMAGE, 'nonce': nonce, 'port': port}
        admin_url = f'postgresql+psycopg://supabase_admin:{password}@127.0.0.1:{port}/postgres'
        managed_url = make_url(admin_url).set(username='postgres').render_as_string(hide_password=False)
        for _ in range(150):
            try:
                with psycopg.connect(admin_url.replace('postgresql+psycopg:', 'postgresql:'), connect_timeout=1) as c: c.execute('SELECT 1')
                break
            except psycopg.Error: time.sleep(.2)
        else: raise RuntimeError('native_postgres_not_ready')
        # Retained native allocator prerequisite: GoTrue creates its real Auth
        # tables/helpers before the source constructor. Share only this NEW
        # container's network namespace; both published ports bind loopback.
        auth_port = int(inspection['NetworkSettings']['Ports']['9999/tcp'][0]['HostPort'])
        auth_origin = 'http://127.0.0.1:'+str(auth_port); issuer = auth_origin+'/auth/v1'
        with psycopg.connect(admin_url.replace('postgresql+psycopg:', 'postgresql:')) as c:
            c.execute(sql.SQL('ALTER ROLE supabase_auth_admin PASSWORD {}').format(sql.Literal(password)))
        auth_env = {'API_EXTERNAL_URL': auth_origin, 'GOTRUE_API_HOST': '0.0.0.0', 'GOTRUE_API_PORT': '9999',
                    'GOTRUE_DB_DRIVER': 'postgres', 'GOTRUE_DB_DATABASE_URL': 'postgres://supabase_auth_admin:'+password+'@127.0.0.1:5432/postgres',
                    'GOTRUE_SITE_URL': 'http://localhost', 'GOTRUE_JWT_SECRET': secrets.token_urlsafe(48),
                    'GOTRUE_JWT_ISSUER': issuer, 'GOTRUE_JWT_AUD': 'authenticated', 'GOTRUE_DISABLE_SIGNUP': 'false',
                    'GOTRUE_EXTERNAL_EMAIL_ENABLED': 'true', 'GOTRUE_MAILER_AUTOCONFIRM': 'true'}
        auth_env_path = output/'auth.env'; adapter.save(auth_env_path, ''.join(k+'='+v+'\n' for k,v in auth_env.items()))
        auth_container = command(['docker', 'run', '-d', '--name', run_id+'-auth', '--label', 'agriplatform.attempt='+run_id,
                                  '--label', 'agriplatform.nonce='+nonce, '--network', 'container:'+container,
                                  '--env-file', auth_env_path, '--pull', 'never', adapter.AUTH_IMAGE], 'create-auth-fixture').stdout.decode().strip()
        auth_inspection = inspect(auth_container, 'auth-inspection')
        assert auth_inspection['Id'] == auth_container and auth_inspection['Image'] == adapter.AUTH_IMAGE
        assert auth_inspection['NetworkMode'] == 'container:'+container
        python = Path(sys.executable).resolve()
        adapter.save(output/'execution-tools.json', {'python_executable': str(python), 'python_sha256': adapter.digest(python),
                     'python_version': '3.15.0', 'packages': {name: version(name) for name in adapter.PACKAGES},
                     'provider_inspection': ref(output/'auth-inspection.log')})
        wait(auth_origin)
        private = {'schema_version': 1, 'disposable': True, 'kind': 'fresh-supabase17', 'admin_url': admin_url,
                   'managed_url': managed_url, 'container_id': container, 'native_image_id': adapter.NATIVE_IMAGE, 'fixture_nonce': nonce, 'attempt_id': run_id}
        # Owner guard requires a NEW private envelope under its native fixture root.
        envelope_dir = frozen/'.local/hosted-e1'/run_id; envelope_dir.mkdir(mode=0o700)
        envelope = envelope_dir/'private.json'; adapter.save(envelope, private)
        engine = q.source.engine(admin_url)
        with engine.begin() as c:
            c.exec_driver_sql('CREATE SCHEMA hosted_source_fixture; CREATE TABLE hosted_source_fixture.identity(nonce text PRIMARY KEY); REVOKE ALL ON SCHEMA hosted_source_fixture FROM PUBLIC,anon,authenticated,service_role; REVOKE ALL ON hosted_source_fixture.identity FROM PUBLIC,anon,authenticated,service_role')
            c.execute(text('INSERT INTO hosted_source_fixture.identity VALUES(:nonce)'), {'nonce': nonce})
        engine.dispose()
        private = q.load_private(envelope)
        qualification = q.Qualification(private, envelope_dir/'leave-owner-qualification.json')
        try: qualification.run()
        finally:
            qualification.save(); qualification.admin.dispose(); qualification.managed.dispose()
        native = adapter.strict((envelope_dir/'native-connections.json').read_bytes())
        engine = q.source.engine(managed_url)
        with engine.begin() as c:
            q.e1.verify(c, 'head')
            assert list(c.exec_driver_sql('SELECT version_num FROM identity.alembic_version').scalars()) == [adapter.IDENTITY]
            assert list(c.exec_driver_sql('SELECT version_num FROM access.alembic_version').scalars()) == [adapter.ACCESS]
        engine.dispose()
        stage('hosted-history-and-reference', {'owner-native': ref(envelope_dir/'leave-owner-qualification.json'), 'container': ref(output/'native-inspection.log')})
        roles = {role: secrets.token_urlsafe(36) for role in ('access_runtime', 'identity_preferences_runtime', 'identity_operator', 'access_operator', 'leave_migrator', 'leave_runtime')}
        def raw(url): return url.replace('postgresql+psycopg:', 'postgresql:', 1)
        def url(role): return make_url(admin_url).set(username=role, password=roles.get(role) or make_url(native[role+'_url']).password).render_as_string(hide_password=False)
        with psycopg.connect(raw(admin_url), autocommit=True) as c:
            # This cluster was uniquely allocated above; no shared/global role is touched.
            for role, secret in roles.items():
                if role.startswith('leave_'): c.execute(sql.SQL('CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS').format(sql.Identifier(role)))
                c.execute(sql.SQL('ALTER ROLE {} PASSWORD {}').format(sql.Identifier(role), sql.Literal(secret)))
            c.execute('CREATE ROLE leave_owner NOLOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS')
            c.execute('GRANT leave_owner TO leave_migrator; CREATE SCHEMA leave AUTHORIZATION leave_owner; GRANT USAGE,CREATE ON SCHEMA leave TO leave_migrator; GRANT USAGE ON SCHEMA leave TO leave_runtime')
        def migrate(label, role='leave_migrator', expected=0):
            evidence = output/label; evidence.mkdir(mode=0o700)
            return command([sys.executable, '-B', ROOT/'apps/leave/api/migrate.py'], label,
                           {'PATH': '/usr/bin:/bin', 'LEAVE_MIGRATION_DATABASE_URL': url(role), 'MIGRATION_EVIDENCE_DIR': str(evidence)}, expected, ROOT/'apps/leave/api')
        migrate('leave-upgrade'); migrate('leave-repeat'); migrate('leave-failure', 'leave_runtime', 1)
        failed = adapter.strict((output/'leave-failure/migrations.json').read_bytes())
        assert failed['complete'] is False and failed['outcome_requires_reconciliation'] is True
        from release import coordinate
        activation = []
        def fail(_): raise RuntimeError('observed_owned_migration_failure')
        blocked = coordinate(['leave'], fail, lambda: activation.append(True))
        assert blocked['activated'] is False and not activation
        adapter.save(output/'activation-blocked.json', blocked)
        migrate('leave-recovery')
        with psycopg.connect(raw(url('leave_migrator'))) as c:
            c.execute('SET LOCAL ROLE leave_owner')
            assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone() == ('0002_selection',)
        stage('leave-migration-failure-repeat-recovery', {name: ref(output/name/'migrations.json') for name in ('leave-upgrade', 'leave-repeat', 'leave-failure', 'leave-recovery')} | {'blocked': ref(output/'activation-blocked.json')})
        subjects = []
        with httpx.Client(timeout=10, trust_env=False) as client:
            for _ in range(2):
                email, secret = 'leave-hosted-'+uuid4().hex+'@example.invalid', secrets.token_urlsafe(36)
                signup = client.post(auth_origin+'/signup', json={'email': email, 'password': secret})
                assert signup.status_code in (200, 201)
                signin = client.post(auth_origin+'/token?grant_type=password', json={'email': email, 'password': secret})
                assert signin.status_code == 200
                subjects.append(signin.json())
        adapter.save(output/'provider-subjects-private.json', subjects)
        executor = str(uuid4()); accounts = [value['user']['id'] for value in subjects]; orgs = [str(uuid4()), str(uuid4())]
        tokens = [value['access_token'] for value in subjects]
        sessions = [json.loads(base64.urlsafe_b64decode(token.split('.')[1]+'='*(-len(token.split('.')[1])%4)))['session_id'] for token in tokens]
        with psycopg.connect(raw(admin_url)) as c:
            c.execute('SET LOCAL ROLE identity_migrator')
            c.execute("INSERT INTO identity.actor(id,kind,display_name,created_by,updated_by) VALUES(%s,'service','Synthetic Leave operator',%s,%s)", (executor, executor, executor))
            c.execute("INSERT INTO identity.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by) VALUES('identity_operator',%s,true,%s,%s)", (executor, executor, executor))
            for org in orgs: c.execute('INSERT INTO identity.org(id,name,slug) VALUES(%s,%s,%s)', (org, 'Synthetic Leave '+org, 'leave-'+org))
            for account in accounts:
                c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator','account_actor.ensure','platform',%s,true,%s,%s)", (uuid4(), account, executor, executor))
                for org in orgs: c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,org_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator','membership.join','organization',%s,%s,true,%s,%s)", (uuid4(), org, account, executor, executor))
            c.execute('RESET ROLE; SET LOCAL ROLE access_migrator')
            c.execute("INSERT INTO access.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by) VALUES('access_operator',%s,true,%s,%s)", (executor, executor, executor))
            for cmd in ('application.register', 'permission.register', 'entry_permission.register', 'application.set_enabled'):
                c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,application_id,enabled,created_by,updated_by) VALUES(%s,'access_operator',%s,'platform','leave',true,%s,%s)", (uuid4(), cmd, executor, executor))
            for org in orgs:
                c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,enabled,created_by,updated_by) VALUES(%s,'access_operator','organization_application.configure','organization',%s,'leave',true,%s,%s)", (uuid4(), org, executor, executor))
                for account in accounts: c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'access_operator','grant.assign','organization',%s,'leave',%s,true,%s,%s)", (uuid4(), org, account, executor, executor))
        def operate(owner_name, cmd, payload, org=None):
            doc = {'schema_version': 1, 'operation_id': str(uuid4()), 'command': cmd, 'scope': {'kind': 'organization', 'org_id': org} if org else {'kind': 'platform'}, 'payload': payload, 'reason_code': 'synthetic_fixture', 'evidence_ref': 'fixture:'+run_id}
            db = create_engine(url(owner_name+'_operator'), hide_parameters=True)
            try:
                with db.connect() as c: result = (identity_operator if owner_name == 'identity' else access_operator).execute(c, json.dumps(doc).encode())
            finally: db.dispose()
            receipts.append({'command': doc, 'receipt': json.loads(json.dumps(asdict(result), default=str))}); return result
        actors = {}
        for account in accounts:
            actors[account] = str(operate('identity', 'account_actor.ensure', {'account_id': account, 'actor_id': str(uuid4()), 'display_name': 'Synthetic Leave account', 'expected_absent': True}).result.target.actor_id)
            for org in orgs:
                receipt = operate('identity', 'membership.join', {'account_id': account, 'expected_previous_membership_id': None, 'is_owner': False}, org)
                if account == accounts[0]:
                    if org == orgs[0]: first_member = str(receipt.result.target.membership_id)
        operate('access', 'application.register', {'app_id': 'leave', 'expected_absent': True})
        permission = 'leave.request.own.read'
        operate('access', 'permission.register', {'app_id': 'leave', 'permission': permission, 'scope_kind': 'organization', 'expected_absent': True})
        operate('access', 'entry_permission.register', {'app_id': 'leave', 'permission': permission, 'expected_absent': True})
        operate('access', 'application.set_enabled', {'app_id': 'leave', 'enabled': True, 'expected_revision': '1'})
        for org in orgs: operate('access', 'organization_application.configure', {'app_id': 'leave', 'enabled': True, 'expected_absent': True}, org)
        operate('access', 'grant.assign', {'account_id': accounts[0], 'membership_id': first_member, 'permission': permission, 'expected_absent': True}, orgs[0])
        adapter.save(output/'owner-command-receipts.json', receipts)
        # Transparent prefix transport only; genuine local GoTrue responses and
        # native session rows remain unchanged. No authentication result is mocked.
        class Provider(BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_GET(self):
                response = httpx.get(auth_origin+'/user', headers={'Authorization': self.headers.get('Authorization', '')}, timeout=5, trust_env=False)
                self.send_response(response.status_code); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(response.content)
        provider = ThreadingHTTPServer(('127.0.0.1', 0), Provider)
        provider_origin = 'http://127.0.0.1:'+str(provider.server_port)
        thread = threading.Thread(target=provider.serve_forever, daemon=True); thread.start()
        key, session_key, preferences_key = [secrets.token_urlsafe(40) for _ in range(3)]
        access_env = {'ACCESS_DATABASE_URL': url('access_runtime'), 'CAPABILITY_ACCESS_DATABASE_URL': url('access_runtime'), 'SUPABASE_URL': provider_origin, 'SUPABASE_ANON_KEY': 'synthetic-public-key', 'LEAVE_SERVICE_KEY': key, 'LEAVE_CURRENT_SESSION_SERVICE_KEY': session_key, 'IDENTITY_PREFERENCES_SERVICE_KEY': preferences_key, 'IDENTITY_PREFERENCES_DATABASE_URL': url('identity_preferences_runtime'), 'IDENTITY_CURRENT_SESSION_DATABASE_URL': raw(native['identity_current_session_runtime_url']), 'IDENTITY_CURRENT_SESSION_AUTH_URL': auth_origin, 'IDENTITY_CURRENT_SESSION_ISSUER': issuer, 'IDENTITY_CURRENT_SESSION_AUDIENCE': 'authenticated', 'IDENTITY_CURRENT_SESSION_POLICY': 'supabase-auth-2.197.0-default'}
        access = start(owner, access_env, 'hosted-access')
        leave = start(ROOT/'apps/leave/api', {'LEAVE_DATABASE_URL': url('leave_runtime'), 'LEAVE_ACCESS_ORIGIN': access, 'LEAVE_SERVICE_KEY': key, 'LEAVE_CURRENT_SESSION_SERVICE_KEY': session_key, 'LEAVE_PREFERENCES_SERVICE_KEY': preferences_key}, 'leave-api')
        headers = {'Authorization': 'Bearer '+tokens[0]}; org = orgs[0]; operation = str(uuid4())
        with httpx.Client(timeout=10, trust_env=False) as client:
            admitted = client.get(leave+'/v1/me/organizations', headers=headers)
            adapter.save(output/'http-admission-status.json', {'status': admitted.status_code, 'expected': 200})
            assert admitted.status_code == 200 and [row['org_id'] for row in admitted.json()['organizations']] == [org]
            selected = client.post(leave+f'/v1/organizations/{org}/context/selection', headers=headers, json={'operation_id': operation})
            assert selected.status_code == 200
            assert client.post(leave+f'/v1/organizations/{org}/context/selection', headers=headers, json={'operation_id': operation}).json() == selected.json()
            with psycopg.connect(raw(admin_url)) as c:
                rows = c.execute('SELECT event_type,event_version,membership_id FROM leave.organization_selection WHERE org_id=%s AND actor_id=%s AND operation_id=%s', (org, actors[accounts[0]], operation)).fetchall()
                assert rows == [('leave.organization_context_selected', 1, int(first_member))]
            adapter.save(output/'http-selection.json', {'admission': admitted.json(), 'selection': selected.json(), 'audit': rows})
            stage('leave-admission-selection-audit', {'http-and-audit': ref(output/'http-selection.json'), 'owner-commands': ref(output/'owner-command-receipts.json')})
            session = client.post(access+'/v2/identity/current-session', headers=headers|{'X-Service-Key': session_key}); assert session.status_code == 200
            language = client.get(leave+'/v1/me/preferences/language', headers=headers); assert language.status_code == 200
            changed = client.put(leave+'/v1/me/preferences/language', headers=headers, json={'operation_id': str(uuid4()), 'expected_revision': language.json()['revision'], 'preferred_locale': 'pt'})
            assert changed.status_code == 200 and changed.json()['preferred_locale'] == 'pt'
            wrong_key = client.post(access+'/v2/identity/current-session', headers=headers|{'X-Service-Key': key}); assert wrong_key.status_code == 403
            cross_scope = client.post(leave+f'/v1/organizations/{orgs[1]}/context/selection', headers=headers, json={'operation_id': str(uuid4())}); assert cross_scope.status_code == 403
            with psycopg.connect(raw(url('leave_runtime'))) as c:
                try: c.execute('SELECT * FROM identity.users')
                except psycopg.Error as error: assert error.sqlstate == '42501'
                else: raise AssertionError('cross_owner_table_read_allowed')
            adapter.save(output/'denials.json', {'wrong_key_status': wrong_key.status_code, 'cross_scope_status': cross_scope.status_code, 'cross_owner_sqlstate': '42501'})
            stage('dedicated-key-and-cross-scope-denial', {'actual-denials': ref(output/'denials.json')})
            logout = client.post(auth_origin+'/logout?scope=local', headers=headers); assert logout.status_code in (200, 204)
            revoked = client.get(leave+'/v1/me/organizations', headers=headers); assert revoked.status_code == 401
            adapter.save(output/'session-preferences.json', {'session': session.json(), 'preferences': changed.json(), 'revoked_session_status': revoked.status_code, 'provider_image': adapter.AUTH_IMAGE, 'scope': 'genuine isolated GoTrue with synthetic accounts and actual hosted native owner/session storage; no Microsoft proof'})
            stage('current-session-and-preferences', {'http': ref(output/'session-preferences.json')})
        assert adapter.consumer_sources() == source_before
        adapter.owner_binding()
        proof = {'schema_version': 1, 'profile': adapter.PROFILE, 'identity_revision': adapter.IDENTITY, 'access_revision': adapter.ACCESS,
                 'owner_reference_sha256': adapter.REFERENCE, 'source_binding_sha256': adapter.SOURCE_BINDING, 'consumer_sources': source_before, 'stages': stages}
    finally:
        if not cleanup_owned(processes, provider, thread, ((auth_container, 'auth'), (container, 'native')), command, inspect, output):
            raise RuntimeError('owned_shutdown_requires_investigation')
    adapter.save(output/'qualification.json', proof)
    print(json.dumps({'status': 'passed', 'qualification': str(output/'qualification.json'), 'scope': 'isolated hosted owners and Leave HTTP; production activation/provider/device proof open'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--output', required=True)
    main(parser.parse_args().output)
