"""Focused native session role/routine checks; historical evidence remains immutable."""
from hashlib import sha256
from pathlib import Path

from sqlalchemy import text

HERE = Path(__file__).parent
RUNTIME = 'identity_current_session_runtime'
OWNER = 'identity_current_session_owner'
REFERENCE_SHA256 = '8ffd1d9d07cd0d0d85673853638c93b561e50a1f7c19eb5c54304c29f5cc89ee'


def verify_session_roles(connection, staged=False, cleanup=None):
    if cleanup is None:
        cleanup = connection.execute(text("SELECT to_regclass('identity.file_cleanup_receipts') IS NOT NULL")).scalar_one()
    from identity_baseline import BaselineError
    def require(condition):
        if not condition: raise BaselineError('identity_current_session_privileges_unsafe')
    for role, login in ((RUNTIME, True), (OWNER, False)):
        flags = connection.execute(text('SELECT rolcanlogin,rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls,rolinherit FROM pg_roles WHERE rolname=:role'), {'role': role}).one_or_none()
        require(flags is not None and tuple(flags) == (login, False, False, False, False, False, False))
    edges = [tuple(row) for row in connection.execute(text("""SELECT pg_get_userbyid(roleid),pg_get_userbyid(member),admin_option,inherit_option,set_option
      FROM pg_auth_members WHERE roleid IN (to_regrole(:runtime),to_regrole(:owner)) OR member IN (to_regrole(:runtime),to_regrole(:owner))"""), {'runtime': RUNTIME, 'owner': OWNER})]
    require(edges == [(OWNER, 'identity_migrator', False, False, True)])
    # Runtime cannot read raw Auth/Identity or change any business data. NOINHERIT
    # is insufficient by itself: effective PUBLIC grants are included here.
    require(not connection.execute(text("""SELECT EXISTS(SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
      WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname !~ '^pg_toast' AND
       ((c.relkind IN ('r','p','v','m','f') AND (has_table_privilege(:runtime,c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN') OR has_any_column_privilege(:runtime,c.oid,'SELECT,INSERT,UPDATE,REFERENCES')))
        OR (c.relkind='S' AND CASE WHEN c.relkind='S' THEN has_sequence_privilege(:runtime,c.oid,'SELECT,USAGE,UPDATE') ELSE false END)))"""), {'runtime': RUNTIME}).scalar_one())
    for table, columns in (('sessions', ('id','user_id','not_after')),
                           ('users', ('id','deleted_at','banned_until','is_anonymous','email','email_confirmed_at'))):
        for column in columns:
            require(connection.execute(text('SELECT has_column_privilege(:owner,:table,:column,\'SELECT\')'),
                {'owner': OWNER, 'table': 'auth.' + table, 'column': column}).scalar_one())
    require(connection.execute(text("SELECT has_schema_privilege(:owner,'auth','USAGE')"), {'owner': OWNER}).scalar_one())
    # Definer custody is as narrow as the caller: no table-wide reads, unrelated
    # reads or writes. The exact allowed columns are checked by effective grants.
    require(not connection.execute(text("""SELECT EXISTS(SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
      WHERE n.nspname !~ '^pg_' AND n.nspname<>'information_schema' AND c.relkind IN ('r','p','v','m','f')
       AND (NOT :cleanup OR (n.nspname,c.relname)<>('identity','file_cleanup_receipts')) AND
       (has_table_privilege(:owner,c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
        OR has_any_column_privilege(:owner,c.oid,'INSERT,UPDATE,REFERENCES')
        OR (has_any_column_privilege(:owner,c.oid,'SELECT') AND (n.nspname,c.relname) NOT IN (('auth','users'),('auth','sessions'),('identity','users'))
            AND (NOT :cleanup OR (n.nspname,c.relname)<>('identity','account_actor')))))"""), {'owner':OWNER,'cleanup':cleanup}).scalar_one())
    allowed={'users':{'id','deleted_at','banned_until','is_anonymous','email','email_confirmed_at'},'sessions':{'id','user_id','not_after'}}
    for table,columns in allowed.items():
        effective={row[0] for row in connection.execute(text("SELECT a.attname FROM pg_attribute a WHERE a.attrelid=to_regclass(:table) AND a.attnum>0 AND NOT a.attisdropped AND has_column_privilege(:owner,a.attrelid,a.attnum,'SELECT')"),{'table':'auth.'+table,'owner':OWNER})}
        require(effective==columns)
    identity_columns={row[0] for row in connection.execute(text("SELECT a.attname FROM pg_attribute a WHERE a.attrelid='identity.users'::regclass AND a.attnum>0 AND NOT a.attisdropped AND has_column_privilege(:owner,a.attrelid,a.attnum,'SELECT')"),{'owner':OWNER})}
    require(identity_columns==(set() if staged else {'id','deleted_at','is_system','actor_key'}))

    if not staged:
        # Match the predecessor's concrete definer boundary, including effective
        # PUBLIC EXECUTE. These two ordinary helpers carry no selected-ID authority.
        require(not connection.execute(text("""SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
          WHERE n.nspname !~ '^pg_' AND n.nspname<>'information_schema'
           AND (n.nspname='identity' OR p.prosecdef) AND has_function_privilege(:runtime,p.oid,'EXECUTE')
           AND p.oid IS DISTINCT FROM to_regprocedure('identity.current_session(uuid,uuid)')
           AND (NOT :cleanup OR p.oid NOT IN (to_regprocedure('identity.prepare_file_cleanup(uuid,uuid,text,bigint)'),to_regprocedure('identity.file_cleanup_proof(text)')))
           AND p.oid NOT IN ('identity.current_org_id()'::regprocedure,'identity.current_member_id()'::regprocedure))"""),{'runtime':RUNTIME,'cleanup':cleanup}).scalar_one())
        for column in ('id','deleted_at','is_system','actor_key'):
            require(connection.execute(text("SELECT has_column_privilege(:owner,'identity.users',:column,'SELECT')"), {'owner':OWNER,'column':column}).scalar_one())
        routine = connection.execute(text("""SELECT pg_get_userbyid(proowner),prosecdef,proconfig,provolatile
            FROM pg_proc WHERE oid='identity.current_session(uuid,uuid)'::regprocedure""")).one()
        require(tuple(routine) == (OWNER, True, ['search_path=pg_catalog, pg_temp'], 's'))
        require(connection.execute(text("SELECT has_function_privilege(:runtime,'identity.current_session(uuid,uuid)','EXECUTE') AND NOT has_function_privilege(:runtime,'identity.current_session(uuid,uuid)','EXECUTE WITH GRANT OPTION')"), {'runtime': RUNTIME}).scalar_one())
        acl = connection.execute(text("SELECT pg_get_userbyid(a.grantee),a.privilege_type,a.is_grantable FROM pg_proc p,LATERAL aclexplode(p.proacl) a WHERE p.oid='identity.current_session(uuid,uuid)'::regprocedure")).all()
        require(set(tuple(row) for row in acl) == {(OWNER, 'EXECUTE', False), (RUNTIME, 'EXECUTE', False)})
    for role in (OWNER, RUNTIME):
        require(not connection.execute(text("SELECT has_database_privilege(:role,current_database(),'CREATE') OR EXISTS(SELECT 1 FROM pg_namespace WHERE nspname !~ '^pg_' AND nspname<>'information_schema' AND has_schema_privilege(:role,oid,'CREATE'))"), {'role': role}).scalar_one())


