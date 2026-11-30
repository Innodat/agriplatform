"""Prepare offline and invoke one explicitly approved local E1-D3 fixture."""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
from tempfile import mkdtemp
from types import SimpleNamespace
from uuid import uuid4

from leave_organization_switch_native_fixture import ROOT, provider_binding, provider_state, run_authorized
from private_json import FixtureError, pairs, read_private_json, write_new_private_json

DEPLOYMENT = ROOT / 'platform/deployment'
TOOLCHAIN = DEPLOYMENT / '.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload'
NODE = TOOLCHAIN / 'node/bin/node'
UV = TOOLCHAIN / 'uv/uv'
PYTHON = ROOT / 'apps/leave/api/.venv/bin/python'
CACHE = DEPLOYMENT / '.local/e1-ref-uv-cache'
BROWSER = Path.home() / '.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64'
SOURCE_WITNESS = ROOT / '.local/e1-opening-clock-host-readiness-20261125-uUoWw2/preflight.json'
SCRIPT = Path(__file__).resolve()
OWNER = ROOT / 'apps/leave'
LIMIT_SECONDS = 540
DIRECTORIES = (
    'apps/leave/api', 'apps/leave/web', 'apps/leave/deployment',
    'platform/api-client/src', 'platform/app-directory-client/src',
    'platform/builder-cli/src', 'platform/builder-cli/schema',
    'platform/builder-cli/templates', 'platform/builder-cli/examples/owner-fixtures',
    'platform/ui-business/src', 'platform/ui-core/src',
    'services/access', 'services/people', 'services/app-directory',
)
FILES = (
    'apps/leave.scaffold.json', 'apps/leave/.generated-files.json', 'apps/leave/generation-inputs.json',
    'apps/leave/local.json', 'apps/pts/tests/integration_fixture.py',
    'package-lock.json', 'tsconfig.json', 'node_modules/playwright-core/browsers.json',
    'node_modules/playwright-core/package.json', 'node_modules/playwright/package.json',
    'platform/builder-cli/package.json', 'platform/deployment/environments/leave-local.json',
    'platform/deployment/dev.py', 'platform/deployment/native_cli.py',
    'platform/deployment/.local/e1-a1-role-custody.json',
    'platform/deployment/.local/e1-choices-role-custody.json',
    'platform/deployment/.local/e1-current-session-role-custody.json',
    'platform/deployment/.local/e1-session-coordinator/00_init_auth_schema.up.sql',
    '.local/e1-people-20261027/positive-people-private/fixture.json',
    '.local/leave-id-b-20261026/review-language-native-private.json',
)
OMIT = {'node_modules', '__pycache__', 'dist', 'runtime-bundle'}
DOCKER = Path('/usr/bin/docker').resolve()

@dataclass(frozen=True)
class CorrectnessProof:
    story: str
    label: str
    description: str
    browser_checks: int
    bindings: tuple[str, ...] = ()

    @property
    def frames(self):
        return DEPLOYMENT / '.local' / self.story.lower()

    @property
    def scope(self):
        return f'one local synthetic {self.story} {self.description}correctness invocation on maintained and fresh Leave'


D3 = CorrectnessProof('E1-D3', 'switch', '', 12)
D4 = CorrectnessProof('E1-D4', 'discard', 'discard ', 6, (
    'prove_leave_draft_discard.py', 'leave_draft_discard_native_checks.py', 'leave-draft-discard-browser.mjs',
))
D5 = CorrectnessProof('E1-D5', 'recovery', 'saved-draft sign-in return ', 6, (
    'prove_leave_draft_recovery.py', 'leave_draft_recovery_native_fixture.py', 'leave-draft-recovery-browser.mjs',
))
D5_BROWSER_PACKAGES = (
    '@supabase/supabase-js', '@supabase/auth-js', '@supabase/functions-js', '@supabase/phoenix',
    '@supabase/postgrest-js', '@supabase/realtime-js', '@supabase/storage-js', 'iceberg-js', 'tslib',
    'vite', 'react', 'react-dom', 'scheduler',
)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def verify_python():
    if not __debug__ or sys.version_info[:3] != (3, 15, 0) or Path(sys.executable).resolve() != PYTHON.resolve():
        raise ValueError('selected_python_required')


