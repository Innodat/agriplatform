"""One-use local source qualification for the bounded hosted Studies owner and consumer."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import signal
import sys
import time

ENTRY = Path(__file__).resolve()
DRIVER = ENTRY.with_name('leave_hosted_studies_fixture_driver.py')
MIGRATION = ENTRY.with_name('leave_packaged_migration_fixture.py')
MIGRATION_SHA256 = '1ea55565402ad3f96423b88f98da22a845ec0b4f3f07a01cea76bc2a131eaea0'


def load_existing_guard():
    with MIGRATION.open('rb') as source:
        raw = source.read()
    if MIGRATION.resolve(strict=True) != MIGRATION or sha256(raw).hexdigest() != MIGRATION_SHA256:
        raise RuntimeError('reviewed workstation guard changed')
    name = '_leave_studies_workstation_guard'
    spec = importlib.util.spec_from_file_location(name, MIGRATION)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(MIGRATION), 'exec', dont_inherit=True), module.__dict__)
    return module


guard = load_existing_guard()
# The stopped disk-admission attempt retains the preceding /28 bridge.
guard.NETWORK_SUBNET = '10.250.241.32/28'
Refusal, require = guard.Refusal, guard.require
sha, canonical, closed_json = guard.sha, guard.canonical, guard.closed_json
private_dir, private_read, write_once = guard.private_dir, guard.private_read, guard.write_once
regular, file_binding = guard.regular, guard.file_binding
FRAME = guard.FRAME
PACKETS = FRAME / 'hosted-studies-packets'
SOURCE = FRAME / 'studies-build-source'
SOURCE_RECORD = FRAME / 'studies-build-sources.json'
SOURCE_RECORD_SHA256 = 'a9aff9165bd1749bb121be878e76b515cc1a75ed99580b970e6048f7bffc1614'
SOURCE_COUNT = 338
SOURCE_DIGEST = 'a814613591c9b0404d77329f8242b5eaf763dbf212b60aec2a44894db0a8fc00'
AUXILIARY_COUNT = 212
AUXILIARY_DIGEST = '8ade49d45a7468d11a9494895cb4d578786d3a8462244148e5624eec79e284b8'
CATALOGUE_RELATIVE = Path('apps/scribeswell/data/reference-catalogue/catalogue.json')
CATALOGUE_SHA256 = '0268f81119bb0de669f3c42898a5d64a30d1a76a60dd359169aa608f4aa54595'
SCOPE = 'leave-e1-local-hosted-studies-source-only'
STANDING_AUTHORITY = '2026-11-25 AGENTS.md standing approval for bounded local packaged migration, HTTP and Studies qualification'
SECRET_FILES = ('studies-context.json',)
STAGE_FILES = (
    'hosted-owners.json', 'hosted-provider.json', 'hosted-bounded-http.json',
    'hosted-current-denials.json', 'hosted-runtime-denials.json',
)


def binding_digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def source_record():
    with regular(SOURCE_RECORD) as source:
        raw = source.read()
    require(sha(raw) == SOURCE_RECORD_SHA256, 'recorded owner source map changed')
    return closed_json(raw)


def candidate_binding():
    require(SOURCE.resolve(strict=True) == SOURCE and SOURCE.is_dir(),
            'candidate projection must be a canonical directory')
    expected = source_record()
    require(type(expected) is dict and len(expected) == SOURCE_COUNT and
            binding_digest(expected) == SOURCE_DIGEST, 'recorded owner source closure changed')
    actual = {}
    for root, directories, names in os.walk(SOURCE):
        here = Path(root)
        require(not any((here / name).is_symlink() for name in directories),
                'candidate projection contains a directory link')
        for name in names:
            path = here / name
            actual[path.relative_to(SOURCE).as_posix()] = file_binding(path)['sha256']
    catalogue = actual.pop(CATALOGUE_RELATIVE.as_posix(), None)
    require(catalogue == CATALOGUE_SHA256, 'independent reference catalogue changed or missing')
    require({name: actual.pop(name, None) for name in expected} == expected,
            'bound owner source changed or missing')
    require(len(actual) == AUXILIARY_COUNT and binding_digest(actual) == AUXILIARY_DIGEST,
            'candidate auxiliary input inventory changed')
    return {'root': str(SOURCE), 'paths': SOURCE_COUNT, 'source_digest': SOURCE_DIGEST,
            'source_record': file_binding(SOURCE_RECORD),
            'auxiliary_paths': AUXILIARY_COUNT, 'auxiliary_digest': AUXILIARY_DIGEST,
            'catalogue': file_binding(SOURCE / CATALOGUE_RELATIVE)}


def packet_path(nonce):
    require(isinstance(nonce, str) and re.fullmatch(guard.NONCE, nonce), 'invalid packet nonce')
    private_dir(FRAME)
    return PACKETS / nonce


def packet_manifest(nonce, packet):
    candidate = candidate_binding()
    workstation = guard.packet_manifest(nonce, packet)
    inputs = workstation['inputs'] | {
        'workstation_guard': file_binding(MIGRATION), 'entrypoint': file_binding(ENTRY),
        'source_driver': file_binding(DRIVER), 'candidate': candidate,
    }
    require(inputs['workstation_guard']['sha256'] == MIGRATION_SHA256,
            'reviewed workstation guard changed')
    return {
        'schema_version': 1, 'scope': SCOPE, 'nonce': nonce, 'inputs': inputs,
        'target': workstation['target'], 'bounds': workstation['bounds'],
        'disks': workstation['disks'], 'container_logging': workstation['container_logging'],
        'constructor_receipt_max_bytes': workstation['constructor_receipt_max_bytes'],
        'workload': {
            'fresh_provider_accounts': 2, 'selected_accounts': 1,
            'identity_head': 'identity_0031_e1_hosted', 'access_head': 'access_0020_hosted',
            'studies_head': 'scribeswell_studies_0009',
            'profile': 'hosted-e1-v1', 'provider_relay': 'direct GET /user on pinned loopback GoTrue',
            'source_routes': 'actual Access ASGI and Scribeswell Studies private router and storage',
        },
        'cleanup': 'Preserve failed observations and stop owned resources. On success record '
                   'terminal state before disposal, then issue the completion receipt.',
        'authorization': {'file': 'approval.json', 'claim': 'invocation.json',
                          'fields': ['scope', 'packet_sha256', 'nonce', 'authority'],
                          'authority': STANDING_AUTHORITY},
        'run_command': [str(guard.PYTHON), '-I', '-S', '-B', str(ENTRY), 'run',
                        '--nonce', nonce, '--digest', '<verified manifest SHA-256>'],
        'receipt_root': str(packet),
    }


def prepare():
    nonce = secrets.token_hex(16)
    packet = packet_path(nonce)
    PACKETS.mkdir(mode=0o700, exist_ok=True)
    private_dir(PACKETS)
    manifest = packet_manifest(nonce, packet)
    packet.mkdir(mode=0o700)
    write_once(packet / 'manifest.json', manifest)
    return nonce, sha(canonical(manifest))


def load_packet(nonce, digest):
    require(isinstance(digest, str) and re.fullmatch(guard.DIGEST, digest), 'invalid packet digest')
    packet = packet_path(nonce)
    private_dir(PACKETS)
    private_dir(packet)
    raw = private_read(packet / 'manifest.json')
    require(secrets.compare_digest(sha(raw), digest), 'packet digest mismatch')
    manifest = closed_json(raw)
    require(type(manifest) is dict and manifest.get('scope') == SCOPE and
            manifest.get('nonce') == nonce, 'packet identity mismatch')
    return packet, manifest


def verify_packet(packet, manifest):
    require(canonical(packet_manifest(manifest['nonce'], packet)) == canonical(manifest),
            'bound packet inputs or executable plan changed')


def read_approval(packet, nonce, digest):
    try:
        approval = closed_json(private_read(packet / 'approval.json'))
    except FileNotFoundError as error:
        raise Refusal('bound standing approval is absent') from error
    require(approval == {'scope': SCOPE, 'packet_sha256': digest, 'nonce': nonce,
                         'authority': STANDING_AUTHORITY}, 'scoped standing approval mismatch')
    return approval


def run(nonce, digest):
    packet, manifest = load_packet(nonce, digest)
    require(not os.path.lexists(packet / 'invocation.json'), 'packet nonce already consumed')
    approval = read_approval(packet, nonce, digest)
    verify_packet(packet, manifest)
    with regular(guard.DOCKER) as docker:
        require(file_binding(guard.DOCKER, docker) == manifest['inputs']['Docker'], 'Docker executable changed')
        return run_claimed(packet, manifest, approval, docker.fileno())


def interpreter_check():
    require(Path(sys.executable).resolve() == guard.PYTHON and sys.version_info[:3] == (3, 15, 0)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, 'use selected Access bundle Python 3.15.0 with -I -S -B')


def verify_evidence_files(packet, qualification_sha256, artifact_sha256, proof_sha256):
    require(type(proof_sha256) is dict and set(proof_sha256) == set(STAGE_FILES),
            'terminal stage evidence inventory changed')
    expected = {'qualification.json': qualification_sha256,
                'prepared-artifact.json': artifact_sha256} | proof_sha256
    for name, digest in expected.items():
        require(sha(private_read(packet / name)) == digest, 'terminal evidence changed: ' + name)


def execute_fixture(docker, resources, manifest, approval):
    packet = docker.packet
    write_once(packet / 'preflight.json', docker.preflight(manifest))
    no_cache = packet / 'unused-bytecode'
    require(not os.path.lexists(no_cache), 'unused bytecode path must remain absent')
    sys.pycache_prefix = str(no_cache)
    sys.path.insert(0, str(guard.SITE))
    import psycopg
    require(psycopg.pq.__impl__ == 'binary', 'pinned Access binary PostgreSQL driver unavailable')
    guard.disk_guard()
    target, admin, managed = guard.allocate(resources, psycopg)
    database = guard.Database(psycopg, docker, target, admin)
    database.verify()
    guard.disk_guard()
    reference = guard.construct_hosted(docker, target, admin, managed, manifest['inputs'])
    hosted = database.hosted_heads(reference)
    require(hosted['identity'] == manifest['workload']['identity_head'] and
            hosted['access'] == manifest['workload']['access_head'], 'unexpected hosted owner heads')
    guard.disk_guard()
    verify_packet(packet, manifest)
    require(file_binding(DRIVER) == manifest['inputs']['source_driver'], 'source driver changed')
    verify_fixture(docker, target)

    def qualify_source():
        sys.modules[ENTRY.stem] = sys.modules[__name__]
        driver = guard.module_at('_leave_studies_source_driver', DRIVER,
                                 manifest['inputs']['source_driver']['sha256'])
        driver.run(packet, manifest, approval, target)

    guard.bounded_child(qualify_source, docker.deadline)
    guard.remaining(docker.deadline, 1)
    verify_packet(packet, manifest)
    database.verify()
    require(database.hosted_heads(reference) == hosted, 'hosted owner ledgers drifted')
    observed = closed_json(private_read(packet / 'source-observations.json'))
    require(type(observed) is dict and observed.get('completed_route') is True and
            observed.get('source_map_sha256') == SOURCE_DIGEST and
            observed.get('driver_sha256') == manifest['inputs']['source_driver']['sha256'],
            'terminal source route and preparation evidence did not reconcile')
    verify_evidence_files(packet, observed['qualification_sha256'], observed['artifact_sha256'],
                          observed['proof_sha256'])
    final_free_bytes = guard.disk_guard()
    guard.remaining(docker.deadline, 1)
    return {'owners': reference, 'source': observed, 'final_free_bytes': final_free_bytes}


def verify_fixture(docker, target):
    guard.verify_target(target, docker.inspect(target.container))
    auth = closed_json(private_read(docker.packet / 'target.json'))['gotrue']
    state = docker.inspect(auth['id'])
    guard.expect_namespace(state, target, running=True)
    require(state['id'] == auth['id'] and state['image'] == guard.AUTH and not state['mounts'] and
            all((state['labels'] or {}).get(key) == value
                for key, value in guard.labels(target.nonce, 'gotrue').items()),
            'running GoTrue fixture identity changed')


def run_claimed(packet, manifest, approval, docker_fd):
    start = time.monotonic()
    original_env = dict(os.environ)
    baseline_path, baseline_cache = sys.path[:], sys.pycache_prefix
    state = {'status': 'failed', 'nonce': manifest['nonce'], 'packet_sha256': approval['packet_sha256']}
    resources, claimed = None, False
    entering_cleanup, interrupted_by = False, None

    def interrupted(signum, _frame):
        nonlocal interrupted_by
        interrupted_by = signum
        if not entering_cleanup:
            raise Refusal('execution interrupted by signal ' + str(signum))

    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        try:
            mask = signal.pthread_sigmask(signal.SIG_BLOCK, set(handlers))
            try:
                try:
                    write_once(packet / 'invocation.json',
                               approval | {'started_at': datetime.now(timezone.utc).isoformat(),
                                           'launcher_pid': os.getpid()})
                except FileExistsError as error:
                    raise Refusal('packet nonce already consumed') from error
                claimed = True
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
            os.environ.clear()
            os.environ.update({'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8',
                               'PSYCOPG_IMPL': 'binary', 'PGSSLMODE': 'disable'})
            docker = guard.Docker(packet, manifest['nonce'], start + guard.BOUNDS['run_seconds'], docker_fd)
            resources = guard.Resources(docker)
            state['proof'] = execute_fixture(docker, resources, manifest, approval)
            state['status'] = 'observed'
        finally:
            # A signal at the transition either raises into the outer handler
            # or records its number without interrupting resource shutdown.
            entering_cleanup = True
    except BaseException as error:
        state['status'] = 'failed'
        state['failure'] = str(error) if isinstance(error, Refusal) else type(error).__name__
        raise
    finally:
        cleanup_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set(handlers))
        try:
            pending = signal.sigpending() & set(handlers)
            if interrupted_by is not None or pending:
                state['status'] = 'failed'
                state['failure'] = 'execution interrupted by signal ' + str(interrupted_by or min(pending))
            for sig in handlers:
                signal.signal(sig, signal.SIG_IGN)
            if resources is not None:
                try:
                    proof = state['proof'] if state['status'] == 'observed' else None
                    custody = resources.finish(proof, state['packet_sha256'])
                    state['custody'] = custody
                    require(custody['confirmed'], 'owned resource custody requires reconciliation')
                    if proof is not None:
                        for name in SECRET_FILES:
                            (packet / name).unlink()
                        guard.dispose_credentials(packet, manifest['nonce'])
                        custody['credentials_removed'] = True
                        state['status'] = 'ready-for-completion'
                except Exception as error:
                    state['status'] = 'failed'
                    state['cleanup_error'] = type(error).__name__
            if claimed:
                state['elapsed_seconds'] = round(time.monotonic() - start, 3)
                result_raw = canonical(state)
                result_path = packet / 'result.json'
                write_once(result_path, result_raw, raw=True)
                if state['status'] == 'ready-for-completion':
                    require(private_read(result_path, maximum=guard.HOSTED_RECEIPT_LIMIT) == result_raw,
                            'terminal result changed before completion publication')
                    completion = state['proof']['source'] | {
                        'status': 'passed', 'nonce': manifest['nonce'],
                        'packet_sha256': approval['packet_sha256'],
                        'terminal_result_sha256': sha(result_raw),
                        'pre_disposal_sha256': state['custody']['pre_disposal_sha256'],
                        'isolation_cleanup_confirmed': True,
                    }
                    completion_path = packet / 'completion.json'
                    write_once(completion_path, completion)
                    require(private_read(completion_path) == canonical(completion),
                            'completion publication did not preserve terminal evidence')
                    state['status'] = 'passed'
        finally:
            os.environ.clear()
            os.environ.update(original_env)
            sys.path[:], sys.pycache_prefix = baseline_path, baseline_cache
            signal.pthread_sigmask(signal.SIG_SETMASK, cleanup_mask)
            for sig, handler in handlers.items():
                signal.signal(sig, handler)
    require(state['status'] == 'passed', state.get('failure', 'owned resource custody requires reconciliation'))
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('prepare')
    for action in ('verify', 'run'):
        command = actions.add_parser(action)
        command.add_argument('--nonce', required=True)
        command.add_argument('--digest', required=True)
    args = parser.parse_args()
    try:
        os.umask(0o077)
        interpreter_check()
        if args.action == 'prepare':
            nonce, digest = prepare()
            print(json.dumps({'nonce': nonce, 'packet_sha256': digest,
                              'manifest': str(packet_path(nonce) / 'manifest.json')}))
        elif args.action == 'verify':
            packet, manifest = load_packet(args.nonce, args.digest)
            verify_packet(packet, manifest)
            print(json.dumps({'status': 'verified', 'nonce': args.nonce,
                              'packet_sha256': args.digest, 'manifest': str(packet / 'manifest.json')}))
        else:
            run(args.nonce, args.digest)
            packet = packet_path(args.nonce)
            print(json.dumps({'status': 'passed', 'result': str(packet / 'result.json'),
                              'completion': str(packet / 'completion.json')}))
    except Refusal as error:
        print('Studies packet refused: ' + str(error), file=sys.stderr)
        return 1
    except Exception as error:
        print('Studies packet stopped: ' + type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
