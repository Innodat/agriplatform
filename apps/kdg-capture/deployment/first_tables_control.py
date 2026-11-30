"""Coordinate KDG's first migration while the host holds its release lock."""
import argparse
from hashlib import sha256
from ipaddress import ip_address
import json
import os
from pathlib import Path
import re
from secrets import token_urlsafe
import stat
import sys
from tempfile import TemporaryDirectory
from urllib.parse import parse_qsl, unquote, urlsplit

import psycopg
from psycopg import sql

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_tables_executor as worker


APPROVED_PACKET_SHA256 = 'e37d659be8f8bcb253b21a8e2daacd4ae471e98f0471e9af9266ca9e8bba7cdd'
APPROVED_ENVIRONMENT_SHA256 = 'b0ca0cb727ccd30258d06c15f09affc593753a05734f248ecb09954345c453df'
RUNTIME = 'kdg_capture_runtime'
OPERATOR = 'kdg_capture_operator'
ADMIN = 'postgres'
MARKER = 'credential-opening.json'
JOB_FIELDS = {'mode', 'operation_id', 'hostaddr', 'admin_dsn', 'runtime_dsn', 'packet_sha256', 'environment_sha256'}
MODES = {'apply', 'reconcile', 'verify', 'inspect'}
FOREIGN_TABLES = (('identity', 'org'), ('access', 'applications'), ('auth', 'users'))
TABLE_PRIVILEGES = 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN'
BUSINESS_TABLES = worker.TABLES - {'alembic_version'}
POLICIES = {(name, 'runtime_read', 'r') for name in BUSINESS_TABLES} | {
    ('capture', 'runtime_create', 'a'), ('capture', 'runtime_update', 'w'),
    ('operation_outcome', 'runtime_append', 'a'), ('capture_revision', 'runtime_append', 'a'),
    ('child_eligibility', 'runtime_issue', 'a'),
}
TRIGGERS = {(name, 'immutable_record', 'reject_immutable_change') for name in
            ('questionnaire', 'questionnaire_version', 'child_eligibility', 'operation_outcome', 'capture_revision')} | {
    ('capture', 'stamp_capture', 'stamp_capture'),
    ('capture', 'capture_snapshot_present', 'require_capture_snapshot'),
    ('operation_outcome', 'stamp_evidence_time', 'stamp_evidence_time'),
    ('capture_revision', 'stamp_evidence_time', 'stamp_evidence_time'),
}
RELATION_GRANTS = {(name, 'SELECT') for name in BUSINESS_TABLES} | {
    (name, 'INSERT') for name in ('capture', 'operation_outcome', 'capture_revision')
}
COLUMN_GRANTS = {('capture', name, 'UPDATE') for name in ('observation_date', 'answers', 'revision')} | {
    ('child_eligibility', name, 'INSERT') for name in
    ('org_id', 'ref', 'account_id', 'membership_id', 'child_id', 'child_revision', 'observed_active',
     'create_permission', 'assignment_id', 'assignment_revision', 'issued_by')
}


class ControlError(ValueError):
    """A fixed, redacted coordinator error."""


def require(condition, code):
    if not condition:
        raise ControlError(code)


def _hex(value, digits):
    return type(value) is str and re.fullmatch(f'[0-9a-f]{{{digits}}}', value) is not None


def _dsn_password(dsn, role):
    invalid = 'kdg_first_tables_database_target_invalid'
    try:
        require(0 < len(dsn) <= 2048 and all(33 <= ord(char) <= 126 for char in dsn)
                and '#' not in dsn and dsn.count('@') == 1
                and re.search(r'%(?![0-9a-fA-F]{2})', dsn) is None, invalid)
        uri = urlsplit(dsn)
        require(uri.scheme in ('postgresql', 'postgresql+psycopg')
                and (uri.hostname, uri.port or 5432, uri.path, uri.username)
                == (worker.HOST, 5432, '/postgres', role), invalid)
        options = parse_qsl(uri.query, keep_blank_values=True, strict_parsing=True, max_num_fields=3)
        if options:
            tls = dict(options)
            require(len(tls) == len(options) and all(tls.values()), invalid)
            if role == ADMIN:
                require(tls.keys() <= {'sslmode', 'connect_timeout'} and tls.get('sslmode') in {'require', 'verify-full'}
                        and re.fullmatch(r'[1-9][0-9]?', tls.get('connect_timeout', '5')), invalid)
            else:
                require(tls.keys() <= {'hostaddr', 'sslmode', 'sslrootcert'} and tls.get('sslmode') == 'verify-full',
                        invalid)
        password = unquote(uri.password or '', errors='strict')
        require(0 < len(password) <= 256 and '\x00' not in password, invalid)
        return password
    except ValueError:
        raise ControlError(invalid) from None


