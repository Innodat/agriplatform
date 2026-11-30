"""KDG's bounded, disposable PostgreSQL qualification for Story 1.2."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from secrets import token_urlsafe
import subprocess
import sys
import tempfile
from time import monotonic, sleep
from uuid import uuid4

import httpx
import psycopg
from psycopg import sql
from sqlalchemy import URL


APP = Path('/proof/app')
PREVIOUS = Path('/previous')
QUESTIONNAIRE_CANDIDATE = 'candidates/initial_questionnaire'
PORT = 55431
DB = f'kdg_schema_{uuid4().hex}'
PRIOR = '0003_kdg_provision_eligibility'
HEAD = '0004_kdg_questionnaire_setup'
OWNER = 'kdg_capture_questionnaire_owner'
OPERATOR = 'kdg_capture_operator'
RUNTIME = 'kdg_capture_runtime'
MIGRATOR = 'kdg_capture_migrator'
OUTSIDER = 'kdg_fixture_outsider'
ROLES = {role: token_urlsafe(24) for role in (OPERATOR, RUNTIME, MIGRATOR, OUTSIDER)}
WRAPPER = 'SELECT kdg_capture.bootstrap_initial_questionnaire(%s)'


def connect(role, database=DB, *, autocommit=False):
    return psycopg.connect(host='127.0.0.1', port=PORT, dbname=database, user=role,
                           password=ROLES.get(role, 'synthetic-kdg-bootstrap'), sslmode='disable',
                           connect_timeout=3, passfile='/dev/null', autocommit=autocommit,
                           options='-c statement_timeout=5000 -c lock_timeout=2000 -c transaction_timeout=8000')


def db_url(role):
    return URL.create('postgresql+psycopg', username=role, password=ROLES[role], host='127.0.0.1',
                      port=PORT, database=DB).render_as_string(hide_password=False)


def setup_database():
    with connect('postgres', 'postgres', autocommit=True) as conn:
        version = conn.execute('SHOW server_version').fetchone()[0]
        assert version.startswith('17.')
        for role, secret in ROLES.items():
            conn.execute(sql.SQL('CREATE ROLE {} LOGIN NOINHERIT PASSWORD {}').format(
                sql.Identifier(role), sql.Literal(secret)))
        conn.execute(sql.SQL('CREATE ROLE {} NOLOGIN NOINHERIT').format(sql.Identifier(OWNER)))
        conn.execute(sql.SQL('GRANT {} TO {} WITH INHERIT FALSE, SET TRUE').format(
            sql.Identifier(OWNER), sql.Identifier(MIGRATOR)))
        conn.execute(sql.SQL('CREATE DATABASE {} TEMPLATE template0').format(sql.Identifier(DB)))
        conn.execute(sql.SQL('REVOKE ALL ON DATABASE {} FROM PUBLIC').format(sql.Identifier(DB)))
        conn.execute(sql.SQL('GRANT CONNECT ON DATABASE {} TO {}').format(sql.Identifier(DB),
                     sql.SQL(',').join(map(sql.Identifier, ROLES))))
    with connect('postgres') as conn:
        conn.execute('CREATE SCHEMA kdg_capture AUTHORIZATION kdg_capture_migrator')
        conn.execute('GRANT USAGE ON SCHEMA kdg_capture TO kdg_capture_runtime')
        conn.execute('CREATE SCHEMA identity; CREATE TABLE identity.actor(id uuid PRIMARY KEY)')
    return version


def migrate(expected, candidates):
    from alembic import command
    from alembic.config import Config

    os.environ.update(KDG_MIGRATION_TARGET_ID='kdg-story31-synthetic',
                      KDG_MIGRATION_ENVIRONMENT_KIND='local_disposable',
                      KDG_MIGRATION_SYNTHETIC_PORT=str(PORT), KDG_MIGRATION_DATABASE_URL=db_url(MIGRATOR))
    config = Config(str(APP / 'alembic.ini'))
    config.set_main_option('version_locations', os.pathsep.join(
        str(APP / 'migrations' / name) for name in ('versions', 'predecessors', *candidates)))
    command.upgrade(config, 'head')
    with connect(MIGRATOR) as conn:
        assert conn.execute('SELECT version_num FROM kdg_capture.alembic_version').fetchall() == [(expected,)]


def envelope(org, definition):
    return {'command': 'questionnaire.bootstrap_initial', 'schema_version': 1, 'operation_id': str(uuid4()),
            'scope': {'kind': 'organization', 'org_id': org}, 'reason_code': 'synthetic_fixture',
            'evidence_ref': 'fixture:story/1.2', 'payload': {'questionnaire_id': str(uuid4()),
                'version_id': str(uuid4()), 'expected_absent': True, 'definition': definition}}


def target(doc):
    return doc['scope']['org_id'], doc['payload']['questionnaire_id'], doc['payload']['version_id']


def bind(doc, actor):
    with connect(MIGRATOR) as conn:
        conn.execute('DELETE FROM kdg_capture.questionnaire_operator_binding')
        conn.execute('''INSERT INTO kdg_capture.questionnaire_operator_binding VALUES
            ('kdg_capture_operator', 'kdg_capture_operator'::regrole::oid, %s, %s, %s, %s, true)''',
            (actor, *target(doc)))


def canonical(doc):
    return json.dumps(doc, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def expect(role, state, statement, params=None):
    try:
        with connect(role) as conn:
            conn.execute(statement, params)
    except psycopg.Error as error:
        assert error.sqlstate == state, (state, error.sqlstate, error.diag.message_primary)
    else:
        raise AssertionError('restricted_statement_succeeded')


def checkout(doc):
    with connect(OPERATOR) as conn:
        return conn.execute(WRAPPER, (canonical(doc),)).fetchone()[0]


def cli(doc, *, error=None, discard_receipt=False):
    with tempfile.TemporaryDirectory(dir='/tmp') as scratch:
        file = Path(scratch) / 'operator-credential'
        file.touch(mode=0o600)
        file.write_text(db_url(OPERATOR) + '\n')
        result = subprocess.run([sys.executable, '-B', '-P', str(APP / 'deployment/questionnaire_setup.py'),
                                 '--synthetic', '--credential-file', str(file)], input=json.dumps(doc), text=True,
                                stdout=subprocess.DEVNULL if discard_receipt else subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=6,
                                env={'PYTHONPATH': os.environ['PYTHONPATH'], 'PYTHONNOUSERSITE': '1',
                                     'PGSERVICE': 'must-not-be-used'})
    assert not result.stderr, 'operator_wrote_diagnostics_to_stderr'
    if discard_receipt:
        assert result.returncode == 0
        return None
    value = json.loads(result.stdout)
    if error:
        assert (result.returncode, value) == (1, {'error_id': error})
    else:
        assert result.returncode == 0, value
    return value


def evidence(doc):
    with connect('postgres') as conn:
        return conn.execute('''SELECT q.created_by::text, v.published_by::text, r.executor_actor_id::text,
            q.created_at, v.published_at, r.committed_at, v.definition, v.definition_hash,
            r.fingerprint_version, r.input_digest, r.reason_code, r.evidence_ref, r.event_id::text
            FROM kdg_capture.questionnaire AS q
            JOIN kdg_capture.questionnaire_version AS v ON (v.org_id,v.questionnaire_id)=(q.org_id,q.id)
            JOIN kdg_capture.questionnaire_setup_receipt AS r
              ON (r.org_id,r.questionnaire_id,r.version_id)=(v.org_id,v.questionnaire_id,v.id)
            WHERE (q.org_id,q.id,v.id)=(%s,%s,%s)''', target(doc)).fetchall()


def assert_absent(doc):
    _, questionnaire, version = target(doc)
    with connect('postgres') as conn:
        for table, field, key in (('questionnaire', 'id', questionnaire),
                                  ('questionnaire_version', 'id', version),
                                  ('questionnaire_setup_receipt', 'questionnaire_id', questionnaire)):
            assert conn.execute(sql.SQL('SELECT count(*) FROM kdg_capture.{} WHERE {}=%s').format(
                sql.Identifier(table), sql.Identifier(field)), (key,)).fetchone() == (0,)


def seed_previous(doc, actor, *, add_version=False):
    org, questionnaire, version = target(doc)
    definition = doc['payload']['definition']
    with connect('postgres') as conn:
        if not add_version:
            conn.execute('INSERT INTO kdg_capture.questionnaire (id,org_id,created_by) VALUES (%s,%s,%s)',
                         (questionnaire, org, actor))
        conn.execute('''INSERT INTO kdg_capture.questionnaire_version
            (id,org_id,questionnaire_id,display_version,definition,definition_hash,published_by)
            VALUES (%s,%s,%s,%s,%s::jsonb,%s,%s)''',
            (version, org, questionnaire, 2 if add_version else 1, canonical(definition),
             sha256(canonical(definition).encode()).hexdigest(), actor))


def run_race(winner, contender, *, expected):
    with connect(OPERATOR) as held, ThreadPoolExecutor(max_workers=1) as pool:
        first = held.execute(WRAPPER, (canonical(winner),)).fetchone()[0]
        with connect(OPERATOR) as waiting:
            def invoke():
                try:
                    result = waiting.execute(WRAPPER, (canonical(contender),)).fetchone()[0]
                    waiting.commit()
                    return result
                except psycopg.Error as error:
                    waiting.rollback()
                    return error.sqlstate
            pending = pool.submit(invoke)
            with connect('postgres', autocommit=True) as observer:
                end = monotonic() + 0.75
                while monotonic() < end:
                    blocked = observer.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',
                                               (waiting.info.backend_pid,)).fetchone()
                    if blocked == ('Lock',):
                        break
                    sleep(0.01)
                else:
                    raise AssertionError('concurrent_contender_did_not_wait')
            held.commit()
            assert pending.result(timeout=2) == (first if expected == 'replay' else expected)
    return first


async def consumer(root, database, doc, *, prior=False, foreign=None, latest=None):
    sys.path.insert(0, str(root / 'api'))
    from runtime import create_app

    org, questionnaire, version = target(doc)
    read_permission = 'kdg_capture.capture.read.own'
    subjects = {token: tuple(str(uuid4()) for _ in range(3)) for token in ('current', 'administrator')}
    calls = []

    def access(request):
        payload = json.loads(request.content)
        assert payload['authorization_scope'] == {'kind': 'organization', 'org_id': org}
        assert request.url.path == '/v2/check' and request.headers['x-service-key'] == 'fixture-service'
        permission = payload['permission']
        calls.append(permission)
        token = request.headers['authorization'].removeprefix('Bearer ')
        if token == 'outage':
            return httpx.Response(503, json={'detail': {'code': 'upstream_unavailable'}})
        if permission != read_permission or token not in subjects:
            return httpx.Response(403, json={'detail': {'code': 'access_denied'}})
        account, actor, decision = subjects[token]
        return httpx.Response(200, json={'permission': permission, 'account_id': account,
            'actor_id': actor, 'membership_id': '1', 'decision_id': decision,
            'checked_at': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            'authorization_scope': payload['authorization_scope'],
            'resource_scope': {'kind': 'own_account', 'account_id': account}})

    app = create_app({'KDG_ORG_ID': org, 'KDG_QUESTIONNAIRE_ID': questionnaire,
                      'KDG_OWN_DATABASE_URL': database, 'KDG_ACCESS_URL': 'https://access.invalid',
                      'KDG_SERVICE_KEY': 'fixture-service'}, transport=httpx.MockTransport(access))
    async with app.router.lifespan_context(app), httpx.AsyncClient(
            base_url='https://kdg.invalid', transport=httpx.ASGITransport(app=app)) as client:
        async def get(path, token='current'):
            response = await client.get(path, headers={'Authorization': f'Bearer {token}'} if token else {})
            assert response.headers['cache-control'] == 'private, no-store'
            return response
        if not prior:
            path = f'/api/v1/questionnaire-versions/{version}'
            for token in subjects:
                exact = await get(path, token)
                assert exact.status_code == 200 and exact.json() == {
                    'questionnaire_id': questionnaire, 'questionnaire_version_id': version,
                    'questionnaire_version': '1', 'definition': doc['payload']['definition']}
            assert calls == [read_permission, read_permission]
            missing = await get('/api/v1/questionnaire-versions/' + str(uuid4()))
            other = await get('/api/v1/questionnaire-versions/' + foreign)
            assert missing.status_code == other.status_code == 404 and missing.json() == other.json()
            for token, status, error in ((None, 401, 'authentication_required'), ('retired', 403, 'access_denied'),
                                         ('no-grant', 403, 'access_denied'),
                                         ('outage', 503, 'authorization_unavailable')):
                denied = await get(path, token)
                assert (denied.status_code, denied.json()['error_id']) == (status, error)
        calls.clear()
        result = await get('/api/v1/provision')
        assert result.status_code == 200, result.status_code
        selected = latest or doc
        found = result.json()['questionnaire']
        assert found['questionnaire_version_id'] == target(selected)[2]
        assert found['definition'] == selected['payload']['definition']
        assert len(calls) == 4 and calls[0] == read_permission


def previous_consumer(doc):
    subprocess.run(['/opt/previous-python/bin/python3.15', '-B', '-P', __file__, '--previous-consumer'],
                   env={'PYTHONPATH': '/opt/previous-site-packages', 'PYTHONNOUSERSITE': '1',
                        'KDG_PROOF_RUNTIME_DATABASE': db_url(RUNTIME)},
                   text=True, input=json.dumps(doc), check=True, timeout=10)


def run():
    sys.path[:0] = [str(APP / 'api'), str(APP / 'deployment')]
    from questionnaire import initial_definition

    postgres = setup_database()
    actor, org = str(uuid4()), str(uuid4())
    definition = initial_definition([str(uuid4()) for _ in range(4)]).model_dump(mode='json')
    doc = envelope(org, definition)
    old = envelope(org, definition)
    migrate(PRIOR, ())
    from owned_migration import MigrationError
    seed_previous(old, actor)
    previous_consumer(old)
    for role in (RUNTIME, OPERATOR):
        with connect('postgres') as conn:
            conn.execute(sql.SQL('GRANT kdg_capture_migrator TO {} WITH INHERIT TRUE').format(sql.Identifier(role)))
        try:
            migrate(HEAD, (QUESTIONNAIRE_CANDIDATE,))
        except MigrationError as error:
            assert str(error) == 'owned_migration_failed_requires_reconciliation'
        else:
            raise AssertionError('inherited_migration_role_admitted')
        with connect('postgres') as conn:
            assert conn.execute('SELECT version_num FROM kdg_capture.alembic_version').fetchall() == [(PRIOR,)]
            assert conn.execute("SELECT to_regprocedure('kdg_capture.bootstrap_initial_questionnaire(text)')").fetchone() == (None,)
            conn.execute(sql.SQL('REVOKE kdg_capture_migrator FROM {}').format(sql.Identifier(role)))
    migrate(HEAD, (QUESTIONNAIRE_CANDIDATE,))
    migrate(HEAD, (QUESTIONNAIRE_CANDIDATE,))
    previous_consumer(old)
    cli(doc, error='access_denied')
    with connect(OPERATOR) as conn:
        conn.execute("SELECT set_config('app.mode','own_write',true),set_config('app.org_id',%s,true),"
                     "set_config('app.actor_id',%s,true)", (org, actor))
        try:
            conn.execute(WRAPPER, (canonical(doc),))
        except psycopg.errors.InsufficientPrivilege:
            conn.rollback()
        else:
            raise AssertionError('guc_forged_operator_binding')
    assert_absent(doc)
    bind(doc, actor)
    with connect('postgres') as conn:
        conn.execute('INSERT INTO identity.actor VALUES (%s)', (actor,))
        conn.execute('GRANT USAGE ON SCHEMA kdg_capture TO kdg_fixture_outsider')
        conn.execute('GRANT EXECUTE ON FUNCTION kdg_capture.bootstrap_initial_questionnaire(text) TO kdg_fixture_outsider')
    expect(OUTSIDER, '42501', WRAPPER, (canonical(doc),))
    expect(RUNTIME, '42501', WRAPPER, (canonical(doc),))
    for statement in ('SET ROLE kdg_capture_migrator', 'SET ROLE kdg_capture_questionnaire_owner',
                      'SELECT * FROM identity.actor', 'SELECT * FROM kdg_capture.alembic_version',
                      'SELECT * FROM kdg_capture.questionnaire_operator_binding',
                      'SELECT * FROM kdg_capture.questionnaire_setup_receipt',
                      'SELECT * FROM kdg_capture.questionnaire',
                      'CREATE TABLE kdg_capture.operator_probe (id int)',
                      'INSERT INTO kdg_capture.questionnaire DEFAULT VALUES',
                      'INSERT INTO kdg_capture.questionnaire_version DEFAULT VALUES'):
        expect(OPERATOR, '42501', statement)
    for foreign_doc in (envelope(str(uuid4()), definition), envelope(org, definition)):
        cli(foreign_doc, error='access_denied')
    invalid = deepcopy(doc)
    invalid['actor_id'] = actor
    expect(OPERATOR, '22023', WRAPPER, (canonical(invalid),))
    cli(invalid, error='command_invalid')
    invalid = deepcopy(doc)
    invalid['payload']['definition']['questions'][0]['label'] = 'forged'
    expect(OPERATOR, '22023', WRAPPER, (canonical(invalid),))
    expect(OPERATOR, '22023', WRAPPER, (canonical(doc).replace('"schema_version":1', '"schema_version":1.0', 1),))
    assert_absent(doc)

    lock_value = {'caller_id': actor, 'caller_kind': 'actor', 'command_type': doc['command'],
                  'lock_version': 1, 'operation_id': doc['operation_id'], 'owner_schema': 'kdg_capture',
                  'scope_id': org, 'scope_kind': 'organization'}
    lock = int.from_bytes(sha256(canonical(lock_value).encode()).digest()[:8], 'big', signed=True)
    with connect('postgres') as conn:
        conn.execute('SELECT pg_advisory_xact_lock(%s)', (lock,))
        cli(doc, error='operation_busy')
    assert_absent(doc)

    with connect('postgres') as conn:
        conn.execute('''CREATE FUNCTION kdg_capture.fixture_fail_receipt() RETURNS trigger
            LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='fixture_failure'; END $$''')
        conn.execute('''CREATE TRIGGER fixture_fail_receipt BEFORE INSERT ON kdg_capture.questionnaire_setup_receipt
            FOR EACH ROW EXECUTE FUNCTION kdg_capture.fixture_fail_receipt()''')
    cli(doc, error='operation_unavailable')
    assert_absent(doc)
    with connect('postgres') as conn:
        conn.execute('DROP TRIGGER fixture_fail_receipt ON kdg_capture.questionnaire_setup_receipt')
        conn.execute('DROP FUNCTION kdg_capture.fixture_fail_receipt()')

    cli(doc, discard_receipt=True)
    first = cli(doc)
    assert cli(doc) == first
    assert cli({key: value for key, value in reversed(tuple(doc.items()))}) == first
    changed = {**doc, 'evidence_ref': 'fixture:changed'}
    cli(changed, error='operation_payload_mismatch')
    cli({**doc, 'operation_id': str(uuid4())}, error='operation_conflict')
    receipt = evidence(doc)
    assert len(receipt) == 1 and receipt[0][:3] == (actor, actor, actor)
    assert receipt[0][3] == receipt[0][4] == receipt[0][5]
    assert datetime.fromisoformat(first['committed_at']) == receipt[0][5]
    assert receipt[0][6:] == (definition, sha256(canonical(definition).encode()).hexdigest(), 'sha256-jcs-v1',
        sha256(canonical(doc).encode()).digest(), doc['reason_code'], doc['evidence_ref'], first['result']['event_id'])
    with connect(MIGRATOR) as conn:
        conn.execute('UPDATE kdg_capture.questionnaire_operator_binding SET enabled=false')
    cli(doc, error='access_denied')
    assert evidence(doc) == receipt

    for expected in ('replay', 'P0002'):
        race = envelope(org, definition)
        bind(race, actor)
        contender = race if expected == 'replay' else {**race, 'operation_id': str(uuid4())}
        original = run_race(race, contender, expected=expected)
        assert checkout(race) == original and len(evidence(race)) == 1
    for table, column in (('questionnaire', 'created_by'), ('questionnaire_version', 'published_by'),
                          ('questionnaire_setup_receipt', 'executor_actor_id')):
        expect('postgres', '23514', f'UPDATE kdg_capture.{table} SET {column}={column}')
        expect(RUNTIME, '42501', f'UPDATE kdg_capture.{table} SET {column}={column}')
        expect(OPERATOR, '42501', f'DELETE FROM kdg_capture.{table}')
    previous_consumer(doc)
    foreign = envelope(str(uuid4()), definition)
    seed_previous(foreign, actor)
    latest = deepcopy(doc)
    latest['payload']['version_id'] = str(uuid4())
    seed_previous(latest, actor, add_version=True)
    assert evidence(doc) == receipt
    asyncio.run(consumer(APP, db_url(RUNTIME), doc, foreign=target(foreign)[2], latest=latest))
    print(json.dumps({'passed': True, 'server_version': postgres, 'revisions': [PRIOR, HEAD, HEAD],
        'checks': ['predecessor_http_before_and_after', 'inherited_migration_role_refusal_and_retry',
                   'original_login_and_direct_grants', 'scope_and_canonical_input',
                   'bounded_outcome_lock_wait', 'atomic_failure_and_retry', 'cli_commit_and_lost_response_replay',
                   'server_attribution_digest_and_immutable_evidence', 'revoked_replay', 'observed_duplicate_and_create_races',
                   'restricted_http_exact_version_foreign_denial_outage_latest_provision']}))


if __name__ == '__main__':
    if Path(__file__).resolve() != APP / 'migrations/tests/qualify_questionnaire_setup.py':
        raise SystemExit('kdg_questionnaire_proof_requires_isolated_carrier')
    if sys.argv[1:] == ['--previous-consumer']:
        asyncio.run(consumer(PREVIOUS, os.environ['KDG_PROOF_RUNTIME_DATABASE'], json.load(sys.stdin), prior=True))
    elif not sys.argv[1:]:
        run()
    else:
        raise SystemExit('kdg_questionnaire_proof_arguments_invalid')