def file_tree(directory):
    for parent, children, files in os.walk(directory):
        children[:] = sorted(name for name in children if name not in OMIT and not name.startswith('.'))
        yield from (Path(parent) / name for name in sorted(files) if not name.endswith('.pyc'))


def inventory(fresh, *, proof=D3):
    paths = {ROOT / name for name in FILES}
    paths.update((NODE, UV, PYTHON.resolve(), DOCKER, SOURCE_WITNESS))
    for name in ('@playwright/test', 'playwright', 'playwright-core'):
        paths.update(file_tree(ROOT / 'node_modules' / name))
    paths.update(file_tree(OWNER / 'web/node_modules/vite'))
    for owner in (OWNER / 'api', ROOT / 'services/access', ROOT / 'services/people', ROOT / 'services/app-directory'):
        venv = owner / '.venv'
        paths.update(((venv / 'bin/python').resolve(), venv / 'pyvenv.cfg'))
        paths.update(venv.glob('lib/python*/site-packages/*.dist-info/RECORD'))
    paths.update(file_tree(BROWSER))
    paths.update(SCRIPT.parent.glob('*organization*switch*'))
    paths.update(SCRIPT.parent.glob('leave_draft*fixture.py'))
    paths.add(SCRIPT.parent / 'leave_choices_native_fixture.py')
    paths.update(SCRIPT.parent / file for file in proof.bindings)
    if proof == D5:
        for name in D5_BROWSER_PACKAGES:
            package = ROOT / 'node_modules' / name
            if not (package / 'package.json').is_file():
                raise ValueError('browser_dependency_unavailable')
            paths.update(path for path in package.rglob('*') if path.is_file())
        paths.update(path for path in (OWNER / 'web/node_modules/vite/dist').rglob('*') if path.is_file())
    for directory in DIRECTORIES:
        paths.update(file_tree(ROOT / directory))
    paths.update(file_tree(fresh))
    required = [ROOT / name for name in FILES]
    required.extend((NODE, UV, PYTHON.resolve(), SOURCE_WITNESS, BROWSER / 'chrome-headless-shell'))
    required.extend(SCRIPT.parent / file for file in proof.bindings)
    if any(not path.is_file() or path.is_symlink() for path in required):
        raise ValueError('required_source_unavailable')
    return {str(path): sha(path) for path in sorted(paths) if path.is_file() and not path.is_symlink()}


def setup(frame, label, argv, cwd=ROOT):
    environment = {
        'PATH': str(NODE.parent) + ':/usr/bin:/bin',
        'LC_ALL': 'C.UTF-8', 'PYTHONDONTWRITEBYTECODE': '1',
    }
    result = subprocess.run(argv, cwd=cwd, env=environment, capture_output=True, timeout=90)
    (frame / (label + '.log')).write_bytes(result.stdout + result.stderr)
    write_new_private_json(frame / (label + '.json'), {
        'argv': list(map(str, argv)), 'cwd': str(cwd), 'exit_code': result.returncode,
    })
    if result.returncode:
        raise RuntimeError(label + '_failed')
    return result.stdout.decode().strip()


