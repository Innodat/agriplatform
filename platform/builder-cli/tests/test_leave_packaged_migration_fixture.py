"""Inert admission and orchestration controls for the packaged migration proof."""
import importlib.util
import os
from pathlib import Path
import py_compile
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import leave_packaged_migration_fixture as fixture


class PacketTests(unittest.TestCase):
    def test_admission_refuses_before_native_effects(self):
        for case in ('consumed', 'missing-approval', 'stale-inputs'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                packet = Path(directory)
                if case == 'consumed':
                    (packet / 'invocation.json').touch()
                approval = Mock(side_effect=fixture.Refusal('missing authority')
                                if case == 'missing-approval' else None)
                verification = Mock(side_effect=fixture.Refusal('changed inputs'))
                with (patch.object(fixture, 'load_packet', return_value=(packet, {})),
                      patch.object(fixture, 'read_approval', approval),
                      patch.object(fixture, 'verify_packet', verification),
                      patch.object(fixture, 'run_claimed') as native):
                    with self.assertRaises(fixture.Refusal):
                        fixture.run('a' * 32, 'b' * 64)
                native.assert_not_called()
                if case != 'stale-inputs':
                    verification.assert_not_called()
                self.assertEqual((packet / 'invocation.json').exists(), case == 'consumed')

    def test_scoped_approval_requires_exact_private_fields(self):
        nonce, digest = 'a' * 32, 'b' * 64
        valid = {'scope': fixture.SCOPE, 'packet_sha256': digest, 'nonce': nonce,
                 'authority': 'explicit one-use approval'}
        for change in ({'scope': 'build-only'}, {'packet_sha256': 'c' * 64},
                       {'nonce': 'd' * 32}, {'authority': ''}, {'extra_field': True}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                packet = Path(directory)
                fixture.write_once(packet / 'approval.json', valid | change)
                with self.assertRaises(fixture.Refusal):
                    fixture.read_approval(packet, nonce, digest)
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            path = packet / 'approval.json'
            fixture.write_once(path, valid)
            self.assertEqual(fixture.read_approval(packet, nonce, digest), valid)
            os.chmod(path, 0o644)
            with self.assertRaises(fixture.Refusal):
                fixture.read_approval(packet, nonce, digest)

    def test_offline_recomputation_refuses_source_drift(self):
        original = {'nonce': 'a' * 32, 'inputs': {'coordinator': {'sha256': 'b' * 64}}}
        drifted = original | {'inputs': {'coordinator': {'sha256': 'c' * 64}}}
        with patch.object(fixture, 'packet_manifest', return_value=drifted):
            with self.assertRaisesRegex(fixture.Refusal, 'bound packet inputs'):
                fixture.verify_packet(Path('/packet'), original)

    def test_stale_adapter_has_no_import_effect(self):
        with tempfile.TemporaryDirectory() as directory:
            deployment = Path(directory)
            marker = deployment / 'imported'
            reviewed = (fixture.DEPLOYMENT / 'leave_hosted.py').read_bytes()
            drift = f'\nPath({str(marker)!r}).touch()\n'.encode()
            (deployment / 'leave_hosted.py').write_bytes(reviewed + drift)
            with patch.object(fixture, 'DEPLOYMENT', deployment):
                with self.assertRaisesRegex(fixture.Refusal, 'bound executable source changed'):
                    fixture.packet_manifest('a' * 32, deployment / 'packet')
            self.assertFalse(marker.exists())

    def test_verified_source_bypasses_timestamp_valid_bytecode(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, marker = root / 'adapter.py', root / 'imported'
            drift = f'from pathlib import Path; Path({str(marker)!r}).touch()\n'.encode()
            source.write_bytes(drift)
            original = source.stat()
            py_compile.compile(str(source), doraise=True,
                               invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
            reviewed = b'VALUE = 23\n'.ljust(len(drift), b' ')
            source.write_bytes(reviewed)
            os.utime(source, ns=(original.st_atime_ns, original.st_mtime_ns))
            module = fixture.module_at('inert_verified_adapter', source, fixture.sha(reviewed))
            self.assertEqual(module.VALUE, 23)
            self.assertFalse(marker.exists())

    def test_extra_frozen_module_invalidates_prepared_import_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            owner = Path(directory)
            (owner / 'owner.py').write_text('value = 1\n')
            nonce = 'a' * 32

            def inventory(_nonce, _packet):
                return {'nonce': nonce, 'frozen_source_count': 623,
                        'frozen_imports': fixture.frozen_import_binding(owner)}

            prepared = inventory(nonce, owner)
            (owner / 'sqlalchemy.py').write_text('raise AssertionError("unexpected import")\n')
            with patch.object(fixture, 'packet_manifest', side_effect=inventory):
                with self.assertRaisesRegex(fixture.Refusal, 'bound packet inputs'):
                    fixture.verify_packet(owner, prepared)

    def test_claim_collision_has_no_native_or_terminal_side_effects(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            fixture.write_once(packet / 'invocation.json', {'retained': True})
            with patch.object(fixture, 'Docker') as docker:
                with self.assertRaisesRegex(fixture.Refusal, 'already consumed'):
                    fixture.run_claimed(packet, {'nonce': 'a' * 32}, {'packet_sha256': 'c' * 64}, -1)
            docker.assert_not_called()
            self.assertFalse((packet / 'result.json').exists())


class EvidenceTests(unittest.TestCase):
    def test_constructor_receipt_accepts_full_bounded_owner_source_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'hosted-owner.json'
            expected = {
                'profile': 'hosted-e1-v1', 'identity_head': 'identity_0031_e1_hosted',
                'access_head': 'access_0020_hosted', 'reference_sha256': 'c' * 64,
            }
            receipt = dict(expected, complete=True, activation_allowed=False,
                           source_sha256={f'owner/{n}/source.py': 'b' * 64 for n in range(3300)})
            fixture.write_once(path, receipt)
            self.assertGreater(path.stat().st_size, 256 * 1024)
            self.assertEqual(fixture.read_constructor_receipt(path), expected)

    def test_target_requires_exact_identity_ports_and_running_state(self):
        target = fixture.Target('c' * 64, 'a' * 32, 32701, 32702, 'd' * 64)
        for change in ({}, {'id': 'e' * 64}, {'image': 'unexpected'},
                       {'labels': fixture.labels('b' * 32, 'postgres')},
                       {'network': 'host'}, {'running': False},
                       {'networks': {target.network_name: {'NetworkID': 'b' * 64}}},
                       {'ports': {'5432/tcp': [{'HostIp': '0.0.0.0', 'HostPort': '32701'}]}},
                       {'ports': {'5432/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '32703'}],
                                  '9999/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '32702'}]}}):
            with self.subTest(change=change):
                postgres = {'id': target.container, 'image': fixture.POSTGRES,
                            'labels': fixture.labels(target.nonce, 'postgres'), 'network': target.network_name,
                            'networks': {target.network_name: {'NetworkID': target.network}},
                            'running': True, 'ports': {
                                '5432/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '32701'}],
                                '9999/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '32702'}]}}
                if change:
                    with self.assertRaises(fixture.Refusal):
                        fixture.verify_target(target, postgres | change)
                else:
                    fixture.verify_target(target, postgres)

    def test_leave_report_requires_exact_final_payload(self):
        before = [fixture.HEADS['leave']]
        report = {'complete': True, 'outcome_requires_reconciliation': False,
                  'owners': {'leave': {'status': 'succeeded', 'before': before,
                                       'revision': fixture.HEADS['leave']}}}
        fixture.verify_leave_report(report, before, 0)
        for changed in (
            report | {'complete': 1}, report | {'execution': {}},
            report | {'owners': {'leave': {'status': 'running', 'before': None, 'revision': None}}},
            report | {'owners': {'leave': {'status': 'succeeded', 'before': [], 'revision': before[0]}}},
            report | {'owners': {'leave': {'status': 'succeeded', 'before': before, 'revision': 'old'}}},
        ):
            with self.subTest(changed=changed), self.assertRaises(fixture.Refusal):
                fixture.verify_leave_report(changed, before, 0)
        with self.assertRaises(fixture.Refusal):
            fixture.verify_leave_report(report, before, 1)
        refusal = {'complete': False, 'outcome_requires_reconciliation': True,
                   'owners': {'leave': {'status': 'failed', 'before': None, 'revision': None}}}
        fixture.verify_leave_report(refusal, before, 1)
        with self.assertRaisesRegex(fixture.Refusal, 'duplicate evidence key'):
            fixture.closed_json(b'{"complete":true,"complete":false}')

    def test_frozen_child_uses_only_bound_dependencies_and_exact_configs(self):
        root = Path('/empty-cache')
        for owner in fixture.TABLES.keys() - fixture.HEADS.keys():
            with self.subTest(owner=owner):
                config = str(fixture.QUALIFIER.parents[1] / f'hosted_e1_{owner}-alembic.ini')
                command = [str(fixture.PYTHON), '-B', '-m', 'alembic', '-c', config, 'upgrade', 'head']
                environment = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'PYTHONDONTWRITEBYTECODE': '1',
                               f'HOSTED_E1_{owner.upper()}_MIGRATION_DATABASE_URL': 'synthetic'}
                argv, env = fixture.owner_child_command(command, environment, root)
                self.assertEqual(argv[:6], [str(fixture.PYTHON), '-P', '-S', '-B', '-X',
                                            f'pycache_prefix={root}'])
                self.assertEqual(argv[6:], command[2:])
                self.assertEqual(env['PYTHONPATH'], str(fixture.SITE))
                with self.assertRaisesRegex(fixture.Refusal, 'unexpected frozen'):
                    fixture.owner_child_command(command, environment | {'PYTHONPATH': '/other'}, root)

    def test_refusal_requires_exact_successful_runtime_login(self):
        marker = 'le1-' + 'a' * 32 + '-people-refusal'
        correct = (b'le1-pg [872] LOG:  connection authorized: user=people_runtime '
                   b'database=postgres application_name=' + marker.encode())
        self.assertEqual(fixture.verify_refusal_login(correct, 'people_runtime', marker), {
            'role': 'people_runtime', 'database': 'postgres', 'marker': marker, 'backend_pid': 872,
        })
        for log in (
            b'le1-pg [872] FATAL:  password authentication failed for user "people_runtime"',
            correct.replace(b'people_runtime', b'people_migrator'),
            correct.replace(b'database=postgres', b'database=other'),
            correct.replace(b'people-refusal', b'leave-refusal'),
            correct + b'\n' + correct,
        ):
            with self.subTest(log=log), self.assertRaisesRegex(fixture.Refusal, 'login was not authorized'):
                fixture.verify_refusal_login(log, 'people_runtime', marker)

    def test_readiness_refuses_success_after_deadline(self):
        check = Mock(return_value=True)
        with (patch.object(fixture.time, 'monotonic', side_effect=[100, 100, 100, 101.1]),
              patch.object(fixture.signal, 'setitimer')):
            with self.assertRaisesRegex(fixture.Refusal, 'readiness expired'):
                fixture.wait_ready(check, 101, OSError, 'readiness expired')
        check.assert_called_once_with(1)

    def test_readiness_interrupts_a_probe_that_does_not_return(self):
        completed = []

        def probe(_budget):
            time.sleep(2)
            completed.append(True)
            return True

        with self.assertRaisesRegex(fixture.Refusal, 'readiness expired'):
            fixture.wait_ready(probe, time.monotonic() + .05, OSError, 'readiness expired')
        self.assertEqual(completed, [])

    def test_failed_constructor_kills_group_before_reaping_leader(self):
        actions = Mock()
        actions.waitid.return_value = SimpleNamespace(si_code=os.CLD_EXITED, si_status=1)
        with (patch.object(fixture.os, 'fork', return_value=123),
              patch.object(fixture.os, 'waitid', actions.waitid),
              patch.object(fixture.os, 'killpg', actions.killpg),
              patch.object(fixture.os, 'waitpid', actions.waitpid)):
            with self.assertRaisesRegex(fixture.Refusal, 'constructor failed'):
                fixture.bounded_child(Mock(), 100)
        self.assertEqual([entry[0] for entry in actions.mock_calls], ['waitid', 'killpg', 'waitpid'])
        actions.killpg.assert_called_once_with(123, signal.SIGKILL)


class MigrationTests(unittest.TestCase):
    def test_upgrade_repeat_coordinator_refusal_and_reconciled_repeat(self):
        events = []
        ledgers = {'people': [], 'leave': []}

        def ledger(owner):
            events.append(('ledger', owner))
            return ledgers[owner][:]

        def job(owner, case, before, expected):
            events.append(('job', owner, case, before, expected))
            if expected == 0:
                ledgers[owner] = [fixture.HEADS[owner]]
            return {'exit_code': expected}

        deny = Mock(return_value={'sqlstate': '42501'})
        checked = Mock()
        path = Path(__file__).resolve().parents[2] / 'deployment/release.py'
        spec = importlib.util.spec_from_file_location('packaged_migration_test_coordinator', path)
        release = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(release)
        result = fixture.exercise_migrations(ledger, job, deny, checked, release.coordinate)
        self.assertEqual([(owner, case, expected) for event, owner, case, before, expected
                          in (entry for entry in events if entry[0] == 'job')],
                         [('people', 'upgrade', 0), ('leave', 'upgrade', 0),
                          ('people', 'repeat', 0), ('leave', 'repeat', 0),
                          ('people', 'runtime-refusal', 1), ('leave', 'runtime-refusal', 1),
                          ('people', 'reconciled-repeat', 0), ('leave', 'reconciled-repeat', 0)])
        self.assertFalse(result['coordinator']['activated'])
        self.assertEqual(result['coordinator']['code'], 'migration_failed')
        self.assertEqual(result['coordinator']['owners']['people']['status'], 'not_attempted')
        self.assertEqual(deny.call_count, 6)
        checked.assert_called_once()

    def test_independent_shutdown_after_failed_stop_and_bad_exit(self):
        events = []

        def stop(resource):
            events.append(('stop', resource))
            if resource == 'auth':
                raise OSError()

        def inspect(resource):
            events.append(('inspect', resource))
            return {'running': False, 'exit_code': 137 if resource == 'auth' else 0,
                    'oom_killed': False}

        result = fixture.shutdown(['postgres', 'auth'], stop, inspect)
        self.assertEqual(events, [('stop', 'auth'), ('inspect', 'auth'),
                                  ('stop', 'postgres'), ('inspect', 'postgres')])
        self.assertEqual(result['auth']['state']['exit_code'], 137)
        self.assertFalse(result['auth']['confirmed'])
        self.assertTrue(result['postgres']['confirmed'])


class CustodyTests(unittest.TestCase):
    def test_report_initializer_can_execute_uid_private_packaged_python(self):
        resources = Mock()
        resources.inspect.return_value = {
            'network': 'none', 'user': '0:0', 'mounts': [{'Destination': '/evidence'}],
        }
        resources.exit.return_value = {'exit_code': 0}
        fixture.report_helper(resources, 'leave-upgrade-custody', 'image', 'mount',
                              ('CHOWN', 'DAC_OVERRIDE'), fixture.REPORT_SETUP)
        argv = resources.container.call_args.args
        self.assertEqual([argv[index + 1] for index, value in enumerate(argv) if value == '--cap-add'],
                         ['CHOWN', 'DAC_OVERRIDE'])

    def test_one_file_docker_log_rotation_disables_compression(self):
        with tempfile.TemporaryDirectory() as directory:
            resources, _ = self.resources(Path(directory))
            resources.docker.call.side_effect = [
                SimpleNamespace(stdout=b''),
                SimpleNamespace(stdout=b'c' * 64),
            ]
            resources.container('gotrue', fixture.AUTH, 'none')
            argv = resources.docker.call.call_args.args
            options = {argv[index + 1] for index, value in enumerate(argv) if value == '--log-opt'}
            self.assertEqual(options, {'max-size=1048576', 'max-file=1', 'compress=false'})

    def test_network_create_and_inspect_bind_explicit_subnet(self):
        with tempfile.TemporaryDirectory() as directory:
            resources, _ = self.resources(Path(directory))
            name = resources.network_name
            network_id = 'c' * 64
            evidence = {'id': network_id, 'name': name, 'driver': 'bridge',
                        'labels': fixture.labels(resources.docker.nonce, 'network'),
                        'options': {'com.docker.network.bridge.enable_ip_masquerade': 'false'},
                        'ipam': [{'Subnet': fixture.NETWORK_SUBNET}]}
            resources.docker.call.side_effect = [
                SimpleNamespace(stdout=b''),
                SimpleNamespace(stdout=network_id.encode(), returncode=0),
                SimpleNamespace(stdout=fixture.canonical(evidence)),
            ]
            self.assertEqual(resources.network(), network_id)
            argv = resources.docker.call.call_args_list[1].args
            self.assertEqual(argv[argv.index('--subnet') + 1], fixture.NETWORK_SUBNET)
            resources.docker.call.side_effect = None
            resources.docker.call.return_value = SimpleNamespace(
                stdout=fixture.canonical(evidence | {'ipam': [{'Subnet': '10.1.0.0/16'}]}))
            with self.assertRaisesRegex(fixture.Refusal, 'network identity changed'):
                resources.verify_network()

    def test_fixture_refuses_overlap_with_host_route(self):
        fixture.verify_host_routes([{'dst': 'default'}, {'dst': '203.0.113.0/24'}])
        with self.assertRaisesRegex(fixture.Refusal, 'overlaps an existing host route'):
            fixture.verify_host_routes([{'dst': fixture.NETWORK_SUBNET}])

    def resources(self, packet):
        docker = Mock(packet=packet, nonce='a' * 32)
        docker.call.return_value = SimpleNamespace(stdout=b'')
        resources = fixture.Resources(docker)
        postgres = fixture.Resource('postgres', 'owned-postgres', fixture.POSTGRES, 'b' * 64)
        resources.items[postgres.name] = postgres
        resources.inspect = Mock(return_value={'running': False, 'oom_killed': False, 'exit_code': 0})
        return resources, postgres

    def test_timed_out_create_without_id_is_unresolved_and_existing_container_is_stopped(self):
        with tempfile.TemporaryDirectory() as directory:
            resources, postgres = self.resources(Path(directory))
            alive = {postgres.name: True}

            def inspect(resource):
                return {'running': alive[resource.name], 'oom_killed': False, 'exit_code': 0}

            def docker_call(*args, **_kwargs):
                if args[:2] == ('container', 'create'):
                    raise subprocess.TimeoutExpired(args[:2], 15)
                if args[:2] == ('container', 'stop'):
                    alive[postgres.name] = False
                return SimpleNamespace(stdout=b'')

            resources.inspect = inspect
            resources.docker.call.side_effect = docker_call
            with self.assertRaises(subprocess.TimeoutExpired):
                resources.container('gotrue', fixture.AUTH, 'container:' + postgres.id)
            result = resources.finish(None, 'd' * 64)
            name = fixture.name_for(resources.docker.nonce, 'gotrue')
            self.assertEqual(result['errors'][name], 'allocation_unresolved_without_verified_id')
            self.assertTrue(result['shutdown'][postgres.name]['confirmed'])
            self.assertFalse(result['confirmed'])
            self.assertEqual(result['removed'], [])

    def test_cleanly_stopped_failed_fixture_is_retained(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            resources, _ = self.resources(packet)
            result = resources.finish(None, 'd' * 64)
            self.assertTrue(result['confirmed'])
            self.assertEqual(result['removed'], [])
            self.assertFalse((packet / 'pre-disposal.json').exists())
            resources.docker.call.assert_not_called()

    def test_proof_and_terminal_receipt_exist_before_first_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            resources, postgres = self.resources(packet)
            proof = {'observations': {'people-upgrade': {'exit_code': 0}}}

            def docker_call(*args, **_kwargs):
                if args[:2] == ('container', 'rm'):
                    receipt = fixture.closed_json(fixture.private_read(packet / 'pre-disposal.json'))
                    self.assertEqual(receipt['proof'], proof)
                    self.assertTrue(receipt['custody']['shutdown'][postgres.name]['confirmed'])
                return SimpleNamespace(stdout=b'')

            resources.docker.call.side_effect = docker_call
            result = resources.finish(proof, 'd' * 64)
            self.assertTrue(result['confirmed'])
            self.assertEqual(result['removed'], [postgres.name])
            self.assertEqual(result['pre_disposal_sha256'], fixture.sha(
                fixture.private_read(packet / 'pre-disposal.json')))

    def test_pre_disposal_write_failure_retains_owned_resources(self):
        with tempfile.TemporaryDirectory() as directory:
            resources, postgres = self.resources(Path(directory))
            with patch.object(fixture, 'write_once', side_effect=OSError):
                result = resources.finish({'proof': 'complete'}, 'd' * 64)
            self.assertFalse(result['confirmed'])
            self.assertTrue(result['shutdown'][postgres.name]['confirmed'])
            self.assertEqual(result['errors']['pre-disposal'], 'OSError')
            self.assertEqual(result['removed'], [])
            resources.docker.call.assert_not_called()


if __name__ == '__main__':
    unittest.main()
