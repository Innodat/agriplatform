"""Source worker for an already admitted and allocated synthetic Studies fixture."""

import asyncio
import base64
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass
import os
from pathlib import Path
import re
import secrets
import sys
import traceback
from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID, uuid4

import leave_hosted_studies_fixture as fixture

require = fixture.require
PROFILE = 'hosted-e1-v1'
PERMISSION = 'scribeswell.studies.use'
IDENTITY_RUNTIME = 'identity_studies_reader_runtime'
IDENTITY_SETUP = 'identity_studies_setup_runtime'
ACCESS_RUNTIME = 'access_studies_runtime'
STUDIES_MIGRATOR = 'scribeswell_studies_migrator'
STUDIES_RUNTIME = 'scribeswell_studies_runtime'
STUDIES_OPERATOR = 'scribeswell_studies_operator'
OWNER_ROLES = {'identity': 'identity_migrator', 'access': 'access_migrator'}

STAGES = fixture.STAGE_FILES
STORAGE_TABLES = ('scribeswell_studies.studies', 'scribeswell_studies.notes',
                  'scribeswell_studies.receipts')
OWNER_TABLES = (
    'identity.users', 'identity.account_actor', 'identity.actor', 'identity.org_member',
    'identity.studies_runtime_principal', 'identity.studies_setup_event',
    'identity.operator_principals', 'identity.operator_authorities',
    'access.studies_runtime_principal', 'access.operator_principals', 'access.operator_authorities',
    'access.applications', 'access.permissions', 'access.studies_account_grant', 'access.studies_assignment_event',
    'auth.users', 'auth.sessions',
)
CHECK_BODY = {'permission': PERMISSION, 'authorization_scope': {'kind': 'account'}}


class StageEvidence:
    def __init__(self, packet, binding, stages):
        self.packet, self.binding, self.stages = packet, binding, stages
        self.hashes = {}

    def record(self, name, observed):
        remaining = tuple(key for key in self.stages if key not in self.hashes)
        require(remaining and remaining[0] == name, 'unexpected hosted evidence stage order')
        require(set(observed) == set(self.stages[name]) and all(value is True for value in observed.values()),
                'stage observations are incomplete or malformed')
        path = self.packet / name
        raw = fixture.canonical(self.binding | observed)
        fixture.write_once(path, raw, raw=True)
        self.hashes[name] = fixture.sha(raw)

    def proof_hashes(self):
        require(self.hashes.keys() == self.stages.keys(), 'hosted evidence stages are incomplete')
        require(all(fixture.sha(fixture.private_read(self.packet / name)) == digest
                    for name, digest in self.hashes.items()), 'hosted evidence stage changed')
        return dict(self.hashes)


@dataclass
class Subject:
    account: str
    email: str
    password: str
    token: str | None = None


def admit_worker(packet, manifest, approval, target):
    fixture.interpreter_check()
    nonce, digest = approval['nonce'], approval['packet_sha256']
    loaded_packet, loaded_manifest = fixture.load_packet(nonce, digest)
    recorded_approval = fixture.read_approval(packet, nonce, digest)
    invocation = fixture.closed_json(fixture.private_read(packet / 'invocation.json'))
    require((packet, manifest) == (loaded_packet, loaded_manifest) and approval == recorded_approval and
            invocation == approval | {'started_at': invocation.get('started_at'), 'launcher_pid': os.getppid()}
            and isinstance(invocation.get('started_at'), str), 'source worker lacks a live packet launcher')
    fixture.verify_packet(packet, manifest)
    require(fixture.file_binding(Path(__file__)) == manifest['inputs']['source_driver'],
            'running source driver changed')
    witnessed = fixture.closed_json(fixture.private_read(packet / 'target.json'))
    require(witnessed['witness'] == fixture.guard.witness(nonce) and
            witnessed['network_id'] == target.network and target.nonce == nonce,
            'source worker fixture witness changed')
    fixture.guard.verify_target(target, witnessed['postgres'])
    fixture.guard.expect_namespace(witnessed['gotrue'], target, running=True)
    require(witnessed['gotrue']['image'] == fixture.guard.AUTH and not witnessed['gotrue']['mounts'],
            'source worker provider identity changed')
    fixture.write_once(packet / 'source-worker-claim.json', {'nonce': nonce, 'packet_sha256': digest})


def load_dependencies():
    source = fixture.SOURCE
    access, app = source / 'services/access', source / 'apps/scribeswell'
    sys.path[:0] = [str(path) for path in (access, access / 'hosted', app / 'backend')]
    import httpx
    from fastapi import FastAPI
    from psycopg import sql
    from sqlalchemy import create_engine, event, text
    from sqlalchemy.engine import Engine, make_url
    import access_operator
    import identity_operator
    import studies_identity
    import studies_readiness as readiness
    import main as access_main
    from personal_notes_access import StudiesAccess
    from personal_notes_router import build_router
    from personal_notes_storage import PersonalNotesStorage
    load = fixture.guard.module_at
    pins = fixture.source_record()
    preparation_path = app / 'tools/py/prepare_managed_personal_notes.py'
    migration_path = app / 'deployment/studies_migrate.py'
    preparation = load('_hosted_studies_storage_preparation', preparation_path,
                       pins[preparation_path.relative_to(source).as_posix()])
    migration = load('_hosted_studies_storage_migration', migration_path,
                     pins[migration_path.relative_to(source).as_posix()])
    return SimpleNamespace(httpx=httpx, FastAPI=FastAPI, sql=sql, create_engine=create_engine,
                           make_url=make_url, event=event, Engine=Engine, text=text,
                           access_operator=access_operator, identity_operator=identity_operator,
                           studies_identity=studies_identity, readiness=readiness, access_main=access_main,
                           StudiesAccess=StudiesAccess, build_router=build_router,
                           PersonalNotesStorage=PersonalNotesStorage,
                           preparation=preparation, migration=migration)


