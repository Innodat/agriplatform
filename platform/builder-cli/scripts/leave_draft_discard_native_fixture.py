"""E1-D4 owner and browser acceptance on an explicitly authorized synthetic clone."""

import json
from pathlib import Path
import signal
import subprocess

from leave_draft_discard_native_checks import verify_discard
from leave_draft_input_native_fixture import ROOT, main, private
from leave_organization_switch_native_fixture import finish_switch, run_browser, write_vite_config


def consume(context):
    args, out, fixture = (context[key] for key in ('args', 'out', 'fixture'))
    origins, apis, targets = (context[key] for key in ('origins', 'apis', 'targets'))
    frame = context['frame']
    witness = verify_discard(context)
    org = context['orgs'][0]
    browser_subjects = context['subjects'][:2]
    witness.update(clone=frame['database'], source_template=frame['template'], browser_scopes=[
        {'org': org, 'employment': subject['employments'][org], 'actor': subject['actor_id']}
        for subject in browser_subjects
    ])
    private(out / 'discard-db-witness.json', witness)
    fixture.checks.extend(witness['checks'])
    directory = context['start'](ROOT / 'services/app-directory', {
        'ACCESS_URL': context['access'],
        'DIRECTORY_SERVICE_KEY': context['directory_key'],
        'APP_PUBLISH_LEAVE': 'true',
        'APP_URL_LEAVE': origins[0] + '/',
        'CORS_ORIGINS': json.dumps(origins),
        'SUPABASE_URL': context['auth'],
        'SUPABASE_ANON_KEY': context['access_env']['SUPABASE_ANON_KEY'],
    }, 'discard-directory')
    for index, target in enumerate(targets):
        web = target / 'web'
        label = f'discard-vite-{index}'
        config = out / f'{label}.mjs'
        vite = web / 'node_modules/vite/bin/vite.js'
        write_vite_config(web, config, int(origins[index].rsplit(':', 1)[1]), apis[index])
        log = (out / f'{label}.log').open('xb')
        try:
            process = subprocess.Popen(
                [args.node, vite, '--config', config, '--configLoader', 'native'], cwd=web,
                env={'PATH': str(Path(args.node).parent) + ':/usr/bin:/bin',
                     'VITE_LEAVE_AUTH_URL': context['auth'],
                     'VITE_LEAVE_AUTH_ANON_KEY': context['access_env']['SUPABASE_ANON_KEY'],
                     'VITE_LEAVE_DIRECTORY_ORIGIN': directory},
                stdout=log, stderr=log,
            )
        except BaseException:
            log.close()
            raise
        fixture.processes.append((process, log))
        fixture.wait(origins[index], '/')
    browser_input = out / 'discard-browser-private.json'
    browser_result = out / 'discard-browser-result.json'
    subjects = [{key: subject[key] for key in ('account', 'email', 'password')} for subject in browser_subjects]
    private(browser_input, {
        'origins': origins, 'org': org, 'directory': directory,
        'subjects': subjects, 'auth_url': context['auth'], 'anon_key': context['access_env']['SUPABASE_ANON_KEY'],
        'browser_executable': args.browser_executable, 'browser_pid': str(out / 'browser-server.pid'),
        'result': str(browser_result),
    })
    run_browser(args.node, args.browser_executable, browser_input, out,
                script='leave-draft-discard-browser.mjs', label='discard')
    result = json.loads(browser_result.read_text())
    assert result['status'] == 'passed'
    fixture.checks.extend(result['checks'])


def run_authorized(args):
    def finish(fixture):
        # The active-work alarm must not interrupt bounded process/provider teardown.
        signal.alarm(0)
        return finish_switch(fixture)

    main(args, consume, organization_switch_finish=finish, guarded_scope='e1-d4')


def reconcile(connect, owned, witness, browser):
    """Compare the observed compact receipts to durable state after shutdown."""
    observations = [(witness['scope'], outcome) for outcome in witness['committed']]
    observations.extend((witness['browser_scopes'][row['arm']], row['outcome']) for row in browser['observations'])
    committed_ids = [outcome['operation_id'] for _, outcome in observations]
    ids = committed_ids + witness['unresolved']
    if len(observations) != 14 or len(set(ids)) != 17:
        raise ValueError('discard_operations_unobserved')
    expected = {
        (scope['org'], scope['employment'], scope['actor'], outcome['operation_id']): outcome['result']
        for scope, outcome in observations if outcome['status'] == 'committed'
    }
    closed = [row for row in observations if row[1]['result']['command'] == 'discard']
    if len(expected) != len(observations) or len(closed) != 3:
        raise ValueError('discard_commits_unobserved')
    with connect(owned['database']) as connection:
        rows = connection.execute('''SELECT org_id::text,employment_id::text,actor_id::text,operation_id::text,result
                                     FROM leave.operation_receipt WHERE operation_id=ANY(%s::uuid[])''', (ids,)).fetchall()
        if len(rows) != len(expected) or {row[:4]: row[4] for row in rows} != expected:
            raise ValueError('discard_receipts_do_not_match')
        for scope, outcome in closed:
            result = outcome['result']
            row = connection.execute('''SELECT state,revision::text,input IS NULL,discarded_by::text,discarded_at IS NOT NULL
                                        FROM leave.draft WHERE org_id=%s AND employment_id=%s AND id=%s''',
                                     (scope['org'], scope['employment'], result['draft_id'])).fetchone()
            if row != ('discarded', result['revision'], True, scope['actor'], True):
                raise ValueError('discard_terminal_rows_do_not_match')
    with connect(owned['template']) as connection:
        if connection.execute("SELECT to_regclass('leave.operation_receipt')").fetchone()[0] is not None:
            count, = connection.execute('SELECT count(*) FROM leave.operation_receipt WHERE operation_id=ANY(%s::uuid[])',
                                        (ids,)).fetchone()
            if count:
                raise ValueError('clone_operation_in_source')
    return {'clone_committed': len(expected), 'clone_discards': len(closed), 'source_operations': 0}
