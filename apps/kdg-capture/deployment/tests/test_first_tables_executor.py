from contextlib import contextmanager, nullcontext
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

DEPLOYMENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEPLOYMENT))
import first_tables_executor as worker


class Reply:
    def __init__(self, rows):
        self.rows = rows

    def one(self):
        return self.rows[0]

    def scalars(self):
        return [row[0] for row in self.rows]

    def mappings(self):
        return self

    def all(self):
        return self.rows


class Connection:
    def __init__(self, *, empty=True, final_tables=None, tls=True, revision=None):
        self.empty = empty
        self.tls = tls
        self.revision = worker.REVISIONS[-1] if revision is None else revision
        self.final_tables = worker.TABLES if final_tables is None else final_tables
        self.operations = []

    def execute(self, sql, parameters=None):
        statement = ' '.join(str(sql).split())
        if statement.startswith('SET LOCAL'):
            return Reply([])
        if statement.startswith('/* identity */'):
            return Reply([{'current': worker.MIGRATOR, 'session': worker.MIGRATOR, 'database_owner': 'postgres',
                           **dict.fromkeys(('superuser', 'bypassrls', 'createdb', 'createrole', 'replication'), False)}])
        if statement.startswith('/* schema */'):
            return Reply([{'owner': worker.MIGRATOR}])
        if 'pg_advisory_xact_lock' in statement:
            self.operations.append('lock')
            return Reply([])
        if 'current_database()' in statement:
            self.operations.append('transport')
            return Reply([('postgres', self.tls)])
        if statement.startswith('SELECT EXISTS'):
            self.operations.append('predecessor')
            if 'pg_catalog.pg_depend' not in statement:
                raise AssertionError('namespace dependencies are outside the predecessor witness')
            return Reply([(not self.empty,)])
        if statement.startswith('REVOKE ALL'):
            self.operations.append('ledger_privileges')
            return Reply([])
        if 'SELECT version_num' in statement:
            self.operations.append('ledger')
            return Reply([(self.revision,)])
        if 'SELECT c.relname' in statement:
            self.operations.append('tables')
            return Reply([(table,) for table in self.final_tables])
        raise AssertionError(statement)