class FixtureDatabase:
    def __init__(self, dependencies, packet, target, stack):
        self.deps, self.packet, self.target, self.stack = dependencies, packet, target, stack
        native = fixture.closed_json(fixture.private_read(packet / 'native-connections.json'))
        native_keys = {'supabase_admin': 'admin_url', 'postgres': 'managed_url'} | {
            role: role + '_url' for role in OWNER_ROLES.values()
        }
        self.urls = {role: self.check_url(native[key], role) for role, key in native_keys.items()}
        self.engines = {}
        with self.engine('supabase_admin').connect() as connection:
            witness = connection.exec_driver_sql(
                "SELECT session_user,current_user,current_setting('server_version_num')::int,nonce "
                'FROM hosted_source_fixture.identity').one()
        require(witness == ('supabase_admin', 'supabase_admin', 170006, fixture.guard.witness(target.nonce)),
                'source worker SQL fixture witness did not match')

    def check_url(self, value, role):
        url = self.deps.make_url(value)
        require(url.drivername == 'postgresql+psycopg' and url.username == role and url.password and
                url.host == '127.0.0.1' and url.port == self.target.postgres_port and
                url.database == 'postgres' and not url.query, 'source worker restricted URL changed')
        return url

    def engine(self, role):
        if role not in self.engines:
            engine = self.deps.create_engine(self.urls[role], hide_parameters=True, connect_args={
                'connect_timeout': 2, 'sslmode': 'disable',
                'options': '-c statement_timeout=5000 -c lock_timeout=1000',
            })
            self.stack.callback(engine.dispose)
            with engine.connect() as connection:
                session = connection.exec_driver_sql('SELECT session_user,current_user').one()
            require(session == (role, role), 'restricted PostgreSQL login differs from assigned role')
            self.engines[role] = engine
        return self.engines[role]

    def raw(self, role):
        return self.urls[role].render_as_string(hide_password=False)

    def configure_passwords(self, roles):
        with self.engine('postgres').begin() as connection:
            for role in roles:
                password = secrets.token_urlsafe(36)
                sql = self.deps.sql
                with connection.connection.driver_connection.cursor() as cursor:
                    cursor.execute(sql.SQL('ALTER ROLE {} PASSWORD {}').format(
                        sql.Identifier(role), sql.Literal(password)))
                self.urls[role] = self.urls['postgres'].set(username=role, password=password)

    def snapshot(self, tables, *, account=None):
        state = {}
        with self.engine('supabase_admin').connect() as connection:
            connection.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            for table in tables:
                # Table names are closed lists in this worker. Account values are bound.
                sql = f'SELECT to_jsonb(row)::text FROM {table} row'
                if account is not None:
                    rows = connection.execute(self.deps.text(sql + ' WHERE account_id=:account '
                                                            'ORDER BY 1'), {'account': UUID(account)})
                else:
                    rows = connection.exec_driver_sql(sql + ' ORDER BY 1')
                state[table] = list(rows.scalars())
        return fixture.binding_digest(state)

    def migrate_storage(self):
        preparation = self.deps.preparation
        managed = self.engine('postgres')
        receipt = preparation.prepare(managed)
        preparation.write_receipt(self.packet / 'storage-preparation.json', receipt)
        self.configure_passwords((STUDIES_MIGRATOR, STUDIES_RUNTIME))
        migration_key = 'SCRIBESWELL_STUDIES_MIGRATION_DATABASE_URL'
        try:
            result = self.deps.migration.upgrade({migration_key: self.raw(STUDIES_MIGRATOR)})
        finally:
            os.environ.pop(migration_key, None)
        with self.engine(STUDIES_MIGRATOR).connect() as connection:
            revision = connection.exec_driver_sql(
                'SELECT version_num FROM scribeswell_studies.alembic_version').scalar_one()
        require(result['before'] is None and result['after'] == revision == 'scribeswell_studies_0009' and
                preparation.prepare(managed, receipt=receipt,
                                    receipt_sha256=preparation.digest(receipt)) == receipt,
                'native Studies storage migration or role preservation failed')
        fixture.write_once(self.packet / 'storage-migration.json', result)


def operator_command(engine, handler, command, payload, expected):
    body = fixture.canonical({
        'schema_version': 1, 'operation_id': str(uuid4()), 'command': command,
        'scope': {'kind': 'platform'}, 'payload': payload, 'reason_code': 'synthetic_fixture',
        'evidence_ref': 'synthetic:hosted-bounded-source',
    })
    with engine.connect() as connection:
        receipt = handler(connection, body)
    require(receipt.result.disposition == expected, 'owner operator disposition differed')


def set_enabled(db, enabled):
    with db.engine('access_migrator').connect() as connection:
        revision = connection.exec_driver_sql(
            "SELECT revision FROM access.applications WHERE app_id='scribeswell'").scalar_one()
    operator_command(db.engine('access_operator'), db.deps.access_operator.execute,
                     'application.set_enabled',
                     {'app_id': 'scribeswell', 'enabled': enabled, 'expected_revision': str(revision)},
                     'changed')