def reference_document(connection):
    from identity_actor_display_catalog import reference_document as previous
    from identity_baseline import catalog_fingerprints
    import json
    catalog = previous(connection)['catalog']
    queries = {
        'session_role_flags': "SELECT rolname,rolcanlogin,rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls,rolinherit FROM pg_roles WHERE rolname IN ('identity_current_session_owner','identity_current_session_runtime')",
        'session_memberships': "SELECT pg_get_userbyid(roleid),pg_get_userbyid(member),admin_option,inherit_option,set_option FROM pg_auth_members WHERE roleid IN (to_regrole('identity_current_session_owner'),to_regrole('identity_current_session_runtime')) OR member IN (to_regrole('identity_current_session_owner'),to_regrole('identity_current_session_runtime'))",
        'session_auth_columns': "SELECT r.rolname,c.relname,a.attname,has_column_privilege(r.oid,c.oid,a.attnum,'SELECT'),has_column_privilege(r.oid,c.oid,a.attnum,'UPDATE') FROM pg_roles r CROSS JOIN pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_attribute a ON a.attrelid=c.oid WHERE n.nspname='auth' AND c.relname IN ('users','sessions') AND a.attnum>0 AND NOT a.attisdropped AND r.rolname IN ('identity_current_session_owner','identity_current_session_runtime')",
    }
    catalog.update(catalog_fingerprints({key: sorted([list(row) for row in connection.execute(text(query))], key=lambda row: json.dumps(row,sort_keys=True)) for key,query in queries.items()}))
    return {'migration_sha256': sha256((HERE/'versions/0029_current_session.py').read_bytes()).hexdigest(),
            'predecessor_reference_sha256': sha256((HERE/'actor-display-reference.json').read_bytes()).hexdigest(),
            'catalog': catalog}


def verify_session_catalog(connection):
    from identity_baseline import BaselineError, compare_catalog
    import json
    from identity_account_grant_catalog import trusted_predecessors
    import identity_account_grant_catalog as account
    import identity_capability_catalog as capability
    import identity_discovery_catalog as discovery
    import identity_people_setup_catalog as people
    import identity_actor_display_catalog as display
    trusted_predecessors()
    # Continue the existing pinned reference/source chain through each additive
    # successor. A head29 catalog match cannot authorize changed historical code.
    for filename, digest, migration in (
        ('account-grant-target-reference.json', account.REFERENCE_SHA256, '0024_account_grant_target.py'),
        ('capability-reader-reference.json', capability.REFERENCE_SHA256, '0025_capability_reader.py'),
        ('discovery-reference.json', discovery.REFERENCE_SHA256, '0026_discovery.py'),
        ('people-setup-reference.json', people.REFERENCE_SHA256, '0027_people_setup_references.py'),
        ('actor-display-reference.json', display.REFERENCE_SHA256, '0028_actor_displays.py')):
        path = HERE/filename
        if digest is None or not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
            raise BaselineError('identity_current_session_predecessor_unavailable')
        if json.loads(path.read_bytes()).get('migration_sha256') != sha256((HERE/'versions'/migration).read_bytes()).hexdigest():
            raise BaselineError('identity_current_session_predecessor_unavailable')
    verify_session_roles(connection)
    path = HERE/'current-session-reference.json'
    if REFERENCE_SHA256 is None or not path.is_file() or sha256(path.read_bytes()).hexdigest() != REFERENCE_SHA256:
        raise BaselineError('identity_current_session_reference_unavailable')
    expected = json.loads(path.read_bytes())
    actual = reference_document(connection)
    if any(expected.get(key) != actual[key] for key in ('migration_sha256','predecessor_reference_sha256')):
        raise BaselineError('identity_current_session_reference_unavailable')
    compare_catalog(actual['catalog'], expected['catalog'])
