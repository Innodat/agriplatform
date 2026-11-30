from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch


DEPLOYMENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEPLOYMENT))
import first_tables_control as control


class FirstTablesControl(unittest.TestCase):
    def setUp(self):
        area = TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.packet = self.root / 'packet.json'
        self.ca = self.root / 'ca.pem'
        self.ca.write_bytes(b'fixture CA')
        self.packet.write_text(json.dumps({'target': {'provider_ca_sha256': sha256(self.ca.read_bytes()).hexdigest()}}))
        self.digest = sha256(self.packet.read_bytes()).hexdigest()
        self.progress = self.root / 'progress'
        self.progress.mkdir()
        self.job = {'mode': 'apply', 'operation_id': 'a' * 32, 'hostaddr': '192.0.0.10',
                    'packet_sha256': self.digest, 'environment_sha256': control.APPROVED_ENVIRONMENT_SHA256,
                    'admin_dsn': f'postgresql://postgres:admin-secret@{control.worker.HOST}:5432/postgres',
                    'runtime_dsn': f'postgresql+psycopg://{control.RUNTIME}:runtime-secret@{control.worker.HOST}:5432/postgres'}
        self.expected_verifier = 'c' * 64
        self.marker = self.progress / 'credential-opening.json'
        self.guard_patch = patch.object(control, 'APPROVED_PACKET_SHA256', self.digest)
        self.guard_patch.start()
        self.addCleanup(self.guard_patch.stop)
        self.check_patch = patch.object(control.worker, 'check', return_value={
            'revision_environment_sha256': control.APPROVED_ENVIRONMENT_SHA256})
        self.check_patch.start()
        self.addCleanup(self.check_patch.stop)

    def run_job(self, **changes):
        return control.run({**self.job, **changes}, self.root, self.packet, self.ca, self.progress)

    def write_marker(self, **job_changes):
        job = control._validate_job({**self.job, **job_changes})
        control._write_marker(self.progress, job, self.expected_verifier)

    def test_wrong_digest_ca_uri_and_role_refuse_before_connection(self):
        with patch.object(control.psycopg, 'connect') as connect:
            for changes in ({'packet_sha256': '1' * 64}, {'environment_sha256': 'b' * 64},
                            {'operation_id': '../credential'},
                            {'hostaddr': '127.0.0.1'}, {'admin_dsn': self.job['runtime_dsn']},
                            {'runtime_dsn': self.job['runtime_dsn'] + '?user=postgres'},
                            {'runtime_dsn': self.job['runtime_dsn'] + '?sslmode=disable'}):
                with self.subTest(changes=tuple(changes)):
                    self.assertEqual(self.run_job(**changes)['status'], 'kdg_first_tables_failed')
            self.ca.write_bytes(b'wrong CA')
            self.assertEqual(self.run_job()['status'], 'kdg_first_tables_failed')
        connect.assert_not_called()
        self.assertFalse(self.marker.exists())

    def test_managed_uri_is_used_only_as_a_credential_source(self):
        self.job['admin_dsn'] += '?sslmode=require&connect_timeout=5'
        job = control._validate_job(self.job)
        with patch.object(control.psycopg, 'connect') as connect:
            control._connection(job, self.ca, control.ADMIN)
        kwargs = connect.call_args.kwargs
        self.assertEqual(kwargs['password'], 'admin-secret')
        self.assertEqual(kwargs['sslmode'], 'verify-full')
        self.assertEqual(kwargs['sslrootcert'], str(self.ca))
        self.assertEqual(kwargs['host'], control.worker.HOST)

    def test_marker_is_private_create_only_and_bound_to_exact_operation(self):
        self.write_marker()
        before = self.marker.read_bytes()
        self.assertEqual(self.marker.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(b'secret', before)
        with self.assertRaises(control.ControlError):
            self.write_marker(operation_id='d' * 32)
        self.assertEqual(self.marker.read_bytes(), before)
        with patch.object(control.psycopg, 'connect') as connect:
            report = self.run_job(mode='reconcile', operation_id='d' * 32)
        self.assertEqual(report['code'], 'kdg_first_tables_progress_invalid')
        connect.assert_not_called()

    def test_worker_error_retires_only_opened_authority_and_is_redacted(self):
        def opened(job, ca, progress, report):
            control._write_marker(progress, job, self.expected_verifier)
            report['credential_opening_witness'] = True
            return 'synthetic-migrator-secret'

        with (patch.object(control, '_open_login', side_effect=opened),
              patch.object(control, '_retire_login') as retire,
              patch.object(control.worker, 'upgrade_first_tables', side_effect=RuntimeError('private SQL and password'))):
            report = self.run_job()
        self.assertEqual(report['code'], 'kdg_first_tables_migration_failed')
        self.assertEqual(report['status'], 'kdg_first_tables_failed_requires_reconciliation')
        self.assertTrue(report['credential_opening_witness'])
        self.assertTrue(report['credential_retired'])
        self.assertEqual(report['state'], 'unknown')
        self.assertNotIn('password', json.dumps(report))
        self.assertEqual(retire.call_args.args[2], self.expected_verifier)

    def test_cleanup_requires_newly_created_marker(self):
        self.write_marker()
        with (patch.object(control, '_open_login', side_effect=control.ControlError('kdg_first_tables_progress_invalid')),
              patch.object(control, '_retire_login') as retire):
            report = self.run_job()
        self.assertEqual(report['status'], 'kdg_first_tables_failed')
        self.assertFalse(report['credential_opening_witness'])
        retire.assert_not_called()

    def test_cleanup_failure_keeps_progress_and_blocks_success(self):
        self.write_marker()

        def uncertain_commit(job, ca, progress, report):
            report['credential_opening_witness'] = True
            raise RuntimeError('private lost-commit diagnostic')

        with (patch.object(control, '_open_login', side_effect=uncertain_commit),
              patch.object(control, '_retire_login', side_effect=RuntimeError('private cleanup diagnostic')),
              patch.object(control.worker, 'upgrade_first_tables') as upgrade):
            report = self.run_job()
        upgrade.assert_not_called()
        self.assertEqual(report['code'], 'kdg_first_tables_credential_retirement_unverified')
        self.assertFalse(report['credential_retired'])
        self.assertTrue(report['credential_opening_witness'])
        self.assertTrue(self.marker.exists())
        self.assertNotIn('private', json.dumps(report))

    def test_reconcile_refuses_to_retire_an_unmatched_verifier(self):
        self.write_marker()
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.execute.return_value.fetchone.return_value = (True, 'd' * 64, False)
        with (patch.object(control, '_connection', return_value=connection),
              patch.object(control, '_check_session')):
            report = self.run_job(mode='reconcile')
        self.assertEqual(report['code'], 'kdg_first_tables_credential_retirement_unverified')
        self.assertTrue(report['credential_opening_witness'])
        self.assertFalse(report['credential_retired'])
        self.assertFalse(any('ALTER ROLE' in str(call) for call in connection.execute.mock_calls))

    def test_reconcile_can_witness_empty_but_verify_requires_committed(self):
        self.write_marker()
        with (patch.object(control, '_retire_login'),
              patch.object(control, '_observe', return_value='empty')):
            report = self.run_job(mode='reconcile')
            self.assertEqual(report['status'], 'kdg_first_tables_reconciled')
            self.assertEqual(report['state'], 'empty')
            report = self.run_job(mode='verify')
        self.assertEqual(report['status'], 'kdg_first_tables_failed')
        self.assertEqual(report['code'], 'kdg_first_tables_committed_state_required')

    def test_nonempty_predecessor_refuses_without_a_marker_or_alter_role(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.execute.return_value.fetchone.return_value = (True,)
        with (patch.object(control, '_connection', return_value=connection),
              patch.object(control, '_check_runtime'), patch.object(control, '_check_session'),
              patch.object(control, '_check_shared_state'), patch.object(control, '_check_roles'),
              patch.object(control.worker, 'upgrade_first_tables') as upgrade):
            report = self.run_job()
        self.assertEqual(report['code'], 'kdg_first_tables_predecessor_not_empty')
        self.assertFalse(self.marker.exists())
        self.assertFalse(any('ALTER ROLE' in str(call) for call in connection.execute.mock_calls))
        upgrade.assert_not_called()

    def test_verify_needs_exact_ledger_and_forced_rls_and_never_retires(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        tables = [(name, control.worker.MIGRATOR, 'r', name != 'alembic_version', name != 'alembic_version')
                  for name in control.worker.TABLES]
        ledger = [('unknown',)]

        def execute(statement, *args):
            reply = MagicMock()
            if statement == control.worker.EMPTY_SCHEMA.text:
                reply.fetchone.return_value = (True,)
            elif 'c.relforcerowsecurity' in statement:
                reply.fetchall.return_value = tables
            elif 'SELECT version_num FROM kdg_capture.alembic_version' in statement:
                reply.fetchall.return_value = ledger
            return reply

        connection.execute.side_effect = execute
        with (patch.object(control, '_connection', return_value=connection),
              patch.object(control, '_check_runtime'), patch.object(control, '_check_session'),
              patch.object(control, '_check_shared_state'), patch.object(control, '_check_roles'),
              patch.object(control, '_credential_state', return_value=(False, None, True)),
              patch.object(control, '_check_schema_contract') as contract,
              patch.object(control, '_retire_login') as retire):
            self.assertEqual(self.run_job(mode='verify')['code'], 'kdg_first_tables_ledger_state_unknown')
            contract.assert_not_called()
            ledger[:] = [(control.worker.REVISIONS[-1],)]
            report = self.run_job(mode='verify')
            self.assertEqual(report['status'], 'kdg_first_tables_verified')
            self.assertEqual(report['revision'], ledger[0][0])
            contract.assert_called_once_with(connection)
            tables.remove(('capture', control.worker.MIGRATOR, 'r', True, True))
            tables.append(('capture', control.worker.MIGRATOR, 'r', True, False))
            self.assertEqual(self.run_job(mode='verify')['code'], 'kdg_first_tables_catalog_state_unknown')
        self.assertFalse(self.marker.exists())
        retire.assert_not_called()

    def test_cli_returns_one_redacted_json_line_and_failed_status(self):
        completed = subprocess.run([sys.executable, '-I', '-B', str(DEPLOYMENT / 'first_tables_control.py'),
                                    *map(str, (self.root, self.packet, self.ca, self.progress))],
                                   input=b'invalid private DSN', capture_output=True, check=False)
        self.assertEqual(completed.returncode, 1)
        self.assertEqual(completed.stderr, b'')
        self.assertEqual(len(completed.stdout.splitlines()), 1)
        self.assertEqual(json.loads(completed.stdout)['code'], 'kdg_first_tables_job_invalid')


if __name__ == '__main__':
    unittest.main()
