"""Exercise D4 through real owner HTTP in an already guarded synthetic clone."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import json
from threading import Barrier, Lock
from time import monotonic, sleep
from uuid import UUID, uuid4

import httpx
import psycopg
from psycopg import sql
from psycopg.errors import InsufficientPrivilege, RaiseException

from leave_draft_input_native_fixture import private, raw


def verify_discard(context):
    """Return safe operation witnesses for independent custody verification."""
    frame = context['frame']
    admin_url = raw(context['urls']['admin'])
    runtime_url = raw(context['leave_urls']['leave_runtime'])
    apis = context['apis']
    other_org, org = context['orgs']
    subject, other_subject = context['subjects'][:2]
    employment = subject['employments'][org]
    actor = subject['actor_id']
    expected_database = frame['database']
    if expected_database == frame['template']:
        raise ValueError('discard_requires_disposable_clone')
    attempts = context['out'] / 'discard-api-attempts'
    attempts.mkdir(mode=0o700)
    attempt_lock = Lock()
    attempt_count = 0

    @contextmanager
    def connection(url=admin_url):
        with psycopg.connect(url, connect_timeout=5, options='-c statement_timeout=5000 -c lock_timeout=2000') as db:
            assert db.execute('SELECT current_database()').fetchone() == (expected_database,)
            yield db

    def scope(db, owner=subject, organization=org):
        db.execute("""SELECT set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),
                             set_config('app.account_id',%s,true),set_config('app.employment_id',%s,true),
                             set_config('app.mode','own_write',true)""",
                   (organization, owner['actor_id'], owner['account'], owner['employments'][organization]))

    def request(method, suffix, command=None, *, arm=0, who=subject, organization=org):
        nonlocal attempt_count
        path = f'/v1/organizations/{organization}{suffix}'
        operation = command.get('operation_id') if command else None
        if operation:
            with attempt_lock:
                attempt_count += 1
                index = attempt_count
            private(attempts / f'{index:03}-issued.json', {
                'operation_id': operation, 'org_id': organization, 'actor_id': who['actor_id'],
                'employment_id': who['employments'][organization], 'method': method, 'target': suffix,
                'guard': command.get('expected_revision', command.get('expected_scope_generation')), 'arm': arm,
            })
        response = httpx.request(method, apis[arm] + path, json=command, timeout=13, trust_env=False,
                                 headers={'Authorization': 'Bearer ' + who['access_token']})
        if operation:
            private(attempts / f'{index:03}-returned.json', {'operation_id': operation, 'status_code': response.status_code})
        return response

    def accepted(response):
        assert response.status_code == 200
        assert response.headers['cache-control'] == 'private, no-store'
        return response.json()

    def rejected(response, status, error):
        assert response.status_code == status and response.json()['error_id'] == error
        return response.json()['details']

    def outcome(operation, **kwargs):
        return accepted(request('GET', '/operations/' + operation, **kwargs))

    def stored(draft):
        with connection() as db:
            return db.execute("""SELECT d.state,d.revision,d.input,d.discarded_by,d.discarded_at,
                                        d.created_by,d.created_at,d.updated_by,d.updated_at,s.generation
                                 FROM leave.draft d JOIN leave.draft_scope s USING(org_id,employment_id)
                                 WHERE d.org_id=%s AND d.employment_id=%s AND d.id=%s""",
                              (org, employment, draft)).fetchone()

    @contextmanager
    def fail_discard_receipt(operation):
        name = 'fixture_d4_discard_receipt'
        predicate = sql.SQL("NEW.command='discard' AND NEW.org_id={} AND NEW.employment_id={} AND NEW.operation_id={}").format(
            sql.Literal(org), sql.Literal(employment), sql.Literal(operation))
        with connection() as db:
            body = sql.SQL("BEGIN IF {} THEN RAISE EXCEPTION 'fixture_d4_evidence_failure'; END IF; RETURN NEW; END;").format(predicate)
            db.execute(sql.SQL('CREATE FUNCTION leave.{}() RETURNS trigger LANGUAGE plpgsql AS {}').format(
                sql.Identifier(name), sql.Literal(body.as_string(db))))
            db.execute(sql.SQL('CREATE TRIGGER {} BEFORE INSERT ON leave.operation_receipt FOR EACH ROW EXECUTE FUNCTION leave.{}()').format(
                sql.Identifier(name), sql.Identifier(name)))
        try:
            yield
        finally:
            with connection() as db:
                db.execute(sql.SQL('DROP TRIGGER {} ON leave.operation_receipt').format(sql.Identifier(name)))
                db.execute(sql.SQL('DROP FUNCTION leave.{}()').format(sql.Identifier(name)))

    def race(first, second):
        """Queue both real HTTP writes behind the restricted scope row lock."""
        def waiting(monitor, count, limit):
            while monotonic() < limit:
                found, = monitor.execute("""SELECT count(*) FROM pg_stat_activity
                    WHERE datname=current_database() AND usename='leave_runtime' AND wait_event_type='Lock'
                    AND query LIKE 'SELECT generation FROM leave.draft_scope%'""").fetchone()
                if found == count:
                    return
                sleep(0.01)
            raise AssertionError('discard_race_waiters_not_observed')

        with ThreadPoolExecutor(max_workers=2) as pool:
            with connection(runtime_url) as lock, closing(psycopg.connect(
                admin_url, connect_timeout=5, autocommit=True, options='-c statement_timeout=1000',
            )) as monitor:
                assert monitor.execute('SELECT current_database()').fetchone() == (expected_database,)
                scope(lock)
                assert lock.execute('SELECT generation FROM leave.draft_scope WHERE org_id=%s AND employment_id=%s FOR UPDATE',
                                    (org, employment)).fetchone() is not None
                limit = monotonic() + 0.85
                a = pool.submit(first)
                waiting(monitor, 1, limit)
                b = pool.submit(second)
                waiting(monitor, 2, limit)
            return a.result(), b.result()

    @contextmanager
    def without_permission(permission):
        with connection() as db:
            grant, revision = db.execute("""SELECT id,revision FROM access.grants WHERE org_id=%s AND user_id=%s
                                           AND permission=%s AND revoked_at IS NULL""",
                                         (org, subject['account'], permission)).fetchone()
        target = dict(account_id=subject['account'], membership_id=subject['memberships'][org], permission=permission)
        operate = context['operate']
        revoked = operate('access', 'grant.revoke', dict(**target, grant_id=grant, expected_revision=str(revision)), org)
        try:
            yield
        finally:
            operate('access', 'grant.assign', dict(**target, expected_revision=revoked.result.revision), org)

    def command(revision):
        return {'operation_id': str(uuid4()), 'expected_revision': revision}

    current = accepted(request('GET', '/me/draft-context?draft_context_version=1'))
    assert current['active_draft'] is None
    generation = current['scope_generation']
    start = {'operation_id': str(uuid4()), 'expected_scope_generation': generation}
    started = accepted(request('POST', '/me/draft/start', start))
    draft = started['result']['draft_id']
    path = '/drafts/' + draft
    empty = accepted(request('GET', path))['input']
    original_save = {**command(started['result']['revision']), 'input': {**empty, 'note': 'Synthetic discard input'}}
    original = accepted(request('PUT', path + '/input', original_save))
    first_guard = original['result']['revision']
    faulted = command(first_guard)
    baseline = stored(draft)
    with fail_discard_receipt(faulted['operation_id']):
        rejected(request('POST', path + '/discard', faulted), 503, 'outcome_unresolved')
        assert stored(draft) == baseline
        assert outcome(faulted['operation_id']) == {'operation_id': faulted['operation_id'], 'status': 'unresolved'}

    stale = command(first_guard)
    latest_save = {**command(first_guard), 'input': {**empty, 'note': 'Synthetic concurrent input'}}
    saved, stale_discard = race(lambda: request('PUT', path + '/input', latest_save),
                               lambda: request('POST', path + '/discard', stale, arm=1))
    latest = accepted(saved)
    second_guard = latest['result']['revision']
    assert rejected(stale_discard, 409, 'leave.draft_revision_conflict') == {'current_revision': second_guard}
    assert stored(draft)[2] == latest_save['input']
    # Give each valid but unrelated caller an existing scope. The protected
    # command must reject the foreign target at the draft lookup.
    for who, organization in ((other_subject, org), (subject, other_org)):
        with connection(runtime_url) as db:
            scope(db, who, organization)
            db.execute('INSERT INTO leave.draft_scope(org_id,employment_id,generation) VALUES(%s,%s,0)',
                       (organization, who['employments'][organization]))
        foreign = request('POST', path + '/discard', command(second_guard), who=who, organization=organization)
        assert rejected(foreign, 404, 'resource_not_found') == {}

    discard = command(second_guard)
    delayed_save = {**command(second_guard), 'input': original_save['input']}
    discarded, late = race(lambda: request('POST', path + '/discard', discard, arm=1),
                           lambda: request('PUT', path + '/input', delayed_save))
    committed = accepted(discarded)
    closed_revision, advanced_generation = str(int(second_guard) + 1), str(int(generation) + 1)
    assert committed == {'operation_id': discard['operation_id'], 'status': 'committed', 'result': {
        'command': 'discard', 'draft_id': draft, 'revision': closed_revision,
        'scope_generation': advanced_generation, 'disposition': 'discarded'}}
    assert rejected(late, 409, 'leave.draft_discarded') == {'draft_id': draft}
    closed = stored(draft)
    assert closed[:4] == ('discarded', int(closed_revision), None, UUID(actor)) and closed[4] is not None
    assert closed[5:7] == baseline[5:7] and closed[7:9] == closed[3:5] and str(closed[9]) == advanced_generation
    assert 'input' not in accepted(request('GET', path))
    current = accepted(request('GET', '/me/draft-context?draft_context_version=1'))
    assert current['scope_generation'] == advanced_generation and current['active_draft'] is None
    assert rejected(request('POST', '/me/draft/start', {**start, 'operation_id': str(uuid4())}),
                    409, 'leave.draft_start_outdated') == {'current_scope_generation': advanced_generation}

    advance = Barrier(2, timeout=5)

    def fresh(arm):
        advance.wait()
        return accepted(request('POST', '/me/draft/start', {
            'operation_id': str(uuid4()), 'expected_scope_generation': advanced_generation,
        }, arm=arm))

    with ThreadPoolExecutor(max_workers=2) as pool:
        replacements = list(pool.map(fresh, range(2)))
    replacement = replacements[0]['result']['draft_id']
    assert replacement != draft and replacement == replacements[1]['result']['draft_id']
    assert {item['result']['disposition'] for item in replacements} == {'created', 'resumed'}
    replacement_path = '/drafts/' + replacement
    new_draft = accepted(request('GET', replacement_path))
    assert new_draft['revision'] == '1' and new_draft['input'] == empty
    assert accepted(request('POST', '/me/draft/start', start, arm=1)) == started
    assert accepted(request('PUT', path + '/input', original_save, arm=1)) == original
    assert accepted(request('POST', path + '/discard', discard)) == committed
    assert outcome(discard['operation_id'], arm=1) == committed
    rejected(request('POST', path + '/discard', {**discard, 'expected_revision': closed_revision}), 409, 'operation_mismatch')
    with without_permission('leave.request.own.manage'):
        rejected(request('POST', replacement_path + '/discard', command('1')), 403, 'access_denied')
        assert accepted(request('POST', path + '/discard', discard)) == committed
    with without_permission('leave.request.own.read'):
        rejected(request('POST', path + '/discard', discard), 403, 'access_denied')
        rejected(request('GET', '/operations/' + discard['operation_id']), 403, 'access_denied')
    assert accepted(request('GET', replacement_path)) == new_draft and stored(draft) == closed

    with connection() as db:
        receipt = db.execute("""SELECT actor_id,created_by,created_at,result,observation
                              FROM leave.operation_receipt WHERE org_id=%s AND employment_id=%s
                                AND draft_id=%s AND command='discard'""", (org, employment, draft)).fetchall()
        assert len(receipt) == 1
        who, created_by, created_at, result, observation = receipt[0]
        assert who == created_by == UUID(actor) and created_at is not None and result == committed['result']
        assert observation['account_id'] == subject['account'] and observation['org_id'] == org
        assert {'input', 'note'}.isdisjoint(observation)
        serialized_evidence = json.dumps((result, observation), ensure_ascii=False)
        assert original_save['input']['note'] not in serialized_evidence
        assert latest_save['input']['note'] not in serialized_evidence
    try:
        with connection(runtime_url) as db:
            scope(db)
            db.execute('UPDATE leave.operation_receipt SET committed_revision=committed_revision WHERE operation_id=%s',
                       (discard['operation_id'],))
    except InsufficientPrivilege:
        pass
    else:
        raise AssertionError('discard_receipt_was_mutable')
    try:
        with connection(runtime_url) as db:
            scope(db)
            db.execute('UPDATE leave.draft SET revision=revision+1 WHERE id=%s', (draft,))
    except RaiseException:
        pass
    else:
        raise AssertionError('discard_closure_was_mutable')

    return {'checks': [
        'failed-receipt-rolled-back-input-lifecycle-revision-attribution-generation',
        'save-first-race-preserved-newer-input-and-rejected-stale-discard',
        'discard-first-race-cleared-payload-and-rejected-delayed-save',
        'matching-receipts-stale-generation-and-concurrent-fresh-start',
        'current-authority-owner-and-organization-refusal-and-immutable-closure-evidence',
    ], 'committed': [started, original, latest, committed, *replacements],
        'unresolved': [faulted['operation_id'], stale['operation_id'], delayed_save['operation_id']],
        'scope': {'org': org, 'employment': employment, 'actor': actor},
    }
