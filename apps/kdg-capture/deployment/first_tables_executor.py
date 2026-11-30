"""First-table migration worker. The CLI verifies inputs offline only."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from ipaddress import ip_address
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import URL, create_engine, pool, text

DEPLOYMENT = Path(__file__).resolve().parent
ROOT = DEPLOYMENT.parents[2]


PROJECT = 'gjbsnxmbhxsvcblzgfts'
HOST = f'db.{PROJECT}.supabase.co'
SCHEMA = 'kdg_capture'
MIGRATOR = 'kdg_capture_migrator'
SHARED_HEADS = {'identity': 'identity_0031_e1_hosted', 'access': 'access_0020_hosted'}
REVISIONS = ('0001_kdg_foundation', '0002_kdg_capture_storage', '0003_kdg_provision_eligibility')
TABLES = frozenset({'questionnaire', 'questionnaire_version', 'child', 'child_assignment', 'child_eligibility',
                    'capture', 'operation_outcome', 'capture_revision', 'alembic_version'})
REVISION_FILES = (
    'apps/kdg-capture/migrations/versions/0001_foundation.py',
    'apps/kdg-capture/migrations/candidates/0002_capture_storage.py',
    'apps/kdg-capture/migrations/candidates/0003_provision_eligibility.py',
)
HELPER = 'apps/kdg-capture/database-tools/owned_migration.py'
SOURCES = ('apps/kdg-capture/alembic.ini', 'apps/kdg-capture/migrations/policy.py', 'apps/kdg-capture/migrations/env.py',
           HELPER, *REVISION_FILES)

EMPTY_SCHEMA = text("""
    SELECT EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'kdg_capture'
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
        WHERE n.nspname = 'kdg_capture'
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_depend d JOIN pg_catalog.pg_namespace n ON n.oid = d.refobjid
        WHERE n.nspname = 'kdg_capture' AND d.refclassid = 'pg_catalog.pg_namespace'::regclass
    )
""")
OWNED_TABLES = text("""
    SELECT c.relname FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'kdg_capture' AND c.relkind IN ('r', 'p')
