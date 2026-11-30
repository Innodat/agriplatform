"""Publish the authorized initial KDG questionnaire under the host release lock."""
import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from importlib import import_module
from ipaddress import ip_address
import json
import os
from pathlib import Path
import re
from secrets import token_urlsafe
import stat
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from uuid import UUID

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
import psycopg
from psycopg import sql
from sqlalchemy import URL, create_engine, pool, text


APP = 'apps/kdg-capture'
DEPLOYMENT = f'{APP}/deployment'
SCHEMA = 'kdg_capture'
ADMIN = 'postgres'
MIGRATOR = 'kdg_capture_migrator'
OPERATOR = 'kdg_capture_operator'
RUNTIME = 'kdg_capture_runtime'
COMMAND_OWNER = 'kdg_capture_questionnaire_owner'
TEMPORARY_ROLES = (OPERATOR, MIGRATOR)
APPROVED_OPERATION = 'b0603105dbb7416988abc75ef9d21046'
APPROVED_PACKET_SHA256 = 'd0b9608550bf0a0218efaf9b6458fd166e0758a3c0e3b7ec80d18a2fa0f0e24b'
APPROVED_CA_SHA256 = '700723581420dd1ac98fd7e9ac529f0ef210eadcaf87fc868a3ad7d114c2f3b7'
STAGED = '.local/kdg-production-rehearsal/initial-questionnaire-candidate.json'
SUCCESSOR = f'{APP}/migrations/candidates/initial_questionnaire/0004_questionnaire_setup.py'
REVISION = '0004_kdg_questionnaire_setup'
PREDECESSOR = '0003_kdg_provision_eligibility'
SOURCE_DIGESTS = {
    f'{APP}/alembic.ini': '976856548f5b38fbf9dcd1a53a81829059b04f4ea069f3a38e1258bb8f5c0b51',
    f'{APP}/migrations/policy.py': '4e2e24b630e73eea255f2ede8e4f40423e037b3724aa8035f5b9759c70d7d838',
    f'{APP}/migrations/env.py': '3f5daa4ccee098e8a5795514800051e11de46114b04dbe815d7f9acb152bbda6',
    f'{APP}/database-tools/owned_migration.py': 'c248afb92411a2dacd93ab0a6c636067a9bf7e157bbc07640d7fa17467f3916c',
    f'{APP}/migrations/versions/0001_foundation.py': '1fc0de88b1a4c363bc73c59079a8c29258a1698d7b13c001da5e45d82d5c6745',
    f'{APP}/migrations/candidates/0002_capture_storage.py': '94c8839b22255dd7d6d2ec3aa13a5a793f14f5937cf54b4bfac6ed058b0d06e8',
    f'{APP}/migrations/candidates/0003_provision_eligibility.py': '10e57d8a64c58089bcb6f8ee4b8691d865f9dae2746c7cff078615433aca4669',
    f'{DEPLOYMENT}/first_tables_control.py': '74073eecf8dca4385611b50089cf59d106b8974bf077a41466bb368b9f67692e',
    f'{DEPLOYMENT}/first_tables_executor.py': '3db0d15859250c8e9fdb6736a7375be27193805b66422082daa5297fd3241fc6',
    f'{DEPLOYMENT}/first_tables_env.py': 'b0ca0cb727ccd30258d06c15f09affc593753a05734f248ecb09954345c453df',
    f'{DEPLOYMENT}/questionnaire_setup.py': '7a6afd09c802abe5c970b1a8322509ac084eb9ac894afa97e456309e49bcba17',
    f'{APP}/api/context.py': '1c58d6432fa321252d5e4fd88d1e1b589bb989cf4243a2fb4a7104a7c9151a06',
    f'{APP}/api/capture_commands.py': '378197903cd973f7807ecad879fc737077071e644be8f44716ea2e3f23727a07',
    f'{APP}/api/questionnaire.py': '7aac78d320f1181fc074c4b6950f5e142ce284c148407c28cce825a2ef63e90a',
    f'{APP}/api/runtime_database.py': '02ed81241abaee082b6bd5be8389ad5dac7a6ba619cf5a9ad756d860a3e03954',
    SUCCESSOR: '88a3620c9a1e574c510aca9c35ccaccf282ecb17e364bb27979ed26ffcf91da8',
    STAGED: '730c4acd0794996a2e7426080822bde09fe06c2e65ffa69bdd8417fae41b0b52',
}
SOURCE_PATHS = tuple(SOURCE_DIGESTS)
NEW_TABLES = {'questionnaire_operator_binding', 'questionnaire_setup_receipt'}
WRAPPER = 'kdg_capture.bootstrap_initial_questionnaire(text)'
JOB_FIELDS = {'mode', 'operation_id', 'packet_sha256', 'hostaddr', 'admin_dsn', 'runtime_dsn', 'bound_sources'}
MODES = {'apply', 'verify', 'reconcile'}
MAX_INPUT = 16384
LOCAL_MODULES = ('first_tables_executor', 'first_tables_control', 'context', 'questionnaire',
                 'capture_commands', 'runtime_database', 'questionnaire_setup')
ALEMBIC_ENV = """
from alembic import context

connection = context.config.attributes.get('connection')
if context.is_offline_mode() or connection is None or not connection.in_transaction():
    raise RuntimeError('kdg_questionnaire_owned_transaction_required')

context.configure(connection=connection, version_table_schema='kdg_capture',
                  version_table='alembic_version', transactional_ddl=True)
options = context.get_context().opts
if (getattr(options.get('fn'), '__name__', None) != 'upgrade'
        or options.get('destination_rev') != '0004_kdg_questionnaire_setup'):
    raise RuntimeError('kdg_questionnaire_upgrade_only')
with context.begin_transaction():
    context.run_migrations()
"""