def prepare(*, proof=D3):
    """Generate and fingerprint a fresh peer in the private frame without Docker or PostgreSQL."""
    frames = proof.frames
    frames.mkdir(mode=0o700, parents=True, exist_ok=True)
    frame = Path(mkdtemp(prefix='proof-', dir=frames))
    fresh = frame / 'fresh/apps/leave'
    verify_python()
    assert setup(frame, 'node', [NODE, '--version']) == 'v26.11.1'
    setup(frame, 'generate-fresh', [
        NODE, ROOT / 'platform/builder-cli/src/generate.ts',
        '--config', ROOT / 'apps/leave.scaffold.json', '--output', fresh,
    ])
    shutil.copyfile(OWNER / 'api/uv.lock', fresh / 'api/uv.lock')
    (fresh / 'web/node_modules').symlink_to(OWNER / 'web/node_modules', target_is_directory=True)
    setup(frame, 'fresh-openapi', [PYTHON, 'export_openapi.py'], fresh / 'api')
    assert sha(fresh / 'api/openapi.json') == sha(OWNER / 'api/openapi.json'), 'native_peer_contract_mismatch'
    cli = ROOT / 'platform/api-client/src/cli.mjs'
    setup(frame, 'fresh-client-types', [
        NODE, cli, '--schema', fresh / 'api/openapi.json', '--output', fresh / 'web/src/api/generated',
    ])
    setup(frame, 'fresh-frontend-type-check', [NODE, ROOT / 'node_modules/typescript/bin/tsc', '--noEmit'], fresh / 'web')
    witness = json.loads(SOURCE_WITNESS.read_text())
    packet = {
        'scope': proof.scope,
        'nonce': uuid4().hex[:24], 'created_at': utc(),
        'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'frame': str(frame), 'fresh': str(fresh), 'deadline_seconds': LIMIT_SECONDS,
        'resource_scope': {
            'source': witness['source_database'], 'source_port': witness['source_port'],
            'source_revision': witness['source_head'], 'database_container': witness['database']['Id'],
            'database_image': witness['database']['Image'], 'network_id': witness['network_id'],
            'provider_image': witness['auth_image'], 'provider_cpus': 1, 'provider_memory_bytes': 268435456,
            'provider_pids': 128, 'browser_arms': 2, 'authorized_synthetic_accounts': 2,
            'created_synthetic_accounts': 3,
            'synthetic_organizations': 2, 'browser_deadline_seconds': 240,
        },
        'source_sha256': inventory(fresh, proof=proof),
    }
    file = frame / 'packet.json'
    write_new_private_json(file, packet)
    print(json.dumps({'packet': str(file), 'sha256': sha(file), 'nonce': packet['nonce']}))