def provision_owner_authority(db, subjects, principal):
    db.configure_passwords(('identity_operator', 'access_operator',
                            IDENTITY_RUNTIME, IDENTITY_SETUP, ACCESS_RUNTIME))
    text = db.deps.text
    with db.engine('identity_migrator').begin() as connection:
        connection.execute(text(
            "INSERT INTO identity.actor(id,kind,display_name,actor_key,created_by,updated_by) "
            "VALUES(:actor,'service','Synthetic Studies executor',:key,:actor,:actor)"),
            {'actor': principal, 'key': 'studies-fixture.' + uuid4().hex})
        connection.execute(text(
            'INSERT INTO identity.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by) '
            "VALUES('identity_operator',:actor,true,:actor,:actor)"), {'actor': principal})
        connection.execute(text(
            'INSERT INTO identity.studies_runtime_principal'
            '(database_login,executor_actor_id,enabled,created_by,updated_by,operation_id) '
            "VALUES('identity_studies_setup_runtime',:actor,true,:actor,:actor,:operation)"),
            {'actor': principal, 'operation': uuid4()})
        for subject in subjects:
            attached = connection.execute(text('SELECT EXISTS(SELECT 1 FROM identity.users WHERE id=:account)'),
                                          {'account': UUID(subject.account)}).scalar_one()
            require(attached is True, 'synthetic signup failed to create a native Identity profile')
            connection.execute(text(
                'INSERT INTO identity.operator_authorities'
                '(id,database_login,command,scope_kind,target_account_id,enabled,created_by,updated_by) '
                "VALUES(:id,'identity_operator','account_actor.ensure','platform',:account,true,:actor,:actor)"),
                {'id': uuid4(), 'actor': principal, 'account': UUID(subject.account)})
    for subject in subjects:
        operator_command(db.engine('identity_operator'), db.deps.identity_operator.execute,
                         'account_actor.ensure', {'account_id': subject.account, 'actor_id': subject.account,
                                                  'display_name': 'Synthetic bounded account',
                                                  'expected_absent': True}, 'created')
    with db.engine('access_migrator').begin() as connection:
        connection.execute(text(
            'INSERT INTO access.studies_runtime_principal'
            '(database_login,executor_actor_id,enabled,created_by,updated_by,operation_id) '
            "VALUES('access_studies_runtime',:actor,true,:actor,:actor,:operation)"),
            {'actor': principal, 'operation': uuid4()})
        connection.execute(text(
            'INSERT INTO access.operator_principals(database_login,executor_actor_id,enabled,created_by,updated_by) '
            "VALUES('access_operator',:actor,true,:actor,:actor)"), {'actor': principal})
        for command in ('application.register', 'permission.register', 'application.set_enabled'):
            connection.execute(text(
                'INSERT INTO access.operator_authorities'
                '(id,database_login,command,scope_kind,application_id,enabled,created_by,updated_by) '
                "VALUES(:id,'access_operator',:command,'platform','scribeswell',true,:actor,:actor)"),
                {'id': uuid4(), 'command': command, 'actor': principal})
    engine, handler = db.engine('access_operator'), db.deps.access_operator.execute
    operator_command(engine, handler, 'application.register',
                     {'app_id': 'scribeswell', 'expected_absent': True}, 'created')
    operator_command(engine, handler, 'permission.register',
                     {'app_id': 'scribeswell', 'permission': PERMISSION, 'scope_kind': 'account',
                      'expected_absent': True}, 'created')
    set_enabled(db, True)
    for subject in subjects:
        with db.engine(ACCESS_RUNTIME).begin() as connection:
            connection.execute(text("SELECT set_config('app.context_kind','user',true),"
                                    "set_config('app.account_id',:account,true)"), {'account': subject.account})
            disposition = connection.execute(text(
                'SELECT disposition FROM access.enroll_studies_account(:operation,:actor)'),
                {'operation': uuid4(), 'actor': UUID(subject.account)}).scalar_one()
        require(disposition == 'created', 'explicit scoped Studies fixture pregrant failed')


def observe_owners(db, readiness, subjects, principal):
    heads = {'identity': readiness.HOSTED_IDENTITY_HEAD, 'access': readiness.HOSTED_ACCESS_HEAD}
    e1 = readiness.hosted_profile()
    observed_actors = {}
    owner_connections = set()
    read_only = []
    catalogue_references = []
    observed_heads = {}

    for owner, role in OWNER_ROLES.items():
        with db.engine(role).connect() as connection:
            connection.exec_driver_sql('SET TRANSACTION READ ONLY')
            identity = connection.exec_driver_sql(
                'SELECT session_user,current_user,pg_backend_pid()').one()
            require(identity[:2] == (role, role), 'qualification owner login changed')
            owner_connections.add(identity[2])
            read_only.append(connection.exec_driver_sql('SHOW transaction_read_only').scalar_one() == 'on')
            observed_heads[owner] = connection.exec_driver_sql(
                f'SELECT version_num FROM {owner}.alembic_version').scalar_one()
            e1.verify(connection, 'head', owner=owner)
            catalogue_references.append(e1.REFERENCE_SHA256 == readiness.HOSTED_REFERENCE_SHA256)
            if owner == 'identity':
                for subject in subjects:
                    observed_actors[subject.account] = readiness.hosted_identity_evidence(connection, subject.account)
                found = connection.exec_driver_sql(
                    'SELECT p.executor_actor_id FROM identity.studies_runtime_principal p '
                    'JOIN identity.actor a ON p.executor_actor_id=a.id '
                    "WHERE p.database_login='identity_studies_setup_runtime' AND p.enabled "
                    "AND a.kind='service' AND a.actor_key IS NOT NULL").scalar_one()
            else:
                registered = connection.exec_driver_sql(
                    'SELECT EXISTS(SELECT 1 FROM access.applications a JOIN access.permissions p USING(app_id) '
                    "WHERE a.app_id='scribeswell' AND a.enabled AND p.permission='scribeswell.studies.use' "
                    "AND p.scope_kind='account')").scalar_one()
                require(registered is True, 'Studies owner registration is absent')
                for account, actor in observed_actors.items():
                    grant = connection.execute(db.deps.text(
                        'SELECT actor_id FROM access.studies_account_grant WHERE account_id=:account '
                        "AND permission='scribeswell.studies.use' AND authorization_scope='account' "
                        'AND revoked_at IS NULL'), {'account': UUID(account)}).scalar_one()
                    require(str(grant) == actor, 'current grant differs from native account actor')
                found = connection.exec_driver_sql(
                    'SELECT executor_actor_id FROM access.studies_runtime_principal '
                    "WHERE database_login='access_studies_runtime' AND enabled").scalar_one()
            require(str(found) == principal, 'owner Studies service principal differs')
    return {
        'true_owner_heads': observed_heads == heads,
        'both_catalogues_roles_reference': catalogue_references == [True, True],
        'independent_owner_connections': len(owner_connections) == 2,
        'owner_observations_read_only': read_only == [True, True],
    }