class RolloutError(ValueError):
    """A fixed safe identifier for host evidence."""


def require(condition, code):
    if not condition:
        raise RolloutError('kdg_questionnaire_' + code)


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate_json_key')
    return result


def _canonical(document):
    return json.dumps(document, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def _bounded_file(path, maximum):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), 'artifacts_invalid')
        data = stream.read(maximum + 1)
    require(0 < len(data) <= maximum, 'artifacts_invalid')
    return data


def _validate_job(job):
    require(type(job) is dict and job.keys() == JOB_FIELDS
            and all(type(job[key]) is str for key in JOB_FIELDS - {'bound_sources'})
            and job['mode'] in MODES, 'job_invalid')
    require(job['operation_id'] == APPROVED_OPERATION and job['packet_sha256'] == APPROVED_PACKET_SHA256,
            'packet_invalid')
    require(type(job['bound_sources']) is dict and job['bound_sources'] == SOURCE_DIGESTS, 'source_mismatch')
    try:
        address = ip_address(job['hostaddr'])
    except ValueError:
        raise RolloutError('kdg_questionnaire_transport_invalid') from None
    require(address.is_global and not address.is_multicast and not address.is_reserved and '%' not in job['hostaddr'],
            'transport_invalid')
    return {**job, 'hostaddr': str(address)}


@contextmanager
def _bound_modules(directory):
    # These scripts use local bare imports. Load only the checked scratch copies
    # even when a qualified test runner has already imported similarly named modules.
    previous_path = sys.path[:]
    previous_modules = {name: sys.modules.pop(name) for name in LOCAL_MODULES if name in sys.modules}
    sys.path[:0] = [str(directory / DEPLOYMENT), str(directory / APP / 'api')]
    try:
        yield import_module('first_tables_control'), import_module('questionnaire_setup')
    finally:
        sys.path[:] = previous_path
        for name in LOCAL_MODULES:
            sys.modules.pop(name, None)
        sys.modules.update(previous_modules)


@dataclass(frozen=True)
class Release:
    control: object
    setup: object
    config: Config
    ca: Path
    directory: Path
    actor: tuple
    publication: object
    definition_sha256: str
    input_sha256: str

    @property
    def target(self):
        return (self.publication.scope.org_id, self.publication.payload.questionnaire_id,
                self.publication.payload.version_id)


@contextmanager
def _release_inputs(job, root, packet, ca, directory):
    try:
        packet_bytes = _bounded_file(packet, 8192)
        require(sha256(packet_bytes).hexdigest() == job['packet_sha256'], 'packet_invalid')
        intent = json.loads(packet_bytes, object_pairs_hook=_unique_object)
        require(intent['operation_id'] == job['operation_id'] and intent['expected_revision'] == PREDECESSOR
                and intent['requested_revision'] == REVISION, 'packet_invalid')
        require(ca.is_absolute(), 'transport_invalid')
        ca_bytes = _bounded_file(ca, 65536)
        require(sha256(ca_bytes).hexdigest() == APPROVED_CA_SHA256, 'transport_invalid')
        trust = directory / 'provider-ca.pem'
        trust.write_bytes(ca_bytes)
        root = root.resolve(strict=True)
        for name, digest in SOURCE_DIGESTS.items():
            source = root / name
            require(source.resolve(strict=True) == source, 'source_mismatch')
            data = _bounded_file(source, 131072)
            require(sha256(data).hexdigest() == digest, 'source_mismatch')
            destination = directory / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
    except RolloutError:
        raise
    except (OSError, ValueError, KeyError, TypeError):
        raise RolloutError('kdg_questionnaire_artifacts_invalid') from None
    with _bound_modules(directory) as (control, setup):
        try:
            publication = setup.parse_command(_canonical(intent['publication']).encode())
            staged = json.loads((directory / STAGED).read_bytes(), object_pairs_hook=_unique_object)
            definition = publication.payload.definition.model_dump(mode='json')
            require(intent['staged_definition_sha256'] == SOURCE_DIGESTS[STAGED] and staged == {
                'status': 'staged_definition_only', 'org_id': publication.scope.org_id,
                'questionnaire_id': publication.payload.questionnaire_id,
                'questionnaire_version_id': publication.payload.version_id, 'definition': definition,
            }, 'staged_definition_mismatch')
            payload = intent['identity']['payload']
            actor = (str(UUID(payload['actor_id'])), payload['kind'], payload['actor_key'], payload['display_name'])
            require(actor[1] == 'service' and intent['project'] == control.worker.PROJECT
                    and intent['provider_ca_sha256'] == setup.RELEASE_CA_SHA256, 'packet_invalid')
            config = _migration_config(directory, control.worker)
        except RolloutError:
            raise
        except Exception:
            raise RolloutError('kdg_questionnaire_artifacts_invalid') from None
        yield Release(control, setup, config, trust, directory, actor, publication,
                      sha256(_canonical(definition).encode()).hexdigest(),
                      sha256(setup.canonical_command(publication).encode()).hexdigest())