def _validate_job(job):
    invalid = 'kdg_first_tables_job_invalid'
    require(type(job) is dict and job.keys() == JOB_FIELDS and all(type(value) is str for value in job.values())
            and job['mode'] in MODES and _hex(job['operation_id'], 32), invalid)
    require(job['packet_sha256'] == APPROVED_PACKET_SHA256, 'kdg_first_tables_packet_invalid')
    require(job['environment_sha256'] == APPROVED_ENVIRONMENT_SHA256, 'kdg_first_tables_environment_invalid')
    try:
        address = ip_address(job['hostaddr'])
    except ValueError:
        raise ControlError('kdg_first_tables_transport_invalid') from None
    require(address.is_global and not address.is_multicast and '%' not in job['hostaddr'],
            'kdg_first_tables_transport_invalid')
    return {**job, 'hostaddr': str(address), 'admin_dsn': _dsn_password(job['admin_dsn'], ADMIN),
            'runtime_dsn': _dsn_password(job['runtime_dsn'], RUNTIME)}


def _check_artifacts(job, root, packet, ca, directory):
    try:
        require(packet.is_file() and not packet.is_symlink() and ca.is_absolute() and ca.is_file()
                and not ca.is_symlink(), 'kdg_first_tables_artifacts_invalid')
        data = packet.read_bytes()
        require(sha256(data).hexdigest() == job['packet_sha256'], 'kdg_first_tables_packet_invalid')
        target = json.loads(data)['target']
        ca_data = ca.read_bytes()
        require(sha256(ca_data).hexdigest() == target['provider_ca_sha256'], 'kdg_first_tables_transport_invalid')
        checked = worker.check(root, packet, job['packet_sha256'])
        require(checked['revision_environment_sha256'] == job['environment_sha256'],
                'kdg_first_tables_environment_invalid')
        trust = directory / 'provider-ca.pem'
        trust.write_bytes(ca_data)
        return trust
    except ControlError:
        raise
    except Exception:
        raise ControlError('kdg_first_tables_artifacts_invalid') from None


def _connection(job, ca, role):
    # Reconstruct libpq parameters from the admitted identity and immutable trust bytes.
    password = job['admin_dsn'] if role == ADMIN else job['runtime_dsn']
    return psycopg.connect(host=worker.HOST, hostaddr=job['hostaddr'], port=5432, dbname='postgres',
                           user=role, password=password, sslmode='verify-full', sslrootcert=str(ca),
                           gssencmode='disable', passfile='/dev/null', connect_timeout=5,
                           application_name='kdg-first-tables-control',
                           options='-c default_transaction_read_only=on -c search_path=pg_catalog '
                                   '-c statement_timeout=4500 -c lock_timeout=1800 '
                                   '-c idle_in_transaction_session_timeout=7000 -c transaction_timeout=15000')


def _check_session(connection, role, *, read_only):
    row = connection.execute('''
        SELECT session_user, current_user, current_database(), current_setting('transaction_read_only'),
               (SELECT ssl FROM pg_catalog.pg_stat_ssl WHERE pid = pg_catalog.pg_backend_pid())
    ''').fetchone()
    require(row == (role, role, 'postgres', 'on' if read_only else 'off', True),
            'kdg_first_tables_database_session_invalid')


def _check_shared_state(connection):
    require(connection.execute('SELECT version_num FROM identity.alembic_version').fetchall()
            == [(worker.SHARED_HEADS['identity'],)], 'kdg_first_tables_identity_head_changed')
    require(connection.execute('SELECT version_num FROM access.alembic_version').fetchall()
            == [(worker.SHARED_HEADS['access'],)], 'kdg_first_tables_access_head_changed')
    require(connection.execute('SELECT enabled, revision FROM access.applications WHERE app_id = %s',
                               (worker.SCHEMA,)).fetchall() == [(False, 1)],
            'kdg_first_tables_disabled_revision_changed')


