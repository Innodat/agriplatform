"""Inert checks for the packaged HTTP packet's admission and evidence guards."""

from email.message import Message
from io import BytesIO
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import leave_packaged_http_fixture as fixture


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.target = fixture.guard.Target('2' * 64, 'a' * 32, 39001, 39002, '3' * 64)
        image = fixture.RUNTIME_IMAGES['access']
        self.state = {
            'id': '1' * 64, 'image': image['image'], 'running': True, 'oom_killed': False,
            'user': fixture.RUNTIME_USER, 'path': image['cmd'][0], 'args': image['cmd'][1:],
            'labels': fixture.guard.labels(self.target.nonce, 'access'), 'mounts': [],
            'network': self.target.network_name,
            'networks': {self.target.network_name: {
                'NetworkID': self.target.network, 'IPAddress': '10.250.241.20', 'Aliases': ['access'],
            }},
            'ports': {'8000/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '39000'}]},
        }

    def test_exact_packaged_listener(self):
        self.assertEqual(fixture.verify_runtime(self.state, self.target, 'access', '1' * 64),
                         ('10.250.241.20', 39000))

    def test_refuse_drift_before_forwarding_credentials(self):
        for change in (
            {'id': '4' * 64}, {'image': 'other'}, {'args': ['different']}, {'user': '0:0'},
            {'mounts': [{'Destination': '/srv'}]},
            {'ports': {'8000/tcp': [{'HostIp': '0.0.0.0', 'HostPort': '39000'}]}},
            {'network': 'host'}, {'networks': {}}, {'labels': {}}, {'oom_killed': True},
        ):
            with self.subTest(change=change), self.assertRaises(fixture.guard.Refusal):
                fixture.verify_runtime(self.state | change, self.target, 'access', '1' * 64)

    def test_refuse_crossed_role_or_listener(self):
        url = fixture.guard.fixture_url('access_runtime', 'secret', self.target.postgres_port)
        operator = fixture.guard.fixture_url('access_operator', 'operator-secret', self.target.postgres_port)
        trusted = {'access_runtime': url, 'access_operator': operator}
        self.assertEqual(fixture.check_sql_url(url, 'postgres', self.target, trusted, 'access_runtime'), url)
        self.assertEqual(fixture.check_sql_url(operator, 'postgres', self.target, trusted, 'access_operator'), operator)
        for drift in (url.replace('39001', '39002'), operator, url + '?options=-c%20role=postgres'):
            with self.subTest(drift=drift), self.assertRaises(fixture.guard.Refusal):
                fixture.check_sql_url(drift, 'postgres', self.target, trusted, 'access_runtime')


class CustodyTests(unittest.TestCase):
    def test_refuse_unreadable_or_changed_artifact_before_disposal(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            with self.assertRaises((FileNotFoundError, fixture.guard.Refusal)):
                fixture.verify_artifacts(packet, {'draft-result.json': '0' * 64})
            fixture.guard.write_once(packet / 'draft-result.json', {'status': 'observed'})
            digest = fixture.guard.sha((packet / 'draft-result.json').read_bytes())
            fixture.verify_artifacts(packet, {'draft-result.json': digest})
            with self.assertRaises(fixture.guard.Refusal):
                fixture.verify_artifacts(packet, {'draft-result.json': '0' * 64})

    def test_failed_workload_retains_credentials_and_cannot_dispose(self):
        resources = SimpleNamespace(finish=Mock(return_value={'confirmed': True}))
        state = {'status': 'failed', 'packet_sha256': '1' * 64, 'proof': {'untrusted': True}}
        with patch.object(fixture.guard, 'dispose_credentials') as dispose:
            fixture.finish(Path('/unused'), resources, state)
        resources.finish.assert_called_once_with(None, '1' * 64)
        dispose.assert_not_called()
        self.assertEqual(state['status'], 'failed')

    def test_artifact_drift_stops_owned_resources_without_disposal(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            resources = SimpleNamespace(finish=Mock(return_value={'confirmed': True}))
            state = {'status': 'observed', 'packet_sha256': '1' * 64,
                     'proof': {'artifact_sha256': {name: '2' * 64 for name in fixture.ARTIFACTS}}}
            with (patch.object(fixture.guard, 'dispose_credentials') as dispose,
                  self.assertRaises(FileNotFoundError)):
                fixture.finish(packet, resources, state)
            resources.finish.assert_called_once_with(None, '1' * 64)
            dispose.assert_not_called()


class PacketTests(unittest.TestCase):
    nonce = 'a' * 32
    digest = 'b' * 64

    def setUp(self):
        self.approval = {'scope': fixture.SCOPE, 'packet_sha256': self.digest,
                         'nonce': self.nonce, 'authority': 'bounded fixture standing approval'}
        self.manifest = {'nonce': self.nonce}

    def test_refuses_wrong_scope_before_native(self):
        for change in ({'scope': fixture.guard.SCOPE}, {'nonce': 'd' * 32}, {'packet_sha256': 'f' * 64}):
            with self.subTest(change=change), TemporaryDirectory() as directory:
                packet = Path(directory)
                fixture.write_once(packet / 'approval.json', self.approval | change)
                with (patch.object(fixture, 'load_packet', return_value=(packet, self.manifest)),
                      patch.object(fixture, 'verify_packet',
                                   side_effect=fixture.guard.Refusal('bound inputs changed')) as verify,
                      patch.object(fixture, 'run_claimed') as native):
                    with self.assertRaises(fixture.guard.Refusal):
                        fixture.run(self.nonce, self.digest)
                verify.assert_not_called()
                native.assert_not_called()
                self.assertFalse((packet / 'invocation.json').exists())

    def test_refuses_drift_from_real_sealed_accepted_access_result(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            accepted = root / 'accepted.json'
            fixture.write_once(accepted, fixture.guard.private_read(fixture.ACCEPTED), raw=True)
            with (patch.object(fixture, 'ACCEPTED', accepted), patch.object(fixture, 'PACKETS', root / 'packets'),
                  patch.object(fixture, 'run_claimed') as native):
                nonce, digest = fixture.prepare()
                packet, manifest = fixture.load_packet(nonce, digest)
                fixture.verify_packet(packet, manifest)
                fixture.write_once(packet / 'approval.json',
                                   self.approval | {'nonce': nonce, 'packet_sha256': digest})
                changed = fixture.guard.closed_json(accepted.read_bytes())
                changed['checks'].reverse()
                accepted.write_bytes(fixture.guard.canonical(changed))
                with self.assertRaisesRegex(fixture.guard.Refusal, 'bound packet inputs'):
                    fixture.run(nonce, digest)
            native.assert_not_called()
            self.assertFalse((packet / 'invocation.json').exists())

    def test_owned_claim_publication_failure_never_runs_workload(self):
        fsync = os.fsync
        calls = 0

        def fail_first(fd):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise OSError('synthetic claim durability failure')
            return fsync(fd)

        with TemporaryDirectory() as directory:
            packet = Path(directory)
            with (patch.object(fixture.os, 'fsync', side_effect=fail_first),
                  patch.object(fixture, 'CustodyDocker') as docker,
                  self.assertRaises(fixture.guard.Refusal)):
                fixture.run_claimed(packet, self.manifest, self.approval, -1)
            docker.assert_not_called()
            result = fixture.guard.closed_json(fixture.guard.private_read(packet / 'result.json'))
            self.assertEqual((result['status'], result['failure']), ('failed', 'OSError'))

    def test_shutdown_entry_interrupt_keeps_fixture(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            proof = {'artifact_sha256': dict.fromkeys(fixture.ARTIFACTS, '0' * 64)}

            def interrupt_during_verification(*_):
                signal.raise_signal(signal.SIGTERM)

            with (patch.object(fixture, 'CustodyDocker'),
                  patch.object(fixture.guard, 'Resources') as resources,
                  patch.object(fixture, 'execute', return_value=proof),
                  patch.object(fixture, 'watchdog', return_value=None),
                  patch.object(fixture, 'verify_artifacts', side_effect=interrupt_during_verification),
                  self.assertRaisesRegex(fixture.guard.Refusal, 'interrupted by signal')):
                resources.return_value.finish.return_value = {'confirmed': True}
                fixture.run_claimed(packet, self.manifest, self.approval, -1)
            resources.return_value.finish.assert_called_once_with(None, self.digest)
            result = fixture.guard.closed_json(fixture.guard.private_read(packet / 'result.json'))
            self.assertEqual(result['status'], 'failed')

    def test_custody_records_interrupts_at_removal_admission_and_after(self):
        for before_disposal in (True, False):
            with self.subTest(before_disposal=before_disposal), TemporaryDirectory() as directory:
                packet = Path(directory)
                proof = {'artifact_sha256': dict.fromkeys(fixture.ARTIFACTS, '0' * 64)}
                docker = object.__new__(fixture.CustodyDocker)

                def probe_disposal(*_):
                    if before_disposal:
                        signal.raise_signal(signal.SIGTERM)
                    try:
                        docker.call('container', 'rm', 'fixture')
                    except fixture.guard.Refusal:
                        return {'confirmed': False, 'removed': []}
                    (packet / 'people-commands-private.json').touch()
                    signal.raise_signal(signal.SIGTERM)
                    return {'confirmed': True, 'removed': ['fixture']}

                with (patch.object(fixture, 'CustodyDocker', return_value=docker),
                      patch.object(fixture.guard.Docker, 'call') as remove,
                      patch.object(fixture.guard, 'Resources') as resources,
                      patch.object(fixture.guard, 'dispose_credentials') as dispose,
                      patch.object(fixture, 'execute', return_value=proof),
                      patch.object(fixture, 'watchdog', return_value=None),
                      patch.object(fixture, 'verify_artifacts'),
                      self.assertRaisesRegex(fixture.guard.Refusal, 'interrupted by signal')):
                    resources.return_value.docker = docker
                    resources.return_value.finish.side_effect = probe_disposal
                    fixture.run_claimed(packet, self.manifest, self.approval, -1)
                self.assertEqual(remove.call_count, 0 if before_disposal else 1)
                self.assertEqual(dispose.call_count, 0 if before_disposal else 1)
                result = fixture.guard.closed_json(fixture.guard.private_read(packet / 'result.json'))
                self.assertEqual((result['status'], result['interrupted_by']), ('failed', signal.SIGTERM))
                self.assertEqual(result['custody']['removed'], [] if before_disposal else ['fixture'])


class WatchdogTests(unittest.TestCase):
    def test_undeliverable_pidfd_signal_prevents_workload_admission(self):
        with patch.object(fixture.signal, 'pidfd_send_signal', side_effect=PermissionError):
            with self.assertRaisesRegex(fixture.guard.Refusal, 'watchdog could not signal'):
                fixture.watchdog(time.monotonic() + 2, fixture.DEADLINE_SIGNAL)

    def test_deadline_delivery_failure_is_visible_in_child_status(self):
        send = signal.pidfd_send_signal

        def refuse_deadline(pidfd, number):
            if number:
                raise PermissionError()
            return send(pidfd, number)

        with patch.object(fixture.signal, 'pidfd_send_signal', side_effect=refuse_deadline):
            worker = fixture.watchdog(time.monotonic() + .1, fixture.DEADLINE_SIGNAL)
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(worker, 0)[1]), 1)

    def test_unexpected_watchdog_exit_is_not_a_clean_stop(self):
        for status in (0, 1 << 8, signal.SIGKILL):
            with (self.subTest(status=status), patch.object(os, 'waitpid', return_value=(123, status)),
                  patch.object(os, 'kill') as kill):
                self.assertFalse(fixture.stop_watchdog(123))
                kill.assert_not_called()

class ObserverTests(unittest.TestCase):
    def test_login_expiry_uses_postgres_utility_statement_string_literal(self):
        with patch.object(sys, 'path', [str(fixture.guard.SITE), *sys.path]):
            from psycopg import sql
        database = fixture.FixtureDatabase(SimpleNamespace(sql=sql), None, None, None, None)
        connection = MagicMock()
        expired_at = fixture.datetime(2026, 11, 25, tzinfo=fixture.timezone.utc)
        with patch.object(database, 'connect', return_value=connection):
            database.configure_logins('fixture', ('people_operator',), expired_at)
        command = connection.__enter__.return_value.execute.call_args.args[0].as_string()
        self.assertTrue(command.startswith('ALTER ROLE "people_operator" PASSWORD '))
        self.assertTrue(command.endswith(" VALID UNTIL '2026-11-25T00:00:00+00:00'"))
        self.assertFalse('::timestamptz' in command)

    def test_first_upgrade_passes_observed_empty_ledger_to_packaged_report(self):
        db = Mock()
        db.ledger.side_effect = [[], [fixture.guard.HEADS['people']], [], [fixture.guard.HEADS['leave']]]
        resources = object()
        images = object()

        def complete_job(resources_arg, db_arg, images_arg, owner, case, before, exit_code):
            self.assertEqual((resources_arg, db_arg, images_arg, case), (resources, db, images, 'upgrade'))
            self.assertEqual((before, exit_code), ([], 0))
            if owner == 'leave':
                fixture.guard.verify_leave_report({
                    'complete': True, 'outcome_requires_reconciliation': False,
                    'owners': {'leave': {'status': 'succeeded', 'before': [],
                                         'revision': fixture.guard.HEADS['leave']}},
                }, before, exit_code)
            return {'exit_code': exit_code}

        with patch.object(fixture.guard, 'run_job', side_effect=complete_job):
            self.assertEqual(fixture.migrate_owners(resources, db, images),
                             {'people': {'exit_code': 0}, 'leave': {'exit_code': 0}})
        db.end_upgrade_authority.assert_called_once_with()

    def test_save_observer_requires_exact_durable_state_and_one_receipt(self):
        binding = {'org': 'org', 'actor': 'actor', 'account': 'account', 'person': 'person',
                   'membership': '1', 'employment': 'worker', 'draft': 'draft', 'revised': '2',
                   'operation': 'operation', 'value': {'note': 'synthetic'}, 'result': {'command': 'save'}}
        row = ('org', 'worker', 'active', '2', binding['value'], 'actor', 'actor')
        receipt = ('org', 'actor', 'actor', 'draft', 'worker', 'operation', '2', binding['result'],
                   {'org_id': 'org', 'account_id': 'account', 'person_id': 'person',
                    'membership_id': '1', 'employment_id': 'worker'},
                   'save')
        fixture.verify_draft_snapshot((row, [receipt]), **binding)
        for snapshot in ((row, [receipt, receipt]), (row, []),
                         ((*row[:4], {'note': 'changed'}, *row[5:]), [receipt]),
                         (row, [(*receipt[:5], 'other-operation', *receipt[6:])]),
                         (row, [(*receipt[:8], {**receipt[8], 'membership_id': '3'}, 'save')])):
            with self.subTest(snapshot=snapshot), self.assertRaises(fixture.guard.Refusal):
                fixture.verify_draft_snapshot(snapshot, **binding)

    def test_revoked_session_response_refuses_extra_payload(self):
        denial = {'error_id': 'authentication_required', 'error': 'Request could not be completed', 'details': {}}
        fixture.verify_revoked_denial(denial)
        for changed in (denial | {'draft': {'note': 'synthetic'}},
                        denial | {'error': 'Copied draft content'}, denial | {'details': {'detail': 'private'}}):
            with self.subTest(changed=changed), self.assertRaises(fixture.guard.Refusal):
                fixture.verify_revoked_denial(changed)


class ProjectionTests(unittest.TestCase):
    def test_people_operator_projection_imports_approved_bytes_and_refuses_mutation(self):
        source_bindings = {name: fixture.guard.file_binding(fixture.PEOPLE_OWNER / name)
                           for name in fixture.PEOPLE_MODULES}
        expected = json.dumps({name: source_bindings[name]['sha256'] for name in fixture.PEOPLE_MODULES})
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            snapshot = fixture.stage_people_sources(packet, source_bindings)
            program = fixture.PEOPLE_PROVISION.split('\nwith Path(sys.argv[3]).open()', 1)[0]
            command = [str(fixture.guard.PYTHON), '-I', '-S', '-B', '-c', program, str(snapshot),
                       str(fixture.guard.SITE), str(packet / 'unused.json'), expected]
            self.assertEqual(subprocess.run(command, cwd=packet, capture_output=True, timeout=6).returncode, 0)
            (snapshot / 'people_operator.py').write_text('raise SystemExit(9)\n')
            self.assertEqual(subprocess.run(command, cwd=packet, capture_output=True, timeout=6).returncode, 3)


class RelayTests(unittest.TestCase):
    def test_relay_rejects_truncated_body_before_forwarding_and_bounds_read(self):
        namespace = {'__name__': '_relay_test'}
        with patch.object(sys, 'argv', ['launcher', '127.0.0.1', '8000', 'people']):
            exec(fixture.RELAY.split('\nsignal.signal(signal.SIGTERM, stop)', 1)[0], namespace)
        relay = object.__new__(namespace['Relay'])
        relay.command = 'POST'
        relay.path = '/v2/identity/organization-context'
        relay.headers = Message()
        relay.headers['Content-Length'] = '4'
        relay.headers['Authorization'] = 'Bearer synthetic'
        relay.rfile = BytesIO(b'abc')
        relay.send_error = Mock()
        upstream = Mock()
        namespace['HTTPConnection'] = Mock(return_value=upstream)
        relay.forward()
        relay.send_error.assert_called_once_with(502)
        upstream.request.assert_not_called()
        relay.handle_one_request = Mock(side_effect=TimeoutError)
        with patch.object(signal, 'setitimer') as bounded:
            relay.handle()
        self.assertEqual([call.args for call in bounded.call_args_list],
                         [(signal.ITIMER_REAL, 3), (signal.ITIMER_REAL, 0)])