def _migration_config(directory, prior):
    migration = directory / 'questionnaire-migration'
    versions = migration / 'versions'
    versions.mkdir(parents=True)
    for name in (*prior.REVISION_FILES, SUCCESSOR):
        source = directory / name
        (versions / source.name).write_bytes(source.read_bytes())
    (migration / 'owned_migration.py').write_bytes((directory / prior.HELPER).read_bytes())
    (migration / 'env.py').write_text(ALEMBIC_ENV, encoding='ascii')
    config = Config()
    config.set_main_option('script_location', str(migration))
    graph = ScriptDirectory.from_config(config)
    require(graph.get_heads() == [REVISION]
            and tuple(item.revision for item in reversed(list(graph.walk_revisions()))) == (*prior.REVISIONS, REVISION),
            'revision_graph_invalid')
    return config


def _credentials(job, control):
    try:
        return {**job, 'admin_dsn': control._dsn_password(job['admin_dsn'], ADMIN),
                'runtime_dsn': control._dsn_password(job['runtime_dsn'], RUNTIME)}
    except control.ControlError:
        raise RolloutError('kdg_questionnaire_database_target_invalid') from None


def _connection(job, release, role, password=None):
    if role in {ADMIN, RUNTIME}:
        return release.control._connection(job, release.ca, role)
    return psycopg.connect(host=release.control.worker.HOST, hostaddr=job['hostaddr'], port=5432,
                           dbname='postgres', user=role, password=password, sslmode='verify-full',
                           sslrootcert=str(release.ca), gssencmode='disable', passfile='/dev/null',
                           connect_timeout=5, application_name='kdg-questionnaire-rollout',
                           options='-c default_transaction_read_only=on -c search_path=pg_catalog '
                                   '-c statement_timeout=4500 -c lock_timeout=1800 '
                                   '-c idle_in_transaction_session_timeout=7000 -c transaction_timeout=15000')


@contextmanager
def _managed(job, release, *, write=False):
    with _connection(job, release, ADMIN) as database:
        database.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ' + ('WRITE' if write else 'ONLY'))
        release.control._check_session(database, ADMIN, read_only=not write)
        require(database.execute("""
            SELECT rolcreaterole AND rolbypassrls AND NOT rolsuper
               AND pg_has_role(oid, 'pg_read_all_data', 'USAGE')
            FROM pg_catalog.pg_roles WHERE rolname = current_user
        """).fetchone() == (True,), 'managed_authority_changed')
        yield database


def _prerequisites(database, release):
    release.control._check_shared_state(database)
    require(database.execute("""
        SELECT id::text, kind, actor_key, display_name FROM identity.actor
        WHERE id = %s OR actor_key = %s
    """, (release.actor[0], release.actor[2])).fetchall() == [release.actor], 'actor_unverified')
    require(database.execute("""
        SELECT nspowner::regrole::text FROM pg_catalog.pg_namespace WHERE nspname = 'kdg_capture'
    """).fetchone() == (MIGRATOR,), 'schema_owner_changed')


def _no_sessions(database, *, runtime=True):
    roles = [MIGRATOR, OPERATOR, COMMAND_OWNER]
    if runtime:
        roles.append(RUNTIME)
    require(database.execute("""
        SELECT NOT EXISTS (SELECT FROM pg_catalog.pg_stat_activity WHERE usename = ANY(%s))
    """, (roles,)).fetchone() == (True,), 'unexpected_sessions')


def _roles(database, *, owner_expected, installed, opened=None):
    opened = opened or {}
    members = [MIGRATOR, OPERATOR, RUNTIME, COMMAND_OWNER]
    rows = database.execute("""
        SELECT rolname, oid, rolcanlogin,
               rolinherit OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls,
               pg_catalog.has_schema_privilege(oid, 'kdg_capture', 'USAGE'),
               pg_catalog.has_schema_privilege(oid, 'kdg_capture', 'CREATE'),
               pg_catalog.has_database_privilege(oid, current_database(), 'CREATE'),
               pg_catalog.has_database_privilege(oid, current_database(), 'CONNECT'),
               rolpassword IS NOT NULL, rolvaliduntil IS NULL OR rolvaliduntil = 'infinity'::timestamptz
         FROM pg_catalog.pg_authid WHERE left(rolname, 12) = 'kdg_capture_' ORDER BY rolname
    """).fetchall()
    expected = {MIGRATOR: (True, True), OPERATOR: (installed, False), RUNTIME: (True, False)}
    if owner_expected:
        expected[COMMAND_OWNER] = (installed, False)
    require({row[0] for row in rows} == set(expected), 'role_state_changed')
    for name, oid, login, elevated, usage, create, db_create, connect, password, unbounded in rows:
        active = name in opened or name == RUNTIME
        require((login, elevated, usage, create, db_create, connect, password, unbounded)
                == (active, False, *expected[name], False, True, active, name not in opened), 'role_state_changed')
        if name in opened:
            require(oid == opened[name]['role_oid'] and _auth(database, name) == _opened_auth(opened[name]),
                    'credential_state_changed')
    edges = database.execute("""
        SELECT parent.rolname, member.rolname, m.admin_option, m.inherit_option, m.set_option
        FROM pg_catalog.pg_auth_members m
        JOIN pg_catalog.pg_roles parent ON parent.oid = m.roleid
        JOIN pg_catalog.pg_roles member ON member.oid = m.member
        WHERE parent.rolname = ANY(%s) OR member.rolname = ANY(%s)
    """, (members, members)).fetchall()
    expected_edges = {(name, ADMIN, True, False, False) for name in expected}
    if owner_expected:
        expected_edges.add((COMMAND_OWNER, MIGRATOR, False, False, True))
    require(len(edges) == len(expected_edges) and set(edges) == expected_edges, 'role_membership_changed')
    return {name: oid for name, oid, *_ in rows}