def _check_roles(connection):
    require(connection.execute("SELECT pg_has_role(current_user, 'pg_read_all_data', 'USAGE')").fetchone() == (True,),
            'kdg_first_tables_managed_read_authority_missing')
    require(connection.execute('''
        SELECT pg_catalog.pg_get_userbyid(nspowner)
        FROM pg_catalog.pg_namespace WHERE nspname = 'kdg_capture'
    ''').fetchone() == (worker.MIGRATOR,), 'kdg_first_tables_schema_owner_changed')
    roles = connection.execute('''
        SELECT rolname, rolcanlogin, rolinherit OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls,
               pg_catalog.has_schema_privilege(oid, 'kdg_capture', 'USAGE'),
               pg_catalog.has_schema_privilege(oid, 'kdg_capture', 'CREATE'),
               pg_catalog.has_database_privilege(oid, current_database(), 'CREATE'),
               pg_catalog.has_database_privilege(oid, current_database(), 'CONNECT'),
               rolpassword IS NOT NULL, rolvaliduntil IS NULL OR rolvaliduntil = 'infinity'::timestamptz
        FROM pg_catalog.pg_authid WHERE rolname = ANY(%s) ORDER BY rolname
    ''', ([worker.MIGRATOR, OPERATOR, RUNTIME],)).fetchall()
    require(roles == [(worker.MIGRATOR, False, False, True, True, False, True, False, True),
                      # The retired operator has no CREATE; installing a role does not grant schema USAGE.
                      (OPERATOR, False, False, False, False, False, True, False, True),
                      (RUNTIME, True, False, True, False, False, True, True, True)],
            'kdg_first_tables_role_state_changed')
    memberships = connection.execute('''
        SELECT parent.rolname, member.rolname, m.admin_option, m.inherit_option, m.set_option
        FROM pg_catalog.pg_auth_members m
        JOIN pg_catalog.pg_roles parent ON parent.oid = m.roleid
        JOIN pg_catalog.pg_roles member ON member.oid = m.member
        WHERE parent.rolname = ANY(%s) OR member.rolname = ANY(%s)
    ''', ([worker.MIGRATOR, OPERATOR, RUNTIME], [worker.MIGRATOR, OPERATOR, RUNTIME])).fetchall()
    # Preserve the existing managed role's ADMIN-only edge on each KDG role.
    admin_edges = {(name, ADMIN, True, False, False) for name in (worker.MIGRATOR, OPERATOR, RUNTIME)}
    require(len(memberships) == len(admin_edges) and set(memberships) == admin_edges,
            'kdg_first_tables_role_membership_changed')
    _require_no_sessions(connection)


def _require_no_sessions(connection):
    require(connection.execute('''
        SELECT NOT EXISTS (SELECT FROM pg_catalog.pg_stat_activity WHERE usename = %s)
    ''', (worker.MIGRATOR,)).fetchone() == (True,), 'kdg_first_tables_migrator_sessions_present')


def _marker_binding(job):
    return {name: job[name] for name in ('operation_id', 'packet_sha256', 'environment_sha256')}


