"""Bounded E1-D3 browser acceptance using an exclusive synthetic provider and database."""
import hashlib
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import secrets
import signal
import subprocess
import threading
import time
from uuid import UUID

import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url

from leave_draft_input_native_fixture import ROOT, main, private, raw
from private_json import read_private_json

ORGANIZATION_NAMES = ['Synthetic charitable organization', 'Synthetic for-profit organization']
FAULTS = {
    'save': ('draft', 'UPDATE', 'OLD.org_id = {} AND OLD.id = {} AND OLD.employment_id = {}'),
    'selection': ('organization_selection', 'INSERT', 'NEW.org_id = {} AND NEW.operation_id = {} AND NEW.actor_id = {}'),
}


def owned_browser_groups(executable, directory, recorded_pid):
    groups = {}
    boundary = b'--user-data-dir=' + os.fsencode(directory) + b'/'
    for process in Path('/proc').glob('[0-9]*'):
        try:
            status = (process / 'stat').read_text().rsplit(')', 1)[1].split()
            state, group = status[0], int(status[2])
            if state == 'Z' or group <= 1:
                continue
            args = (process / 'cmdline').read_bytes().split(b'\0')
            owns_scope = args and args[0] == os.fsencode(executable) and any(arg.startswith(boundary) for arg in args)
            if owns_scope or group == recorded_pid:
                groups[group] = groups.get(group, False) or owns_scope
        except (OSError, ValueError, IndexError):
            continue
    return groups