def signup(http, origin):
    subjects = []
    with http.Client(timeout=4, trust_env=False) as client:
        for _ in range(2):
            email = 'studies-' + uuid4().hex + '@example.invalid'
            password = secrets.token_urlsafe(32)
            response = client.post(origin + '/signup', json={'email': email, 'password': password})
            require(response.status_code in (200, 201), 'synthetic provider signup failed')
            body = response.json()
            account = str(UUID(body['user']['id']))
            require(UUID(account).int != 0 and body['user']['email'] == email,
                    'provider signup did not return the new synthetic subject')
            subjects.append(Subject(account, email, password))
    require(subjects[0].account != subjects[1].account, 'provider fixture subjects are not distinct')
    return subjects


def observe_provider(db, origin, subjects):
    sessions = set()
    with db.deps.httpx.Client(timeout=4, trust_env=False) as client:
        for subject in subjects:
            response = client.post(origin + '/token?grant_type=password',
                                   json={'email': subject.email, 'password': subject.password})
            require(response.status_code == 200, 'genuine provider password sign-in failed')
            body = response.json()
            require(body['user']['id'] == subject.account and body['user']['email'] == subject.email,
                    'provider password sign-in returned a different subject')
            subject.token = body['access_token']
            payload = subject.token.split('.')[1]
            claims = fixture.closed_json(base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4)))
            require(claims['sub'] == subject.account and UUID(claims['session_id']).int != 0,
                    'provider sign-in did not return a fresh attributable session')
            sessions.add(claims['session_id'])
    with db.engine('identity_migrator').connect() as connection:
        identity = [db.deps.readiness.hosted_identity_evidence(connection, subject.account)
                    for subject in subjects]
        memberships = connection.execute(db.deps.text(
            'SELECT count(*) FROM identity.org_member WHERE user_id=ANY(:accounts)'),
            {'accounts': [UUID(subject.account) for subject in subjects]}).scalar_one()
    with db.engine('access_migrator').connect() as connection:
        grants = connection.execute(db.deps.text(
            'SELECT count(*) FROM access.studies_account_grant WHERE account_id=ANY(:accounts) '
            "AND actor_id=account_id AND permission='scribeswell.studies.use' "
            "AND authorization_scope='account' AND revoked_at IS NULL"),
            {'accounts': [UUID(subject.account) for subject in subjects]}).scalar_one()
    with db.engine('supabase_admin').connect() as connection:
        no_employment = connection.exec_driver_sql("SELECT to_regclass('people.employment') IS NULL").scalar_one()
    return {'genuine_provider_signin': len(sessions) == 2,
            'native_profile_hook': identity == [subject.account for subject in subjects],
            'explicit_actor_and_grant': identity == [subject.account for subject in subjects] and grants == 2,
            'zero_memberships_employment': memberships == 0 and no_employment is True}