def _write_marker(progress, job, verifier_digest):
    try:
        directory = os.open(progress, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fd = os.open(MARKER, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
            with os.fdopen(fd, 'w', encoding='ascii') as stream:
                json.dump({**_marker_binding(job), 'verifier_sha256': verifier_digest}, stream, sort_keys=True)
                stream.write('\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.fsync(directory)
        finally:
            os.close(directory)
    except OSError:
        raise ControlError('kdg_first_tables_progress_invalid') from None


def _read_marker(progress, job):
    invalid = 'kdg_first_tables_progress_invalid'
    try:
        directory = os.open(progress, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fd = os.open(MARKER, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            with os.fdopen(fd, 'rb') as stream:
                info = os.fstat(stream.fileno())
                require(stat.S_ISREG(info.st_mode) and info.st_mode & 0o077 == 0 and info.st_nlink == 1, invalid)
                data = stream.read(1025)
        finally:
            os.close(directory)
        require(len(data) <= 1024, invalid)
        marker = json.loads(data)
        binding = _marker_binding(job)
        require(type(marker) is dict and marker.keys() == binding.keys() | {'verifier_sha256'}
                and all(marker[key] == value for key, value in binding.items())
                and _hex(marker['verifier_sha256'], 64), invalid)
        return marker['verifier_sha256']
    except (OSError, ValueError, TypeError):
        raise ControlError(invalid) from None


def _open_login(job, ca, progress, report):
    _check_runtime(job, ca, committed=False)
    with _connection(job, ca, ADMIN) as connection:
        connection.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ WRITE')
        _check_session(connection, ADMIN, read_only=False)
        _check_shared_state(connection)
        _check_roles(connection)
        require(connection.execute(worker.EMPTY_SCHEMA.text).fetchone() == (False,),
                'kdg_first_tables_predecessor_not_empty')
        password = token_urlsafe(32)
        verifier = connection.pgconn.encrypt_password(password.encode('ascii'), worker.MIGRATOR.encode('ascii'),
                                                      b'scram-sha-256')
        require(verifier.startswith(b'SCRAM-SHA-256$'), 'kdg_first_tables_credential_invalid')
        expiry, = connection.execute("SELECT clock_timestamp() + interval '90 seconds'").fetchone()
        _write_marker(progress, job, sha256(verifier).hexdigest())
        report['credential_opening_witness'] = True
        # PostgreSQL's utility statement requires a literal. The plaintext never enters SQL.
        connection.execute(sql.SQL('ALTER ROLE {} LOGIN PASSWORD {} VALID UNTIL {}').format(
            sql.Identifier(worker.MIGRATOR), sql.Literal(verifier.decode('ascii')), sql.Literal(expiry.isoformat())))
    return password


def _credential_state(connection):
    return connection.execute('''
        SELECT rolcanlogin, pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(rolpassword, 'UTF8')), 'hex'),
               rolvaliduntil IS NOT DISTINCT FROM 'infinity'::timestamptz
        FROM pg_catalog.pg_authid WHERE rolname = %s
    ''', (worker.MIGRATOR,)).fetchone()


def _retire_login(job, ca, verifier_digest):
    with _connection(job, ca, ADMIN) as connection:
        _check_session(connection, ADMIN, read_only=True)
        observed = _credential_state(connection)
        invalid = 'kdg_first_tables_credential_retirement_unverified'
        require(observed is not None, invalid)
        login, digest, _ = observed
        changed = login or digest is not None
        if changed:
            # The progress marker is durable before ALTER ROLE. If another operation
            # changed the credential, this operation may only report that uncertainty.
            require(digest == verifier_digest, invalid)
            connection.rollback()
            connection.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ WRITE')
            _check_session(connection, ADMIN, read_only=False)
            require(_credential_state(connection) == observed, invalid)
            connection.execute("ALTER ROLE kdg_capture_migrator NOLOGIN PASSWORD NULL VALID UNTIL 'infinity'")
    with _connection(job, ca, ADMIN) as connection:
        _check_session(connection, ADMIN, read_only=True)
        observed = _credential_state(connection)
        require(observed is not None and observed[:2] == (False, None) and (not changed or observed[2] is True), invalid)
        _require_no_sessions(connection)


def _check_runtime(job, ca, *, committed):
    with _connection(job, ca, RUNTIME) as connection:
        _check_session(connection, RUNTIME, read_only=True)
        require(connection.execute("SELECT has_schema_privilege(current_user, 'kdg_capture', 'CREATE')")
                .fetchone() == (False,), 'kdg_first_tables_runtime_schema_create')
        denied = list(FOREIGN_TABLES)
        if committed:
            denied.append((worker.SCHEMA, 'alembic_version'))
        for table in denied:
            view = sql.Identifier(*table)
            column = sql.Identifier('version_num') if table[0] == worker.SCHEMA else sql.SQL('1')
            try:
                with connection.transaction():
                    connection.execute(sql.SQL('SELECT {} FROM {} LIMIT 0').format(column, view))
            except psycopg.errors.InsufficientPrivilege:
                pass
            else:
                raise ControlError('kdg_first_tables_runtime_table_access')
            require(connection.execute('''
                SELECT has_any_column_privilege(current_user, c.oid, 'SELECT')
                FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = %s AND c.relname = %s
            ''', table).fetchone() == (False,),
                    'kdg_first_tables_runtime_table_access')
        if committed:
            require(connection.execute('''
                SELECT has_table_privilege(current_user, 'kdg_capture.alembic_version', %s),
                       has_any_column_privilege(current_user, 'kdg_capture.alembic_version', 'SELECT,INSERT,UPDATE,REFERENCES')
            ''', (TABLE_PRIVILEGES,)).fetchone() == (False, False), 'kdg_first_tables_runtime_ledger_privilege')


def _check_schema_contract(connection):
    invalid = 'kdg_first_tables_catalog_state_unknown'
    policies = connection.execute("""
        SELECT c.relname, p.polname, p.polcmd, p.polpermissive,
               p.polroles = ARRAY[(SELECT oid FROM pg_catalog.pg_roles WHERE rolname = %s)]
        FROM pg_catalog.pg_policy p JOIN pg_catalog.pg_class c ON c.oid = p.polrelid
        WHERE c.relnamespace = 'kdg_capture'::regnamespace
    """, (RUNTIME,)).fetchall()
    require(set(policies) == {(*row, True, True) for row in POLICIES}, invalid)
    triggers = connection.execute("""
        SELECT c.relname, t.tgname, p.proname, t.tgenabled, p.pronamespace = c.relnamespace
        FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid
        JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND NOT t.tgisinternal
    """).fetchall()
    require(set(triggers) == {(*row, 'O', True) for row in TRIGGERS}, invalid)
    routines = connection.execute("""
        SELECT p.proname, p.pronargs, pg_catalog.pg_get_userbyid(p.proowner), p.prosecdef,
               NOT EXISTS (SELECT FROM aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a
                           WHERE a.grantee <> p.proowner)
        FROM pg_catalog.pg_proc p WHERE p.pronamespace = 'kdg_capture'::regnamespace
    """).fetchall()
    require(set(routines) == {(row[2], 0, worker.MIGRATOR, False, True) for row in TRIGGERS}, invalid)
    indexes = connection.execute("""
        SELECT c.relname, i.indisvalid AND i.indisready AND i.indislive, con.oid IS NOT NULL
        FROM pg_catalog.pg_class c JOIN pg_catalog.pg_index i ON i.indexrelid = c.oid
        LEFT JOIN pg_catalog.pg_constraint con ON con.conindid = c.oid AND con.conrelid = i.indrelid
        WHERE c.relnamespace = 'kdg_capture'::regnamespace
    """).fetchall()
    require(all(valid for _, valid, _ in indexes)
            and {name for name, _, constraint in indexes if not constraint} == {'uq_capture_create_outcome'}, invalid)
    relation_grants = connection.execute("""
        SELECT c.relname, a.privilege_type, pg_catalog.pg_get_userbyid(a.grantee), a.is_grantable
        FROM pg_catalog.pg_class c CROSS JOIN LATERAL aclexplode(c.relacl) a
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND a.grantee <> c.relowner
    """).fetchall()
    column_grants = connection.execute("""
        SELECT c.relname, att.attname, a.privilege_type, pg_catalog.pg_get_userbyid(a.grantee), a.is_grantable
        FROM pg_catalog.pg_class c JOIN pg_catalog.pg_attribute att ON att.attrelid = c.oid
        CROSS JOIN LATERAL aclexplode(att.attacl) a
        WHERE c.relnamespace = 'kdg_capture'::regnamespace AND NOT att.attisdropped AND a.grantee <> c.relowner
    """).fetchall()
    require(set(relation_grants) == {(*row, RUNTIME, False) for row in RELATION_GRANTS}
            and set(column_grants) == {(*row, RUNTIME, False) for row in COLUMN_GRANTS}, invalid)


def _observe(job, ca):
    with _connection(job, ca, ADMIN) as connection:
        connection.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
        _check_session(connection, ADMIN, read_only=True)
        _check_shared_state(connection)
        _check_roles(connection)
        empty = connection.execute(worker.EMPTY_SCHEMA.text).fetchone() == (False,)
        if not empty:
            tables = connection.execute('''
                SELECT c.relname, pg_catalog.pg_get_userbyid(c.relowner), c.relkind, c.relrowsecurity, c.relforcerowsecurity
                FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'kdg_capture' AND c.relkind NOT IN ('i', 'I')
            ''').fetchall()
            require(set(tables) == {(name, worker.MIGRATOR, 'r', name != 'alembic_version', name != 'alembic_version')
                                    for name in worker.TABLES}
                    and _credential_state(connection) == (False, None, True),
                    'kdg_first_tables_catalog_state_unknown')
            require(connection.execute('SELECT version_num FROM kdg_capture.alembic_version').fetchall()
                    == [(worker.REVISIONS[-1],)], 'kdg_first_tables_ledger_state_unknown')
            _check_schema_contract(connection)
    _check_runtime(job, ca, committed=not empty)
    return 'empty' if empty else 'committed'


def _retire_for_operation(job, ca, progress, report):
    digest = _read_marker(progress, job)
    report['credential_opening_witness'] = True
    try:
        _retire_login(job, ca, digest)
    except Exception:
        raise ControlError('kdg_first_tables_credential_retirement_unverified') from None
    report['credential_retired'] = True


def _apply(job, root, packet, ca, progress, report):
    try:
        password = _open_login(job, ca, progress, report)
        try:
            worker.upgrade_first_tables(root, packet, job['packet_sha256'], environment_sha256=job['environment_sha256'],
                                        password=password, hostaddr=job['hostaddr'], ca=ca)
        except Exception:
            raise ControlError('kdg_first_tables_migration_failed') from None
    finally:
        if report['credential_opening_witness']:
            _retire_for_operation(job, ca, progress, report)


def run(job, root, packet, ca, progress):
    """Return redacted evidence for one scoped invocation guarded by the host."""
    report = {'status': 'kdg_first_tables_failed', 'state': 'unknown',
              'credential_opening_witness': False, 'credential_retired': False}
    try:
        job = _validate_job(job)
        mode = job['mode']
        report.update(mode=mode, operation_id=job['operation_id'], packet_sha256=job['packet_sha256'])
        root, packet, ca, progress = map(Path, (root, packet, ca, progress))
        with TemporaryDirectory(prefix='kdg-first-tables-control-') as scratch:
            trust = _check_artifacts(job, root, packet, ca, Path(scratch))
            if mode == 'apply':
                _apply(job, root, packet, trust, progress, report)
            elif mode == 'reconcile':
                # The host must stop the original worker before entering reconcile mode.
                _retire_for_operation(job, trust, progress, report)
            state = _observe(job, trust)
            require(mode in ('reconcile', 'inspect') or state == 'committed', 'kdg_first_tables_committed_state_required')
            report.update(state=state, credential_retired=True)
            if state == 'committed':
                report.update(revision=worker.REVISIONS[-1], shared_heads=worker.SHARED_HEADS,
                              application_enabled=False, application_revision=1)
        report['status'] = {'apply': 'kdg_first_tables_applied', 'reconcile': 'kdg_first_tables_reconciled',
                            'verify': 'kdg_first_tables_verified', 'inspect': 'kdg_first_tables_inspected'}[mode]
    except ControlError as error:
        report['code'] = str(error)
    except Exception:
        report['code'] = 'kdg_first_tables_control_failed'
    if 'code' in report and report['credential_opening_witness']:
        report['status'] = 'kdg_first_tables_failed_requires_reconciliation'
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    for path in ('root', 'packet', 'ca', 'progress'):
        parser.add_argument(path, type=Path)
    args = parser.parse_args(argv)
    if args.check_only:
        try:
            with TemporaryDirectory(prefix='kdg-first-tables-check-') as scratch:
                _check_artifacts({'packet_sha256': APPROVED_PACKET_SHA256,
                                  'environment_sha256': APPROVED_ENVIRONMENT_SHA256},
                                 args.root, args.packet, args.ca, Path(scratch))
        except ControlError as error:
            print(json.dumps({'status': 'kdg_first_tables_failed', 'code': str(error)}))
            return 1
        print(json.dumps({'status': 'kdg_first_tables_sources_verified', 'packet_sha256': APPROVED_PACKET_SHA256}))
        return 0
    try:
        data = sys.stdin.buffer.read(8193)
        job = json.loads(data) if len(data) <= 8192 else None
    except (ValueError, OSError):
        job = None
    result = run(job, args.root, args.packet, args.ca, args.progress)
    print(json.dumps(result, sort_keys=True))
    return int('code' in result)


if __name__ == '__main__':
    raise SystemExit(main())