def verify(file, digest, nonce, *, proof=D3):
    file = file.absolute()
    frame = file.parent
    if (file.name != 'packet.json' or frame.parent.resolve() != proof.frames.resolve()
            or frame.resolve() != frame):
        raise ValueError('packet_identity_mismatch')
    file_descriptor = os.open(file, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    with os.fdopen(file_descriptor, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600
                or info.st_uid != os.getuid() or info.st_nlink != 1):
            raise ValueError('packet_file_custody_mismatch')
        packet_bytes = stream.read(4 * 1024 * 1024 + 1)
    if len(packet_bytes) > 4 * 1024 * 1024 or hashlib.sha256(packet_bytes).hexdigest() != digest:
        raise ValueError('packet_digest_mismatch')
    packet = json.loads(packet_bytes, object_pairs_hook=pairs)
    fresh = frame / 'fresh/apps/leave'
    if (packet['nonce'] != nonce or packet['frame'] != str(frame) or packet['fresh'] != str(fresh)
            or packet['deadline_seconds'] != LIMIT_SECONDS or packet['scope'] != proof.scope):
        raise ValueError('packet_scope_mismatch')
    current_head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if (current_head != packet['source_head'] or packet['source_sha256'] != inventory(fresh, proof=proof)
            or (fresh / 'web/node_modules').resolve() != (OWNER / 'web/node_modules').resolve()):
        raise ValueError('bound_sources_changed')
    return frame, fresh, packet


def preflight(resources):
    # Read-only, after verifying user authority. The fixture guard repeats its
    # own target and source selector checks before the clone is created.
    from identity_native_guard import guard
    import dev
    import native_cli
    from identity_native_guard import RUN
    from qualify_current_session import IMAGE
    from sqlalchemy.engine import make_url
    import psycopg

    target, path = guard()
    project = dev.project_identity(target, RUN)
    container, = dev.decode(native_cli.docker(['container', 'inspect', 'supabase_db_' + project], path))
    network = container['NetworkSettings']['Networks'][project + '-network']['NetworkID']
    auth_image = native_cli.docker(['image', 'inspect', IMAGE, '--format', '{{.Id}}'], path).decode().strip()
    if (container['Id'], container['Image'], network, auth_image) != (
        resources['database_container'], resources['database_image'], resources['network_id'], resources['provider_image'],
    ):
        raise ValueError('fixture_image_or_target_changed')
    source = read_private_json(ROOT / '.local/e1-people-20261027/positive-people-private/fixture.json')
    urls = {name: make_url(value) for name, value in source['urls'].items()}
    preference = read_private_json(ROOT / '.local/leave-id-b-20261026/review-language-native-private.json')
    urls['preferences'] = make_url(preference['runtime_url'])
    expected = ('127.0.0.1', resources['source_port'])
    if any((url.host, url.port) != expected or url.query for url in urls.values()):
        raise ValueError('fixture_database_mismatch')
    url = urls['admin']
    if url.database != resources['source'] or url.username != 'supabase_admin':
        raise ValueError('fixture_source_mismatch')
    with psycopg.connect(
        url.set(drivername='postgresql').render_as_string(hide_password=False), connect_timeout=5,
        options='-c default_transaction_read_only=on -c statement_timeout=5000',
    ) as connection:
        version, = connection.execute('SELECT version_num FROM identity.alembic_version').fetchone()
    if version != resources['source_revision']:
        raise ValueError('fixture_baseline_revision_changed')
    return path, {
        'checked_at': utc(), 'source_revision': version,
        'linux_free_bytes': shutil.disk_usage(ROOT).free,
        'windows_c_free_bytes': shutil.disk_usage('/mnt/c').free if Path('/mnt/c').is_mount() else None,
    }


def invoke(file, digest, nonce, *, proof=D3):
    verify_python()
    frame, fresh, packet = verify(file, digest, nonce, proof=proof)
    if (frame / 'invocation.json').exists():
        raise ValueError('packet_nonce_already_consumed')
    try:
        approval = read_private_json(frame / 'approval.json')
    except FixtureError:
        raise ValueError('explicit_packet_authorization_required') from None
    if (approval.get('kind') != 'explicit_user_authority' or approval.get('packet_sha256') != digest
            or approval.get('nonce') != nonce or not approval.get('recorded_at') or not approval.get('authority')):
        raise ValueError('explicit_packet_authorization_required')
    write_new_private_json(frame / 'invocation.json', {
        'packet_sha256': digest, 'nonce': nonce, 'started_at': utc(),
    })
    def deadline(_signum, _frame):
        raise TimeoutError(f'{proof.story.removeprefix("E1-")}_native_fixture_deadline')
    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(LIMIT_SECONDS)
    succeeded = False
    try:
        for name in tuple(os.environ):
            if name.startswith(('DOCKER_', 'PG')):
                os.environ.pop(name)
        path, preflight_evidence = preflight(packet['resource_scope'])
        write_new_private_json(frame / 'preflight.json', preflight_evidence)
        import native_cli
        local = native_cli.environment(path)
        os.environ.update(DOCKER_HOST=local['DOCKER_HOST'], DOCKER_CONFIG=local['DOCKER_CONFIG'], PATH=local['PATH'])
        runner = run_authorized
        if proof == D4:
            from leave_draft_discard_native_fixture import run_authorized as runner
        elif proof == D5:
            from leave_draft_recovery_native_fixture import run_authorized as runner
        runner(SimpleNamespace(
            output=str(frame), first=str(OWNER), second=str(fresh), previous=str(fresh),
            performance=False, node=str(NODE), uv=str(UV), cache=str(CACHE),
            browser_executable=str(BROWSER / 'chrome-headless-shell'),
            consumer_scope=packet['scope'],
        ))
        verify(file, digest, nonce, proof=proof)
        succeeded = True
    finally:
        signal.alarm(0)
        write_new_private_json(frame / 'terminal.json', {
            'status': 'passed-pending-independent-custody' if succeeded else 'failed-or-interrupted',
            'packet_sha256': digest, 'nonce': nonce, 'finished_at': utc(),
        })


def terminal_custody(file, digest, nonce, cleanup, *, proof=D3):
    import native_cli
    import psycopg
    from psycopg import sql
    from sqlalchemy.engine import make_url

    frame, _, packet = verify(file, digest, nonce, proof=proof)
    resource = packet['resource_scope']
    terminal = read_private_json(frame / 'terminal.json')
    native = frame / 'native'
    outcome = json.loads((native / 'result.json').read_text())
    label = proof.label
    browser = read_private_json(native / (label + '-browser-result.json'))
    shutdown = read_private_json(native / (label + '-browser-shutdown.json'))
    if (terminal['packet_sha256'] != digest or terminal['nonce'] != nonce
            or terminal['status'] != 'passed-pending-independent-custody' or outcome['status'] != 'passed'
            or browser['status'] != 'passed' or len(set(browser['checks'])) != proof.browser_checks
            or shutdown['exit_code'] != 0 or not shutdown['browser_pid']
            or shutdown['forced'] or shutdown['remaining_process_groups']):
        raise ValueError('passing_native_evidence_required')
    state = read_private_json(native / 'fixture-state.json')
    if state['provider_output'] != 'platform/deployment/.local/e1-current-session/pts-adopt-' + state['nonce']:
        raise ValueError('provider_output_not_bound')
    owned = provider_binding(ROOT / state['provider_output'])
    if not owned or owned['template'] != resource['source']:
        raise ValueError('provider_source_not_bound')
    path, _ = preflight(resource)
    provider = provider_state(owned, path, resource['network_id'])
    if (not provider or provider['ExitCode'] != 0 or any(provider[key] for key in ('OOMKilled', 'Running', 'Dead'))
            or not any(stop.get('container_id') == provider['container_id'] and not stop['forced']
                       for stop in outcome['shutdown'])):
        raise ValueError('provider_exit_unconfirmed')
    source = read_private_json(ROOT / '.local/e1-people-20261027/positive-people-private/fixture.json')
    admin = make_url(source['urls']['admin']).set(drivername='postgresql')
    witness = read_private_json(native / (label + '-db-witness.json'))
    if (witness['source_template'], witness['clone']) != (resource['source'], owned['database']):
        raise ValueError('clone_witness_mismatch')

    def connect(database, writable=False):
        options = '-c statement_timeout=5000 -c lock_timeout=2000'
        if not writable:
            options += ' -c default_transaction_read_only=on'
        return psycopg.connect(admin.set(database=database).render_as_string(hide_password=False),
                               connect_timeout=5, options=options, autocommit=True)

    def catalog(connection):
        name = owned['database']
        clone = connection.execute('SELECT oid, pg_get_userbyid(datdba) FROM pg_database WHERE datname=%s', (name,)).fetchone()
        template = connection.execute('SELECT oid FROM pg_database WHERE datname=%s', (owned['template'],)).fetchone()
        role = connection.execute(
            "SELECT oid,shobj_description(oid,'pg_authid') FROM pg_roles WHERE rolname=%s", (owned['provider_role'],),
        ).fetchone()
        sessions, = connection.execute('SELECT count(*) FROM pg_stat_activity WHERE datname=%s', (name,)).fetchone()
        outside = None
        if clone and role:
            outside, = connection.execute(
                """SELECT count(*) FROM pg_shdepend WHERE refclassid='pg_authid'::regclass AND refobjid=%s
                   AND NOT (dbid=%s OR (dbid=0 AND classid='pg_database'::regclass AND objid=%s))""",
                (role[0], clone[0], clone[0]),
            ).fetchone()
        return {'clone': list(clone) if clone else None, 'source': list(template) if template else None,
                'role': list(role) if role else None, 'sessions': sessions, 'outside_dependencies': outside}

    if proof == D4:
        from leave_draft_discard_native_fixture import reconcile
        business = reconcile(connect, owned, witness, browser)
    elif proof == D5:
        from leave_draft_recovery_native_fixture import reconcile
        business = reconcile(connect, owned, witness, browser)
    else:
        business = reconcile_switch(connect, owned, witness)
    with connect('postgres') as connection:
        before = catalog(connection)
    if (not before['clone'] or not before['source'] or not before['role']
            or before['clone'][0] == before['source'][0] or before['clone'][1] != 'postgres'
            or before['role'][1] != 'e1-current-session:' + owned['nonce']
            or before['sessions'] or before['outside_dependencies'] != 0):
        raise ValueError('exclusive_fixture_custody_unconfirmed')
    report = {'packet_sha256': digest, 'nonce': nonce, 'provider': provider, 'catalog': before, **business}
    receipt = frame / 'terminal-custody.json'
    if not cleanup:
        write_new_private_json(receipt, report)
        return receipt
    if read_private_json(receipt) != report:
        raise ValueError('custody_changed_before_cleanup')
    space = lambda: {name: shutil.disk_usage(path).free for name, path in [('linux', ROOT), ('windows_c', '/mnt/c')]}
    space_before = space()
    native_cli.docker(['container', 'rm', provider['container_id']], path)
    with connect('postgres', writable=True) as connection:
        if catalog(connection) != before:
            raise ValueError('catalog_changed_before_cleanup')
        connection.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(owned['database'])))
        connection.execute(sql.SQL('DROP ROLE {}').format(sql.Identifier(owned['provider_role'])))
        after = catalog(connection)
    if (after['clone'] or after['role'] or after['source'] != before['source']
            or provider_state(owned, path, resource['network_id']) is not None):
        raise ValueError('owned_fixture_removal_unconfirmed')
    cleanup_receipt = frame / 'terminal-cleanup.json'
    write_new_private_json(cleanup_receipt, {**report, 'catalog_after': after, 'disk_before': space_before,
                                           'disk_after': space(), 'cleanup_verified': True})
    return cleanup_receipt


