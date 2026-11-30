"""Explicit KDG-only retained synthetic fixture. No setup on import; never logs secrets."""
from pathlib import Path
from hashlib import sha256
import json,os,secrets,stat,sys
from uuid import uuid4
import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[4]
RUN='99b7231c-0a5b-4bdb-98e8-3329564c526a'
SOURCE=ROOT/'platform/deployment/.local/identity-baseline/organization-check-reviewed3-20261022'
BASE=ROOT/'platform/deployment/.local/kdg-schema-native-20261023'
ROLES=('kdg_capture_migrator','kdg_capture_runtime','kdg_capture_operator')
class FixtureError(Exception):pass

def private_json(path):
    path=Path(path)
    if not path.is_absolute() or path.resolve()!=path:raise FixtureError('schema_fixture_custody_invalid')
    for parent in (path,*path.parents):
        if parent.is_symlink():raise FixtureError('schema_fixture_custody_invalid')
    info=path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077 or info.st_nlink!=1 or info.st_size>1048576:raise FixtureError('schema_fixture_custody_invalid')
    return json.loads(path.read_text())

def write(path,value):
    with Path(path).open('x') as output:
        os.chmod(path,0o600);json.dump(value,output,sort_keys=True,indent=2)

def original():
    sys.path.insert(0,str(ROOT/'platform/deployment'))
    import dev,native_cli
    target_path=ROOT/'platform/deployment/environments/kdg-local.json';raw=dev.read(target_path);target=dev.decode(raw)
    native_cli.check_run(ROOT/'platform/deployment/.local/kdg'/RUN,target,raw,RUN)
    run=private_json(SOURCE/'run.json')
    if run['run_id']!=RUN:raise FixtureError('schema_fixture_source_invalid')
    values=private_json(SOURCE/'credentials.json');url=make_url(values['admin_url'])
    if (url.host,url.port,url.database,url.username)!=('127.0.0.1',55482,'postgres','postgres') or url.query or not url.password:raise FixtureError('schema_fixture_source_invalid')
    return url.set(drivername='postgresql',username='supabase_admin'),values

def connect(url,*,readonly=False):
    return psycopg.connect(url.render_as_string(hide_password=False),connect_timeout=5,hostaddr='127.0.0.1',sslmode='disable',gssencmode='disable',passfile='/dev/null',options='-c search_path=pg_catalog -c statement_timeout=10000 -c lock_timeout=2000'+(' -c default_transaction_read_only=on' if readonly else ''))

def old_state(admin,source,exclude_database=None):
    """Dedicated read-only inspection: catalogue and digests, no old script execution."""
    with connect(admin,readonly=True) as c:
        assert c.execute('SHOW transaction_read_only').fetchone()[0]=='on'
        databases=c.execute('SELECT datname,pg_get_userbyid(datdba),datacl::text FROM pg_database WHERE datname<>%s ORDER BY datname',(exclude_database or '',)).fetchall()
        roles=c.execute('SELECT rolname,rolsuper,rolinherit,rolcreaterole,rolcreatedb,rolcanlogin,rolreplication,rolbypassrls,rolconnlimit,rolvaliduntil::text,rolconfig FROM pg_roles WHERE NOT(rolname=ANY(%s)) ORDER BY rolname',(list(ROLES),)).fetchall()
        memberships=c.execute('SELECT roleid,member,grantor,admin_option,inherit_option,set_option FROM pg_auth_members WHERE roleid NOT IN(SELECT oid FROM pg_roles WHERE rolname=ANY(%s)) AND member NOT IN(SELECT oid FROM pg_roles WHERE rolname=ANY(%s)) ORDER BY roleid,member',(list(ROLES),list(ROLES))).fetchall()
    states={}
    # Only previously identified synthetic cases, not unknown databases or Auth tables.
    for name,raw in sorted(source['databases'].items()):
        url=make_url(raw)
        if url.host not in ('127.0.0.1','localhost') or url.port!=55482 or url.query:raise FixtureError('schema_fixture_source_invalid')
        if url.database=='postgres':continue
        if not url.database.startswith('ida_99b7231c0a5b_'):raise FixtureError('schema_fixture_source_invalid')
        with connect(admin.set(database=url.database),readonly=True) as c:
            assert c.execute('SHOW transaction_read_only').fetchone()[0]=='on'
            tables=c.execute("SELECT n.nspname,c.relname,c.relkind,c.relacl::text,pg_get_userbyid(c.relowner),c.relrowsecurity,c.relforcerowsecurity FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN('identity','access','sample') AND c.relkind IN('r','p') ORDER BY n.nspname,c.relname").fetchall()
            data=[]
            for schema,table,*_ in tables:
                expression=sql.SQL("SELECT count(*),md5(COALESCE(string_agg(row_to_json(t)::text,E'\\n' ORDER BY row_to_json(t)::text),'')) FROM {}.{} t").format(sql.Identifier(schema),sql.Identifier(table))
                data.append((schema,table,*c.execute(expression).fetchone()))
            states[name]=dict(catalog=tables,data=data)
    return sha256(json.dumps(dict(databases=databases,roles=roles,memberships=memberships,states=states),sort_keys=True,default=str).encode()).hexdigest()

