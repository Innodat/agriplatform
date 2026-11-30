"""Focused controls for the bounded questionnaire publication worker."""
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch


DEPLOYMENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEPLOYMENT))
import questionnaire_rollout as rollout


class QuestionnaireRolloutTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.job = {
            'mode': 'apply', 'operation_id': rollout.APPROVED_OPERATION, 'hostaddr': '192.0.0.10',
            'packet_sha256': rollout.APPROVED_PACKET_SHA256, 'bound_sources': rollout.SOURCE_DIGESTS.copy(),
            'admin_dsn': 'fixture-managed-credential', 'runtime_dsn': 'fixture-runtime-credential',
        }
        self.marker = {'role_oid': 19321, 'verifier_sha256': 'c' * 64, 'expires_at': '2026-11-26T12:01:02.000001Z'}

    def test_invalid_job_is_rejected_without_artifacts_or_database(self):
        result = rollout.run({}, '/missing', '/missing', '/missing', '/missing')
        self.assertEqual(result['code'], 'kdg_questionnaire_job_invalid')
        self.assertEqual(result['state'], 'unknown')

    def test_wrong_operation_target_and_source_map_never_connect(self):
        changed_sources = {**rollout.SOURCE_DIGESTS, rollout.SUCCESSOR: '0' * 64}
        with patch.object(rollout, '_release_inputs') as artifacts:
            for changes, code in (
                ({'operation_id': 'a' * 32}, 'packet_invalid'),
                ({'packet_sha256': 'a' * 64}, 'packet_invalid'),
                ({'hostaddr': '127.0.0.1'}, 'transport_invalid'),
                ({'bound_sources': changed_sources}, 'source_mismatch'),
                ({'mode': 'retry'}, 'job_invalid'),
            ):
                with self.subTest(code=code):
                    result = rollout.run({**self.job, **changes}, self.scratch, 'packet', 'ca', self.scratch)
                    self.assertEqual(result['code'], f'kdg_questionnaire_{code}')
                    self.assertNotIn(self.job['admin_dsn'], repr(result))
                    self.assertNotIn(self.job['runtime_dsn'], repr(result))
            artifacts.assert_not_called()

    def test_markers_are_private_create_only_and_bound_to_role_and_exact_operation(self):
        progress = self.scratch
        op = rollout.OPERATOR
        migrator = rollout.MIGRATOR
        self.assertIsNone(rollout._read_marker(progress, self.job, op))
        rollout._write_marker(progress, self.job, op, self.marker)
        path = progress / 'credential-opening-operator.json'
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertIsNone(rollout._read_marker(progress, self.job, migrator))
        observed = rollout._read_marker(progress, self.job, op)
        self.assertEqual(rollout._opened_auth(observed), rollout._opened_auth(self.marker))
        original_bytes = path.read_bytes()
        with self.assertRaisesRegex(rollout.RolloutError, 'progress_invalid'):
            rollout._write_marker(progress, self.job, op, self.marker)
        self.assertEqual(path.read_bytes(), original_bytes)
        with self.assertRaisesRegex(rollout.RolloutError, 'progress_invalid'):
            rollout._read_marker(progress, {**self.job, 'operation_id': 'a' * 32}, op)
        (progress / 'credential-opening-migrator.json').symlink_to(path)
        with self.assertRaisesRegex(rollout.RolloutError, 'progress_invalid'):
            rollout._read_marker(progress, self.job, migrator)

    def test_retirement_closes_only_exact_witnesses_and_refuses_foreign_authority(self):
        write = MagicMock()
        foreign = (940, True, 'a' * 64, self.marker['expires_at'])
        with (patch.object(rollout, '_managed', return_value=nullcontext(write)),
              patch.object(rollout, '_no_sessions') as sessions,
              patch.object(rollout, '_auth', side_effect=[rollout._opened_auth(self.marker), foreign])):
            with self.assertRaisesRegex(rollout.RolloutError, 'credential_retirement_unverified'):
                rollout._retire_logins(self.job, object(), {rollout.OPERATOR: self.marker})
        sessions.assert_called_once_with(write, runtime=False)
        write.execute.assert_called_once()
        statement = write.execute.call_args.args[0].as_string()
        self.assertIn(rollout.OPERATOR, statement)
        self.assertNotIn(rollout.MIGRATOR, statement)
        self.assertNotIn(self.marker['verifier_sha256'], statement)

    def test_marker_interruption_only_exposes_a_complete_witness(self):
        with patch.object(rollout.os, 'link', side_effect=OSError('interrupted publish')):
            with self.assertRaisesRegex(rollout.RolloutError, 'progress_invalid'):
                rollout._write_marker(self.scratch, self.job, rollout.OPERATOR, self.marker)
        self.assertIsNone(rollout._read_marker(self.scratch, self.job, rollout.OPERATOR))
        self.assertEqual(list(self.scratch.iterdir()), [])
        rollout._write_marker(self.scratch, self.job, rollout.OPERATOR, self.marker)
        os.link(self.scratch / 'credential-opening-operator.json', self.scratch / '.writing-interrupted')
        self.assertEqual(rollout._read_marker(self.scratch, self.job, rollout.OPERATOR)['verifier_sha256'],
                         self.marker['verifier_sha256'])

    def test_reconcile_binding_removes_provisional_set_edge_in_same_transaction(self):
        database = MagicMock()
        database.execute.return_value.fetchall.return_value = [(True,)]
        database.execute.return_value.fetchone.return_value = (rollout.ADMIN, rollout.MIGRATOR)
        release = object()
        oid = 19321
        with (patch.object(rollout, '_managed', return_value=nullcontext(database)) as transaction,
              patch.object(rollout, '_inspect', side_effect=[{'binding_state': 'enabled'}, {'binding_state': 'disabled'}]),
              patch.object(rollout, '_binding', return_value='enabled'),
              patch.object(rollout, '_change_binding') as binding):
            rollout._reconcile_binding(self.job, release, oid)
        transaction.assert_called_once_with(self.job, release, write=True)
        binding.assert_called_once_with(database, release, oid, enable=False)
        statements = [' '.join(call.args[0].split()) for call in database.execute.call_args_list]
        self.assertEqual(statements[1:], [
            'GRANT kdg_capture_migrator TO postgres WITH ADMIN FALSE, INHERIT FALSE, SET TRUE',
            'SET LOCAL ROLE kdg_capture_migrator', 'SELECT session_user, current_user', 'RESET ROLE',
            'REVOKE kdg_capture_migrator FROM postgres GRANTED BY postgres',
        ])

    def test_reconcile_never_replaces_an_existing_managed_grantor_edge(self):
        database = MagicMock()
        database.execute.return_value.fetchall.return_value = [(False,)]
        with (patch.object(rollout, '_managed', return_value=nullcontext(database)),
              patch.object(rollout, '_inspect', return_value={'binding_state': 'enabled'}),
              patch.object(rollout, '_binding', return_value='enabled'),
              patch.object(rollout, '_change_binding') as binding):
            with self.assertRaisesRegex(rollout.RolloutError, 'binding_retirement_unverified'):
                rollout._reconcile_binding(self.job, object(), 19321)
        binding.assert_not_called()
        database.execute.assert_called_once()
        self.assertIn('SELECT grantor', database.execute.call_args.args[0])

    def test_verify_performs_readback_without_apply_or_reconcile(self):
        release = MagicMock()
        report = {}
        state = {'state': 'published', 'binding_state': 'disabled'}
        with (patch.object(rollout, '_observe', return_value=state) as inspect,
              patch.object(rollout, '_apply') as apply,
              patch.object(rollout, '_reconcile') as reconcile):
            job = {**self.job, 'mode': 'verify'}
            rollout._execute(job, release, self.scratch, report)
        inspect.assert_called_once_with(job, release)
        release.control._check_runtime.assert_called_once_with(job, release.ca, committed=True)
        apply.assert_not_called()
        reconcile.assert_not_called()
        self.assertEqual(report, {**state, 'credentials_retired': True})

    def test_readback_requires_exact_attribution_definition_and_receipt(self):
        test_ids = tuple(f'00000000-0000-0000-0000-{index:012d}' for index in range(1, 7))
        org, questionnaire, version, actor, operation, event = test_ids
        definition = MagicMock()
        definition.model_dump.return_value = {'schema_version': 1, 'questions': [{'required': True}]}
        expected_digest = sha256(b'{"questions":[{"required":true}],"schema_version":1}').hexdigest()
        publish = SimpleNamespace(payload=SimpleNamespace(definition=definition), operation_id=operation,
                                  reason_code='initial_setup', evidence_ref='fixture')
        target = SimpleNamespace(target=(org, questionnaire, version), publication=publish, actor=(actor,),
                                 definition_sha256=expected_digest, input_sha256='b' * 64,
                                 setup=SimpleNamespace(COMMAND='questionnaire.bootstrap_initial'))
        local_time = datetime(2026, 11, 26, 12, 30, tzinfo=timezone(timedelta(hours=2)))
        question = [(questionnaire, org, actor, local_time)]
        published = [(version, org, questionnaire, 1, definition.model_dump.return_value,
                      target.definition_sha256, actor, local_time)]
        receipt = [(org, operation, questionnaire, version, event, rollout.OPERATOR, self.marker['role_oid'],
                    actor, 'sha256-jcs-v1', target.input_sha256, 'initial_setup', 'fixture', local_time)]
        database = MagicMock()
        database.execute.return_value.fetchall.side_effect = [question, published, receipt]
        result = rollout._published(database, target, self.marker['role_oid'])
        self.assertEqual(result['committed_at'], '2026-11-26T10:30:00.000000Z')
        self.assertEqual(result['result']['event_id'], event)
        self.assertNotIn(target.input_sha256, repr(result))
        database.execute.return_value.fetchall.side_effect = [[(questionnaire, org, org, local_time)], published, receipt]
        with self.assertRaisesRegex(rollout.RolloutError, 'publication_unverified'):
            rollout._published(database, target, self.marker['role_oid'])
        altered_version = [(*published[0][:4], {'schema_version': 1, 'questions': [{'required': 1}]}, *published[0][5:])]
        database.execute.return_value.fetchall.side_effect = [question, altered_version, receipt]
        with self.assertRaisesRegex(rollout.RolloutError, 'publication_unverified'):
            rollout._published(database, target, self.marker['role_oid'])


if __name__ == '__main__':
    unittest.main()