class SourceRoutes:
    def __init__(self, db, artifact_raw, origin):
        self.db, self.origin = db, origin
        self.deps = deps = db.deps
        artifact_text = artifact_raw.decode('utf-8')
        artifact = deps.readiness.validate_artifact(artifact_text)
        self.calls = Counter()
        self.key = secrets.token_urlsafe(32)
        self.client = deps.httpx.AsyncClient
        calls = self.calls

        class CountingDatabase(deps.studies_identity.AsyncDatabase):
            def __init__(self, role):
                super().__init__(db.raw(role))
                self.role = role

            def begin(self, deadline):
                calls[self.role] += 1
                return super().begin(deadline)

        class ObservedStorage(deps.PersonalNotesStorage):
            def transaction(self, *args, **kwargs):
                calls['storage'] += 1
                return super().transaction(*args, **kwargs)

        class ObservedAccessTransport(deps.httpx.ASGITransport):
            async def handle_async_request(self, request):
                require(str(request.url).startswith('http://access.fixture/'), 'unexpected private Access target')
                calls['private_access'] += 1
                return await super().handle_async_request(request)

        environment = {
            'SCRIBESWELL_SERVICE_KEY': self.key, 'SUPABASE_URL': origin,
            'SUPABASE_ANON_KEY': 'synthetic-loopback-provider',
            'STUDIES_READINESS_JSON': artifact_text,
            'STUDIES_ACCESS_MODE': deps.readiness.BOUNDED_MODE,
            'STUDIES_ALLOWED_ACCOUNT_ID': artifact['account_id'], 'STUDIES_ENROLLMENT_ENABLED': 'false',
            'STUDIES_ACCESS_DATABASE_URL': db.raw(ACCESS_RUNTIME),
            'STUDIES_IDENTITY_DATABASE_URL': db.raw(IDENTITY_RUNTIME),
            'STUDIES_IDENTITY_SETUP_DATABASE_URL': db.raw(IDENTITY_SETUP),
        }
        with patch.dict(os.environ, environment):
            self.owner = deps.access_main.create_app(
                db=object(), studies_db=CountingDatabase(ACCESS_RUNTIME),
                studies_identity_db=CountingDatabase(IDENTITY_RUNTIME),
                studies_setup_db=CountingDatabase(IDENTITY_SETUP),
                actor_display_configuration={}, current_session_configuration={},
            )
        self.consumer = deps.FastAPI()
        self.consumer.include_router(deps.build_router(
            deps.StudiesAccess('http://access.fixture', self.key, ObservedAccessTransport(app=self.owner),
                               allowed_account_id=artifact['account_id']),
            ObservedStorage(db.raw(STUDIES_RUNTIME)),
        ))

    async def request(self, app, method, path, subject=None, body=None, *, content=None):
        deps, origin, calls = self.deps, self.origin, self.calls

        class ProviderTransport(deps.httpx.AsyncHTTPTransport):
            async def handle_async_request(self, request):
                require(request.method == 'GET' and str(request.url) == origin + '/auth/v1/user',
                        'unexpected provider request from selected runtime')
                calls['provider'] += 1
                upstream = deps.httpx.Request(
                    'GET', origin + '/user', headers=request.headers, extensions=request.extensions)
                response = await super().handle_async_request(upstream)
                calls[f'provider_status_{response.status_code}'] += 1
                return response

        def observed_client(*args, **kwargs):
            if 'transport' not in kwargs:
                kwargs['transport'] = ProviderTransport(trust_env=False)
                kwargs['trust_env'] = False
            return self.client(*args, **kwargs)

        headers = {} if subject is None else {'Authorization': 'Bearer ' + subject.token}
        if app is self.owner:
            headers['X-Service-Key'] = self.key
        # The owner keeps its regular provider verification. Only the route
        # prefix is adapted to the pinned GoTrue listener's direct API.
        with patch.object(deps.httpx, 'AsyncClient', observed_client):
            async with self.client(transport=deps.httpx.ASGITransport(app=app),
                                   base_url='http://source.fixture', trust_env=False) as client:
                return await client.request(method, path, headers=headers, json=body, content=content)

    async def owner_check(self, subject):
        return await self.request(self.owner, 'POST', '/v2/check', subject, CHECK_BODY)

    async def read_studies(self, subject):
        return await self.request(self.consumer, 'GET', '/api/studies', subject)

    @staticmethod
    def checked(response, status):
        require(response.status_code in status if isinstance(status, tuple) else response.status_code == status,
                f'private route returned unexpected status {response.status_code}')
        require(response.headers.get('cache-control') == 'private, no-store',
                'private route did not return no-store')
        return response.json()

    async def save_reload(self, subject):
        selected_check = self.checked(await self.owner_check(subject), 200)
        require(selected_check['account_id'] == selected_check['actor_id'] == subject.account and
                selected_check['permission'] == PERMISSION and
                selected_check['authorization_scope'] == {'kind': 'account'},
                'selected Access decision did not bind the current synthetic actor')
        study = self.checked(await self.request(self.consumer, 'POST', '/api/studies', subject,
                                                {'operation_id': str(uuid4()), 'title': 'Synthetic Studies'}), 200)

        def note_value(content):
            return {'document': {'version': 1, 'blocks': [{
                'type': 'paragraph', 'direction': 'ltr',
                'content': [{'type': 'text', 'text': content, 'marks': []}],
            }]}, 'connections': [], 'highlights': []}

        studies_path = '/api/studies/' + study['study_id'] + '/notes'
        note = self.checked(await self.request(
            self.consumer, 'POST', studies_path, subject,
            {'operation_id': str(uuid4()), 'value': note_value('Synthetic beginning')}), 200)
        note_path = studies_path + '/' + note['note_id']
        operation = str(uuid4())
        value = note_value('Synthetic saved input')
        saved = self.checked(await self.request(
            self.consumer, 'PUT', note_path, subject,
            {'operation_id': operation, 'expected_revision': note['revision'], 'value': value}), 200)
        read = self.checked(await self.request(self.consumer, 'GET', note_path, subject), 200)
        receipt = self.checked(await self.request(
            self.consumer, 'GET', '/api/operations/' + operation + '?command=note.replace', subject), 200)
        require(saved == {'operation_id': operation, 'command': 'note.replace',
                          'study_id': study['study_id'], 'note_id': note['note_id'], 'revision': '2'}
                and note['revision'] == '1' and read['id'] == note['note_id']
                and read['revision'] == saved['revision'] and read['value'] == value
                and read['owner_account_id'] == read['updated_by_actor_id'] == subject.account
                and receipt == {'status': 'committed', 'outcome': saved},
                'selected Save, reload, revision or operation receipt differed')
        return note_path

    async def observe_boundaries(self, selected, other):
        note_path = await self.save_reload(selected)
        calls = self.calls.copy()
        denied = self.checked(await self.read_studies(other), 403)
        require(denied['code'] == 'studies_access_denied' and
                self.calls - calls == {'private_access': 1, 'provider': 1, 'provider_status_200': 1},
                'wrong-account request touched owner data or was not verified by GoTrue')
        calls = self.calls.copy()
        require(self.checked(await self.read_studies(None), 401)['code'] == 'authentication_required'
                and self.calls == calls, 'anonymous request contacted a private dependency')
        require(self.checked(await self.owner_check(None), 401)['error_id'] == 'authentication_required'
                and self.calls == calls, 'anonymous owner request contacted a private dependency')

        owner_before = self.db.snapshot(OWNER_TABLES + STORAGE_TABLES)
        attempts = 0

        async def unread_body():
            nonlocal attempts
            attempts += 1
            yield b'{}'

        for subject in (selected, other, None):
            refused = await self.request(self.owner, 'POST', '/v2/enrollments/scribeswell-studies',
                                         subject, content=unread_body())
            require(self.checked(refused, 403)['error_id'] == 'access_denied',
                    'bounded Access enrollment refusal differs')
        for subject in (selected, other):
            refused = await self.request(self.consumer, 'POST', '/api/studies/enrollment', subject,
                                         {'operation_id': str(uuid4())})
            require(self.checked(refused, 403)['code'] == 'studies_access_denied',
                    'bounded Scribeswell enrollment refusal differs')
        owner_after = self.db.snapshot(OWNER_TABLES + STORAGE_TABLES)
        return note_path, {
            'selected_check_and_saved_write': bool(note_path),
            'wrong_and_anonymous_denied': denied['code'] == 'studies_access_denied',
            'enrollment_no_upstream_effects': attempts == 0 and self.calls == calls and owner_before == owner_after,
            'private_no_store': True,  # Every response above passed checked(), including each refusal.
        }

    async def observe_denial(self, subject, status, dependency_calls):
        before = self.calls.copy()
        response = await self.read_studies(subject)
        body = self.checked(response, status)
        expected_code = 'studies_access_denied' if response.status_code == 403 else 'authentication_required'
        observed = self.calls - before
        require(body['code'] == expected_code and
                {key: value for key, value in observed.items() if not key.startswith('provider_status_')}
                == dict(dependency_calls, private_access=1, provider=1),
                'current denial did not occur at the expected source boundary')
        return response.status_code