def reconcile_switch(connect, owned, witness):
    from psycopg import sql

    observations = witness['observations']
    saves = {(row['org'], row['operation'], row['evidence']['save_revision']) for row in observations
             if row['operation'] and row['evidence'].get('save_revision')}
    events = {(row['org'], row['operation'], row['evidence']['selection_event']) for row in observations
              if row['operation'] and row['evidence'].get('selection_event')}
    if not saves or not events:
        raise ValueError('clone_operations_unobserved')
    ids = [item[1] for item in saves | events]
    with connect(owned['database']) as connection:
        committed = connection.execute(
            'SELECT org_id::text,operation_id::text,committed_revision::text FROM leave.operation_receipt WHERE operation_id=ANY(%s::uuid[])',
            (ids,),
        ).fetchall()
        selected = connection.execute(
            'SELECT org_id::text,operation_id::text,event_id::text FROM leave.organization_selection WHERE operation_id=ANY(%s::uuid[])',
            (ids,),
        ).fetchall()
    with connect(owned['template']) as connection:
        for table in ('operation_receipt', 'organization_selection'):
            if connection.execute('SELECT to_regclass(%s)', ('leave.' + table,)).fetchone()[0] is not None:
                count, = connection.execute(
                    sql.SQL('SELECT count(*) FROM leave.{} WHERE operation_id=ANY(%s::uuid[])').format(sql.Identifier(table)),
                    (ids,),
                ).fetchone()
                if count:
                    raise ValueError('clone_operation_in_source')
    if set(committed) != saves or set(selected) != events:
        raise ValueError('exclusive_fixture_custody_unconfirmed')
    return {'clone_saves': len(saves), 'clone_selections': len(events), 'source_operations': 0}


def main(*, proof=D3):
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=proof.scope)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('prepare')
    for action in ('verify', 'run', 'custody', 'cleanup'):
        command = commands.add_parser(action)
        command.add_argument('--packet', type=Path, required=True)
        command.add_argument('--sha256', required=True)
        command.add_argument('--nonce', required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(proof=proof)
    elif args.action == 'verify':
        verify(args.packet, args.sha256, args.nonce, proof=proof)
        print(proof.story + ' packet and source bindings verified offline')
    elif args.action == 'run':
        invoke(args.packet, args.sha256, args.nonce, proof=proof)
    else:
        print(terminal_custody(args.packet, args.sha256, args.nonce, cleanup=args.action == 'cleanup', proof=proof))


if __name__ == '__main__':
    main()