def _revision(database):
    rows = database.execute('SELECT version_num FROM kdg_capture.alembic_version').fetchall()
    require(rows in ([(PREDECESSOR,)], [(REVISION,)]), 'revision_unknown')
    return rows[0][0]


def _catalog(database, release, *, installed):
    tables = release.control.worker.TABLES | (NEW_TABLES if installed else set())
    actual = database.execute("""
        SELECT c.relname, c.relowner::regrole::text, c.relkind, c.relrowsecurity, c.relforcerowsecurity
        FROM pg_catalog.pg_class c
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND c.relkind NOT IN ('i', 'I')
    """).fetchall()
    require(set(actual) == {(name, MIGRATOR, 'r', name != 'alembic_version', name != 'alembic_version')
                            for name in tables}, 'catalog_changed')
    schema_acl = database.execute("""
        SELECT a.grantee::regrole::text, a.privilege_type, a.is_grantable
        FROM pg_catalog.pg_namespace n CROSS JOIN LATERAL aclexplode(coalesce(n.nspacl, acldefault('n', n.nspowner))) a
        WHERE n.nspname = 'kdg_capture' AND a.grantee <> n.nspowner
    """).fetchall()
    users = (RUNTIME, OPERATOR, COMMAND_OWNER) if installed else (RUNTIME,)
    require(set(schema_acl) == {(name, 'USAGE', False) for name in users}, 'catalog_changed')
    if not installed:
        release.control._check_schema_contract(database)
        return
    _successor_catalog(database, release.control)


def _successor_catalog(database, prior):
    grants = database.execute("""
        SELECT c.relname, a.privilege_type, a.grantee::regrole::text, a.is_grantable
        FROM pg_catalog.pg_class c CROSS JOIN LATERAL aclexplode(c.relacl) a
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND a.grantee <> c.relowner
    """).fetchall()
    additions = {('questionnaire_operator_binding', 'SELECT'), ('questionnaire_setup_receipt', 'SELECT'),
                 ('questionnaire_setup_receipt', 'INSERT'), ('questionnaire', 'INSERT'),
                 ('questionnaire_version', 'INSERT')}
    require(set(grants) == ({(*grant, RUNTIME, False) for grant in prior.RELATION_GRANTS}
                            | {(*grant, COMMAND_OWNER, False) for grant in additions}), 'catalog_changed')
    columns = database.execute("""
        SELECT c.relname, att.attname, a.privilege_type, a.grantee::regrole::text, a.is_grantable
        FROM pg_catalog.pg_class c JOIN pg_catalog.pg_attribute att ON att.attrelid = c.oid
        CROSS JOIN LATERAL aclexplode(att.attacl) a
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND NOT att.attisdropped AND a.grantee <> c.relowner
    """).fetchall()
    require(set(columns) == {(*grant, RUNTIME, False) for grant in prior.COLUMN_GRANTS}, 'catalog_changed')
    policies = database.execute("""
        SELECT c.relname, p.polname, p.polcmd, p.polpermissive,
               ARRAY(SELECT oid::regrole::text FROM unnest(p.polroles) AS roles(oid))
        FROM pg_catalog.pg_policy p JOIN pg_catalog.pg_class c ON c.oid = p.polrelid
        WHERE c.relnamespace = 'kdg_capture'::regnamespace
    """).fetchall()
    expected = {(*item, RUNTIME) for item in prior.POLICIES} | {
        ('questionnaire_operator_binding', 'manage_questionnaire_binding', '*', MIGRATOR),
        ('questionnaire_operator_binding', 'read_questionnaire_binding', 'r', COMMAND_OWNER),
        ('questionnaire_setup_receipt', 'read_questionnaire_evidence', 'r', MIGRATOR),
        ('questionnaire_setup_receipt', 'read_questionnaire_receipt', 'r', COMMAND_OWNER),
        ('questionnaire_setup_receipt', 'write_questionnaire_receipt', 'a', COMMAND_OWNER),
        ('questionnaire', 'initial_questionnaire', 'a', COMMAND_OWNER),
        ('questionnaire_version', 'initial_questionnaire_version', 'a', COMMAND_OWNER),
    }
    require(all(permissive and len(roles) == 1 for *_, permissive, roles in policies)
            and {(table, name, operation, roles[0]) for table, name, operation, _, roles in policies} == expected,
            'catalog_changed')
    triggers = database.execute("""
        SELECT c.relname, t.tgname, p.proname, t.tgenabled, p.pronamespace = c.relnamespace
        FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid
        JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND NOT t.tgisinternal
    """).fetchall()
    expected_triggers = prior.TRIGGERS | {('questionnaire_setup_receipt', name, 'reject_immutable_change')
                                          for name in ('immutable_record', 'immutable_truncate')}
    require(set(triggers) == {(*item, 'O', True) for item in expected_triggers}, 'catalog_changed')
    routines = database.execute("""
        SELECT p.proname, pg_get_function_identity_arguments(p.oid), p.proowner::regrole::text, p.prosecdef,
               ARRAY(SELECT a.grantee::regrole::text FROM aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a
                     WHERE a.grantee <> p.proowner AND NOT a.is_grantable),
               NOT EXISTS (SELECT FROM aclexplode(p.proacl) a WHERE a.grantee <> p.proowner AND a.is_grantable)
        FROM pg_catalog.pg_proc p WHERE p.pronamespace = 'kdg_capture'::regnamespace
    """).fetchall()
    expected_routines = {(row[2], '', MIGRATOR, False, (), True) for row in prior.TRIGGERS}
    expected_routines.add(('bootstrap_initial_questionnaire', 'canonical_input text',
                           COMMAND_OWNER, True, (OPERATOR,), True))
    require({(*row[:4], tuple(row[4]), row[5]) for row in routines} == expected_routines, 'catalog_changed')