def observe_current_denials(db, routes, selected, principal):
    sql = db.deps.text
    admin = db.engine('supabase_admin')
    account = UUID(selected.account)
    before = db.snapshot(STORAGE_TABLES)
    statuses = {}
    for column, expression in (('email_confirmed_at', 'NULL'),
                               ('banned_until', "statement_timestamp()+interval '1 hour'"),
                               ('deleted_at', 'statement_timestamp()')):
        with admin.begin() as connection:
            original = connection.execute(sql(f'SELECT {column} FROM auth.users WHERE id=:account'),
                                          {'account': account}).scalar_one()
            changed = connection.execute(sql(f'UPDATE auth.users SET {column}={expression} WHERE id=:account'),
                                         {'account': account}).rowcount
            require(changed == 1, 'provider fixture eligibility observation did not target one subject')
        try:
            statuses[column] = asyncio.run(routes.observe_denial(selected, (401, 403), {}))
            require(db.snapshot(STORAGE_TABLES) == before, 'provider denial changed saved private data')
        finally:
            with admin.begin() as connection:
                connection.execute(sql(f'UPDATE auth.users SET {column}=:original WHERE id=:account'),
                                   {'original': original, 'account': account})
        routes.checked(asyncio.run(routes.owner_check(selected)), 200)

    identity = db.engine('identity_migrator')
    with identity.begin() as connection:
        changed = connection.execute(sql(
            'UPDATE identity.users SET deleted_at=statement_timestamp() WHERE id=:account AND deleted_at IS NULL'),
            {'account': account}).rowcount
        require(changed == 1, 'local fixture eligibility observation did not target one live subject')
    try:
        statuses['local_ineligible'] = asyncio.run(routes.observe_denial(selected, 403, {IDENTITY_RUNTIME: 1}))
        require(db.snapshot(STORAGE_TABLES) == before, 'local eligibility denial changed saved private data')
    finally:
        with identity.begin() as connection:
            connection.execute(sql('UPDATE identity.users SET deleted_at=NULL WHERE id=:account'), {'account': account})
    routes.checked(asyncio.run(routes.owner_check(selected)), 200)

    set_enabled(db, False)
    try:
        statuses['app_disabled'] = asyncio.run(routes.observe_denial(
            selected, 403, {IDENTITY_RUNTIME: 1, ACCESS_RUNTIME: 1}))
        require(db.snapshot(STORAGE_TABLES) == before, 'application denial changed saved private data')
    finally:
        set_enabled(db, True)
    routes.checked(asyncio.run(routes.owner_check(selected)), 200)

    with db.engine('access_migrator').begin() as connection:
        connection.execute(sql("SELECT pg_advisory_xact_lock(hashtextextended('access:studies-account:v1:'||:account,0))"),
                           {'account': selected.account})
        changed = connection.execute(sql(
            'UPDATE access.studies_account_grant SET revoked_at=statement_timestamp(),revoked_by=:actor,'
            'revocation_operation_id=:operation WHERE account_id=:account AND revoked_at IS NULL'),
            {'account': account, 'actor': UUID(principal), 'operation': uuid4()}).rowcount
        require(changed == 1, 'grant revocation did not target one current fixture grant')
    statuses['grant_revoked'] = asyncio.run(routes.observe_denial(
        selected, 403, {IDENTITY_RUNTIME: 1, ACCESS_RUNTIME: 1}))
    fixture.write_once(db.packet / 'denial-statuses.json', statuses)
    return {
        'grant_revoke_denied': statuses['grant_revoked'] == 403,
        'application_disable_denied': statuses['app_disabled'] == 403,
        'provider_ineligible_denied': all(statuses[key] in (401, 403) for key in
                                          ('email_confirmed_at', 'banned_until', 'deleted_at')),
        'local_ineligible_denied': statuses['local_ineligible'] == 403,
        'saved_data_retained': db.snapshot(STORAGE_TABLES) == before,
    }


