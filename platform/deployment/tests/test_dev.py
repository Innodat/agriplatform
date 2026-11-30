"""Public CLI acceptance/guard tests; all writes use a copied synthetic workspace."""
import copy
import errno
import base64
from contextlib import ExitStack
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[3]
FILES = [
    'platform/deployment/dev.py',
    'platform/deployment/schema/development-target-v1.json',
    'platform/deployment/environments/kdg-local.json',
    'platform/deployment/fixtures/kdg-synthetic-v1.json',
    'platform/deployment/registry.json',
    'platform/docs/architecture/contracts/scaffold-environment-and-generation.md',
    'platform/deployment/resources.py',
    'platform/deployment/tests/qualify_resources.py',
    'platform/deployment/networks.py',
    'platform/deployment/daemon_images.py',
    'platform/deployment/tests/qualify_daemon_images.py',
    'platform/deployment/volumes.py',
    'platform/deployment/tests/qualify_volumes.py',
    'platform/deployment/startup.py',
    'platform/deployment/create_profile.py',
    'platform/deployment/startup_lifecycle.py',
    'platform/deployment/fixtures/supabase-pg17-lifecycle.md',
    'platform/deployment/fixtures/supabase-pg17-bootstrap.txt',
    'platform/deployment/fixtures/supabase-pg17-profile.md',
    'platform/deployment/tests/qualify_networks.py',
    'platform/docs/architecture/contracts/scaffold-dependency-baseline-2026-10-14.md',
]
FILES += [str(path.relative_to(ROOT)) for path in sorted((ROOT / 'platform/deployment/fixtures/supabase-kong-source').iterdir())]
FILES += ['platform/deployment/fixtures/supabase-kong-image-api-config.json',
          'platform/deployment/fixtures/supabase-kong-image-api-config.md']
FILES += [str(path.relative_to(ROOT)) for path in sorted((ROOT / 'platform/deployment/fixtures/supabase-gotrue-source').iterdir())]


def synthetic_url(url, original_ports, ports):
    # A single replacement avoids applying another mapping to a newly chosen
    # port that happens to equal a different original port.
    from urllib.parse import urlsplit, urlunsplit
    parts = urlsplit(url)
    for name, original in original_ports.items():
        if parts.port == original:
            return urlunsplit(parts._replace(netloc=parts.hostname + ':' + str(ports[name])))
    return url


def reserve_loopback_pair(reservations):
    for attempt in range(16):
        with ExitStack() as candidate:
            try:
                ipv4 = candidate.enter_context(socket.socket(socket.AF_INET))
                ipv4.bind(('127.0.0.1', 0))
                port = ipv4.getsockname()[1]
                ipv6 = candidate.enter_context(socket.socket(socket.AF_INET6))
                ipv6.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                ipv6.bind(('::1', port))
            except OSError as error:
                if error.errno != errno.EADDRINUSE or attempt == 15:
                    raise
            else:
                reservations.enter_context(candidate.pop_all())
                return port


class PortReservationRegression(unittest.TestCase):
    def test_ipv6_conflict_retries_and_closes_failed_pair(self):
        from unittest.mock import Mock, patch
        sockets = [Mock() for _ in range(4)]
        for item in sockets:
            item.__enter__ = Mock(return_value=item)
            item.__exit__ = Mock()
        sockets[0].getsockname.return_value = ('127.0.0.1', 1234)
        sockets[2].getsockname.return_value = ('127.0.0.1', 5678)
        sockets[1].bind.side_effect = OSError(errno.EADDRINUSE, 'occupied')
        with patch.object(socket, 'socket', side_effect=sockets), ExitStack() as reservations:
            self.assertEqual(reserve_loopback_pair(reservations), 5678)
            for item in sockets[:2]:
                item.__exit__.assert_called_once()
            for item in sockets[2:]:
                item.__exit__.assert_not_called()
        for item in sockets:
            item.__exit__.assert_called_once()

    def test_retry_is_bounded_and_unexpected_errors_propagate(self):
        from unittest.mock import MagicMock, patch
        for code, count in [(errno.EADDRINUSE, 16), (errno.EACCES, 1)]:
            with self.subTest(code=code):
                candidate = MagicMock()
                candidate.__enter__.return_value = candidate
                candidate.bind.side_effect = OSError(code, 'blocked')
                with patch.object(socket, 'socket', return_value=candidate) as factory, ExitStack() as reservations:
                    with self.assertRaises(OSError) as failure:
                        reserve_loopback_pair(reservations)
                    self.assertEqual(failure.exception.errno, code)
                    self.assertEqual(factory.call_count, count)
                    self.assertEqual(candidate.__exit__.call_count, count)


class PreparationAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in FILES:
            source = ROOT / name
            if source.exists():
                destination = self.root / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
        sample = self.root / FILES[2]
        self.target = json.loads(sample.read_text()) if sample.exists() else {}
        self.target['workspace_root'] = str(self.root)
        # Legacy acceptance exercises copied sources, so it must not reserve the
        # real shared development target's ports. Keep both loopback families held
        # while choosing distinct temporary ports, then release before invocation.
        original_ports = self.target['ports'].copy()
        with ExitStack() as reservations:
            for name in original_ports:
                self.target['ports'][name] = reserve_loopback_pair(reservations)
        for field in ['origins', 'callback_urls']:
            self.target[field] = [synthetic_url(url, original_ports, self.target['ports']) for url in self.target[field]]
        sample.write_text(json.dumps(self.target))
        schema_path = self.root / FILES[1]
        schema = json.loads(schema_path.read_text())
        for name, port in self.target['ports'].items():
            schema['properties']['ports']['properties'][name]['const'] = port
        for field in ['origins', 'callback_urls']:
            schema['properties'][field]['const'] = self.target[field]
        schema_path.write_text(json.dumps(schema))
        self.input = self.root / 'target.json'
        self.run_id = str(uuid.uuid4())
        self.run = self.root / 'platform/deployment/.local/kdg' / self.run_id

    def invoke(self, command='prepare', target=None, extra=()):
        self.input.write_text(json.dumps(self.target if target is None else target))
        return subprocess.run([sys.executable, str(self.root / FILES[0]), command,
                               '--target', str(self.input), '--run-id', self.run_id, *extra],
                              capture_output=True, text=True, cwd='/tmp')

    def refused(self, result, stage=None, code=None):
        self.assertNotEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertFalse(data['ok'])
        self.assertEqual(result.stderr, '')
        self.assertNotIn('sensitive-marker', result.stdout)
        if stage is not None:
            self.assertEqual(data['stage'], stage)
        if code is not None:
            self.assertEqual(data['code'], code)

    def test_prepare_repeat_binds_sources_and_stays_unqualified(self):
        first = self.invoke()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        inventory = self.run / 'inventory.json'
        original = inventory.read_bytes()
        data = json.loads(original)
        self.assertFalse(data['runtime_ready'])
        self.assertEqual(data['run_id'], self.run_id)
        self.assertEqual(set(data['identities']['containers']), {'identity', 'access', 'kdg_capture'})
        self.assertIn('baseline_sha256', data)
        self.assertEqual(inventory.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.run.stat().st_mode & 0o777, 0o700)
        self.assertEqual(self.invoke().returncode, 0)
        self.assertEqual(inventory.read_bytes(), original)
        source = self.root / FILES[-1]
        source.write_text(source.read_text() + '\nchanged\n')
        self.refused(self.invoke())
        self.assertEqual(inventory.read_bytes(), original)

    def test_closed_input_adversaries_refused_before_run_write(self):
        mutations = [lambda x: x.pop('owner_ids'),
                     lambda x: x.update(unknown='sensitive-marker'),
                     lambda x: x.update(schema_version=True),
                     lambda x: x.update(environment_kind='production'),
                     lambda x: x.update(owner_ids=['identity', 'access', 'people']),
                     lambda x: x.update(workspace_root='/tmp/foreign'),
                     lambda x: x['ports'].update(web=True),
                     lambda x: x['ports'].update(web=5189),
                     lambda x: x['origins'].append('https://sensitive-marker.supabase.co'),
                     lambda x: x.update(fixture_ref='../sensitive-marker'),
                     lambda x: x.update(secret_refs=['sensitive-marker']),
                     lambda x: x.update(project_id_prefix='foreign')]
        for mutate in mutations:
            target = copy.deepcopy(self.target)
            mutate(target)
            with self.subTest(target=target):
                self.refused(self.invoke(target=target))
                self.assertFalse(self.run.exists())

    def test_duplicate_key_invalid_uuid_and_unknown_cli_safe(self):
        self.input.write_text('{"schema_version":1,"schema_version":1,"secret":"sensitive-marker"}')
        args = [sys.executable, str(self.root / FILES[0]), 'prepare', '--target', str(self.input), '--run-id', self.run_id]
        self.refused(subprocess.run(args, capture_output=True, text=True))
        self.run_id = '../sensitive-marker'
        self.refused(self.invoke())
        self.run_id = str(uuid.uuid4()).upper()
        self.refused(self.invoke())
        self.refused(self.invoke(extra=['--sensitive-marker']))

    def test_foreign_run_and_unexpected_inventory_files_refused(self):
        self.run.mkdir(parents=True)
        (self.run / 'foreign').write_text('untouched')
        self.refused(self.invoke())
        self.assertEqual((self.run / 'foreign').read_text(), 'untouched')

    def test_changed_target_refuses_reuse(self):
        self.assertEqual(self.invoke().returncode, 0)
        original = (self.run / 'inventory.json').read_bytes()
        target = copy.deepcopy(self.target)
        target['environment_kind'] = 'ci_disposable'
        self.refused(self.invoke(target=target))
        self.assertEqual((self.run / 'inventory.json').read_bytes(), original)

    def test_symlink_target_source_and_run_ancestor_refused(self):
        self.input.write_text(json.dumps(self.target))
        linked = self.root / 'linked.json'
        linked.symlink_to(self.input)
        self.refused(subprocess.run([sys.executable, str(self.root / FILES[0]), 'prepare', '--target', str(linked), '--run-id', self.run_id], capture_output=True, text=True))
        source = self.root / FILES[-1]
        real = source.with_suffix('.real')
        source.rename(real)
        source.symlink_to(real)
        self.refused(self.invoke())
        source.unlink()
        real.rename(source)
        outside = self.root / 'outside'
        outside.mkdir()
        (self.root / 'platform/deployment/.local').symlink_to(outside, target_is_directory=True)
        self.refused(self.invoke())
        self.assertEqual(list(outside.iterdir()), [])

    def test_occupied_port_refuses_before_run_write(self):
        for family, host, port in [(socket.AF_INET, '127.0.0.1', self.target['ports']['web']),
                                   (socket.AF_INET, '0.0.0.0', self.target['ports']['database'])]:
            with self.subTest(host=host, port=port), socket.socket(family) as listener:
                if family == socket.AF_INET6:
                    listener.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                listener.bind((host, port))
                listener.listen()
                self.refused(self.invoke(), 'ports', 'port_unavailable')
            self.assertFalse(self.run.exists())

    def test_undelivered_commands_fail_without_mutation(self):
        # up now has dedicated read-only prerequisite acceptance in test_docker_gate.
        for command in ['verify', 'stop']:
            self.refused(self.invoke(command), command, 'runtime_adapter_unqualified')
        self.refused(self.invoke('reset'), 'confirmation', 'target_confirmation_required')
        self.refused(self.invoke('reset', extra=['--confirm-target', 'foreign']),
                     'confirmation', 'target_confirmation_required')
        self.refused(self.invoke('reset', extra=['--confirm-target', 'kdg-local']),
                     'reset', 'runtime_adapter_unqualified')
        self.assertFalse(self.run.exists())
        self.assertEqual(self.invoke().returncode, 0)
        original = (self.run / 'inventory.json').read_bytes()
        for command in ['verify', 'stop', 'reset']:
            self.refused(self.invoke(command, extra=['--confirm-target', 'kdg-local'] if command == 'reset' else []),
                         command, 'runtime_adapter_unqualified')
            self.assertEqual((self.run / 'inventory.json').read_bytes(), original)

    def test_all_source_changes_refuse_reuse(self):
        self.assertEqual(self.invoke().returncode, 0)
        original = (self.run / 'inventory.json').read_bytes()
        for name in [FILES[1], FILES[3], FILES[4]]:
            source = self.root / name
            before = source.read_bytes()
            source.write_bytes(before + b'\n')
            self.refused(self.invoke())
            self.assertEqual((self.run / 'inventory.json').read_bytes(), original)
            source.write_bytes(before)
        target = copy.deepcopy(self.target)
        target['secret_refs'][0] = 'sensitive-marker'
        self.refused(self.invoke(target=target))
        self.assertEqual((self.run / 'inventory.json').read_bytes(), original)

    def test_tampering_permissions_and_inventory_symlink_refused(self):
        self.assertEqual(self.invoke().returncode, 0)
        inventory = self.run / 'inventory.json'
        original = inventory.read_bytes()
        tampered = json.loads(original)
        tampered['identities']['project'] = 'foreign'
        inventory.write_text(json.dumps(tampered))
        self.refused(self.invoke())
        inventory.write_bytes(original)
        inventory.chmod(0o644)
        self.refused(self.invoke())
        self.assertEqual(inventory.stat().st_mode & 0o777, 0o644)
        inventory.chmod(0o600)
        self.run.chmod(0o755)
        self.refused(self.invoke())
        self.run.chmod(0o700)
        inventory.unlink()
        outside = self.root / 'outside-inventory'
        outside.write_bytes(original)
        inventory.symlink_to(outside)
        self.refused(self.invoke())
        self.assertTrue(inventory.is_symlink())
        self.assertEqual(outside.read_bytes(), original)

    def test_concurrent_same_run_never_replaces_inventory(self):
        self.input.write_text(json.dumps(self.target))
        args = [sys.executable, str(self.root / FILES[0]), 'prepare', '--target', str(self.input), '--run-id', self.run_id]
        processes = [subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        results = [process.communicate(timeout=15) for process in processes]
        self.assertTrue(any(process.returncode == 0 for process in processes), results)
        for process, (out, err) in zip(processes, results):
            self.assertEqual(err, '')
            self.assertEqual(json.loads(out)['ok'], process.returncode == 0)
        self.assertEqual(set(path.name for path in self.run.iterdir()), {'inventory.json', 'supabase'})
        before = (self.run / 'inventory.json').read_bytes()
        self.assertEqual(self.invoke().returncode, 0)
        self.assertEqual((self.run / 'inventory.json').read_bytes(), before)

    def test_target_traversal_and_source_ancestor_symlink_refused(self):
        self.input.write_text(json.dumps(self.target))
        args = [sys.executable, str(self.root / FILES[0]), 'prepare', '--target', str(self.root / 'missing/../target.json'), '--run-id', self.run_id]
        self.refused(subprocess.run(args, capture_output=True, text=True))
        source = self.root / 'platform/docs'
        moved = self.root / 'moved-docs'
        source.rename(moved)
        source.symlink_to(moved, target_is_directory=True)
        self.refused(self.invoke())
        self.assertFalse(self.run.exists())

    def test_inventory_boolean_number_substitution_refused(self):
        self.assertEqual(self.invoke().returncode, 0)
        inventory = self.run / 'inventory.json'
        original = inventory.read_bytes()
        for field, value in [('schema_version', True), ('runtime_ready', 0)]:
            with self.subTest(field=field):
                tampered = json.loads(original)
                tampered[field] = value
                inventory.write_text(json.dumps(tampered))
                self.refused(self.invoke(), 'inventory', 'prepared_input_changed')
                self.assertEqual(json.loads(inventory.read_bytes())[field], value)
        inventory.write_bytes(original)
        self.assertEqual(self.invoke().returncode, 0)

    def test_malformed_schema_refuses_without_traceback_or_run(self):
        schema = self.root / FILES[1]
        for malformed in [[], '', None, True]:
            schema.write_text(json.dumps(malformed))
            self.refused(self.invoke(), 'schema', 'unsupported_schema')
            self.assertFalse(self.run.exists())

    def test_writable_output_ancestors_refused_before_run_write(self):
        local = self.root / 'platform/deployment/.local'
        local.mkdir(mode=0o755)
        local.chmod(0o777)
        self.refused(self.invoke(), 'inventory', 'unprotected_directory')
        self.assertEqual(list(local.iterdir()), [])
        local.chmod(0o755)
        kdg = local / 'kdg'
        kdg.mkdir(mode=0o700)
        kdg.chmod(0o777)
        self.refused(self.invoke(), 'inventory', 'unprotected_directory')
        self.assertEqual(list(kdg.iterdir()), [])
        kdg.chmod(0o700)
        self.assertEqual(self.invoke().returncode, 0)

    def test_reserved_resource_names_are_exact_and_disjoint_between_runs(self):
        names = []
        for run_id in [self.run_id, str(uuid.uuid4())]:
            self.run_id = run_id
            self.assertEqual(self.invoke().returncode, 0)
            inventory = self.root / 'platform/deployment/.local/kdg' / run_id / 'inventory.json'
            data = json.loads(inventory.read_bytes())
            token = base64.urlsafe_b64encode(uuid.UUID(run_id).bytes).decode().rstrip('=')
            project = 'agriplatform-kdg-' + token
            expected = {'project': project, 'network': project + '-network',
                        'volumes': {'database': 'supabase_db_' + project},
                        'containers': {owner: project + '-' + owner for owner in self.target['owner_ids']}}
            self.assertEqual(data['identities'], expected)
            names.append({project, expected['network'], *expected['volumes'].values(),
                          *expected['containers'].values()})
        self.assertTrue(names[0].isdisjoint(names[1]))

class SourceSnapshotCharacterization(unittest.TestCase):
    """Fresh source reads and filesystem failure contracts, without daemon access."""
    def setUp(self):
        from contextlib import ExitStack
        from unittest.mock import patch
        import dev
        import startup
        self.dev, self.startup = dev, startup
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        temporary = self.stack.enter_context(tempfile.TemporaryDirectory(prefix='env-source-snapshot-'))
        self.root = Path(temporary)
        self.parent = self.root / 'sources'
        self.parent.mkdir(mode=0o700)
        self.names = ['sources/' + name for name in ('a', 'b', 'c', 'd', 'a')]
        for name in set(self.names): (self.root / name).write_bytes(b'public-source')
        self.stack.enter_context(patch.object(dev, 'ROOT', self.root))
        self.stack.enter_context(patch.object(dev, 'SOURCES', self.names))
        self.stack.enter_context(patch.object(startup, 'PROOF_SOURCES', []))

    def calls(self):
        import daemon_images
        return [('source_evidence', self.dev.source_evidence),
                ('source_snapshot', self.startup.source_snapshot),
                ('file_snapshot', lambda: daemon_images.file_snapshot([self.root / name for name in self.names]))]

    def test_every_invocation_freshly_reads_changed_content_and_file_signatures(self):
        for label, call in self.calls():
            with self.subTest(owner=label):
                path = self.parent / 'a'
                path.write_bytes(b'first-public-source')
                first = call()
                path.write_bytes(b'next-public-source')
                changed = call()
                self.assertNotEqual(first, changed)
                path.chmod(0o640)
                mode_changed = call()
                path.rename(self.parent / 'previous')
                path.write_bytes(b'next-public-source')
                replaced = call()
                if label == 'file_snapshot':
                    self.assertNotEqual(changed, mode_changed)
                    self.assertNotEqual(mode_changed, replaced)
                else:
                    self.assertEqual(changed, mode_changed)
                    self.assertEqual(mode_changed, replaced)
                (self.parent / 'previous').unlink()

    def test_file_snapshot_rejects_content_inode_and_mode_changes_during_read(self):
        import daemon_images
        from unittest.mock import patch
        for fault in ('content', 'inode', 'mode'):
            with self.subTest(fault=fault):
                path = self.parent / 'a'
                path.write_bytes(b'public-source')
                path.chmod(0o600)
                original = self.dev.read_at
                def changed(fd, name, *args, **kwargs):
                    raw = original(fd, name, *args, **kwargs)
                    if fault == 'content': path.write_bytes(b'changed-public-source')
                    elif fault == 'mode': path.chmod(0o640)
                    else:
                        path.rename(self.parent / 'previous')
                        path.write_bytes(b'public-source')
                    return raw
                with patch.object(self.dev, 'read_at', side_effect=changed), self.assertRaises(self.dev.Refusal) as error:
                    daemon_images.file_snapshot([path])
                self.assertEqual((error.exception.stage, error.exception.code), ('daemon_images', 'image_evidence_changed'))
                if (self.parent / 'previous').exists(): (self.parent / 'previous').unlink()

    def test_initial_symlink_and_nonregular_source_refuse_without_following(self):
        for label, call in self.calls():
            for fault in ('parent-symlink', 'file-symlink', 'directory'):
                with self.subTest(owner=label, fault=fault):
                    if fault == 'parent-symlink':
                        self.parent.rename(self.root / 'held')
                        self.parent.symlink_to(self.root / 'held', target_is_directory=True)
                    else:
                        (self.parent / 'a').unlink()
                        if fault == 'file-symlink': (self.parent / 'a').symlink_to(self.parent / 'b')
                        else: (self.parent / 'a').mkdir()
                    try:
                        with self.assertRaises((OSError, self.dev.Refusal)): call()
                    finally:
                        if fault == 'parent-symlink':
                            self.parent.unlink()
                            (self.root / 'held').rename(self.parent)
                        else:
                            if fault == 'directory': (self.parent / 'a').rmdir()
                            else: (self.parent / 'a').unlink()
                            (self.parent / 'a').write_bytes(b'public-source')

    def test_failed_read_and_cancellation_close_descriptors_preserving_original_error(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        for label, call in self.calls():
            for failure in (OSError('source read failed'), KeyboardInterrupt()):
                with self.subTest(owner=label, failure=type(failure).__name__):
                    descriptors = []
                    directory = self.dev.directory
                    @contextmanager
                    def tracked(*args, **kwargs):
                        with directory(*args, **kwargs) as fd:
                            descriptors.append(fd)
                            yield fd
                    with patch.object(self.dev, 'directory', tracked), patch.object(self.dev, 'read_at', side_effect=failure):
                        with self.assertRaises(type(failure)) as error: call()
                    self.assertIs(error.exception, failure)
                    self.assertTrue(descriptors)
                    for fd in descriptors:
                        with self.assertRaises(OSError): os.fstat(fd)


class SnapshotParentReuseAcceptance(unittest.TestCase):
    def fixture(self):
        owner = SourceSnapshotCharacterization(methodName='runTest')
        owner.setUp()
        self.addCleanup(owner.doCleanups)
        return owner

    def test_parent_walks_reused_but_reads_order_duplicates_and_freshness_preserved(self):
        from unittest.mock import patch
        owner = self.fixture()
        for label, call in owner.calls():
            with self.subTest(owner=label):
                with patch.object(owner.dev, 'directory', wraps=owner.dev.directory) as directories, \
                        patch.object(owner.dev, 'read_at', wraps=owner.dev.read_at) as reads:
                    first = call()
                expected = ['a', 'b', 'c', 'd'] if label == 'source_snapshot' else ['a', 'b', 'c', 'd', 'a']
                self.assertEqual([call.args[1] for call in reads.call_args_list], expected)
                self.assertEqual(directories.call_count, 2, 'one initial parent walk and one final identity walk required')
                (owner.parent / 'a').write_bytes(b'new-public-source')
                with patch.object(owner.dev, 'read_at', wraps=owner.dev.read_at) as reads:
                    second = call()
                self.assertEqual(reads.call_count, len(expected))
                self.assertNotEqual(first, second)
                (owner.parent / 'a').write_bytes(b'public-source')

    def test_post_read_parent_replacement_and_symlink_refuse_and_close_held_fds(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        owner = self.fixture()
        for label, call in owner.calls():
            for fault in ('replacement', 'symlink'):
                with self.subTest(owner=label, fault=fault):
                    descriptors, raced = [], []
                    original_read, original_directory = owner.dev.read_at, owner.dev.directory
                    @contextmanager
                    def tracked(*args, **kwargs):
                        with original_directory(*args, **kwargs) as fd:
                            descriptors.append(fd)
                            yield fd
                    def replace(fd, name, *args, **kwargs):
                        raw = original_read(fd, name, *args, **kwargs)
                        if not raced:
                            owner.parent.rename(owner.root / 'held')
                            if fault == 'symlink': owner.parent.symlink_to(owner.root / 'held', target_is_directory=True)
                            else:
                                owner.parent.mkdir(mode=0o700)
                                for filename in ('a', 'b', 'c', 'd'): (owner.parent / filename).write_bytes(b'public-source')
                            raced.append(True)
                        return raw
                    try:
                        with patch.object(owner.dev, 'directory', tracked), patch.object(owner.dev, 'read_at', side_effect=replace):
                            with self.assertRaises((OSError, owner.dev.Refusal)) as error: call()
                        if fault == 'replacement':
                            self.assertIsInstance(error.exception, owner.dev.Refusal)
                            self.assertEqual((error.exception.stage, error.exception.code),
                                ('daemon_images', 'image_evidence_changed') if label == 'file_snapshot' else ('paths', 'unsafe_path'))
                        for fd in descriptors:
                            with self.assertRaises(OSError): os.fstat(fd)
                    finally:
                        if fault == 'symlink': owner.parent.unlink()
                        else: shutil.rmtree(owner.parent)
                        (owner.root / 'held').rename(owner.parent)

    def test_multiple_parents_close_on_success_and_cleanup_fault_preserves_active_error(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        owner = self.fixture()
        other = owner.root / 'other'
        other.mkdir(mode=0o700)
        (other / 'source').write_bytes(b'public-source')
        owner.names = owner.dev.SOURCES = ['sources/a', 'other/source', 'sources/b']
        for label, call in owner.calls():
            for failure in (None, OSError('source read failed'), KeyboardInterrupt()):
                with self.subTest(owner=label, failure=type(failure).__name__):
                    descriptors, reads = [], []
                    original_directory, original_read = owner.dev.directory, owner.dev.read_at
                    @contextmanager
                    def tracked(*args, **kwargs):
                        with original_directory(*args, **kwargs) as fd:
                            descriptors.append(fd)
                            try:
                                yield fd
                            finally:
                                if failure is not None: raise ValueError('parent cleanup failed')
                    def read(fd, name, *args, **kwargs):
                        reads.append(name)
                        if failure is not None and len(reads) == 2: raise failure
                        return original_read(fd, name, *args, **kwargs)
                    with patch.object(owner.dev, 'directory', tracked), patch.object(owner.dev, 'read_at', side_effect=read):
                        if failure is None: call()
                        else:
                            with self.assertRaises(type(failure)) as error: call()
                            self.assertIs(error.exception, failure)
                    for fd in descriptors:
                        with self.assertRaises(OSError): os.fstat(fd)