""")


class ExecutorError(ValueError):
    """Fixed, redacted worker errors."""


def require(condition, error):
    if not condition:
        raise ExecutorError(error)


def _release_packet(packet, expected_digest):
    try:
        data = packet.read_bytes()
        require(sha256(data).hexdigest() == expected_digest, 'kdg_first_tables_packet_invalid')
        plan = json.loads(data)
        target = plan['target']
        tables = plan['initial_objects']
        bindings = {entry['path']: entry['sha256'] for entry in plan['bound_sources']}
        require(plan['schema_version'] == 1 and plan['application'] == SCHEMA
                and target == {'project': PROJECT, 'endpoint': HOST, 'database': 'postgres', 'schema': SCHEMA,
                               'app_must_remain_disabled': True, 'shared_heads': SHARED_HEADS,
                               'provider_ca_sha256': target['provider_ca_sha256']}
                and re.fullmatch('[a-f0-9]{64}', target['provider_ca_sha256'])
                and plan['revisions'] == list(REVISIONS) and plan['observed_production_ledger'] is None
                and len(bindings) == len(plan['bound_sources']) == len(SOURCES) and set(bindings) == set(SOURCES)
                and tables['ledger'] == 'kdg_capture.alembic_version'
                and set(tables['business_tables']) == TABLES - {'alembic_version'}, 'kdg_first_tables_packet_invalid')
        return target, bindings
    except (OSError, ValueError, KeyError, TypeError):
        raise ExecutorError('kdg_first_tables_packet_invalid') from None


@contextmanager
def _migration_config(root, bindings, env):
    with TemporaryDirectory(prefix='kdg-first-tables-') as scratch:
        directory = Path(scratch)
        (directory / 'versions').mkdir()
        try:
            for name in SOURCES:
                path = root / name
                require(not path.is_symlink() and path.resolve().is_relative_to(root.resolve()),
                        'kdg_first_tables_source_mismatch')
                data = path.read_bytes()
                require(sha256(data).hexdigest() == bindings[name], 'kdg_first_tables_source_mismatch')
                if name in REVISION_FILES:
                    (directory / 'versions' / path.name).write_bytes(data)
                elif name == HELPER:
                    (directory / path.name).write_bytes(data)
            (directory / 'env.py').write_bytes(env)
            config = Config()
            config.set_main_option('script_location', str(directory))
            revisions = ScriptDirectory.from_config(config)
            require(revisions.get_heads() == [REVISIONS[-1]]
                    and tuple(item.revision for item in reversed(list(revisions.walk_revisions()))) == REVISIONS,
                    'kdg_first_tables_revision_graph_invalid')
        except ExecutorError:
            raise
        except Exception:
            raise ExecutorError('kdg_first_tables_source_mismatch') from None
        yield config


@contextmanager
def _owned_helper(directory):
    name = '_kdg_bound_migration_' + uuid4().hex
    spec = spec_from_file_location(name, directory / 'owned_migration.py')
    module = module_from_spec(spec)
    sys.modules[name] = module
    try:
        try:
            spec.loader.exec_module(module)
        except Exception:
            raise ExecutorError('kdg_first_tables_source_mismatch') from None
        yield module
    finally:
        sys.modules.pop(name, None)


def _alembic_environment():
    try:
        return (DEPLOYMENT / 'first_tables_env.py').read_bytes()
    except OSError:
        raise ExecutorError('kdg_first_tables_environment_invalid') from None


def check(root, packet, expected_digest):
    """Verify the reviewed source packet without constructing a database engine."""
    _, bindings = _release_packet(packet, expected_digest)
    env = _alembic_environment()
    with _migration_config(root, bindings, env):
        return {'status': 'kdg_first_tables_sources_verified', 'packet_sha256': expected_digest,
                'revision_environment_sha256': sha256(env).hexdigest(), 'revisions': list(REVISIONS),
                'migration_executed': False}


def _transport(target, password, hostaddr, ca, directory):
    try:
        address = ip_address(hostaddr)
        require(address.is_global and not address.is_multicast and '%' not in hostaddr
                and type(password) is str and 0 < len(password) <= 256 and '\x00' not in password
                and ca.is_absolute() and not ca.is_symlink(),
                'kdg_first_tables_transport_invalid')
        ca_bytes = ca.read_bytes()
        require(sha256(ca_bytes).hexdigest() == target['provider_ca_sha256'], 'kdg_first_tables_transport_invalid')
        trust = directory / 'provider-ca.pem'
        trust.write_bytes(ca_bytes)
        return URL.create('postgresql+psycopg', username=MIGRATOR, password=password, host=HOST,
                          port=5432, database='postgres'), {
            'hostaddr': str(address), 'sslmode': 'verify-full', 'sslrootcert': str(trust), 'gssencmode': 'disable',
            'passfile': '/dev/null', 'connect_timeout': 5, 'options': '-c search_path=pg_catalog',
        }
    except (OSError, ValueError, TypeError):
        raise ExecutorError('kdg_first_tables_transport_invalid') from None


def _upgrade_in_transaction(engine, config, owner):
    refusal = None
    policy = owner.MigrationPolicy(SCHEMA, MIGRATOR, 'kdg_capture_runtime', 'kdg_capture_operator')
    try:
        with owner.migration_transaction(engine, policy) as connection:
            try:
                database, ssl = connection.execute(text("""
                    SELECT current_database(), (SELECT ssl FROM pg_catalog.pg_stat_ssl WHERE pid = pg_catalog.pg_backend_pid())
                """)).one()
                require(database == 'postgres' and ssl is True, 'kdg_first_tables_transport_invalid')
                exists, = connection.execute(EMPTY_SCHEMA).one()
                require(exists is False, 'kdg_first_tables_predecessor_not_empty')
                config.attributes['connection'] = connection
                command.upgrade(config, REVISIONS[-1])
                connection.execute(text('REVOKE ALL ON kdg_capture.alembic_version FROM PUBLIC,kdg_capture_runtime,kdg_capture_operator'))
                revision = list(connection.execute(text('SELECT version_num FROM kdg_capture.alembic_version')).scalars())
                tables = set(connection.execute(OWNED_TABLES).scalars())
                require(revision == [REVISIONS[-1]] and tables == TABLES, 'kdg_first_tables_postcondition_invalid')
            except ExecutorError as error:
                refusal = error
                raise
    except owner.MigrationError:
        if refusal is not None:
            raise refusal from None
        raise ExecutorError('kdg_first_tables_failed_requires_reconciliation') from None


def upgrade_first_tables(root, packet, expected_digest, *, environment_sha256, password, hostaddr, ca):
    """Worker entry for an authorized host coordinator with a direct owner login.

    The coordinator owns the host lock, current shared-owner checks, approval,
    address selection, credential lifecycle, evidence and fresh readback.
    """
    target, bindings = _release_packet(packet, expected_digest)
    env = _alembic_environment()
    require(sha256(env).hexdigest() == environment_sha256, 'kdg_first_tables_environment_invalid')
    with _migration_config(root, bindings, env) as config, _owned_helper(Path(config.get_main_option('script_location'))) as owner:
        directory = Path(config.get_main_option('script_location'))
        url, options = _transport(target, password, hostaddr, ca, directory)
        try:
            engine = create_engine(url, poolclass=pool.NullPool, hide_parameters=True, connect_args=options)
        except Exception:
            raise ExecutorError('kdg_first_tables_transport_invalid') from None
        try:
            _upgrade_in_transaction(engine, config, owner)
        finally:
            try:
                engine.dispose()
            except Exception:
                raise ExecutorError('kdg_first_tables_dispose_failed_requires_reconciliation') from None
    return {'status': 'kdg_first_tables_committed', 'revision': REVISIONS[-1], 'packet_sha256': expected_digest}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packet', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(check(ROOT, args.packet, args.sha256), sort_keys=True))
    except ExecutorError as error:
        raise SystemExit(str(error)) from None