def sql_refused(db, role, statement):
    engine = db.engine('supabase_admin' if role == STUDIES_OPERATOR else role)
    with engine.connect() as connection:
        if role == STUDIES_OPERATOR:
            connection.exec_driver_sql('SET LOCAL SESSION AUTHORIZATION scribeswell_studies_operator')
            require(connection.exec_driver_sql('SELECT session_user,current_user').one() == (role, role),
                    'NOLOGIN fixture role did not enter restricted session authorization')
        try:
            connection.exec_driver_sql(statement)
        except Exception as error:
            return getattr(getattr(error, 'orig', None), 'sqlstate', None) == '42501'
        return False


def observe_runtime_denials(db, sources, verify_bindings):
    reads = {
        IDENTITY_RUNTIME: ('identity.users', 'auth.users', 'identity.alembic_version', 'cs.identity_sentinel'),
        IDENTITY_SETUP: ('identity.users', 'auth.users', 'identity.alembic_version', 'cs.identity_sentinel'),
        ACCESS_RUNTIME: ('access.studies_account_grant', 'auth.users', 'access.alembic_version', 'cs.identity_sentinel'),
        STUDIES_RUNTIME: ('identity.users', 'auth.users', 'scribeswell_studies.alembic_version', 'cs.identity_sentinel'),
    }
    roles = {
        IDENTITY_RUNTIME: 'identity_migrator', IDENTITY_SETUP: 'identity_migrator',
        ACCESS_RUNTIME: 'access_migrator', STUDIES_RUNTIME: STUDIES_MIGRATOR,
        STUDIES_MIGRATOR: 'postgres', STUDIES_OPERATOR: 'postgres',
    }
    read_denials = [sql_refused(db, role, f'SELECT 1 FROM {table} LIMIT 1')
                    for role, tables in reads.items() for table in tables]
    role_denials = [sql_refused(db, role, 'SET ROLE ' + forbidden) for role, forbidden in roles.items()]
    temp_denials = [sql_refused(db, role, 'CREATE TEMP TABLE forbidden_temp(id integer)')
                    for role in (STUDIES_MIGRATOR, STUDIES_RUNTIME, STUDIES_OPERATOR)]
    verify_bindings()
    return {'raw_owner_auth_ledger_denied': all(read_denials), 'set_role_denied': all(role_denials),
            'create_temp_denied': all(temp_denials),
            'source_bindings_reverified': db.deps.readiness.hosted_source_hashes() == sources}


def prepare_distinct(db, readiness, record, qualification_sha256, selected, counterpart, principal):
    observations = []

    def observe_read_only(connection, cursor, statement, *_):
        if statement.strip().upper() == 'SET TRANSACTION READ ONLY':
            with connection.connection.driver_connection.cursor() as witness:
                witness.execute('SELECT session_user,current_user,current_setting(\'transaction_read_only\')')
                observations.append(witness.fetchone())

    tables = OWNER_TABLES + STORAGE_TABLES
    before = db.snapshot(tables)
    db.deps.event.listen(db.deps.Engine, 'after_cursor_execute', observe_read_only)
    profile = readiness.HOSTED_PROFILE
    arguments = (db.raw('identity_migrator'), db.raw('access_migrator'),
                 db.packet / 'qualification.json', record['release_id'])
    try:
        try:
            readiness.prepare(*arguments, profile=profile, account_id=selected.account)
        except ValueError as error:
            require(str(error) == 'studies_account_pregrant_required',
                    'revoked target refused preparation for a different reason')
        else:
            raise fixture.Refusal('revoked target unexpectedly passed preparation')
        expected = [(role, role, 'on') for role in OWNER_ROLES.values()]
        require(observations == expected, 'revoked-target refusal did not perform the owner read-only checks')
        observations.clear()
        artifact = readiness.prepare(*arguments, profile=profile, account_id=counterpart.account)
        require(observations == expected, 'actual preparation did not use both restricted read-only owner logins')
    finally:
        db.deps.event.remove(db.deps.Engine, 'after_cursor_execute', observe_read_only)
    require(db.snapshot(tables) == before, 'read-only Studies preparation changed owner or saved state')
    require(counterpart.account != selected.account and artifact['account_id'] == counterpart.account
            and artifact['qualified_account_id'] == selected.account
            and artifact['service_actor_id'] == artifact['qualified_service_actor_id'] == principal
            and artifact['qualification_sha256'] == qualification_sha256
            and artifact['sources_sha256'] == readiness.binding_digest(record['sources']),
            'prepared artifact account or exact source bindings differed')
    output = db.packet / 'prepared-artifact.json'
    raw = fixture.canonical(artifact)
    fixture.write_once(output, raw, raw=True)
    require(readiness.validate_artifact(raw.decode('utf-8')) == artifact,
            'prepared artifact validation differed')
    return raw


