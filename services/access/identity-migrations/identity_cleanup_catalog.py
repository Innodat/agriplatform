"""Additive cleanup evidence; inherited current-session sources stay pinned."""
from hashlib import sha256
import json
from pathlib import Path
from sqlalchemy import text

HERE = Path(__file__).parent
REFERENCE_SHA256 = '74f11bbf6c335413d1e997c9151c9fc0a73883723ba2f53901c0b1da9f612a40'


def verify_cleanup_roles(connection):
    from identity_baseline import BaselineError
    from identity_session_catalog import verify_session_roles, OWNER, RUNTIME
    verify_session_roles(connection, cleanup=True)
    def require(condition):
        if not condition: raise BaselineError('identity_file_cleanup_privileges_unsafe')
    require(connection.execute(text("SELECT has_table_privilege(:owner,'identity.file_cleanup_receipts','SELECT') AND has_table_privilege(:owner,'identity.file_cleanup_receipts','INSERT') AND NOT has_table_privilege(:owner,'identity.file_cleanup_receipts','UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN') AND NOT has_any_column_privilege(:owner,'identity.file_cleanup_receipts','UPDATE,REFERENCES')"), {'owner': OWNER}).scalar_one())
    require(tuple(connection.execute(text("SELECT relrowsecurity,relforcerowsecurity FROM pg_class WHERE oid='identity.file_cleanup_receipts'::regclass")).one()) == (True, True))
    columns={row[0] for row in connection.execute(text("SELECT a.attname FROM pg_attribute a WHERE a.attrelid='identity.account_actor'::regclass AND a.attnum>0 AND NOT a.attisdropped AND has_column_privilege(:owner,a.attrelid,a.attnum,'SELECT')"), {'owner': OWNER})}
    require(columns == {'account_id','actor_id','actor_kind'})
    for routine, volatility in (('identity.prepare_file_cleanup(uuid,uuid,text,bigint)', 'v'), ('identity.file_cleanup_proof(text)', 's')):
        actual = connection.execute(text('SELECT pg_get_userbyid(proowner),prosecdef,proconfig,provolatile FROM pg_proc WHERE oid=to_regprocedure(:routine)'), {'routine': routine}).one()
        require(tuple(actual) == (OWNER, True, ['search_path=pg_catalog, pg_temp'], volatility))
        privileges = connection.execute(text('SELECT pg_get_userbyid(a.grantee),a.privilege_type,a.is_grantable FROM pg_proc p,LATERAL aclexplode(p.proacl) a WHERE p.oid=to_regprocedure(:routine)'), {'routine': routine}).all()
        require(set(tuple(row) for row in privileges) == {(OWNER, 'EXECUTE', False), (RUNTIME, 'EXECUTE', False)})


def reference_document(connection):
    from identity_session_catalog import reference_document as previous
    return {'migration_sha256': sha256((HERE/'versions/0030_file_cleanup.py').read_bytes()).hexdigest(),
            'predecessor_reference_sha256': sha256((HERE/'current-session-reference.json').read_bytes()).hexdigest(),
            'catalog': previous(connection)['catalog']}


def verify_cleanup_catalog(connection):
    from identity_baseline import BaselineError, compare_catalog
    from identity_session_catalog import REFERENCE_SHA256 as previous_pin
    from identity_account_grant_catalog import trusted_predecessors
    trusted_predecessors()
    # The full inherited source chain remains verified, without comparing head30
    # against head29's catalogue (the additive routines/table are intentional).
    import identity_account_grant_catalog as account
    import identity_capability_catalog as capability
    import identity_discovery_catalog as discovery
    import identity_people_setup_catalog as people
    import identity_actor_display_catalog as display
    for filename, pin, migration in (
        ('account-grant-target-reference.json', account.REFERENCE_SHA256, '0024_account_grant_target.py'),
        ('capability-reader-reference.json', capability.REFERENCE_SHA256, '0025_capability_reader.py'),
        ('discovery-reference.json', discovery.REFERENCE_SHA256, '0026_discovery.py'),
        ('people-setup-reference.json', people.REFERENCE_SHA256, '0027_people_setup_references.py'),
        ('actor-display-reference.json', display.REFERENCE_SHA256, '0028_actor_displays.py'),
        ('current-session-reference.json', previous_pin, '0029_current_session.py')):
        path = HERE/filename
        if sha256(path.read_bytes()).hexdigest() != pin or json.loads(path.read_bytes())['migration_sha256'] != sha256((HERE/'versions'/migration).read_bytes()).hexdigest():
            raise BaselineError('identity_file_cleanup_predecessor_unavailable')
    verify_cleanup_roles(connection)
    path = HERE/'file-cleanup-reference.json'
    if REFERENCE_SHA256 is None or not path.is_file() or sha256(path.read_bytes()).hexdigest() != REFERENCE_SHA256:
        raise BaselineError('identity_file_cleanup_reference_unavailable')
    expected = json.loads(path.read_bytes()); actual = reference_document(connection)
    if any(expected.get(key) != actual[key] for key in ('migration_sha256', 'predecessor_reference_sha256')):
        raise BaselineError('identity_file_cleanup_reference_unavailable')
    compare_catalog(actual['catalog'], expected['catalog'])