def _auth(database, role):
    return database.execute("""
        SELECT oid, rolcanlogin,
               encode(sha256(convert_to(rolpassword, 'UTF8')), 'hex'),
               to_char(rolvaliduntil AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.US"Z"')
        FROM pg_catalog.pg_authid WHERE rolname = %s
    """, (role,)).fetchone()


def _opened_auth(marker):
    return (marker['role_oid'], True, marker['verifier_sha256'], marker['expires_at'])


def _marker_name(role):
    name = {MIGRATOR: 'migrator', OPERATOR: 'operator'}[role]
    return 'credential-opening-' + name + '.json'


def _marker_binding(job, role):
    return {'operation_id': job['operation_id'], 'packet_sha256': job['packet_sha256'], 'role': role}


def _write_marker(progress, job, role, marker):
    try:
        directory = os.open(progress, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            temporary = '.writing-' + token_urlsafe(12)
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory)
            try:
                with os.fdopen(fd, 'w', encoding='ascii') as receipt:
                    receipt.write(_canonical({**_marker_binding(job, role), **marker}) + '\n')
                    receipt.flush()
                    os.fsync(receipt.fileno())
                os.link(temporary, _marker_name(role), src_dir_fd=directory, dst_dir_fd=directory,
                        follow_symlinks=False)
            finally:
                os.unlink(temporary, dir_fd=directory)
            os.fsync(directory)
        finally:
            os.close(directory)
    except OSError:
        raise RolloutError('kdg_questionnaire_progress_invalid') from None