def run_browser(node, browser, browser_input, out, *, script='leave-organization-switch-browser.mjs', label='switch'):
    scratch = out / 'browser-tmp'
    scratch.mkdir(mode=0o700)
    pid_file = out / 'browser-server.pid'
    argv = [node, ROOT / 'platform/builder-cli/scripts' / script, browser_input]
    environment = {'PATH': str(Path(node).parent) + ':/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'TMPDIR': str(scratch)}
    with (out / (label + '-browser.log')).open('xb') as log:
        process = subprocess.Popen(argv, cwd=ROOT, env=environment, stdout=log, stderr=log)
        forced = False
        try:
            if process.wait(timeout=220) != 0:
                raise RuntimeError(label + '_browser_failed')
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    forced = True
                    process.kill()
                    process.wait(timeout=5)
            recorded_pid = int(pid_file.read_text()) if pid_file.exists() else None
            groups = owned_browser_groups(browser, scratch, recorded_pid)
            if groups:
                forced = True
                for group, owned in groups.items():
                    if owned:
                        try:
                            os.killpg(group, signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline and owned_browser_groups(browser, scratch, recorded_pid):
                    time.sleep(0.1)
                for group, owned in owned_browser_groups(browser, scratch, recorded_pid).items():
                    if owned:
                        try:
                            os.killpg(group, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
            remaining = owned_browser_groups(browser, scratch, recorded_pid)
            private(out / (label + '-browser-shutdown.json'), {
                'argv': list(map(str, argv)), 'exit_code': process.returncode, 'browser_pid': recorded_pid,
                'forced': forced, 'remaining_process_groups': list(remaining),
            })
            if forced or remaining:
                raise RuntimeError(label + '_browser_shutdown_unverified')


def write_vite_config(web, config, port, api):
    vite_api = web / 'node_modules/vite/dist/node/index.js'
    # Optimized JavaScript lives outside the app, so Oxc must not discover
    # tsconfig.json by walking up from the fixture cache.
    tsconfig = json.dumps(str(web / 'tsconfig.json'))
    config.write_text(
        f'import base from {json.dumps(str(web / "vite.config.ts"))};\n'
        f'import {{mergeConfig}} from {json.dumps(str(vite_api))};\n'
        'export default mergeConfig(await base({command:"serve",mode:"development"}),'
        f'{{root:{json.dumps(str(web))},envDir:false,cacheDir:{json.dumps(str(config.with_suffix(".cache")))},'
        f'oxc:{{tsconfig:{tsconfig}}},'
        f'server:{{host:"127.0.0.1",port:{port},strictPort:true,'
        f'proxy:{{"/api":{{target:{json.dumps(api)},rewrite:path=>path.slice(4)}}}}}}}});\n'
    )


def consume(context):
    args, out, fixture = (context[key] for key in ('args', 'out', 'fixture'))
    origins, apis, targets = (context[key] for key in ('origins', 'apis', 'targets'))
    scope, subjects = context['orgs'], context['subjects'][:2]
    frame = context['frame']
    admin = raw(context['urls']['admin'])
    assert make_url(admin).database == frame['database'] != frame['template']
    control_key = secrets.token_urlsafe(32)
    fault_lock = threading.Lock()
    active_faults = set()
    audits = []

    def through_clone(connection):
        assert connection.execute('SELECT current_database()').fetchone() == (frame['database'],)

    def observe(connection, subject, org, operation):
        employment = subject['employments'][org]
        row = connection.execute(
            "SELECT id,revision,input FROM leave.draft WHERE org_id=%s AND employment_id=%s AND state='active'",
            (org, employment),
        ).fetchone()
        count, = connection.execute(
            'SELECT count(*) FROM leave.organization_selection WHERE org_id=%s AND account_id=%s AND actor_id=%s',
            (org, subject['account'], subject['actor_id']),
        ).fetchone()
        evidence = {'selection_count': count, 'draft': None}
        if row:
            draft, revision, value = row
            evidence['draft'] = {'id': str(draft), 'revision': str(revision),
                                 'note_sha256': hashlib.sha256(value['note'].encode()).hexdigest()}
        if operation:
            receipt = connection.execute(
                "SELECT committed_revision FROM leave.operation_receipt WHERE org_id=%s AND actor_id=%s AND operation_id=%s AND command='save'",
                (org, subject['actor_id'], operation),
            ).fetchone()
            event = connection.execute(
                'SELECT event_id FROM leave.organization_selection WHERE org_id=%s AND account_id=%s AND actor_id=%s AND operation_id=%s',
                (org, subject['account'], subject['actor_id'], operation),
            ).fetchone()
            evidence['save_revision'] = str(receipt[0]) if receipt else None
            evidence['selection_event'] = str(event[0]) if event else None
        return evidence

    def set_fault(connection, action, kind, subject, org, identifier):
        table, event, predicate = FAULTS[kind]
        name = 'fixture_d3_' + kind
        function = sql.SQL('leave.{}').format(sql.Identifier(name))
        if action == 'remove':
            connection.execute(sql.SQL('DROP TRIGGER {} ON leave.{}').format(sql.Identifier(name), sql.Identifier(table)))
            connection.execute(sql.SQL('DROP FUNCTION {}()').format(function))
            return
        assert kind not in active_faults
        owner = subject['employments'][org] if kind == 'save' else subject['actor_id']
        if kind == 'save':
            draft = observe(connection, subject, org, None)['draft']
            assert draft and draft['id'] == str(identifier)
        where = sql.SQL(predicate).format(sql.Literal(org), sql.Literal(identifier), sql.Literal(owner))
        body = sql.SQL(
            "BEGIN IF {} THEN RAISE EXCEPTION USING ERRCODE='P0001', MESSAGE='synthetic_d3_failure'; END IF; RETURN NEW; END;"
        ).format(where).as_string(connection)
        connection.execute(sql.SQL('CREATE FUNCTION {}() RETURNS trigger LANGUAGE plpgsql AS {}').format(function, sql.Literal(body)))
        connection.execute(sql.SQL(
            'CREATE TRIGGER {} BEFORE {} ON leave.{} FOR EACH ROW EXECUTE FUNCTION {}()'
        ).format(sql.Identifier(name), sql.SQL(event), sql.Identifier(table), function))

    def configure(connection, org, enabled):
        assert type(enabled) is bool
        current, revision = connection.execute(
            "SELECT enabled,revision FROM access.organization_applications WHERE org_id=%s AND app_id='leave'",
            (org,),
        ).fetchone()
        assert current is not enabled
        context['operate']('access', 'organization_application.configure', {
            'app_id': 'leave', 'enabled': enabled, 'expected_revision': str(revision),
        }, org)

    def action(value):
        action = value.get('action')
        assert type(value.get('arm')) is int and value['arm'] in (0, 1) and value['org'] in scope
        subject, org = subjects[value['arm']], value['org']
        with fault_lock:
            with psycopg.connect(admin, connect_timeout=4, options='-c statement_timeout=4000 -c lock_timeout=2000') as connection:
                through_clone(connection)
                if action == 'observe':
                    assert set(value) <= {'action', 'arm', 'org', 'operation'}
                    evidence = observe(connection, subject, org, UUID(value['operation']) if value.get('operation') else None)
                elif action in ('install', 'remove'):
                    assert set(value) == {'action', 'arm', 'org', 'kind', 'identifier'}
                    set_fault(connection, action, value['kind'], subject, org, UUID(value['identifier']))
                    evidence = {'status': 'ok'}
                elif action == 'configure':
                    assert set(value) == {'action', 'arm', 'org', 'enabled'}
                    configure(connection, org, value['enabled'])
                    evidence = {'status': 'ok'}
                else:
                    raise ValueError('unsupported_fixture_action')
            if action == 'install':
                active_faults.add(value['kind'])
            elif action == 'remove':
                active_faults.remove(value['kind'])
            audits.append({'action': action, 'arm': value['arm'], 'org': org,
                           'operation': value.get('operation'), 'evidence': evidence})
        return evidence

    class Control(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            self.connection.settimeout(5)
            if self.path != '/d3' or not secrets.compare_digest(self.headers.get('X-Fixture-Key', ''), control_key):
                self.send_error(403)
                return
            try:
                length = int(self.headers['Content-Length'])
                assert 0 < length <= 1024
                evidence = action(json.loads(self.rfile.read(length)))
            except Exception as error:
                self.send_error(500, type(error).__name__)
                return
            data = json.dumps(evidence).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    with ThreadingHTTPServer(('127.0.0.1', 0), Control) as control:
        worker = threading.Thread(target=control.serve_forever, daemon=True)
        worker.start()
        try:
            directory = context['start'](ROOT / 'services/app-directory', {
                'ACCESS_URL': context['access'],
                'DIRECTORY_SERVICE_KEY': context['directory_key'],
                'APP_PUBLISH_LEAVE': 'true',
                'APP_URL_LEAVE': origins[0] + '/',
                'CORS_ORIGINS': json.dumps(origins),
                'SUPABASE_URL': context['auth'],
                'SUPABASE_ANON_KEY': context['access_env']['SUPABASE_ANON_KEY'],
            }, 'switch-directory')
            for index, target in enumerate(targets):
                web = target / 'web'
                label = f'switch-vite-{index}'
                config = out / f'{label}.mjs'
                vite = web / 'node_modules/vite/bin/vite.js'
                port = int(origins[index].rsplit(':', 1)[1])
                write_vite_config(web, config, port, apis[index])
                log = (out / f'{label}.log').open('xb')
                process = subprocess.Popen(
                    [args.node, vite, '--config', config, '--configLoader', 'native'], cwd=web,
                    env={'PATH': str(Path(args.node).parent) + ':/usr/bin:/bin',
                         'VITE_LEAVE_AUTH_URL': context['auth'],
                         'VITE_LEAVE_AUTH_ANON_KEY': context['access_env']['SUPABASE_ANON_KEY'],
                         'VITE_LEAVE_DIRECTORY_ORIGIN': directory},
                    stdout=log, stderr=log,
                )
                fixture.processes.append((process, log))
                fixture.wait(origins[index], '/')
            browser_input = out / 'switch-browser-private.json'
            browser_result = out / 'switch-browser-result.json'
            private(browser_input, {
                'origins': origins, 'orgs': scope, 'names': ORGANIZATION_NAMES,
                'subjects': [{key: subject[key] for key in ('account', 'email', 'password')} for subject in subjects],
                'auth_url': context['auth'], 'anon_key': context['access_env']['SUPABASE_ANON_KEY'],
                'directory': directory,
                'browser_executable': args.browser_executable,
                'browser_pid': str(out / 'browser-server.pid'),
                'control': f'http://127.0.0.1:{control.server_port}/d3', 'control_key': control_key,
                'result': str(browser_result),
            })
            run_browser(args.node, args.browser_executable, browser_input, out)
            result = json.loads(browser_result.read_text())
            assert result['status'] == 'passed'
            fixture.checks.extend(result['checks'])
        finally:
            control.shutdown()
            worker.join(timeout=5)
            for kind in sorted(active_faults):
                action({'action': 'remove', 'arm': 0, 'org': scope[0], 'kind': kind,
                        'identifier': '00000000-0000-0000-0000-000000000000'})
            private(out / 'switch-db-witness.json', {
                'observations': audits, 'clone': frame['database'], 'source_template': frame['template'],
            })


def provider_binding(provider_out):
    directory = Path(provider_out)
    parent = ROOT / 'platform/deployment/.local/e1-current-session'
    if directory.resolve().parent != parent or not re.fullmatch(r'pts-adopt-[a-f0-9]{32}', directory.name):
        raise ValueError('unbound_provider_output')
    custody = directory / 'private.json'
    if not custody.exists():
        custody = directory / 'private-initial.json'
    if not custody.exists():
        return None
    frame = read_private_json(custody)
    nonce = frame['nonce']
    if (not re.fullmatch(r'[a-f0-9]{32}', nonce)
            or frame['container'] != 'e1-current-session-' + nonce[:16]
            or frame['database'] != 'ids_88a737ddad7b_' + nonce[:8]
            or frame['provider_role'] != 'e1_session_provider_' + nonce[:12]):
        raise ValueError('unbound_provider_scope')
    return frame


def provider_state(frame, path, network_id):
    import native_cli
    from identity_native_guard import RUN
    from qualify_current_session import IMAGE_ID

    raw_state = native_cli.docker(['container', 'inspect', frame['container']], path, missing=True)
    if raw_state is None:
        return None
    container, = json.loads(raw_state)
    labels = container['Config']['Labels']
    host = container['HostConfig']
    if (container['Image'] != IMAGE_ID or labels['agriplatform.current-session'] != frame['nonce']
            or labels['agriplatform.run'] != RUN or container['Mounts']
            or host['RestartPolicy']['Name'] != 'no' or host['LogConfig']['Type'] != 'none'
            or (host['Memory'], host['NanoCpus'], host['PidsLimit']) != (268435456, 1000000000, 128)
            or set(host['PortBindings']) != {'9999/tcp'}
            or [binding['HostIp'] for binding in host['PortBindings']['9999/tcp']] != ['127.0.0.1']
            or {network['NetworkID'] for network in container['NetworkSettings']['Networks'].values()} != {network_id}
            or (frame['container_id'] and container['Id'] != frame['container_id'])):
        raise ValueError('unbound_provider_container')
    return {'container_id': container['Id'], 'image_id': container['Image'],
            **{key: container['State'][key] for key in ('ExitCode', 'OOMKilled', 'Running', 'Dead')}}


def finish_switch(fixture):
    """Stop all launched processes and resolve a provider even during partial setup."""
    import native_cli
    from identity_native_guard import PORT, RUN, guard

    stops = []
    for process, log in reversed(fixture.processes):
        try:
            if process.poll() is None:
                process.terminate()
            try:
                code = process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                process.kill()
                code = process.wait(timeout=5)
            stops.append({'pid': process.pid, 'exit_code': code, 'forced': code == -9})
        except Exception as error:
            stops.append({'pid': process.pid, 'failure_type': type(error).__name__, 'forced': True})
        finally:
            log.close()
    provider_out = getattr(fixture, 'provider_out', None)
    if provider_out is not None:
        try:
            frame = provider_binding(provider_out)
            if frame is not None:
                target, path = guard()
                assert target['ports']['database'] == PORT
                network_id = native_cli.network(target, RUN, False, path)
                initial = provider_state(frame, path, network_id)
                if initial is not None:
                    if initial['Running']:
                        native_cli.docker(['stop', '--time', '10', initial['container_id']], path)
                    final = provider_state(frame, path, network_id)
                    assert final is not None and final['container_id'] == initial['container_id']
                    stops.append({**final, 'forced': final['OOMKilled'] or final['Running']
                                  or final['Dead'] or final['ExitCode'] != 0})
                else:
                    stops.append({'provider_container_absent': True, 'forced': bool(fixture.containers)})
        except Exception as error:
            stops.append({'provider_reconciliation_failed': type(error).__name__, 'forced': True})
    attached = fixture.session_owner.ATTACHED_PROVIDER
    if attached is not None:
        forced = False
        try:
            attached.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            attached.terminate()
            try:
                attached.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                attached.kill()
                attached.communicate(timeout=5)
            forced = True
        stops.append({'provider_attach_exit_code': attached.returncode, 'forced': forced or attached.returncode != 0})
    private(fixture.out / 'cleanup.json', {'stops': stops})
    private(fixture.out / 'fixture-state.json', {
        'checks': fixture.checks, 'provider_output': str(provider_out.relative_to(ROOT)) if provider_out else None,
        'nonce': fixture.nonce,
    })
    return stops


def run_authorized(args):
    """Only the bound launcher calls the owner after consuming its one-use receipt."""
    main(args, consume, organization_switch_finish=finish_switch)
