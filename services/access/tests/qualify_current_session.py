"""Fresh guarded GoTrue/Identity session qualification; retained fixtures are read-only.

Run with the qualified owner Python and --output under platform/deployment/.local/
e1-current-session/. The selected synthetic source is cloned once. Failed attempts,
credentials and logs remain private; only the freshly owned GoTrue container is removed.
"""
import argparse
import asyncio
import base64
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from uuid import uuid4, UUID

import httpx
import psycopg
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[3]
ACCESS = ROOT/'services/access'
sys.path[:0] = [str(ACCESS), str(ACCESS/'tests'), str(ACCESS/'identity-migrations'),
               str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard, RUN
from private_json import read_private_json, write_new_private_json

IMAGE = 'public.ecr.aws/supabase/gotrue@sha256:839f529492d116b4e8b7777c953a27c381d34c15a744b1bcefde5eefaa1f9f9f'
IMAGE_ID = 'sha256:1181bff5ba4ce440013a63cef9f4cf13024c432d705c9b1fbc9e5b949e852f48'
AUTH_BASELINE_SHA256 = '4c3ab2565f2836d8fa0a54fd9d153facaee0c4c6258fa0a794c93446ddc10f71'
ATTACHED_PROVIDER = None
RUNTIME = 'identity_current_session_runtime'
OWNER = 'identity_current_session_owner'


def raw(url): return url.replace('postgresql+psycopg://', 'postgresql://', 1)


def private(path, value):
    write_new_private_json(path, value)


def command(argv, out, label, *, environment=None, cwd=ROOT, expected=0):
    result = subprocess.run([str(value) for value in argv], cwd=cwd, env=environment,
                            capture_output=True, timeout=120)
    log = out/(label + '.log')
    with log.open('xb') as handle:
        handle.write(b'container inspection omitted; credential custody is separate\n' if str(argv[0]) == 'docker' and str(argv[1]) == 'inspect' else result.stdout + result.stderr)
    private(out/(label + '.json'), {'argv': [str(value) for value in argv], 'exit_code': result.returncode,
                                  'log_sha256': sha256(log.read_bytes()).hexdigest()})
    assert result.returncode == expected, label + '_failed_see_private_log'
    return result


def mint(secret, issuer, **claims):
    encode = lambda value: base64.urlsafe_b64encode(json.dumps(value, separators=(',', ':')).encode()).rstrip(b'=').decode()
    value = encode({'alg': 'HS256', 'typ': 'JWT'}) + '.' + encode({
        'iss': issuer, 'aud': 'authenticated', 'role': 'service_role', 'iat': int(time.time()),
        'exp': int(time.time()) + 3600, **claims})
    return value + '.' + base64.urlsafe_b64encode(hmac.digest(secret.encode(), value.encode(), 'sha256')).rstrip(b'=').decode()


def source_hashes():
    files = list(ACCESS.glob('current_session_*.py')) + [ACCESS/'file_cleanup_native.py', ACCESS/'file_cleanup_preflight.py', ACCESS/'main.py', Path(__file__), ACCESS/'tests/test_current_session.py', ACCESS/'tests/test_file_cleanup_proof.py', ACCESS/'tests/prepare_file_cleanup_reference.py']
    files += list((ACCESS/'identity-migrations').glob('*.py')) + list((ACCESS/'identity-migrations/versions').glob('*.py'))
    files += list((ACCESS/'tools').glob('prepare_identity_session_*.sql'))
    files += [ACCESS/'deployment/verify_runtime.py',ACCESS/'deployment/package_runtime.py',ACCESS/'deployment/Dockerfile',ACCESS/'deployment/Dockerfile.dockerignore',ACCESS/'deployment/manifest.json',ACCESS/'openapi.json',ACCESS/'contracts/generated/types.gen.ts',ROOT/'platform/deployment/release.py']
    return {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in sorted(files)}


def inspect_owned(frame, out, label):
    native = json.loads(command(['docker', 'inspect', frame['container']], out, label).stdout)[0]
    assert native['Id'] == frame['container_id'] and native['Image'] == IMAGE_ID, 'provider_identity_changed'
    assert native['Config']['Labels']['agriplatform.current-session'] == frame['nonce'], 'provider_custody_changed'
    assert native['Config']['Labels']['agriplatform.run'] == RUN, 'provider_run_changed'
    assert native['HostConfig']['RestartPolicy']['Name'] == 'no' and not native['Mounts'], 'provider_mount_or_restart'
    assert native['HostConfig']['LogConfig']['Type'] == 'none', 'provider_logging_enabled'
    assert native['NetworkSettings']['Networks'][frame['network']]['NetworkID'] == frame['network_id'], 'provider_network_changed'
    if native['State']['Running']:
        assert native['NetworkSettings']['Ports']['9999/tcp'] == [{'HostIp': '127.0.0.1', 'HostPort': frame['port']}], 'provider_ingress_changed'
    return native


def upgrade(url, out, label, *, predecessor=False, expected=0):
    source = ROOT/'platform/deployment/.local/e1-session-coordinator/preimplementation-source' if predecessor else ROOT
    environment = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'PYTHONDONTWRITEBYTECODE': '1',
                   'IDENTITY_MIGRATION_DATABASE_URL': url}
    return command([sys.executable, '-I', '-B', '-m', 'alembic', '-c', source/'services/access/identity-alembic.ini',
                    'upgrade', 'head'], out, label, environment=environment, cwd=source, expected=expected)