def _read_marker(progress, job, role):
    try:
        directory = os.open(progress, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            try:
                fd = os.open(_marker_name(role), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            except FileNotFoundError:
                return None
            with os.fdopen(fd, 'rb') as receipt:
                info = os.fstat(receipt.fileno())
                require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600
                        # A stopped writer can leave the temporary hard link
                        # after publishing the fully written canonical marker.
                        and info.st_nlink in (1, 2) and info.st_uid == os.geteuid(), 'progress_invalid')
                data = receipt.read(1025)
        finally:
            os.close(directory)
        require(len(data) <= 1024, 'progress_invalid')
        document = json.loads(data, object_pairs_hook=_unique_object)
        binding = _marker_binding(job, role)
        require(type(document) is dict and document.keys() == binding.keys() | {
            'verifier_sha256', 'role_oid', 'expires_at',
        } and all(document.get(key) == value for key, value in binding.items())
            and isinstance(document['verifier_sha256'], str)
            and re.fullmatch('[a-f0-9]{64}', document['verifier_sha256'])
            and type(document['role_oid']) is int and 0 < document['role_oid'] < 2**32
            and isinstance(document['expires_at'], str)
            and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z', document['expires_at']),
            'progress_invalid')
        return document
    except (OSError, ValueError, TypeError):
        raise RolloutError('kdg_questionnaire_progress_invalid') from None


def _open_login(job, release, progress, role, opened):
    password = token_urlsafe(32)
    with _managed(job, release, write=True) as database:
        _prerequisites(database, release)
        _no_sessions(database)
        installed = _revision(database) == REVISION
        require(installed == (role == OPERATOR), 'revision_unknown')
        oids = _roles(database, owner_expected=True, installed=installed, opened=opened)
        if installed:
            require(_binding(database, release, oids[OPERATOR]) == 'absent', 'binding_changed')
        verifier = database.pgconn.encrypt_password(password.encode('ascii'), role.encode('ascii'), b'scram-sha-256')
        require(verifier.startswith(b'SCRAM-SHA-256$'), 'credential_invalid')
        expiry, = database.execute("""
            SELECT to_char((clock_timestamp() + make_interval(secs => %s)) AT TIME ZONE 'UTC',
                           'YYYY-MM-DD"T"HH24:MI:SS.US"Z"')
        """, (90 if role == MIGRATOR else 45,)).fetchone()
        marker = {'role_oid': oids[role], 'verifier_sha256': sha256(verifier).hexdigest(), 'expires_at': expiry}
        _write_marker(progress, job, role, marker)
        opened[role] = marker
        database.execute(sql.SQL('ALTER ROLE {} LOGIN PASSWORD {} VALID UNTIL {}').format(
            sql.Identifier(role), sql.Literal(verifier.decode('ascii')), sql.Literal(expiry)))
    return password


def _retire_logins(job, release, witnesses):
    # Retire each witnessed credential independently. A mismatched credential or
    # a reused role name stays untouched and requires further reconciliation.
    unverified = False
    with _managed(job, release, write=True) as database:
        _no_sessions(database, runtime=False)
        for role in TEMPORARY_ROLES:
            observed = _auth(database, role)
            marker = witnesses.get(role)
            if observed is None or (marker and observed[0] != marker['role_oid']):
                unverified = True
                continue
            if observed[1:] == (False, None, None):
                continue
            if marker is None or observed != _opened_auth(marker):
                unverified = True
                continue
            database.execute(sql.SQL("ALTER ROLE {} NOLOGIN PASSWORD NULL VALID UNTIL 'infinity'").format(
                sql.Identifier(role)))
    require(not unverified, 'credential_retirement_unverified')
    with _managed(job, release) as database:
        _no_sessions(database, runtime=False)
        for role in TEMPORARY_ROLES:
            observed = _auth(database, role)
            require(observed is not None and observed[1:] == (False, None, None),
                    'credential_retirement_unverified')


def _migrate(job, release, password):
    control = release.control
    url = URL.create('postgresql+psycopg', username=MIGRATOR, password=password, host=control.worker.HOST,
                     port=5432, database='postgres')
    options = {
        'hostaddr': job['hostaddr'], 'sslmode': 'verify-full', 'sslrootcert': str(release.ca),
        'gssencmode': 'disable', 'passfile': '/dev/null', 'connect_timeout': 5,
        'application_name': 'kdg-questionnaire-migrate', 'options': '-c search_path=pg_catalog',
    }
    engine = create_engine(url, poolclass=pool.NullPool, hide_parameters=True, connect_args=options)
    directory = Path(release.config.get_main_option('script_location'))
    try:
        with control.worker._owned_helper(directory) as owner:
            policy = owner.MigrationPolicy(SCHEMA, MIGRATOR, RUNTIME, OPERATOR)
            with owner.migration_transaction(engine, policy) as connection:
                database, encrypted = connection.execute(text("""
                    SELECT current_database(),
                       (SELECT ssl FROM pg_catalog.pg_stat_ssl WHERE pid = pg_catalog.pg_backend_pid())
                """)).one()
                require(database == 'postgres' and encrypted is True, 'transport_invalid')
                ledger = text('SELECT version_num FROM kdg_capture.alembic_version')
                require(list(connection.execute(ledger).scalars()) == [PREDECESSOR], 'revision_unknown')
                release.config.attributes['connection'] = connection
                command.upgrade(release.config, REVISION)
                require(list(connection.execute(ledger).scalars()) == [REVISION], 'revision_unknown')
    except Exception:
        raise RolloutError('kdg_questionnaire_migration_failed') from None
    finally:
        engine.dispose()


def _binding_parameters(release, operator_oid):
    return (OPERATOR, operator_oid, release.actor[0], *release.target)


def _binding(database, release, operator_oid):
    rows = database.execute("""
        SELECT login_role::text, login_oid, actor_id::text, org_id::text,
               questionnaire_id::text, version_id::text, enabled
        FROM kdg_capture.questionnaire_operator_binding
    """).fetchall()
    if not rows:
        return 'absent'
    require(len(rows) == 1 and rows[0][:-1] == _binding_parameters(release, operator_oid), 'binding_changed')
    return 'enabled' if rows[0][-1] else 'disabled'


def _change_binding(database, release, operator_oid, *, enable):
    require(_revision(database) == REVISION, 'revision_unknown')
    require(database.execute("SELECT to_regrole(%s)::oid", (OPERATOR,)).fetchone() == (operator_oid,), 'binding_changed')
    current = _binding(database, release, operator_oid)
    params = _binding_parameters(release, operator_oid)
    if enable:
        require(current == 'absent', 'binding_changed')
        database.execute("""
            INSERT INTO kdg_capture.questionnaire_operator_binding
                   (login_role, login_oid, actor_id, org_id, questionnaire_id, version_id, enabled)
            VALUES (%s, %s, %s, %s, %s, %s, true)
        """, params)
    elif current == 'enabled':
        changed = database.execute("""
            UPDATE kdg_capture.questionnaire_operator_binding SET enabled = false
            WHERE (login_role, login_oid, actor_id, org_id, questionnaire_id, version_id)
                  = (%s, %s, %s, %s, %s, %s) AND enabled
        """, params)
        require(changed.rowcount == 1, 'binding_changed')
    require(_binding(database, release, operator_oid) == ('enabled' if enable else 'disabled'), 'binding_changed')


def _set_binding(job, release, password, operator_oid, *, enable):
    try:
        with _connection(job, release, MIGRATOR, password) as database:
            database.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ WRITE')
            release.control._check_session(database, MIGRATOR, read_only=False)
            _change_binding(database, release, operator_oid, enable=enable)
    except RolloutError:
        raise
    except psycopg.Error:
        raise RolloutError('kdg_questionnaire_binding_write_failed') from None


def _operator_options(job, release, password):
    ca = release.ca
    host, port, database = release.setup.RELEASE_TARGET
    options = urlencode({'hostaddr': job['hostaddr'], 'sslmode': 'verify-full', 'sslrootcert': str(ca)})
    # token_urlsafe contains only URI-safe characters. Keep the adapter's
    # credential file process-private and unlink it before opening a connection.
    credential = release.directory / 'operator-url'
    fd = os.open(credential, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as stream:
            stream.write(f'postgresql://{OPERATOR}:{password}@{host}:{port}/{database}?{options}\n')
        release.setup.RELEASE_CA_SHA256 = APPROVED_CA_SHA256
        return release.setup.connection_options(credential, synthetic=False)
    finally:
        credential.unlink()


def _published(database, release, operator_oid):
    # Read at most two records from each table. One exact first publication is
    # expected, with no other questionnaire, version or receipt in this schema.
    questionnaire = database.execute("""
        SELECT id::text, org_id::text, created_by::text, created_at
        FROM kdg_capture.questionnaire LIMIT 2
    """).fetchall()
    version = database.execute("""
        SELECT id::text, org_id::text, questionnaire_id::text, display_version,
               definition, definition_hash, published_by::text, published_at
        FROM kdg_capture.questionnaire_version LIMIT 2
    """).fetchall()
    receipt = database.execute("""
        SELECT org_id::text, operation_id::text, questionnaire_id::text, version_id::text,
               event_id::text, executor_login::text, executor_login_oid, executor_actor_id::text,
               fingerprint_version, encode(input_digest, 'hex'), reason_code, evidence_ref, committed_at
        FROM kdg_capture.questionnaire_setup_receipt LIMIT 2
    """).fetchall()
    if not (questionnaire or version or receipt):
        return None
    require(len(questionnaire) == len(version) == len(receipt) == 1, 'publication_unverified')
    org_id, questionnaire_id, version_id = release.target
    operation = release.publication
    actor_id = release.actor[0]
    event = receipt[0][4]
    committed_at = receipt[0][-1]
    require(isinstance(committed_at, datetime) and UUID(event).int != 0, 'publication_unverified')
    require(sha256(_canonical(version[0][4]).encode()).hexdigest() == release.definition_sha256,
            'publication_unverified')
    require(questionnaire == [(questionnaire_id, org_id, actor_id, committed_at)] and version == [(
        version_id, org_id, questionnaire_id, 1, operation.payload.definition.model_dump(mode='json'),
        release.definition_sha256, actor_id, committed_at,
    )] and receipt == [(
        org_id, operation.operation_id, questionnaire_id, version_id, event, OPERATOR, operator_oid, actor_id,
        'sha256-jcs-v1', release.input_sha256, operation.reason_code, operation.evidence_ref, committed_at,
    )], 'publication_unverified')
    committed_utc = committed_at.astimezone(timezone.utc).isoformat(timespec='microseconds').replace('+00:00', 'Z')
    return {
        'operation_id': operation.operation_id, 'status': 'committed', 'command_version': 1, 'result_version': 1,
        'committed_at': committed_utc, 'result': {
            'command': release.setup.COMMAND, 'target': {'org_id': org_id, 'questionnaire_id': questionnaire_id,
                                                       'version_id': version_id},
            'disposition': 'created', 'revision': '1', 'event_id': event,
        },
    }


def _inspect(database, release, *, opened=None, initial=False):
    _prerequisites(database, release)
    _no_sessions(database)
    revision = _revision(database)
    installed = revision == REVISION
    require(not initial or not installed, 'predecessor_required')
    has_owner = database.execute("SELECT to_regrole(%s) IS NOT NULL", (COMMAND_OWNER,)).fetchone() == (True,)
    require((not initial or not has_owner) and (not installed or has_owner), 'role_state_changed')
    oids = _roles(database, owner_expected=has_owner, installed=installed, opened=opened)
    _catalog(database, release, installed=installed)
    safe = {
        'revision': revision, 'state': 'installed' if installed else 'predecessor',
        'binding_state': 'absent', 'shared_heads': release.control.worker.SHARED_HEADS,
        'application_enabled': False, 'application_revision': 1,
    }
    if not installed:
        require(database.execute("""
            SELECT EXISTS (SELECT FROM kdg_capture.questionnaire)
               OR EXISTS (SELECT FROM kdg_capture.questionnaire_version)
        """).fetchone() == (False,), 'predecessor_not_empty')
        return safe
    operator_oid = oids[OPERATOR]
    safe['binding_state'] = _binding(database, release, operator_oid)
    receipt = _published(database, release, operator_oid)
    if receipt:
        require(safe['binding_state'] in {'enabled', 'disabled'}, 'binding_changed')
        safe.update(state='published', receipt=receipt, definition_sha256=release.definition_sha256,
                    executor_actor_id=release.actor[0], executor_login_oid=operator_oid)
    return safe


def _observe(job, release, *, opened=None, initial=False):
    with _managed(job, release) as database:
        return _inspect(database, release, opened=opened, initial=initial)


def _prepare_owner(job, release):
    with _managed(job, release, write=True) as database:
        _inspect(database, release, initial=True)
        database.execute("""
            CREATE ROLE kdg_capture_questionnaire_owner NOLOGIN NOINHERIT NOSUPERUSER NOCREATEDB
                NOCREATEROLE NOREPLICATION NOBYPASSRLS
        """)
        database.execute("""
            GRANT kdg_capture_questionnaire_owner TO kdg_capture_migrator
            WITH ADMIN FALSE, INHERIT FALSE, SET TRUE
        """)
        _roles(database, owner_expected=True, installed=False)


def _apply(job, release, progress, report):
    release.control._check_runtime(job, release.ca, committed=True)
    _observe(job, release, initial=True)
    for role in TEMPORARY_ROLES:
        require(_read_marker(progress, job, role) is None, 'progress_already_exists')
    report['mutation_attempted'] = True
    _prepare_owner(job, release)
    opened = {}
    migrator_password = None
    binding_attempted = False
    try:
        migrator_password = _open_login(job, release, progress, MIGRATOR, opened)
        _migrate(job, release, migrator_password)
        installed = _observe(job, release, opened=opened)
        require(installed['state'] == 'installed' and installed['binding_state'] == 'absent',
                'installation_unverified')
        operator_password = _open_login(job, release, progress, OPERATOR, opened)
        oid = opened[OPERATOR]['role_oid']
        binding_attempted = True
        _set_binding(job, release, migrator_password, oid, enable=True)
        try:
            result = release.setup.execute(_operator_options(job, release, operator_password), release.publication)
        except release.setup.SetupError:
            raise RolloutError('kdg_questionnaire_publication_failed') from None
        verified = _observe(job, release, opened=opened)
        require(verified['state'] == 'published' and verified['binding_state'] == 'enabled'
                and release.setup.Receipt.model_validate(verified['receipt']) == result, 'publication_unverified')
    finally:
        try:
            if binding_attempted:
                with _managed(job, release) as database:
                    current = _binding(database, release, opened[OPERATOR]['role_oid'])
                if current == 'enabled':
                    _set_binding(job, release, migrator_password, opened[OPERATOR]['role_oid'], enable=False)
        finally:
            report['credential_opening_witness'] = sorted(opened)
            if opened:
                _retire_logins(job, release, opened)
                report['credentials_retired'] = True


def _reconcile(job, release, progress, report):
    markers = {role: _read_marker(progress, job, role) for role in TEMPORARY_ROLES}
    require(markers[OPERATOR] is None or markers[MIGRATOR] is not None, 'progress_invalid')
    report['credential_opening_witness'] = sorted(role for role, marker in markers.items() if marker)
    _retire_logins(job, release, markers)
    report['credentials_retired'] = True
    state = _observe(job, release)
    if state['binding_state'] != 'enabled':
        return
    report.update(state)
    require(markers[OPERATOR] is not None, 'binding_retirement_unverified')
    _reconcile_binding(job, release, markers[OPERATOR]['role_oid'])
    report['binding_reconciled'] = True


def _reconcile_binding(job, release, operator_oid):
    # The prior host schema setup used this SET-only edge in a single transaction.
    # An error rolls back both the edge and the binding update. No login reopens.
    with _managed(job, release, write=True) as database:
        require(_inspect(database, release)['binding_state'] == 'enabled'
                and _binding(database, release, operator_oid) == 'enabled', 'binding_retirement_unverified')
        require(database.execute("""
            SELECT grantor <> 'postgres'::regrole::oid FROM pg_catalog.pg_auth_members
            WHERE roleid = 'kdg_capture_migrator'::regrole AND member = 'postgres'::regrole
        """).fetchall() == [(True,)], 'binding_retirement_unverified')
        database.execute("""
            GRANT kdg_capture_migrator TO postgres WITH ADMIN FALSE, INHERIT FALSE, SET TRUE
        """)
        database.execute('SET LOCAL ROLE kdg_capture_migrator')
        require(database.execute('SELECT session_user, current_user').fetchone() == (ADMIN, MIGRATOR),
                'binding_retirement_unverified')
        _change_binding(database, release, operator_oid, enable=False)
        database.execute('RESET ROLE')
        database.execute('REVOKE kdg_capture_migrator FROM postgres GRANTED BY postgres')
        require(_inspect(database, release)['binding_state'] == 'disabled', 'binding_retirement_unverified')


def _execute(job, release, progress, report):
    mode = job['mode']
    if mode == 'apply':
        try:
            _apply(job, release, progress, report)
        except Exception:
            if report['credentials_retired']:
                try:
                    report.update(_observe(job, release))
                except Exception:
                    # Preserve the initiating failure when state cannot be read.
                    pass
            raise
    elif mode == 'reconcile':
        # The host must prove the originating worker stopped before dispatch.
        _reconcile(job, release, progress, report)
    state = _observe(job, release)
    report.update(state)
    require(state['binding_state'] != 'enabled', 'binding_retirement_unverified')
    if mode != 'reconcile':
        require(state['state'] == 'published' and state['binding_state'] == 'disabled', 'publication_unverified')
    release.control._check_runtime(job, release.ca, committed=True)
    report['credentials_retired'] = True


def run(job, root, packet, ca, progress):
    """Return redacted release evidence for one host-custodied invocation."""
    report = {'status': 'kdg_questionnaire_failed', 'state': 'unknown', 'credential_opening_witness': [],
              'credentials_retired': False, 'mutation_attempted': False}
    try:
        job = _validate_job(job)
        mode = job['mode']
        report.update(mode=mode, operation_id=job['operation_id'], packet_sha256=job['packet_sha256'])
        with TemporaryDirectory(prefix='kdg-questionnaire-rollout-') as scratch:
            with _release_inputs(job, Path(root), Path(packet), Path(ca), Path(scratch)) as release:
                job = _credentials(job, release.control)
                _execute(job, release, Path(progress), report)
        report['status'] = {
            'apply': 'kdg_questionnaire_applied',
            'verify': 'kdg_questionnaire_verified',
            'reconcile': 'kdg_questionnaire_reconciled',
        }[mode]
    except RolloutError as error:
        report['code'] = str(error)
    except Exception:
        report['code'] = 'kdg_questionnaire_control_failed'
    if 'code' in report and (report['mutation_attempted'] or report.get('mode') == 'reconcile'):
        report['status'] = 'kdg_questionnaire_failed_requires_reconciliation'
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'packet', 'ca', 'progress'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    try:
        data = sys.stdin.buffer.read(MAX_INPUT + 1)
        job = json.loads(data, object_pairs_hook=_unique_object) if len(data) <= MAX_INPUT else None
    except (ValueError, OSError, RecursionError):
        job = None
    # Dedicated non-root process. Do not import external libpq defaults from
    # the host's separate application or administrator environment.
    for name in tuple(os.environ):
        if name.startswith('PG'):
            del os.environ[name]
    result = run(job, args.root, args.packet, args.ca, args.progress)
    print(json.dumps(result, sort_keys=True))
    return int('code' in result)


if __name__ == '__main__':
    raise SystemExit(main())