def prepare():
    admin,source=original();BASE.mkdir(parents=True,exist_ok=True,mode=0o700)
    directory=BASE/('fixture-'+uuid4().hex);directory.mkdir(mode=0o700)
    database='kdg_schema_'+uuid4().hex
    passwords={role:secrets.token_urlsafe(32) for role in ROLES}
    with connect(admin,readonly=True) as c:
        flags=c.execute('SELECT current_user,session_user,rolsuper FROM pg_roles WHERE rolname=current_user').fetchone()
        if flags!=('supabase_admin','supabase_admin',True):raise FixtureError('schema_fixture_admin_invalid')
        if c.execute('SELECT 1 FROM pg_roles WHERE rolname=ANY(%s)',(list(ROLES),)).fetchone():raise FixtureError('schema_fixture_existing_roles_refused')
        if c.execute('SELECT 1 FROM pg_database WHERE datname=%s',(database,)).fetchone():raise FixtureError('schema_fixture_existing_database_refused')
    before=old_state(admin,source,database)
    urls={label:admin.set(database=database,username=role,password=passwords[role]).render_as_string(hide_password=False) for label,role in zip(('migrator','runtime','operator'),ROLES)}
    private=dict(schema_version=1,run_id=RUN,target_id='kdg-local',environment_kind='local_disposable',database=database,urls=urls)
    write(directory/'fixture.json',private)
    write(directory/'planned.json',dict(database=database,roles=ROLES,retained=True,before=before,source_credentials_sha256=sha256((SOURCE/'credentials.json').read_bytes()).hexdigest()))
    with connect(admin) as c:
        for role in ROLES:
            c.execute(sql.SQL('CREATE ROLE {} LOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD {}').format(sql.Identifier(role),sql.Literal(passwords[role])))
    with connect(admin) as c:
        c.autocommit=True
        c.execute(sql.SQL('CREATE DATABASE {} OWNER supabase_admin TEMPLATE template0').format(sql.Identifier(database)))
    with connect(admin.set(database=database)) as c:
        c.execute(sql.SQL('REVOKE ALL ON DATABASE {} FROM PUBLIC').format(sql.Identifier(database)))
        c.execute(sql.SQL('GRANT CONNECT ON DATABASE {} TO {}').format(sql.Identifier(database),sql.SQL(',').join(map(sql.Identifier,ROLES))))
        c.execute('CREATE SCHEMA kdg_capture AUTHORIZATION kdg_capture_migrator')
        c.execute('REVOKE ALL ON SCHEMA kdg_capture FROM PUBLIC')
        c.execute('GRANT USAGE ON SCHEMA kdg_capture TO kdg_capture_runtime,kdg_capture_operator')
        c.execute('CREATE SCHEMA fixture_foreign AUTHORIZATION supabase_admin')
        c.execute('REVOKE ALL ON SCHEMA fixture_foreign FROM PUBLIC')
        c.execute('CREATE TABLE fixture_foreign.sentinel(value integer PRIMARY KEY)')
        c.execute('INSERT INTO fixture_foreign.sentinel VALUES(1)')
        c.execute('CREATE FUNCTION fixture_foreign.sentinel_value() RETURNS integer LANGUAGE sql IMMUTABLE AS $$SELECT 1$$')
        c.execute('REVOKE ALL ON FUNCTION fixture_foreign.sentinel_value() FROM PUBLIC')
    assert old_state(admin,source,database)==before,'schema_fixture_old_state_changed'
    write(directory/'prepared.json',dict(retained=True,database=database,roles=ROLES,before=before,old_state_unchanged=True,fixture_sha256=sha256((directory/'fixture.json').read_bytes()).hexdigest()))
    return directory

def load(path):
    path=Path(path).absolute()
    if path.name!='fixture.json' or path.parent.parent!=BASE or not path.parent.name.startswith('fixture-'):raise FixtureError('schema_fixture_path_invalid')
    value=private_json(path);prepared=private_json(path.with_name('prepared.json'))
    if prepared['fixture_sha256']!=sha256(path.read_bytes()).hexdigest() or value['run_id']!=RUN or value['target_id']!='kdg-local' or value['environment_kind']!='local_disposable':raise FixtureError('schema_fixture_changed')
    for label,role in zip(('migrator','runtime','operator'),ROLES):
        url=make_url(value['urls'][label])
        if (url.drivername,url.host,url.port,url.database,url.username)!=('postgresql','127.0.0.1',55482,value['database'],role) or url.query or not url.password or not __import__('re').fullmatch('kdg_schema_[0-9a-f]{32}',url.database):raise FixtureError('schema_fixture_url_invalid')
    return value,prepared

if __name__=='__main__':
    try:
        if sys.argv[1:]!=['--prepare']:raise FixtureError('schema_fixture_action_invalid')
        print(json.dumps({'prepared':True,'fixture':str(prepare()/'fixture.json')}))
    except Exception:
        print('schema_fixture_preparation_failed',file=sys.stderr);raise SystemExit(1) from None
