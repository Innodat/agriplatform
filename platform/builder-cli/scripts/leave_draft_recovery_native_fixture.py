"""E1-D5 browser return against the guarded synthetic Leave owners."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
import signal
import subprocess
import threading
from uuid import UUID

import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url

from leave_draft_input_native_fixture import ROOT, main, private, raw
from leave_organization_switch_native_fixture import finish_switch, run_browser, write_vite_config


CASES = {'same-account-saved-return', 'fresh-revision-after-return', 'different-account-safe-return'}


def consume(context):
    args, out, fixture = (context[key] for key in ('args', 'out', 'fixture'))
    origins, apis, targets = (context[key] for key in ('origins', 'apis', 'targets'))
    frame, org = context['frame'], context['orgs'][0]
    subjects = context['subjects'][:2]
    admin = raw(context['urls']['admin'])
    if make_url(admin).database != frame['database'] or frame['database'] == frame['template']:
        raise ValueError('recovery_clone_not_bound')
    control_key = secrets.token_urlsafe(32)
    revocations = []
    control_lock = threading.Lock()

    class Control(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            self.connection.settimeout(5)
            if self.path != '/d5' or not secrets.compare_digest(self.headers.get('X-Fixture-Key', ''), control_key):
                self.send_error(403)
                return
            try:
                length = int(self.headers['Content-Length'])
                if not 1 <= length <= 256:
                    raise ValueError('invalid_control_length')
                payload = json.loads(self.rfile.read(length))
                arm = payload['arm']
                if set(payload) != {'arm', 'session'} or type(arm) is not int or arm not in (0, 1):
                    raise ValueError('invalid_control_scope')
                subject = subjects[arm]
                with control_lock:
                    if sum(row['arm'] == arm for row in revocations) >= 2:
                        raise ValueError('control_revocation_limit')
                    session = UUID(payload['session'])
                    with psycopg.connect(admin, connect_timeout=4,
                                         options='-c statement_timeout=4000 -c lock_timeout=2000') as connection:
                        if connection.execute('SELECT current_database()').fetchone() != (frame['database'],):
                            raise ValueError('recovery_clone_mismatch')
                        changed = connection.execute('DELETE FROM auth.sessions WHERE id=%s AND user_id=%s',
                                                     (session, subject['account'])).rowcount
                        if changed != 1:
                            raise ValueError('unmatched_synthetic_session')
                    revocations.append({'arm': arm, 'account': subject['account'], 'session': str(session)})
            except (KeyError, OSError, TypeError, ValueError, psycopg.Error):
                self.send_error(400)
                return
            self.send_response(204)
            self.end_headers()

    directory = context['start'](ROOT / 'services/app-directory', {
        'ACCESS_URL': context['access'],
        'DIRECTORY_SERVICE_KEY': context['directory_key'],
        'APP_PUBLISH_LEAVE': 'true',
        'APP_URL_LEAVE': origins[0] + '/',
        'CORS_ORIGINS': json.dumps(origins),
        'SUPABASE_URL': context['auth'],
        'SUPABASE_ANON_KEY': context['access_env']['SUPABASE_ANON_KEY'],
    }, 'recovery-directory')
    for index, target in enumerate(targets):
        web = target / 'web'
        label = f'recovery-vite-{index}'
        config = out / f'{label}.mjs'
        write_vite_config(web, config, int(origins[index].rsplit(':', 1)[1]), apis[index])
        log = (out / f'{label}.log').open('xb')
        try:
            process = subprocess.Popen(
                [args.node, web / 'node_modules/vite/bin/vite.js', '--config', config, '--configLoader', 'native'],
                cwd=web, env={'PATH': str(Path(args.node).parent) + ':/usr/bin:/bin',
                              'VITE_LEAVE_AUTH_URL': context['auth'],
                              'VITE_LEAVE_AUTH_ANON_KEY': context['access_env']['SUPABASE_ANON_KEY'],
                              'VITE_LEAVE_DIRECTORY_ORIGIN': directory}, stdout=log, stderr=log,
            )
        except BaseException:
            log.close()
            raise
        fixture.processes.append((process, log))
        fixture.wait(origins[index], '/')

    with ThreadingHTTPServer(('127.0.0.1', 0), Control) as control:
        worker = threading.Thread(target=control.serve_forever, daemon=True)
        worker.start()
        try:
            browser_input = out / 'recovery-browser-private.json'
            browser_result = out / 'recovery-browser-result.json'
            private(browser_input, {
                'origins': origins, 'org': org, 'directory': directory,
                'subjects': [{key: subject[key] for key in ('account', 'email', 'password')} for subject in subjects],
                'auth_url': context['auth'], 'anon_key': context['access_env']['SUPABASE_ANON_KEY'],
                'browser_executable': args.browser_executable, 'browser_pid': str(out / 'browser-server.pid'),
                'result': str(browser_result), 'control': f'http://127.0.0.1:{control.server_port}/d5',
                'control_key': control_key,
            })
            run_browser(args.node, args.browser_executable, browser_input, out,
                        script='leave-draft-recovery-browser.mjs', label='recovery')
            result = json.loads(browser_result.read_text())
            if result['status'] != 'passed':
                raise ValueError('recovery_browser_incomplete')
            fixture.checks.extend(result['checks'])
        finally:
            control.shutdown()
            worker.join(timeout=5)
            private(out / 'recovery-db-witness.json', {
                'clone': frame['database'], 'source_template': frame['template'],
                'created_accounts': [subject['account'] for subject in context['subjects']],
                'scopes': [{'org': org, 'account': subject['account'], 'actor': subject['actor_id'],
                            'employment': subject['employments'][org]} for subject in subjects],
                'revocations': revocations,
            })


def run_authorized(args):
    def finish(fixture):
        signal.alarm(0)
        return finish_switch(fixture)

    main(args, consume, organization_switch_finish=finish, guarded_scope='e1-d5')


def reconcile(connect, owned, witness, browser):
    """Compare each observed operation and both exact employment scopes after shutdown."""
    expected_checks = {f'{arm}-{case}' for arm in (0, 1) for case in CASES}
    if set(browser['checks']) != expected_checks or len(witness['revocations']) != 4:
        raise ValueError('recovery_case_incomplete')
    scopes = witness['scopes']
    receipts, selections, operation_ids, rejected_ids = {}, {}, set(), set()
    for arm, scope in enumerate(scopes):
        outcomes = [row['outcome'] for row in browser['observations'] if row['arm'] == arm]
        events = [row for row in browser['selections'] if row['arm'] == arm]
        revocations = [row for row in witness['revocations'] if row['arm'] == arm]
        failed = [row for row in browser['attempts'] if row['arm'] == arm and row['status'] == 401]
        lookups = [row for row in browser['outcomeLookups'] if row['arm'] == arm]
        if ([outcome['result']['command'] for outcome in outcomes] != ['start', 'save', 'save']
                or len(events) != 2 or len(revocations) != 2
                or len(failed) != 1 or not failed[0]['path'].endswith('/input')
                or lookups != [{'arm': arm, 'operation_id': outcomes[1]['operation_id'], 'status': 401}]
                or any(row['account'] != scope['account'] for row in revocations)):
            raise ValueError('recovery_operation_sequence_mismatch')
        rejected_ids.add(failed[0]['operation_id'])
        keys = ('org', 'employment', 'actor')
        for outcome in outcomes:
            operation = outcome['operation_id']
            receipts[tuple(scope[key] for key in keys) + (operation,)] = outcome['result']
            operation_ids.add(operation)
        for event in events:
            operation = event['operation_id']
            selections[(scope['org'], scope['account'], scope['actor'], operation)] = event['event_id']
            operation_ids.add(operation)
    if len(operation_ids) != 10 or len(rejected_ids) != 2 or not operation_ids.isdisjoint(rejected_ids):
        raise ValueError('recovery_operation_identity_mismatch')
    with connect(owned['database']) as connection:
        employments = [scope['employment'] for scope in scopes]
        accounts = [scope['account'] for scope in scopes]
        committed = connection.execute('''SELECT org_id::text,employment_id::text,actor_id::text,operation_id::text,result
                                         FROM leave.operation_receipt WHERE employment_id=ANY(%s::uuid[])''',
                                       (employments,)).fetchall()
        selected = connection.execute('''SELECT org_id::text,account_id::text,actor_id::text,operation_id::text,event_id::text
                                        FROM leave.organization_selection WHERE account_id=ANY(%s::uuid[])''',
                                      (accounts,)).fetchall()
        remaining_sessions, = connection.execute('SELECT count(*) FROM auth.sessions WHERE id=ANY(%s::uuid[])',
                                                 ([row['session'] for row in witness['revocations']],)).fetchone()
        rejected_receipts, = connection.execute('SELECT count(*) FROM leave.operation_receipt WHERE operation_id=ANY(%s::uuid[])',
                                                (list(rejected_ids),)).fetchone()
        if ({row[:4]: row[4] for row in committed} != receipts or {row[:4]: row[4] for row in selected} != selections
                or remaining_sessions or rejected_receipts):
            raise ValueError('recovery_durable_operations_mismatch')
        for scope in scopes:
            last = next(value for key, value in reversed(receipts.items()) if key[1] == scope['employment'])
            rows = connection.execute('''SELECT id::text,state,revision::text FROM leave.draft
                                        WHERE org_id=%s AND employment_id=%s''',
                                      (scope['org'], scope['employment'])).fetchall()
            if rows != [(last['draft_id'], 'active', last['revision'])]:
                raise ValueError('recovery_draft_state_mismatch')
    with connect(owned['template']) as connection:
        for table in ('operation_receipt', 'organization_selection'):
            if connection.execute('SELECT to_regclass(%s)', ('leave.' + table,)).fetchone()[0] is not None:
                count, = connection.execute(
                    sql.SQL('SELECT count(*) FROM leave.{} WHERE operation_id=ANY(%s::uuid[])').format(sql.Identifier(table)),
                    (list(operation_ids | rejected_ids),),
                ).fetchone()
                if count:
                    raise ValueError('recovery_operation_in_source')
        accounts_in_source, = connection.execute('SELECT count(*) FROM auth.users WHERE id=ANY(%s::uuid[])',
                                                 (witness['created_accounts'],)).fetchone()
        if accounts_in_source:
            raise ValueError('synthetic_recovery_account_in_source')
    return {'clone_draft_receipts': len(receipts), 'clone_selection_events': len(selections),
            'clone_revoked_sessions': len(witness['revocations']), 'clone_rejected_receipts': 0,
            'source_operations': 0, 'source_synthetic_accounts': 0}