def run(packet, manifest, approval, target):
    stage = 'worker-admission'
    try:
        admit_worker(packet, manifest, approval, target)
        stage = 'candidate-source-bindings'
        deps = load_dependencies()
        readiness = deps.readiness
        sources = readiness.hosted_source_hashes()
        require(sources == fixture.source_record() and len(sources) == fixture.SOURCE_COUNT,
                'executing owner source closure differs from the verified packet')
        require(tuple(readiness.HOSTED_STAGES) == STAGES, 'owner stage order or inventory differs')
        driver_hash = manifest['inputs']['source_driver']['sha256']
        origin = f'http://127.0.0.1:{target.auth_port}'
        release = 'leave-e1-studies-source-' + target.nonce
        principal = str(uuid4())

        def verify_bindings():
            require(fixture.candidate_binding() == manifest['inputs']['candidate'] and
                    fixture.file_binding(Path(__file__)) == manifest['inputs']['source_driver'],
                    'executed source, driver or catalogue drifted')

        with ExitStack() as stack:
            stage = 'fresh-owner-bootstrap'
            db = FixtureDatabase(deps, packet, target, stack)
            subjects = signup(deps.httpx, origin)
            selected, counterpart = subjects
            provision_owner_authority(db, subjects, principal)
            stage = 'native-storage-preparation'
            fixture.guard.disk_guard()
            db.migrate_storage()
            fixture.write_once(packet / 'studies-context.json', {
                'roles': {role: db.raw(role) for role in (IDENTITY_RUNTIME, IDENTITY_SETUP, ACCESS_RUNTIME,
                                                        STUDIES_MIGRATOR, STUDIES_RUNTIME)},
                'subjects': [subject.account for subject in subjects],
            })
            base = {
                'schema_version': readiness.HOSTED_VERSION, 'profile': PROFILE,
                'release_id': release, 'account_id': selected.account,
                'service_actor_id': principal, 'driver_sha256': driver_hash,
            }
            evidence = StageEvidence(packet, base | {'executed_sources': sources}, readiness.HOSTED_STAGES)
            stage = STAGES[0]
            evidence.record(stage, observe_owners(db, readiness, subjects, principal))
            stage = STAGES[1]
            evidence.record(stage, observe_provider(db, origin, subjects))

            record = base | {
                'identity_revision': readiness.HOSTED_IDENTITY_HEAD,
                'access_revision': readiness.HOSTED_ACCESS_HEAD, 'mode': readiness.BOUNDED_MODE,
                'enrollment_enabled': False, 'runtime_sources': readiness.runtime_hashes(),
                'owner_reference_sha256': readiness.HOSTED_REFERENCE_SHA256,
            }
            provisional = record | {
                'qualified_account_id': selected.account, 'qualified_service_actor_id': principal,
                'qualification_sha256': '0' * 64, 'sources_sha256': readiness.binding_digest(sources),
                'proof_sha256': dict.fromkeys(STAGES, '0' * 64),
            }
            readiness.validate_hosted_artifact(provisional)
            fixture.write_once(packet / 'provisional-native-test-input.json', provisional)
            stage = STAGES[2]
            routes = SourceRoutes(db, fixture.canonical(provisional), origin)
            prior_note, boundaries = asyncio.run(routes.observe_boundaries(selected, counterpart))
            evidence.record(stage, boundaries)
            stage = STAGES[3]
            evidence.record(stage, observe_current_denials(db, routes, selected, principal))
            stage = STAGES[4]
            evidence.record(stage, observe_runtime_denials(db, sources, verify_bindings))

            stage = 'closed-source-qualification'
            proof_hashes = evidence.proof_hashes()
            qualification = record | {'sources': sources, 'cases': dict.fromkeys(proof_hashes, True),
                                      'proof_sha256': proof_hashes}
            path = packet / 'qualification.json'
            qualification_raw = fixture.canonical(qualification)
            fixture.write_once(path, qualification_raw, raw=True)
            readiness.validate_hosted_qualification(readiness.closed_json(qualification_raw), packet)
            qualification_sha256 = fixture.sha(qualification_raw)
            stage = 'distinct-read-only-artifact-preparation'
            artifact_raw = prepare_distinct(db, readiness, qualification, qualification_sha256,
                                            selected, counterpart, principal)
            artifact_sha256 = fixture.sha(artifact_raw)
            stage = 'prepared-artifact-save-and-reload'
            proved_routes = SourceRoutes(db, artifact_raw, origin)
            selected_before = db.snapshot(STORAGE_TABLES, account=selected.account)
            asyncio.run(proved_routes.save_reload(counterpart))
            proved_routes.checked(asyncio.run(proved_routes.owner_check(selected)), 403)
            proved_routes.checked(asyncio.run(proved_routes.request(
                proved_routes.consumer, 'GET', prior_note, counterpart)), 404)
            require(db.snapshot(STORAGE_TABLES, account=selected.account) == selected_before,
                    'prepared counterpart changed previously acknowledged private data')
            verify_bindings()
            require(readiness.hosted_source_hashes() == sources, 'terminal source files changed')
            fixture.verify_evidence_files(packet, qualification_sha256, artifact_sha256, proof_hashes)
            fixture.write_once(packet / 'source-observations.json', {
                'schema_version': readiness.HOSTED_VERSION, 'profile': PROFILE, 'release_id': release,
                'source_map_sha256': readiness.binding_digest(sources), 'driver_sha256': driver_hash,
                'qualification_sha256': qualification_sha256, 'artifact_sha256': artifact_sha256,
                'proof_sha256': proof_hashes,
                'actual_owner_preparation': True, 'read_only_owner_transactions': True,
                'revoked_preparation_refused': True, 'distinct_prepared_account': True,
                'completed_route': True,
            })
    except BaseException as error:
        safe = {'stage': stage, 'type': type(error).__name__,
                'frames': [{'file': Path(frame.filename).name, 'line': frame.lineno,
                            'function': frame.name} for frame in traceback.extract_tb(error.__traceback__)]}
        state = getattr(getattr(error, 'orig', error), 'sqlstate', None)
        if isinstance(state, str) and re.fullmatch('[0-9A-Z]{5}', state):
            safe['sqlstate'] = state
        if isinstance(error, fixture.Refusal):
            safe['refusal'] = str(error)
        fixture.write_once(packet / 'source-worker-error.json', safe)
        raise