class FirstTablesExecutor(unittest.TestCase):
    def setUp(self):
        self.stage = TemporaryDirectory()
        self.addCleanup(self.stage.cleanup)
        self.root = Path(self.stage.name)
        self.ca = self.root / 'ca.pem'
        self.ca.write_bytes(b'synthetic-fixture-ca')
        self.repo = DEPLOYMENT.parents[2]
        self.environment = sha256((DEPLOYMENT / 'first_tables_env.py').read_bytes()).hexdigest()
        self.packet = {
            'schema_version': 1,
            'application': 'kdg_capture',
            'target': {'project': worker.PROJECT, 'endpoint': worker.HOST, 'database': 'postgres',
                       'schema': 'kdg_capture', 'app_must_remain_disabled': True,
                       'provider_ca_sha256': sha256(self.ca.read_bytes()).hexdigest(),
                       'shared_heads': worker.SHARED_HEADS},
            'bound_sources': [{'path': path, 'sha256': sha256((self.repo / path).read_bytes()).hexdigest()}
                              for path in worker.SOURCES],
            'revisions': list(worker.REVISIONS),
            'initial_objects': {'business_tables': sorted(worker.TABLES - {'alembic_version'}),
                                'ledger': 'kdg_capture.alembic_version'},
            'observed_production_ledger': None,
        }

    def packet_inputs(self):
        packet = self.root / 'packet.json'
        packet.write_text(json.dumps(self.packet))
        return self.repo, packet, sha256(packet.read_bytes()).hexdigest()

    def test_check_binds_all_three_revisions_before_any_database_setup(self):
        with patch.object(worker, 'create_engine') as connect:
            report = worker.check(*self.packet_inputs())
        self.assertEqual(report['revisions'], list(worker.REVISIONS))
        self.assertEqual(report['revision_environment_sha256'], self.environment)
        self.assertFalse(report['migration_executed'])
        connect.assert_not_called()

    def test_digest_and_revision_changes_fail_before_connection(self):
        with patch.object(worker, 'create_engine') as connect:
            root, packet, _ = self.packet_inputs()
            with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_packet_invalid'):
                worker.check(root, packet, '0' * 64)
            self.packet['bound_sources'][-1]['sha256'] = '0' * 64
            with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_source_mismatch'):
                worker.check(*self.packet_inputs())
        connect.assert_not_called()

    def test_refuses_a_nonempty_predecessor_before_invoking_alembic(self):
        connection = Connection(empty=False)
        with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_predecessor_not_empty'):
            self.simulate(connection)
        self.assertEqual(connection.operations, ['begin', 'lock', 'transport', 'predecessor', 'rollback', 'disposed'])

    def test_checks_the_ledger_and_tables_before_the_owner_transaction_commits(self):
        connection = Connection()
        report = self.simulate(connection)
        self.assertEqual(connection.operations, ['begin', 'lock', 'transport', 'predecessor', 'upgrade', 'ledger_privileges',
                                                 'ledger', 'tables', 'commit', 'disposed'])
        self.assertEqual(report['revision'], worker.REVISIONS[-1])

    def test_wrong_table_inventory_rolls_back(self):
        connection = Connection(final_tables={'alembic_version'})
        with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_postcondition_invalid'):
            self.simulate(connection)
        self.assertEqual(connection.operations[-2:], ['rollback', 'disposed'])

    def test_unexpected_ledger_rolls_back(self):
        connection = Connection(revision=worker.REVISIONS[1])
        with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_postcondition_invalid'):
            self.simulate(connection)
        self.assertEqual(connection.operations[-2:], ['rollback', 'disposed'])

    def test_alembic_failure_is_redacted_and_never_reaches_postconditions(self):
        connection = Connection()
        with self.assertRaisesRegex(worker.ExecutorError, '^kdg_first_tables_failed_requires_reconciliation$'):
            self.simulate(connection, upgrade_error=ValueError('synthetic-secret'))
        self.assertEqual(connection.operations,
                         ['begin', 'lock', 'transport', 'predecessor', 'upgrade', 'rollback', 'disposed'])

    def test_wrong_tls_fails_before_alembic(self):
        connection = Connection(tls=False)
        with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_transport_invalid'):
            self.simulate(connection)
        self.assertEqual(connection.operations, ['begin', 'lock', 'transport', 'rollback', 'disposed'])

    def test_changed_trust_and_multicast_fail_before_engine_creation(self):
        with patch.object(worker, 'create_engine') as engine:
            with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_transport_invalid'):
                worker.upgrade_first_tables(*self.packet_inputs(), environment_sha256=self.environment,
                                           password='synthetic-secret', hostaddr='ff02::1', ca=self.ca)
            packet = self.packet_inputs()
            self.ca.write_bytes(b'other-ca')
            with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_transport_invalid'):
                worker.upgrade_first_tables(*packet, environment_sha256=self.environment, password='synthetic-secret',
                                           hostaddr='2001:4860:4860::8888', ca=self.ca)
        engine.assert_not_called()

    def test_environment_mismatch_fails_before_engine_creation(self):
        with patch.object(worker, 'create_engine') as engine:
            with self.assertRaisesRegex(worker.ExecutorError, 'kdg_first_tables_environment_invalid'):
                worker.upgrade_first_tables(*self.packet_inputs(), environment_sha256='0' * 64, password='synthetic-secret',
                                           hostaddr='2001:4860:4860::8888', ca=self.ca)
        engine.assert_not_called()

    def test_alembic_environment_uses_the_existing_transaction_and_refuses_other_commands(self):
        env = DEPLOYMENT / 'first_tables_env.py'
        connection = Mock()
        connection.in_transaction.return_value = True
        def upgrade():
            pass
        fake = Mock()
        fake.config = SimpleNamespace(attributes={'connection': connection})
        fake.is_offline_mode.return_value = False
        fake.begin_transaction.return_value = nullcontext()
        fake.get_context.return_value.opts = {'fn': upgrade, 'destination_rev': worker.REVISIONS[-1]}
        with patch('alembic.context', fake):
            run_path(str(env))
            fake.configure.assert_called_once_with(connection=connection, version_table_schema='kdg_capture',
                                                   version_table='alembic_version', transactional_ddl=True)
            fake.run_migrations.assert_called_once_with()
            fake.run_migrations.reset_mock()
            fake.get_context.return_value.opts['destination_rev'] = worker.REVISIONS[0]
            with self.assertRaisesRegex(RuntimeError, 'kdg_first_tables_upgrade_only'):
                run_path(str(env))
            fake.run_migrations.assert_not_called()
            connection.in_transaction.return_value = False
            with self.assertRaisesRegex(RuntimeError, 'kdg_first_tables_owned_transaction_required'):
                run_path(str(env))

    def simulate(self, connection, *, upgrade_error=None):
        @contextmanager
        def transaction():
            connection.operations.append('begin')
            try:
                yield connection
            except Exception:
                connection.operations.append('rollback')
                raise
            else:
                connection.operations.append('commit')

        def upgrade(config, destination):
            self.assertIs(config.attributes['connection'], connection)
            self.assertEqual(destination, worker.REVISIONS[-1])
            connection.operations.append('upgrade')
            if upgrade_error is not None:
                raise upgrade_error

        with patch.object(worker, 'create_engine') as engine, patch.object(worker.command, 'upgrade', upgrade):
            resource = engine.return_value
            resource.begin.side_effect = transaction
            resource.dispose.side_effect = lambda: connection.operations.append('disposed')

            def inspect_engine(database, *, connect_args, **kwargs):
                trust = Path(connect_args['sslrootcert'])
                self.assertNotEqual(trust, self.ca)
                self.assertEqual(trust.read_bytes(), self.ca.read_bytes())
                return resource

            engine.side_effect = inspect_engine
            try:
                return worker.upgrade_first_tables(*self.packet_inputs(), environment_sha256=self.environment, password='synthetic-secret',
                                                   hostaddr='2001:4860:4860::8888', ca=self.ca)
            finally:
                database, = engine.call_args.args
                options = engine.call_args.kwargs['connect_args']
                self.assertEqual((database.username, database.host, database.database),
                                 ('kdg_capture_migrator', worker.HOST, 'postgres'))
                self.assertEqual(options['sslmode'], 'verify-full')
                self.assertFalse(Path(options['sslrootcert']).exists())
                self.assertEqual(options['gssencmode'], 'disable')
                self.assertEqual(options['passfile'], '/dev/null')


if __name__ == '__main__':
    unittest.main()