def prepare(args):
    provider_cpus=getattr(args,'provider_cpus',1)
    assert type(provider_cpus) is int and provider_cpus in (1,2),'provider_cpus_invalid'
    provider_pool_size=getattr(args,'provider_pool_size',None)
    assert provider_pool_size is None or type(provider_pool_size) is int and provider_pool_size==20,'provider_pool_size_invalid'
    os.umask(0o077)
    target, run_path = guard()
    out = Path(args.output).resolve()
    assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-current-session') and not out.exists(), 'output_must_be_new'
    out.mkdir(parents=True, mode=0o700)
    private(out/'sources-before.json', source_hashes())
    source = read_private_json(ROOT/'.local/e1-people-20261027/positive-people-private/fixture.json')
    admin = make_url(source['urls']['admin'])
    assert (admin.username, admin.host, admin.port, admin.database) == ('supabase_admin', '127.0.0.1', 55582, 'pep_88a737ddad7b_637fdaa0'), 'source_not_approved'
    assert not admin.query, 'source_selectors_invalid'
    nonce = uuid4().hex
    database = 'ids_88a737ddad7b_' + nonce[:8]
    urls = {name: make_url(value).set(database=database).render_as_string(hide_password=False)
            for name, value in source['urls'].items()}
    frame = {'database': database, 'template': admin.database, 'urls': urls,
             'nonce': nonce, 'container': 'e1-current-session-' + nonce[:16],
             'network': None, 'network_id': None, 'container_id': None, 'port': None,
             'secret': secrets.token_urlsafe(48), 'provider_role': 'e1_session_provider_' + nonce[:12],
             'provider_password': secrets.token_urlsafe(36)}
    private(out/'private-initial.json', frame)
    with psycopg.connect(raw(source['urls']['admin']), autocommit=True) as connection:
        assert connection.execute('SELECT version_num FROM identity.alembic_version').fetchall() == [('identity_0027',)], 'source_head_changed'
        connection.execute(sql.SQL('CREATE DATABASE {} WITH TEMPLATE {} OWNER postgres').format(sql.Identifier(database), sql.Identifier(admin.database)))
    # Global roles are created only once with new, custody-marked names. On retry,
    # retained credentials/memberships are verified and never reset.
    custody = ROOT/'platform/deployment/.local/e1-current-session-role-custody.json'
    if custody.exists():
        roles = read_private_json(custody)
    else:
        assert not getattr(args,'reuse_cluster_roles',False),'existing_session_custody_required'
        roles = {name: secrets.token_urlsafe(36) for name in ('identity_actor_display_runtime', RUNTIME)}
        private(custody, roles)
    with psycopg.connect(raw(urls['admin']), autocommit=True) as connection:
        for name in ('identity_actor_display_runtime',):
            found = connection.execute("SELECT shobj_description(oid,'pg_authid') FROM pg_roles WHERE rolname=%s", (name,)).fetchone()
            if found: assert found == ('e1-current-session:' + RUN,), 'role_custody_invalid'
            else:
                assert not getattr(args,'reuse_cluster_roles',False),'existing_session_role_required'
                connection.execute(sql.SQL('CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}').format(sql.Identifier(name), sql.Literal(roles[name])))
                connection.execute(sql.SQL('COMMENT ON ROLE {} IS {}').format(sql.Identifier(name), sql.Literal('e1-current-session:' + RUN)))
    # The source's minimal Auth fixture is expanded from the selected provider's
    # exact initial schema before GoTrue applies its real historical migrations.
    baseline = Path(args.auth_baseline).resolve()
    assert baseline.is_relative_to(ROOT/'platform/deployment/.local/e1-session-coordinator'), 'baseline_custody_invalid'
    assert sha256(baseline.read_bytes()).hexdigest()==AUTH_BASELINE_SHA256,'pinned_provider_baseline_changed'
    private(out/'provider-baseline-source.json', {'path': str(baseline.relative_to(ROOT)), 'sha256': sha256(baseline.read_bytes()).hexdigest()})
    with psycopg.connect(raw(urls['admin']), autocommit=True) as connection:
        connection.execute(sql.SQL('CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}').format(sql.Identifier(frame['provider_role']), sql.Literal(frame['provider_password'])))
        connection.execute(sql.SQL('COMMENT ON ROLE {} IS {}').format(sql.Identifier(frame['provider_role']), sql.Literal('e1-current-session:' + nonce)))
        connection.execute(sql.SQL('GRANT CREATE ON DATABASE {} TO {}').format(sql.Identifier(database), sql.Identifier(frame['provider_role'])))
        connection.execute(sql.SQL('ALTER SCHEMA auth OWNER TO {}').format(sql.Identifier(frame['provider_role'])))
        connection.execute(sql.SQL('ALTER TABLE auth.users OWNER TO {}').format(sql.Identifier(frame['provider_role'])))
        # The clone's synthetic Auth helper routines precede genuine provider
        # initialization; only their owner-local definitions may be replaced.
        for signature, in connection.execute("SELECT oid::regprocedure::text FROM pg_proc WHERE pronamespace='auth'::regnamespace").fetchall():
            connection.execute(sql.SQL('ALTER FUNCTION {} OWNER TO {}').format(sql.SQL(signature), sql.Identifier(frame['provider_role'])))
        # Derive only missing baseline columns from a temporary table created by
        # the pinned upstream statement, preserving the cloned table and its FKs.
        connection.execute('CREATE SCHEMA session_auth_baseline')
        statement = baseline.read_text().replace('{{ index .Options "Namespace" }}', 'auth')
        start = statement.index('CREATE TABLE IF NOT EXISTS auth.users')
        end = statement.index(';', start)
        definition = statement[start:end + 1].replace('auth.users', 'session_auth_baseline.users', 1)
        connection.execute(definition)
        columns = connection.execute("SELECT a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,pg_get_expr(d.adbin,d.adrelid) FROM pg_attribute a LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum WHERE a.attrelid='session_auth_baseline.users'::regclass AND a.attnum>0 AND NOT a.attisdropped ORDER BY a.attnum").fetchall()
        existing = {row[0] for row in connection.execute("SELECT attname FROM pg_attribute WHERE attrelid='auth.users'::regclass AND attnum>0 AND NOT attisdropped")}
        for name, kind, required, default in columns:
            if name in existing: continue
            # Existing synthetic rows have no provider login; newly required
            # columns are nullable until GoTrue's normal migrations establish it.
            connection.execute(sql.SQL('ALTER TABLE auth.users ADD COLUMN {} {}').format(sql.Identifier(name), sql.SQL(kind)))
            if default is not None:
                connection.execute(sql.SQL('ALTER TABLE auth.users ALTER COLUMN {} SET DEFAULT {}').format(sql.Identifier(name), sql.SQL(default)))
        connection.execute('DROP SCHEMA session_auth_baseline CASCADE')
        # These synthetic-source columns postdate00. Preserve their values and
        # grants under explicit temporary names so GoTrue executes its genuine
        # later migrations instead of fabricating provider history.
        legacy_grants = connection.execute("SELECT a.attname,pg_get_userbyid(x.grantee),x.privilege_type,x.is_grantable FROM pg_attribute a,LATERAL aclexplode(a.attacl) x WHERE a.attrelid='auth.users'::regclass AND a.attname IN ('deleted_at','email_confirmed_at','banned_until','is_anonymous')").fetchall()
        private(out/'legacy-auth-column-grants.json', [list(row) for row in legacy_grants])
        for name in ('deleted_at','email_confirmed_at','banned_until','is_anonymous'):
            connection.execute(sql.SQL('ALTER TABLE auth.users RENAME COLUMN {} TO {}').format(sql.Identifier(name), sql.Identifier('fixture_legacy_' + name)))
    # Revalidate selected immutable image, actual network and loopback port before
    # starting this one new provider. Do not change retained Auth configuration.
    import native_cli, dev
    frame['network'] = dev.project_identity(target, RUN) + '-network'
    frame['network_id'] = native_cli.network(target, RUN, False, run_path)
    image = json.loads(command(['docker', 'image', 'inspect', IMAGE], out, 'image-inspect').stdout)[0]
    assert image['Id'] == IMAGE_ID and image['Architecture'] == 'amd64', 'provider_image_changed'
    provider_url = admin.set(username=frame['provider_role'], password=frame['provider_password'],
        host='supabase_db_' + dev.project_identity(target, RUN), port=5432, database=database,
        drivername='postgresql', query={'sslmode': 'disable', 'search_path': 'auth,extensions,public'}).render_as_string(hide_password=False)
    # Optional first-consumer expiry qualification; existing session-owner runs
    # retain their exact one-hour default. This affects only this fresh provider.
    jwt_expiry=getattr(args,'jwt_expiry_seconds',3600)
    assert type(jwt_expiry) is int and 60<=jwt_expiry<=3600,'fixture_jwt_expiry_invalid'
    frame['jwt_expiry_seconds']=jwt_expiry
    environment = {'GOTRUE_API_HOST': '0.0.0.0', 'GOTRUE_API_PORT': '9999', 'API_EXTERNAL_URL': 'http://127.0.0.1:9999',
        'GOTRUE_SITE_URL': 'http://127.0.0.1:9999', 'GOTRUE_DB_DRIVER': 'postgres', 'GOTRUE_DB_DATABASE_URL': provider_url,
        'GOTRUE_DB_NAMESPACE': 'auth', 'GOTRUE_DB_MIGRATIONS_PATH': '/usr/local/etc/auth/migrations', 'GOTRUE_JWT_SECRET': frame['secret'], 'GOTRUE_JWT_AUD': 'authenticated',
        'GOTRUE_JWT_ISSUER': 'https://current-session.example.invalid/' + nonce, 'GOTRUE_JWT_EXP': str(jwt_expiry),
        'GOTRUE_DISABLE_SIGNUP': 'true', 'GOTRUE_EXTERNAL_EMAIL_ENABLED': 'true',
        'GOTRUE_MAILER_AUTOCONFIRM': 'false', 'GOTRUE_LOG_LEVEL': 'fatal',
        'GOTRUE_SECURITY_REFRESH_TOKEN_ROTATION_ENABLED': 'true',
        'GOTRUE_SESSIONS_SINGLE_PER_USER': 'false'}
    if provider_pool_size is not None:environment.update(GOTRUE_DB_MAX_POOL_SIZE=str(provider_pool_size),GOTRUE_DB_MAX_IDLE_POOL_SIZE=str(provider_pool_size))
    envfile = out/'provider.env'
    with envfile.open('x') as handle: handle.write(''.join(name + '=' + value + '\n' for name, value in environment.items()))
    frame['issuer'] = environment['GOTRUE_JWT_ISSUER']
    provider_ports=['-p','127.0.0.1::8000'] if args.image else []
    command(['docker', 'create', *(['--pull=never'] if getattr(args,'reuse_cluster_roles',False) else []),
             '--name', frame['container'], '--label', 'agriplatform.current-session=' + nonce,
             '--label', 'agriplatform.run=' + RUN, '--network', frame['network'], '--restart', 'no', '--log-driver', 'none',
             '--memory', '256m', '--cpus', str(provider_cpus), '--pids-limit', '128', '--security-opt', 'no-new-privileges',
             '--env-file', envfile, '-p', '127.0.0.1::9999', *provider_ports, IMAGE], out, 'provider-create')
    global ATTACHED_PROVIDER
    ATTACHED_PROVIDER = subprocess.Popen(['docker','start','-a',frame['container']], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    time.sleep(3)
    if ATTACHED_PROVIDER.poll() is not None:
        diagnostic = ATTACHED_PROVIDER.communicate(timeout=2)[0][:65536].decode('utf-8', errors='replace')
        import re
        state = re.search(r'SQLSTATE ([0-9A-Z]{5})', diagnostic)
        categories = [word for word in ('config','database','migration','permission denied','connection refused','password authentication','no such file','schema','search_path') if word in diagnostic.lower()]
        # Raw provider diagnostics are never persisted, even on startup failure.
        schema = re.search(r'permission denied for schema (auth|public|extensions)\b', diagnostic)
        private(out/'provider-startup-failure.json', {'exit_code': ATTACHED_PROVIDER.returncode, 'sqlstate': state.group(1) if state else None, 'categories': categories, 'schema': schema.group(1) if schema else None, 'owner_required': 'must be owner' in diagnostic.lower()})
        raise AssertionError('provider_startup_failed_safe_classification_retained')
    inspected = json.loads(command(['docker', 'inspect', frame['container']], out, 'provider-initial-inspect').stdout)[0]
    frame['container_id'] = inspected['Id']
    frame['port'] = inspected['NetworkSettings']['Ports']['9999/tcp'][0]['HostPort']
    frame['origin'] = 'http://127.0.0.1:' + frame['port']
    if args.image:frame['packaged_port']=inspected['NetworkSettings']['Ports']['8000/tcp'][0]['HostPort']
    private(out/'private.json', frame)
    inspect_owned(frame, out, 'provider-custody')
    return out, frame, roles


def qualify(args):
    out, frame, roles = prepare(args)
    checks = []
    stopped = False
    try:
        with httpx.Client(timeout=2, trust_env=False) as client:
            for _ in range(100):
                try:
                    if client.get(frame['origin'] + '/health').status_code == 200: break
                except httpx.HTTPError: pass
                time.sleep(.1)
            else: raise AssertionError('fresh_provider_not_ready')
            checks.append('fresh-image-bound-provider-ready-on-clone')
            with psycopg.connect(raw(frame['urls']['admin']), autocommit=True) as connection:
                connection.execute(sql.SQL('REVOKE CREATE ON DATABASE {} FROM {}').format(sql.Identifier(frame['database']), sql.Identifier(frame['provider_role'])))
                for name in ('deleted_at','email_confirmed_at','banned_until','is_anonymous'):
                    connection.execute(sql.SQL('UPDATE auth.users SET {}={}').format(sql.Identifier(name), sql.Identifier('fixture_legacy_' + name)))
                for name, recipient, privilege, grantable in read_private_json(out/'legacy-auth-column-grants.json'):
                    connection.execute(sql.SQL('GRANT {}({}) ON auth.users TO {}' + (' WITH GRANT OPTION' if grantable else '')).format(sql.SQL(privilege), sql.Identifier(name), sql.Identifier(recipient)))
                for name in ('deleted_at','email_confirmed_at','banned_until','is_anonymous'):
                    connection.execute(sql.SQL('ALTER TABLE auth.users DROP COLUMN {}').format(sql.Identifier('fixture_legacy_' + name)))
            admin_token = mint(frame['secret'], frame['issuer'])
            subjects = []
            for index in range(2):
                password = secrets.token_urlsafe(32)
                email = 'session-' + frame['nonce'] + '-' + str(index) + '@example.invalid'
                response = client.post(frame['origin'] + '/admin/users', headers={'Authorization': 'Bearer ' + admin_token},
                    json={'email': email, 'password': password, 'email_confirm': True})
                assert response.status_code == 200, 'synthetic_provider_user_creation_failed'
                account = response.json()['id']
                response = client.post(frame['origin'] + '/token?grant_type=password', json={'email': email, 'password': password})
                assert response.status_code == 200 and response.json()['user']['id'] == account, 'normal_password_signin_failed'
                subjects.append({'account': account, 'email': email, 'password': password, **response.json()})
            private(out/'subjects-private.json', subjects)
            with psycopg.connect(raw(frame['urls']['admin']), autocommit=True) as connection:
                exists = connection.execute("SELECT shobj_description(oid,'pg_authid') FROM pg_roles WHERE rolname=%s", (RUNTIME,)).fetchone()
                if exists:
                    assert exists == ('e1-current-session:' + RUN,), 'runtime_role_custody_invalid'
                    assert connection.execute("SELECT shobj_description(oid,'pg_authid') FROM pg_roles WHERE rolname=%s", (OWNER,)).fetchone() == ('e1-current-session:' + RUN,), 'owner_role_custody_invalid'
                else:
                    connection.execute((ACCESS/'tools/prepare_identity_session_roles.sql').read_text())
                    connection.execute(sql.SQL('ALTER ROLE {} PASSWORD {}').format(sql.Identifier(RUNTIME), sql.Literal(roles[RUNTIME])))
                    for name in (OWNER, RUNTIME):
                        connection.execute(sql.SQL('COMMENT ON ROLE {} IS {}').format(sql.Identifier(name), sql.Literal('e1-current-session:' + RUN)))
                connection.execute((ACCESS/'tools/prepare_identity_session_auth.sql').read_text())
            # Actual missing-routine failure under the restricted login precedes29.
            runtime_url = make_url(frame['urls']['admin']).set(username=RUNTIME, password=roles[RUNTIME]).render_as_string(hide_password=False)
            with psycopg.connect(raw(frame['urls']['admin'])) as connection:
                connection.execute(sql.SQL('GRANT USAGE ON SCHEMA identity TO {}').format(sql.Identifier(RUNTIME)))
            try:
                with psycopg.connect(raw(runtime_url)) as connection:
                    connection.execute('SELECT identity.current_session(%s,%s)', (subjects[0]['account'], uuid4()))
            except psycopg.errors.UndefinedFunction as failure:
                private(out/'native-red.json', {'sqlstate': failure.sqlstate, 'actual_login': RUNTIME})
            else: raise AssertionError('native_acceptance_RED_not_observed')
            finally:
                with psycopg.connect(raw(frame['urls']['admin'])) as connection:
                    connection.execute(sql.SQL('REVOKE USAGE ON SCHEMA identity FROM {}').format(sql.Identifier(RUNTIME)))
            # Record the new owner reference by exact rollback-only migration
            # execution; earlier migration/reference bytes remain unchanged.
            from alembic.migration import MigrationContext
            from alembic.operations import Operations
            import importlib.util
            import identity_session_catalog as catalog
            module_spec = importlib.util.spec_from_file_location('_session29', ACCESS/'identity-migrations/versions/0029_current_session.py')
            migration = importlib.util.module_from_spec(module_spec)
            module_spec.loader.exec_module(migration)
            engine = create_engine(frame['urls']['identity'], hide_parameters=True)
            try:
                with engine.connect() as connection:
                    transaction = connection.begin()
                    try:
                        # Exact unchanged28 runs first in this rollback-only
                        # observation, fully verifying27 and its own postcondition.
                        prior_spec = importlib.util.spec_from_file_location('_session28', ACCESS/'identity-migrations/versions/0028_actor_displays.py')
                        prior = importlib.util.module_from_spec(prior_spec)
                        prior_spec.loader.exec_module(prior)
                        with Operations.context(MigrationContext.configure(connection)):
                            prior.upgrade()
                            migration.upgrade()
                        reference = catalog.reference_document(connection)
                    finally: transaction.rollback()
            finally: engine.dispose()
            reference['_generated'] = 'GENERATED by tests/qualify_current_session.py; rollback-only exact28 then29 on verified27; never hand-edit'
            reference_path = ACCESS/'identity-migrations/current-session-reference.json'
            if reference_path.exists():
                assert json.loads(reference_path.read_text()) == reference, 'session_reference_changed'
            else:
                with reference_path.open('x') as handle: handle.write(json.dumps(reference, sort_keys=True, indent=2) + '\n')
            digest = sha256(reference_path.read_bytes()).hexdigest()
            support = ACCESS/'identity-migrations/identity_session_catalog.py'
            content = support.read_text()
            if 'REFERENCE_SHA256 = None' in content:
                support.write_text(content.replace('REFERENCE_SHA256 = None', 'REFERENCE_SHA256 = ' + repr(digest)))
                catalog.REFERENCE_SHA256 = digest
            else: assert catalog.REFERENCE_SHA256 == digest, 'session_reference_pin_changed'
            private(out/'reference29-source-execution.json', {'reference_sha256': digest, 'rollback_only': True,
                'migration_sha256': reference['migration_sha256']})
            private(out/'sources-after-reference.json', source_hashes())
            # A real postcondition failure must roll back28/29, retain27 and
            # block activation; recovery is the same controlled upgrade after
            # reconciliation, never an automatic downgrade.
            driver = out/'injected-postcondition-failure.py'
            driver.write_text("import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path.cwd()/'services/access/identity-migrations'))\nimport identity_baseline as b\noriginal=b.verify_owned_postcondition\ndef injected(c,require_head=False):\n original(c,require_head=require_head)\n if require_head:raise b.BaselineError('identity_session_fixture_postcondition_failure')\nb.verify_owned_postcondition=injected\nfrom alembic.config import main\nmain()\n")
            sys.path.insert(0,str(ROOT/'platform/deployment'))
            from release import coordinate
            activations=[]; states=[]
            def failed_upgrade(owner):
                assert owner == 'identity'
                environment={'PATH':'/usr/bin:/bin','IDENTITY_MIGRATION_DATABASE_URL':frame['urls']['identity']}
                command([sys.executable,'-I','-B',driver,'-c',ACCESS/'identity-alembic.ini','upgrade','head'],out,'injected-migration-failure',environment=environment,expected=1)
                raise RuntimeError('identity_migration_failed_requires_reconciliation')
            outcome=coordinate(['identity'],failed_upgrade,lambda:activations.append(True),lambda state:states.append(json.loads(json.dumps(state))))
            assert not outcome['activated'] and not activations, 'failed_migration_activated_release'
            with psycopg.connect(raw(frame['urls']['admin'])) as connection:
                assert connection.execute('SELECT version_num FROM identity.alembic_version').fetchall()==[('identity_0027',)],'failed_migration_ledger_changed'
                assert connection.execute("SELECT to_regprocedure('identity.current_session(uuid,uuid)'),to_regprocedure('identity.actor_displays(uuid[])')").fetchone()==(None,None),'failed_migration_left_routines'
            private(out/'migration-failure-release.json',{'states':states,'activation_calls':len(activations),'ledger_preserved':'identity_0027','recovery':'same controlled upgrade after inspected rollback'})
            checks.append('real-postcondition-failure-rollback-and-activation-block-recovery')
            upgrade(frame['urls']['identity'], out, 'identity29-upgrade')
            upgrade(frame['urls']['identity'], out, 'identity29-repeat')
            checks += ['native-missing-routine-red', 'controlled-upgrade-and-repeat']
            from identity_session_catalog import verify_session_roles
            from identity_baseline import BaselineError
            for grant in ('GRANT SELECT(encrypted_password) ON auth.users TO identity_current_session_owner',
                          'GRANT UPDATE(id) ON auth.users TO identity_current_session_owner',
                          'GRANT SELECT(id) ON auth.sessions TO identity_current_session_runtime'):
                guard_engine=create_engine(frame['urls']['admin'],hide_parameters=True)
                try:
                    with guard_engine.connect() as connection:
                        transaction=connection.begin()
                        try:
                            connection.exec_driver_sql(grant)
                            try:verify_session_roles(connection)
                            except BaselineError:pass
                            else:raise AssertionError('unsafe_native_grant_not_refused')
                        finally:transaction.rollback()
                finally:guard_engine.dispose()
            checks.append('rollback-only-native-excess-auth-column-owner-write-and-runtime-read-guards')
            if args.review_guards:
                before_path=ROOT/'platform/deployment/.local/e1-current-session/review-fixes/identity_session_catalog_before.py'
                before_spec=importlib.util.spec_from_file_location('_session_catalog_before_review',before_path)
                before_catalog=importlib.util.module_from_spec(before_spec);before_spec.loader.exec_module(before_catalog)
                observations=[]
                for recipient in (RUNTIME,'PUBLIC'):
                    guard_engine=create_engine(frame['urls']['admin'],hide_parameters=True)
                    try:
                        with guard_engine.connect() as connection:
                            transaction=connection.begin()
                            try:
                                connection.exec_driver_sql("CREATE FUNCTION public.session_review_probe() RETURNS boolean LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS 'SELECT true'")
                                connection.exec_driver_sql('REVOKE ALL ON FUNCTION public.session_review_probe() FROM PUBLIC')
                                connection.exec_driver_sql('GRANT EXECUTE ON FUNCTION public.session_review_probe() TO '+recipient)
                                connection.exec_driver_sql('SET LOCAL ROLE '+RUNTIME)
                                assert connection.exec_driver_sql('SELECT current_user,public.session_review_probe()').one()==(RUNTIME,True),'restricted_probe_not_executable'
                                connection.exec_driver_sql('RESET ROLE')
                                before_catalog.verify_session_roles(connection)
                                try:verify_session_roles(connection)
                                except BaselineError:pass
                                else:raise AssertionError('unrelated_definer_not_refused')
                                observations.append({'execute_recipient':recipient,'restricted_execute':True,'before_guard_accepted':True,'after_guard_refused':True,'rollback_only':True})
                            finally:transaction.rollback()
                    finally:guard_engine.dispose()
                private(out/'review-native-function-guards.json',{'cases':observations,'before_source_sha256':sha256(before_path.read_bytes()).hexdigest(),'after_source_sha256':sha256((ACCESS/'identity-migrations/identity_session_catalog.py').read_bytes()).hexdigest()})


            from current_session_http import create_app, ACTIVE
            from current_session_native import NativeCurrentSessionReader, PrivateConnection, ProviderVerifier
            key = secrets.token_urlsafe(36)
            # DSN stays private and exact; no provider admin credential enters owner.
            verifier = ProviderVerifier(frame['origin'], 'synthetic-public-key', frame['issuer'], 'authenticated')
            reader = NativeCurrentSessionReader(PrivateConnection(raw(runtime_url)))
            app = create_app({ACTIVE: key}, verifier, reader)
            if args.image:
                image=json.loads(command(['docker','image','inspect',args.image],out,'packaged-image-inspect').stdout)[0]
                frame['packaged_image_id']=image['Id']
                assert image['Config']['User']=='65532:65532','packaged_image_user_invalid'
                frame['packaged_container']='e1-current-session-api-'+frame['nonce'][:16]
                provider_admin=make_url(frame['urls']['admin'])
                database_host='supabase_db_'+__import__('dev').project_identity(guard()[0],RUN)
                session_database=make_url(runtime_url).set(host=database_host,port=5432).render_as_string(hide_password=False)
                environment={'ACCESS_DATABASE_URL':make_url(frame['urls']['runtime']).set(host=database_host,port=5432).render_as_string(hide_password=False),
                    'SUPABASE_URL':'http://127.0.0.1:9999','SUPABASE_ANON_KEY':'synthetic-public-key',
                    'PTS_CURRENT_SESSION_SERVICE_KEY':key,
                    'IDENTITY_CURRENT_SESSION_DATABASE_URL':session_database,
                    'IDENTITY_CURRENT_SESSION_AUTH_URL':'http://127.0.0.1:9999',
                    'IDENTITY_CURRENT_SESSION_ISSUER':frame['issuer'],
                    'IDENTITY_CURRENT_SESSION_AUDIENCE':'authenticated',
                    'IDENTITY_CURRENT_SESSION_POLICY':'supabase-auth-2.197.0-default'}
                secret_file=out/'packaged.env'
                with secret_file.open('x') as handle:handle.write(''.join(name+'='+value+'\n' for name,value in environment.items()))
                command(['docker','run','-d','--name',frame['packaged_container'],'--label','agriplatform.current-session-api='+frame['nonce'],
                    '--label','agriplatform.run='+RUN,'--network','container:'+frame['container_id'],'--restart','no','--log-driver','none',
                    '--memory','256m','--cpus','1','--pids-limit','128','--security-opt','no-new-privileges',
                    '--env-file',secret_file,frame['packaged_image_id']],out,'packaged-start')
                inspection=json.loads(command(['docker','inspect',frame['packaged_container']],out,'packaged-custody').stdout)[0]
                frame['packaged_container_id']=inspection['Id']
                private(out/'packaged-private.json',frame)
                assert inspection['Image']==frame['packaged_image_id'] and not inspection['Mounts'],'packaged_custody_changed'
                assert inspection['HostConfig']['NetworkMode']=='container:'+frame['container_id'],'packaged_network_changed'
                with httpx.Client(timeout=.5,trust_env=False) as health:
                    for _ in range(60):
                        try:
                            if health.get('http://127.0.0.1:'+frame['packaged_port']+'/health').status_code==200:break
                        except httpx.HTTPError:pass
                        time.sleep(.1)
                    else:raise AssertionError('packaged_service_not_healthy')
                checks.append('actual-packaged-image-current-session-service')
                if args.review_guards:
                    private(out/'review-packaged-failure.json',{'injected_after_packaged_start':True,'provider_id':frame['container_id'],'api_id':frame['packaged_container_id']})
                    raise AssertionError('review_packaged_failure_injected')

            async def request(bearer, expected):
                started = time.monotonic()
                async with httpx.AsyncClient(transport=None if args.image else httpx.ASGITransport(app=app), base_url='http://127.0.0.1:'+frame['packaged_port'] if args.image else 'http://identity',trust_env=False) as owner:
                    response = await owner.post('/v2/identity/current-session', headers={'Authorization': 'Bearer ' + bearer, 'X-Service-Key': key})
                assert response.status_code == expected, 'owner_http_status_' + str(response.status_code) + '_expected_' + str(expected)
                assert response.headers['cache-control'] == 'private, no-store', 'owner_cache_policy'
                assert time.monotonic() - started < 2.2, 'owner_exceeded_total_deadline'
                return response.json()
            first = asyncio.run(request(subjects[0]['access_token'], 200))
            second = asyncio.run(request(subjects[1]['access_token'], 200))
            assert first['account_id'] == subjects[0]['account'] and first['session_id'] != second['session_id'], 'exact_subject_session_binding'
            matrix=[]
            signed_cases = {
                'expired': mint(frame['secret'],frame['issuer'],sub=subjects[1]['account'],session_id=second['session_id'],role='authenticated',exp=1),
                'wrong_issuer': mint(frame['secret'],'https://foreign.example.invalid',sub=subjects[1]['account'],session_id=second['session_id'],role='authenticated'),
                'wrong_audience': mint(frame['secret'],frame['issuer'],sub=subjects[1]['account'],session_id=second['session_id'],role='authenticated',aud='foreign'),
                'missing_session': mint(frame['secret'],frame['issuer'],sub=subjects[1]['account'],role='authenticated'),
                'unknown_session': mint(frame['secret'],frame['issuer'],sub=subjects[1]['account'],session_id=str(uuid4()),role='authenticated'),
                'foreign_session': mint(frame['secret'],frame['issuer'],sub=subjects[1]['account'],session_id=first['session_id'],role='authenticated'),
                'future_nbf': mint(frame['secret'],frame['issuer'],sub=subjects[1]['account'],session_id=second['session_id'],role='authenticated',nbf=int(time.time())+600),
                'tampered_signature': subjects[1]['access_token'][:-2] + 'xx',
            }
            for name,bearer in signed_cases.items():
                provider_response=client.get(frame['origin']+'/user',headers={'Authorization':'Bearer '+bearer})
                asyncio.run(request(bearer,401))
                matrix.append({'case':name,'provider_status':provider_response.status_code,'owner_status':401})
            private(out/'credential-matrix.json',matrix)
            checks.append('real-provider-tampered-expired-issuer-audience-missing-unknown-foreign-future-credentials')
            # Provider responds while the native routine waits on its own table.
            # The original2s deadline must release the owned connection/task.
            with psycopg.connect(raw(frame['urls']['admin'])) as blocker:
                blocker.execute('LOCK TABLE identity.users IN ACCESS EXCLUSIVE MODE')
                asyncio.run(request(subjects[1]['access_token'],503))
                with psycopg.connect(raw(frame['urls']['admin']),autocommit=True) as observer:
                    released_by=time.monotonic()+.25
                    while observer.execute("SELECT count(*) FROM pg_stat_activity WHERE usename=%s AND datname=current_database() AND state<>'idle'",(RUNTIME,)).fetchone()[0]:
                        assert time.monotonic()<released_by,'native_timeout_left_active_work'
                        time.sleep(.01)
            asyncio.run(request(subjects[1]['access_token'],200))
            checks.append('actual-native-lock-deadline-release-and-retry')
            refreshed = client.post(frame['origin'] + '/token?grant_type=refresh_token', json={'refresh_token': subjects[1]['refresh_token']})
            assert refreshed.status_code == 200, 'normal_refresh_failed'
            refresh_token = refreshed.json()['access_token']
            refreshed_proof = asyncio.run(request(refresh_token, 200))
            assert refreshed_proof['session_id'] == second['session_id'], 'refresh_changed_session_unexpectedly'
            with psycopg.connect(raw(frame['urls']['identity'])) as connection:
                connection.execute('UPDATE identity.users SET deleted_at=now() WHERE id=%s', (subjects[1]['account'],))
            asyncio.run(request(refresh_token, 401))
            with psycopg.connect(raw(frame['urls']['identity'])) as connection:
                connection.execute('UPDATE identity.users SET deleted_at=NULL WHERE id=%s', (subjects[1]['account'],))
            asyncio.run(request(refresh_token, 200))
            checks.append('independent-identity-profile-retirement-denied-and-fixture-restored')
            logout = client.post(frame['origin'] + '/logout?scope=local', headers={'Authorization': 'Bearer ' + subjects[0]['access_token']})
            assert logout.status_code in (200, 204), 'normal_local_logout_failed'
            assert int(time.time()) < int(__import__('current_session_native')._decode_segment(subjects[0]['access_token'].split('.')[1])['exp']), 'logout_probe_jwt_expired'
            asyncio.run(request(subjects[0]['access_token'], 401))
            asyncio.run(request(subjects[1]['access_token'], 200))
            asyncio.run(request(refresh_token, 200))
            checks += ['normal-password-signin-two-independent-sessions', 'normal-refresh-same-session',
                       'actual-local-logout-unexpired-A-denied-B-and-refreshed-B-live']
            # Prove pair, expiry, current account and restricted actual permissions.
            with psycopg.connect(raw(runtime_url)) as connection:
                assert connection.execute('SELECT identity.current_session(%s,%s)', (subjects[1]['account'], second['session_id'])).fetchone() == (True,)
                assert connection.execute('SELECT identity.current_session(%s,%s)', (subjects[0]['account'], second['session_id'])).fetchone() == (False,)
                assert connection.execute('SELECT identity.current_session(%s,%s)', (subjects[1]['account'], uuid4())).fetchone() == (False,)
            for statement in ('SELECT id FROM auth.sessions', 'SELECT id FROM auth.users', 'SELECT id FROM identity.users',
                              'UPDATE auth.sessions SET not_after=now()', 'CREATE TABLE identity.session_forbidden(id int)'):
                try:
                    with psycopg.connect(raw(runtime_url)) as connection: connection.execute(statement)
                except psycopg.errors.InsufficientPrivilege: pass
                else: raise AssertionError('restricted_runtime_allowed_forbidden_operation')
            with psycopg.connect(raw(frame['urls']['runtime'])) as connection:
                try: connection.execute('SELECT id FROM auth.sessions')
                except psycopg.errors.InsufficientPrivilege: pass
                else: raise AssertionError('application_runtime_raw_auth_read')
            checks += ['exact-pair-unknown-foreign-session', 'actual-runtime-app-raw-auth-and-write-denials']
            with psycopg.connect(raw(frame['urls']['admin'])) as connection:
                connection.execute('UPDATE auth.sessions SET not_after=now()-interval \'1 second\' WHERE id=%s', (second['session_id'],))
            asyncio.run(request(refresh_token, 401))
            checks.append('native-not-after-expiration-denied')
        if args.image:
            inspection=json.loads(command(['docker','inspect',frame['packaged_container']],out,'packaged-pre-stop').stdout)[0]
            assert inspection['Id']==frame['packaged_container_id'] and inspection['Image']==frame['packaged_image_id'],'packaged_custody_changed'
            assert inspection['Config']['Labels']['agriplatform.current-session-api']==frame['nonce'],'packaged_labels_changed'
            command(['docker','stop','--time','10',frame['packaged_container']],out,'packaged-stop')
            final=json.loads(command(['docker','inspect',frame['packaged_container']],out,'packaged-stopped').stdout)[0]
            assert not final['State']['Running'] and final['State']['ExitCode']==0 and not final['State']['OOMKilled'],'packaged_shutdown_not_clean'
            command(['docker','rm',frame['packaged_container']],out,'packaged-remove')
            checks.append('actual-packaged-image-unforced-shutdown')
        # Every provider socket/runtime dependency is closed before container stop.
        inspect_owned(frame, out, 'provider-pre-stop-custody')
        command(['docker', 'stop', '--time', '10', frame['container']], out, 'provider-stop')
        native = inspect_owned(frame, out, 'provider-stopped-custody')
        assert not native['State']['Running'] and native['State']['ExitCode'] == 0 and not native['State']['OOMKilled'], 'provider_shutdown_not_clean'
        command(['docker', 'rm', frame['container']], out, 'provider-remove')
        if ATTACHED_PROVIDER is not None:
            ATTACHED_PROVIDER.communicate(timeout=5)
            assert ATTACHED_PROVIDER.returncode == 0, 'provider_attach_unwind_failed'
        stopped = True
        assert read_private_json(out/'sources-after-reference.json') == source_hashes(), 'implementation_sources_changed_during_qualification'
        report = {'status': 'passed', 'run_id': RUN, 'database': frame['database'], 'image': IMAGE, 'image_id': IMAGE_ID,
                  'policy': 'supabase-auth-2.197.0-default', 'packaged_image_id':frame.get('packaged_image_id'), 'checks': checks, 'provider_shutdown': {'forced': False, 'exit_code': 0},
                  'source_sha256': source_hashes(), 'scope': 'fresh synthetic clone only; no hosted/browser qualification'}
        private(out/'current-session-native-proof.json', report)
        print(json.dumps({'status': 'passed', 'checks': len(checks), 'evidence': str((out/'current-session-native-proof.json').relative_to(ROOT))}))
    finally:
        if not stopped:
            # Failure retains owned provider and private recovery inputs for explicit
            # guarded inspection. Never publish success or silently remove evidence.
            private(out/'incomplete.json', {'status': 'failed', 'provider_retained': frame['container'], 'packaged_api_retained':frame.get('packaged_container'), 'cleanup_confirmed': False})


def cleanup_failed(output):
    """Stop only this adapter's failed, newly owned providers; retain containers/DBs."""
    target, run_path = guard()
    import dev, native_cli
    directory=Path(output).resolve()
    assert directory.is_relative_to(ROOT/'platform/deployment/.local/e1-current-session') and directory.is_dir(),'cleanup_custody_invalid'
    frame_file=next((directory/name for name in ('packaged-private.json','private.json','private-initial.json') if (directory/name).exists()),None)
    assert frame_file is not None,'cleanup_frame_missing'
    frame=read_private_json(frame_file)
    name=frame['container']
    assert name=='e1-current-session-'+frame['nonce'][:16],'cleanup_name_invalid'
    inspected=json.loads(command(['docker','inspect',name],directory,'failed-provider-inspection-'+uuid4().hex).stdout)[0]
    assert inspected['Image']==IMAGE_ID and inspected['Config']['Image']==IMAGE,'cleanup_image_changed'
    assert inspected['Config']['Labels'].get('agriplatform.current-session')==frame['nonce'] and inspected['Config']['Labels'].get('agriplatform.run')==RUN,'cleanup_labels_changed'
    if frame.get('container_id'):assert inspected['Id']==frame['container_id'],'cleanup_container_changed'
    assert not inspected['Mounts'] and inspected['HostConfig']['RestartPolicy']['Name']=='no' and inspected['HostConfig']['LogConfig']['Type']=='none','cleanup_configuration_changed'
    project=dev.project_identity(target,RUN)
    expected_network=native_cli.network(target,RUN,False,run_path)
    assert inspected['NetworkSettings']['Networks'][project+'-network']['NetworkID']==expected_network,'cleanup_network_changed'
    packaged_result=None
    if frame.get('packaged_container'):
        api_name=frame['packaged_container']
        assert api_name=='e1-current-session-api-'+frame['nonce'][:16],'cleanup_packaged_name_invalid'
        api=json.loads(command(['docker','inspect',api_name],directory,'failed-packaged-inspection-'+uuid4().hex).stdout)[0]
        assert api['Id']==frame['packaged_container_id'],'cleanup_packaged_container_changed'
        assert api['Image']==frame['packaged_image_id'] and api['Config']['Image']==frame['packaged_image_id'],'cleanup_packaged_image_changed'
        assert api['Config']['Labels'].get('agriplatform.current-session-api')==frame['nonce'] and api['Config']['Labels'].get('agriplatform.run')==RUN,'cleanup_packaged_labels_changed'
        assert api['HostConfig']['NetworkMode']=='container:'+frame['container_id'],'cleanup_packaged_network_changed'
        assert not api['Mounts'] and api['HostConfig']['RestartPolicy']['Name']=='no' and api['HostConfig']['LogConfig']['Type']=='none','cleanup_packaged_configuration_changed'
        api_was_running=api['State']['Running']
        if api_was_running:command(['docker','stop','--time','10',api_name],directory,'failed-packaged-stop-'+uuid4().hex)
        api_final=json.loads(command(['docker','inspect',api_name],directory,'failed-packaged-stopped-'+uuid4().hex).stdout)[0]
        assert api_final['Id']==api['Id'] and api_final['Image']==frame['packaged_image_id'] and not api_final['State']['Running'],'cleanup_packaged_not_confirmed'
        packaged_result={'container_id':api_final['Id'],'was_running':api_was_running,'running':False,'exit_code':api_final['State']['ExitCode'],'oom_killed':api_final['State']['OOMKilled'],
                         'forced':api_final['State']['ExitCode']==137 or api_final['State']['OOMKilled'],'failed_container_and_clone_retained':True}
        private(directory/('failed-packaged-shutdown-'+uuid4().hex+'.json'),packaged_result)
        assert not packaged_result['forced'],'failed_packaged_forced_shutdown'
    was_running=inspected['State']['Running']
    if was_running:
        ports=inspected['NetworkSettings']['Ports']['9999/tcp']
        assert len(ports)==1 and ports[0]['HostIp']=='127.0.0.1','cleanup_ingress_changed'
        if frame.get('port'):assert ports[0]['HostPort']==frame['port'],'cleanup_port_changed'
        command(['docker','stop','--time','10',name],directory,'failed-provider-stop-'+uuid4().hex)
    final=json.loads(command(['docker','inspect',name],directory,'failed-provider-stopped-'+uuid4().hex).stdout)[0]
    assert final['Id']==inspected['Id'] and final['Image']==IMAGE_ID and not final['State']['Running'],'cleanup_not_confirmed'
    result={'container_id':final['Id'],'was_running':was_running,'running':False,'exit_code':final['State']['ExitCode'],'oom_killed':final['State']['OOMKilled'],
            'forced':final['State']['ExitCode']==137 or final['State']['OOMKilled'],'failed_container_and_clone_retained':True}
    private(directory/('failed-provider-shutdown-'+uuid4().hex+'.json'),result)
    assert not result['forced'],'failed_provider_forced_shutdown'
    private(directory/('failed-fixture-shutdown-'+uuid4().hex+'.json'),{'provider':result,'packaged_api':packaged_result})
    print(json.dumps({'failed_fixture_provider_stopped':True,'was_running':was_running,'exit_code':result['exit_code'],'packaged_api_stopped':packaged_result is not None}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--image',help='Optional built Access image ID/tag; run the complete HTTP matrix through its packaged service')
    parser.add_argument('--review-guards',action='store_true',help='Focused native definer guards then injected packaged-start failure; requires --image; clean up with --cleanup-failed')
    parser.add_argument('--cleanup-failed', action='store_true', help='Guard and stop this failed owned provider; retain all evidence/clone/container')
    parser.add_argument('--auth-baseline', help='Pinned GoTrue00_init_auth_schema.up.sql under coordinator custody')
    args = parser.parse_args()
    try:
        if args.cleanup_failed: cleanup_failed(args.output)
        else:
            assert args.auth_baseline, 'provider_baseline_required'
            assert not args.review_guards or args.image,'review_guard_image_required'
            qualify(args)
    except Exception:
        error = sys.exception()
        output = Path(args.output)
        if output.is_dir():
            detail = str(error) if isinstance(error, AssertionError) and str(error).replace('_','').isalnum() else 'dependency_failure'
            private(output/('failure-' + uuid4().hex + '.json'), {'error_type': type(error).__name__, 'failure_id': detail, 'sqlstate': getattr(error,'sqlstate',None)})
        print('current_session_qualification_failed_see_private_evidence', file=sys.stderr)
        raise SystemExit(1) from None
