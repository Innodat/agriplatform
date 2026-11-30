"""New source-bound E1-CHOICES native/browser/package qualification on a fresh clone.

Imports only repository-owned fixture startup/custody helpers. Retained private files
are explicit synthetic credentials/baselines, never an ignored implementation source.
"""
import argparse,asyncio,hashlib,importlib.util,json,os,secrets,socket,subprocess,sys,uuid,shutil
from pathlib import Path
from datetime import datetime,timezone
import httpx,psycopg
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'services/access'),str(ROOT/'services/access/tests'),str(ROOT/'services/access/identity-migrations'),str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard,RUN
from private_json import read_private_json,write_new_private_json
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def raw(url):return url.replace('postgresql+psycopg:','postgresql:',1)
def private(path,value):write_new_private_json(path,json.loads(json.dumps(value,default=str)))
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]

def bootstrap_choices_roles(admin_url,leave_urls,admin,out,*,reuse_cluster_roles=False):
    """Protected, guarded disposable cluster custody; never adopt foreign roles."""
    custody_path=ROOT/'platform/deployment/.local/e1-choices-role-custody.json'
    if custody_path.exists():
        custody=read_private_json(custody_path)
    else:
        assert not reuse_cluster_roles,'existing_choices_custody_required'
        custody={'leave_operator':secrets.token_urlsafe(40)}
        private(custody_path,custody)
    assert set(custody)=={'leave_operator'}
    with psycopg.connect(raw(admin_url),autocommit=True) as c:
        for role,login in [('leave_command_owner',False),('leave_operator',True)]:
            actual=c.execute("SELECT shobj_description(oid,'pg_authid'),rolcanlogin,rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolinherit,rolreplication FROM pg_roles WHERE rolname=%s",(role,)).fetchone()
            expected=('e1-choices:'+RUN,login,False,False,False,False,False,False)
            if actual is None:
                assert not reuse_cluster_roles,'existing_choices_role_required'
                statement=sql.SQL('CREATE ROLE {} {} NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS NOREPLICATION').format(sql.Identifier(role),sql.SQL('LOGIN' if login else 'NOLOGIN'))
                if login:statement+=sql.SQL(' PASSWORD {}').format(sql.Literal(custody[role]))
                c.execute(statement)
                c.execute(sql.SQL('COMMENT ON ROLE {} IS {}').format(sql.Identifier(role),sql.Literal('e1-choices:'+RUN)))
            else:assert actual==expected,'foreign_choices_role_refused'
        assert c.execute("SELECT count(*) FROM pg_auth_members m JOIN pg_roles r ON r.oid=m.member WHERE r.rolname='leave_operator'").fetchone()[0]==0
        if reuse_cluster_roles:
            assert c.execute("SELECT pg_has_role('leave_owner','leave_command_owner','MEMBER')").fetchone()==(True,),'existing_choices_membership_required'
        else:c.execute('GRANT leave_command_owner TO leave_owner')
        c.execute('GRANT USAGE ON SCHEMA leave TO leave_command_owner,leave_operator')
        c.execute('GRANT CREATE ON SCHEMA leave TO leave_command_owner')
    leave_urls['leave_operator']=admin.set(drivername='postgresql+psycopg',username='leave_operator',password=custody['leave_operator']).render_as_string(hide_password=False)
    private(out/'choices-role-custody.json',{'marker':'e1-choices:'+RUN,'roles':['leave_command_owner','leave_operator'],'operator_owner_membership':False,'protected_setup_only':True})

def verify_choice_review_regressions(admin_url,operator_url,org,actor,out):
    """Focused real-SQL review boundaries, callable without the browser qualifier."""
    import copy,concurrent.futures,time
    import rfc8785,leave_operator
    from draft_choices import resolve_rows
    from psycopg.rows import dict_row
    observed=[]
    def create(code,name,organization=org,target=None):
        return dict(schema_version=1,operation_id=str(uuid.uuid4()),command='leave_type.create',scope=dict(kind='organization',org_id=organization),payload=dict(type_id=target or str(uuid.uuid4()),version_id=str(uuid.uuid4()),code=code,name=name,permitted_modes=['hours'],effective_from='2099-01-01',effective_to=None,expected_absent=True),reason_code='synthetic_fixture',evidence_ref='fixture:choice-review')
    async def operate(body,application_name=None):
        async with await psycopg.AsyncConnection.connect(raw(operator_url),autocommit=True,application_name=application_name or 'e1_choices_review') as c:
            return await leave_operator.execute(c,json.dumps(body,ensure_ascii=False).encode())
    def execute(body):return asyncio.run(operate(body))
    async def outcome(body):
        async with await psycopg.AsyncConnection.connect(raw(operator_url),autocommit=True) as c:return await leave_operator.outcome(c,body['command'],body['operation_id'],body['scope']['org_id'],body['payload']['type_id'])
    def counts():
        with psycopg.connect(raw(admin_url)) as c:return tuple(c.execute('SELECT (SELECT count(*) FROM leave.leave_type),(SELECT count(*) FROM leave.configuration_change),(SELECT count(*) FROM leave.operation_outcome)').fetchone())
    def denied(call):
        try:call()
        except leave_operator.OperationError as e:assert e.code=='access_denied'
        else:raise AssertionError('restricted_choice_authority_bypassed')
    before=counts();null_kind=create('null_scope_'+uuid.uuid4().hex,'Null scope refused');null_kind['scope']['kind']=None
    try:
        with psycopg.connect(raw(operator_url)) as c:c.execute('SELECT leave.execute_command(%s::jsonb,%s)',(json.dumps(null_kind),rfc8785.dumps(null_kind)))
    except psycopg.Error as e:assert e.sqlstate=='22023'
    else:raise AssertionError('null_scope_kind_committed')
    assert counts()==before;observed.append('raw-null-kind-refused-without-domain-event-outcome')
    before=counts();nbsp=create('raw_nbsp_'+uuid.uuid4().hex,'\u00a0Annual\u00a0')
    try:
        with psycopg.connect(raw(operator_url)) as c:c.execute('SELECT leave.execute_command(%s::jsonb,%s)',(json.dumps(nbsp),rfc8785.dumps(nbsp)))
    except psycopg.Error as e:assert e.sqlstate in ('22023','23514')
    else:raise AssertionError('untrimmed_NBSP_configuration_committed')
    assert counts()==before
    normalized=execute(nbsp)
    feff=create('feff_'+uuid.uuid4().hex,'\ufeffAnnual\ufeff');execute(feff)
    for body,expected in ((nbsp,'Annual'),(feff,'\ufeffAnnual\ufeff')):
        with psycopg.connect(raw(admin_url),row_factory=dict_row) as c:
            row=c.execute('SELECT t.id,t.org_id,t.archived_at,t.choice_version_id,t.revision,v.id version_id,v.name,v.permitted_modes,v.published_at FROM leave.leave_type t JOIN leave.leave_type_version v ON v.id=t.choice_version_id WHERE t.id=%s',(body['payload']['type_id'],)).fetchone()
        assert resolve_rows([row],row,org,body['payload']['type_id']).selected.choice.name==expected
    observed.append('SQL-configuration-API-NBSP-normalization-and-FEFF-agreement')
    scoped=str(uuid.uuid4());a,b=str(uuid.uuid4()),str(uuid.uuid4())
    with psycopg.connect(raw(admin_url)) as c:c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id) VALUES(%s,%s,%s)',('leave_operator','leave_type.create',scoped))
    body_b=create('exact_b','Same organization other target',scoped,b);execute(body_b)
    with psycopg.connect(raw(admin_url)) as c:
        c.execute('DELETE FROM leave.operator_authority WHERE login_name=%s AND org_id=%s',('leave_operator',scoped))
        c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id,type_id) VALUES(%s,%s,%s,%s)',('leave_operator','leave_type.create',scoped,a))
    body_a=create('exact_a','Exact target',scoped,a);committed=execute(body_a);assert asyncio.run(outcome(body_a))==committed
    before=counts();denied(lambda:execute(body_b));denied(lambda:asyncio.run(outcome(body_b)));assert counts()==before
    observed.append('non-null-type-A-execute-outcome-and-same-org-type-B-denied-no-effects')
    archive=dict(schema_version=1,operation_id=str(uuid.uuid4()),command='leave_type.archive',scope=dict(kind='organization',org_id=scoped),payload=dict(type_id=a,expected_revision=committed['result']['revision']),reason_code='synthetic_fixture',evidence_ref='fixture:choice-review')
    with psycopg.connect(raw(admin_url)) as c:c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id,type_id) VALUES(%s,%s,%s,%s)',('leave_operator','leave_type.archive',scoped,a))
    # Exercise raw SQL: Python execute intentionally refuses an already-open
    # connection, so it cannot establish this stored-function isolation boundary.
    fresh_target=str(uuid.uuid4());fresh=create('isolation_fresh','Isolation refusal',scoped,fresh_target)
    with psycopg.connect(raw(admin_url)) as c:c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id,type_id) VALUES(%s,%s,%s,%s)',('leave_operator','leave_type.create',scoped,fresh_target))
    isolation_results=[]
    for isolation in ('REPEATABLE READ','SERIALIZABLE','READ UNCOMMITTED'):
        for body in (fresh,archive,body_a):
            before=counts()
            try:
                with psycopg.connect(raw(operator_url)) as c:
                    c.execute('SET TRANSACTION ISOLATION LEVEL '+isolation)
                    c.execute("SELECT set_config('statement_timeout','2000',true),set_config('lock_timeout','1000',true)")
                    c.execute('SELECT leave.execute_command(%s::jsonb,%s)',(json.dumps(body),rfc8785.dumps(body)))
            except psycopg.Error as e:assert e.sqlstate=='22023'
            else:raise AssertionError('nondefault_isolation_command_accepted')
            assert counts()==before
            isolation_results.append(dict(isolation=isolation,command=body['command'],replay=body is body_a,refused_sqlstate='22023',effects_unchanged=True))
        before=counts()
        try:
            with psycopg.connect(raw(operator_url)) as c:
                c.execute('SET TRANSACTION ISOLATION LEVEL '+isolation)
                c.execute("SELECT set_config('statement_timeout','2000',true),set_config('lock_timeout','1000',true)")
                # Establish the caller's snapshot before a separately committed
                # authority deletion, then try to disclose the old receipt.
                c.execute('SELECT count(*) FROM pg_catalog.pg_class')
                with psycopg.connect(raw(admin_url)) as admin_connection:admin_connection.execute('DELETE FROM leave.operator_authority WHERE login_name=%s AND command=%s AND org_id=%s AND type_id=%s',('leave_operator','leave_type.create',scoped,a))
                c.execute('SELECT leave.command_outcome(%s,%s,%s,%s)',(body_a['command'],scoped,a,body_a['operation_id']))
        except psycopg.Error as e:assert e.sqlstate=='22023'
        else:raise AssertionError('nondefault_isolation_stale_outcome_disclosed')
        finally:
            with psycopg.connect(raw(admin_url)) as c:c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id,type_id) VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING',('leave_operator','leave_type.create',scoped,a))
        assert counts()==before
        isolation_results.append(dict(isolation=isolation,command='outcome_after_committed_revocation',refused_sqlstate='22023',effects_unchanged=True))
    private(out/'raw-isolation-regressions.json',dict(status='passed',attempts=isolation_results))
    observed.append('raw-nondefault-isolation-create-archive-replay-and-stale-outcome-refused-without-effects')
    before=counts();application='e1_choices_review_wait_'+uuid.uuid4().hex[:12]
    with psycopg.connect(raw(admin_url)) as locker:
        locker.execute('SELECT id FROM leave.leave_type WHERE id=%s FOR UPDATE',(a,))
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(lambda:asyncio.run(operate(archive,application)))
            try:
                deadline=time.monotonic()+1
                while True:
                    with psycopg.connect(raw(admin_url)) as c:waiting=c.execute("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE application_name=%s AND wait_event_type='Lock')",(application,)).fetchone()[0]
                    if waiting:break
                    if time.monotonic()>=deadline:raise AssertionError('archive_target_lock_not_observed')
                    time.sleep(.01)
                with psycopg.connect(raw(admin_url)) as c:c.execute('DELETE FROM leave.operator_authority WHERE login_name=%s AND command=%s AND org_id=%s AND type_id=%s',('leave_operator','leave_type.archive',scoped,a))
            finally:locker.commit()
            denied(lambda:future.result(timeout=3))
    assert counts()==before
    with psycopg.connect(raw(admin_url)) as c:assert c.execute('SELECT archived_at,revision::text FROM leave.leave_type WHERE id=%s',(a,)).fetchone()==(None,committed['result']['revision'])
    observed.append('bounded-observed-target-lock-revocation-refused-no-domain-event-outcome')
    private(out/'review-boundary-regressions.json',dict(status='passed',checks=observed))
    return dict(checks=observed,feff=feff['payload']['type_id'],normalized=nbsp['payload']['type_id'])

def verify_choices(admin_url,leave_urls,orgs,actor,subjects,apis,targets,frame,out):
    """Actual owner commands, restricted SQL and consuming HTTP; synthetic data only."""
    import copy,concurrent.futures,itertools
    import rfc8785
    sys.path.insert(0,str(ROOT/'apps/leave/api'))
    import leave_operator
    operator_url=raw(leave_urls['leave_operator']);runtime_url=raw(leave_urls['leave_runtime'])
    receipts=[];observations=[];checks=[];command_counter=itertools.count(1)
    command_dir=out/'operator-command-attempts';command_dir.mkdir()
    def envelope(command,payload,org=None):
        return dict(schema_version=1,operation_id=str(uuid.uuid4()),command=command,scope=dict(kind='organization',org_id=org or orgs[0]),payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:choices')
    def create(code,name,modes,org=None,id=None):
        return envelope('leave_type.create',dict(type_id=id or str(uuid.uuid4()),version_id=str(uuid.uuid4()),code=code,name=name,permitted_modes=modes,effective_from='2099-01-01',effective_to='2099-12-31',expected_absent=True),org)
    async def execute_async(body):
        async with await psycopg.AsyncConnection.connect(operator_url,autocommit=True) as c:
            return await leave_operator.execute(c,json.dumps(body,ensure_ascii=False).encode())
    def execute(body):
        index=next(command_counter);private(command_dir/(str(index)+'-intent.json'),{'command':body})
        try:
            value=asyncio.run(execute_async(body));receipts.append(dict(command=body,receipt=value));private(command_dir/(str(index)+'-terminal.json'),{'status':'committed','receipt':value});return value
        except BaseException as e:
            private(command_dir/(str(index)+'-terminal.json'),{'status':'failed','error_id':getattr(e,'code',None),'failure_type':type(e).__name__});raise
    async def lookup_async(body):
        async with await psycopg.AsyncConnection.connect(operator_url,autocommit=True) as c:
            return await leave_operator.outcome(c,body['command'],body['operation_id'],body['scope']['org_id'],body['payload']['type_id'])
    def lookup(body):return asyncio.run(lookup_async(body))
    def failed(call,allowed):
        try:call()
        except leave_operator.OperationError as e:
            assert e.code in allowed,(e.code,allowed);return e.code
        raise AssertionError('expected_operator_failure')
    def http(origin,org,selected=None,query=None,subject=None,expected=200):
        params={} if query is None else query
        if selected is not None:params['selected_type_id']=selected
        r=httpx.get(origin+f'/v1/organizations/{org}/draft-choices',params=params,headers={'Authorization':'Bearer '+(subject or subjects[0])['access_token']},timeout=12,trust_env=False)
        assert r.status_code==expected,(r.status_code,expected)
        assert r.headers.get('cache-control')=='private, no-store'
        return r.json()
    with psycopg.connect(raw(admin_url)) as c:
        c.execute('INSERT INTO leave.operator_principal(login_name,executor_actor_id) VALUES(%s,%s)',('leave_operator',actor))
        for org in orgs:
            for cmd in ('leave_type.create','leave_type.archive'):
                c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id,type_id) VALUES(%s,%s,%s,NULL)',('leave_operator',cmd,org))
    for origin in apis:
        assert http(origin,orgs[0])=={'choices':[],'next_cursor':None,'selected':{'status':'not_requested'}}
        assert http(origin,orgs[0],str(uuid.uuid4()))['selected']=={'status':'obsolete'}
    checks.append('real-HTTP-empty-configuration-explicit-selected-not-requested-and-obsolete')
    ids={'annual':'00000000-0000-4000-8000-000000000001','sick':'00000000-0000-4000-8000-000000000002','family':'00000000-0000-4000-8000-000000000003','beyond':'f0000000-0000-4000-8000-000000000001'}
    initial=create('annual','Annual',['full_days','half_day','hours'],id=ids['annual'])
    first=execute(initial);assert first['result']['disposition']=='created'
    assert execute(initial)==first and lookup(initial)==first
    changed=copy.deepcopy(initial);changed['reason_code']='setup_correction'
    failed(lambda:execute(changed),{'operation_payload_mismatch','operation_conflict'})
    unresolved=copy.deepcopy(initial);unresolved['operation_id']=str(uuid.uuid4());assert lookup(unresolved)=={'operation_id':unresolved['operation_id'],'status':'unresolved'}
    concurrent_body=create('sick','Sick',['half_day','hours'],id=ids['sick'])
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:asyncio.run(execute_async(concurrent_body)),range(2)))
    assert results[0]==results[1];receipts.append(dict(command=concurrent_body,receipt=results[0]))
    execute(create('family_responsibility','Family Responsibility',['full_days','half_day','hours'],id=ids['family']))
    execute(create('beyond','Selected beyond first page',['hours'],id=ids['beyond']))
    # All seven nonempty subsets; no today-based policy inference despite2099 applicability.
    subsets=[]
    for size in (1,2,3):
        for modes in itertools.combinations(['full_days','half_day','hours'],size):
            body=create('subset_'+str(len(subsets)),'Permitted subset '+str(len(subsets)),list(modes),id='20000000-0000-4000-8000-'+format(len(subsets)+1,'012x'));execute(body);subsets.append(dict(type_id=body['payload']['type_id'],modes=list(modes)))
    for index in range(96):
        execute(create('page_'+str(index),'Page example '+str(index),['full_days'],id=str(uuid.UUID('10000000-0000-4000-8000-'+format(index+1,'012x')))))
    unicode_body=create('unicode','Congé 😀 "plain" \\ label',['hours','full_days'],id='30000000-0000-4000-8000-000000000001')
    execute(unicode_body)
    # Fingerprint bytes independently bound at the SQL boundary, not only by CLI parser.
    forged=create('forged','Forged canonical document',['hours'])
    try:
        with psycopg.connect(operator_url) as c:
            c.execute('SELECT leave.execute_command(%s::jsonb,%s)',(json.dumps(forged),rfc8785.dumps({**forged,'reason_code':'setup_correction'})))
    except psycopg.Error as e:assert e.sqlstate=='22023'
    else:raise AssertionError('forged_canonical_bytes_accepted')
    for field,value in [('name','bad\u0085name'),('name','bad\u007fname'),('permitted_modes',['hours','hours'])]:
        invalid=create('invalid_'+uuid.uuid4().hex,'Invalid scalar fixture',['hours'])
        invalid['payload'][field]=value
        try:
            with psycopg.connect(operator_url) as c:
                c.execute('SELECT leave.execute_command(%s::jsonb,%s)',(json.dumps(invalid),rfc8785.dumps(invalid)))
        except psycopg.Error as e:assert e.sqlstate in ('22023','23514')
        else:raise AssertionError('raw_SQL_invalid_configuration_accepted')
    numeric_version=create('numeric_version','Non JCS version',['hours']);numeric_version['schema_version']=1.0
    non_jcs=json.dumps(numeric_version,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    try:
        with psycopg.connect(operator_url) as c:c.execute('SELECT leave.execute_command(%s::jsonb,%s)',(json.dumps(numeric_version),non_jcs))
    except psycopg.Error as e:assert e.sqlstate in ('22023','23514')
    else:raise AssertionError('non_JCS_numeric_version_accepted')
    checks.append('restricted-operator-all-mode-subsets-Unicode-canonical-binding-replay-concurrent-once')
    review=verify_choice_review_regressions(admin_url,operator_url,orgs[0],actor,out);checks.extend(review['checks'])
    for origin in apis:
        assert http(origin,orgs[0],review['feff'])['selected']['choice']['name']=='\ufeffAnnual\ufeff'
        assert http(origin,orgs[0],review['normalized'])['selected']['choice']['name']=='Annual'
    with psycopg.connect(raw(admin_url)) as c:
        for body in (initial,concurrent_body):
            assert c.execute('SELECT count(*) FROM leave.operation_outcome WHERE operation_id=%s',(body['operation_id'],)).fetchone()==(1,)
            assert c.execute('SELECT count(*) FROM leave.configuration_change WHERE operation_id=%s',(body['operation_id'],)).fetchone()==(1,)
        c.execute('UPDATE leave.operator_principal SET enabled=false WHERE login_name=%s',('leave_operator',))
    failed(lambda:lookup(initial),{'access_denied'});failed(lambda:execute(initial),{'access_denied'})
    with psycopg.connect(raw(admin_url)) as c:c.execute('UPDATE leave.operator_principal SET enabled=true WHERE login_name=%s',('leave_operator',))
    with psycopg.connect(raw(admin_url)) as c:c.execute('DELETE FROM leave.operator_authority WHERE login_name=%s AND command=%s AND org_id=%s',('leave_operator','leave_type.create',orgs[0]))
    failed(lambda:lookup(initial),{'access_denied'})
    with psycopg.connect(raw(admin_url)) as c:c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id,type_id) VALUES(%s,%s,%s,NULL)',('leave_operator','leave_type.create',orgs[0]))
    wrong=create('wrong_org','Wrong scope',['hours'],org=str(uuid.uuid4()))
    failed(lambda:execute(wrong),{'access_denied'})
    # Required-history failure aborts domain change and outcome in the same transaction.
    rollback=create('rollback','Rollback fixture',['hours'])
    with psycopg.connect(raw(admin_url)) as c:
        c.execute("CREATE FUNCTION leave.fixture_fail_event() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'synthetic_event_failure'; END $$")
        c.execute('CREATE TRIGGER fixture_fail_event BEFORE INSERT ON leave.configuration_change FOR EACH ROW EXECUTE FUNCTION leave.fixture_fail_event()')
    try:failed(lambda:execute(rollback),{'operation_unavailable','command_invalid'})
    finally:
        with psycopg.connect(raw(admin_url)) as c:c.execute('DROP TRIGGER fixture_fail_event ON leave.configuration_change');c.execute('DROP FUNCTION leave.fixture_fail_event()')
    with psycopg.connect(raw(admin_url)) as c:
        assert c.execute('SELECT count(*) FROM leave.leave_type WHERE id=%s',(rollback['payload']['type_id'],)).fetchone()==(0,)
        assert c.execute('SELECT count(*) FROM leave.operation_outcome WHERE operation_id=%s',(rollback['operation_id'],)).fetchone()==(0,)
    checks.append('current-operator-principal-command-scope-and-outcome-authority-atomic-history-rollback')
    # Exercise the protected adapter itself, not only its underlying SQL functions.
    cli_dir=out/'cli-private';cli_dir.mkdir(mode=0o700)
    target_document=dict(schema_version=1,owner='leave',environment_kind='local_disposable',run_id=RUN,database=frame['database'],database_url=leave_urls['leave_operator'],environment_target_ref='platform/deployment/environments/leave-local.json',target_sha256=hashlib.sha256((ROOT/'platform/deployment/environments/leave-local.json').read_bytes()).hexdigest())
    target_path=cli_dir/'target.json';private(target_path,target_document)
    cli_results=[]
    def cli(target,arguments,status=0,code=None):
        result=subprocess.run([sys.executable,str(target/'api/operator_cli.py'),*map(str,arguments)],env={'PATH':'/usr/bin:/bin','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,timeout=20)
        assert result.returncode==status,('cli_exit',result.returncode,status)
        value=json.loads(result.stdout)
        if code is not None:assert value=={'code':code}
        assert result.stderr==b''
        cli_results.append(dict(target=str(target),exit_code=result.returncode,result=value));return value
    for index,target in enumerate(targets):
        body=create('cli_'+str(index),'CLI example '+str(index),['hours'],id='40000000-0000-4000-8000-'+format(index+1,'012x'))
        path=cli_dir/('command-'+str(index)+'.json');private(path,body)
        committed=cli(target,['execute','--target',target_path,'--command-file',path]);assert committed['status']=='committed'
        assert cli(target,['outcome','--target',target_path,'--command',body['command'],'--operation-id',body['operation_id'],'--org-id',orgs[0],'--type-id',body['payload']['type_id']])==committed
        assert cli(target,['execute','--target',target_path,'--command-file',path])==committed
        cli(target,['execute','--target',target_path,'--command-file',path,'--actor-id',actor],2,'command_invalid')
        for label,invalid in [('wrong-database',{**target_document,'database':'unrelated_database'}),('runtime-credential',{**target_document,'database_url':leave_urls['leave_runtime']})]:
            invalid_path=cli_dir/(label+'-'+str(index)+'.json');private(invalid_path,invalid)
            cli(target,['execute','--target',invalid_path,'--command-file',path],2,'leave_operator_target_invalid')
    private(out/'cli-adapter-results.json',cli_results)
    checks.append('maintained-fresh-protected-CLI-commit-outcome-replay-actor-spoof-wrong-target-runtime-refusal')
    foreign=create('foreign','Foreign scoped label',['hours'],org=orgs[1]);execute(foreign)
    archived=create('archived','Archived label',['full_days']);created=execute(archived)
    archive=envelope('leave_type.archive',dict(type_id=archived['payload']['type_id'],expected_revision=created['result']['revision']))
    archive_result=execute(archive);assert execute(archive)==archive_result and lookup(archive)==archive_result
    assert int(archive_result['result']['revision'])==int(created['result']['revision'])+1
    stale=envelope('leave_type.archive',archive['payload']);failed(lambda:execute(stale),{'operation_conflict'})
    duplicate=create('archived','Do not reuse archived code',['hours']);failed(lambda:execute(duplicate),{'operation_conflict'})
    for origin in apis:
        page=http(origin,orgs[0],ids['beyond']);assert len(page['choices'])==100 and page['next_cursor'] and page['selected']['status']=='available'
        assert page['selected']['choice']['type_id']==ids['beyond'] and ids['beyond'] not in [x['type_id'] for x in page['choices']]
        second=http(origin,orgs[0],ids['beyond'],{'cursor':page['next_cursor']});all_choices=page['choices']+second['choices'];assert second['next_cursor'] is None
        assert [x['type_id'] for x in all_choices]==sorted(x['type_id'] for x in all_choices)
        for subset in subsets:assert next(x for x in all_choices if x['type_id']==subset['type_id'])['permitted_modes']==subset['modes']
        for selected in (str(uuid.uuid4()),foreign['payload']['type_id'],archived['payload']['type_id']):assert http(origin,orgs[0],selected)['selected']=={'status':'obsolete'}
        for query in ({'cursor':'bad'},{'unknown':'x'},{'cursor':page['next_cursor']}):
            http(origin,orgs[1] if 'cursor'in query and query['cursor']!='bad' else orgs[0],query=query,expected=422)
        http(origin,orgs[0],query=[('selected_type_id',ids['annual']),('selected_type_id',ids['annual'])],expected=422)
        http(origin,str(uuid.uuid4()),expected=403)
        http(origin,orgs[0],subject=subjects[2],expected=403)
        observations.append(dict(origin=origin,first_page=page,second_page=second))
    checks.append('real-current-HTTP-100-plus-lookahead-selected-beyond-page-foreign-archive-safe-denial')
    with psycopg.connect(runtime_url) as c:
        assert c.execute('SELECT session_user,current_user').fetchone()==('leave_runtime','leave_runtime')
        c.execute("SELECT set_config('app.mode','own_read',true)")
        assert c.execute('SELECT count(*) FROM leave.leave_type').fetchone()==(0,)
        for org in ('',str(uuid.uuid4()),'malformed',orgs[0]):
            c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.mode','own_read',true)",(org,))
            rows=c.execute('SELECT DISTINCT org_id FROM leave.leave_type').fetchall();assert rows==([(uuid.UUID(orgs[0]),)] if org==orgs[0] else [])
    forbidden=['INSERT INTO leave.leave_type(id) VALUES(gen_random_uuid())','UPDATE leave.leave_type SET choice_version_id=NULL','SELECT * FROM leave.configuration_change','SELECT * FROM leave.operation_outcome','SELECT * FROM identity.users','CREATE TABLE leave.forbidden(id int)','SET ROLE leave_command_owner']
    for role in ('leave_runtime','leave_operator'):
        for query in forbidden:
            try:
                with psycopg.connect(raw(leave_urls[role])) as c:c.execute(query)
            except psycopg.Error as e:assert e.sqlstate=='42501',('unexpected_denial_state',role,e.sqlstate)
            else:raise AssertionError('forbidden_role_query_accepted:'+role)
    # Protected alternate paths must still obey immutable/publication/scope constraints.
    for query,params in [
        ('UPDATE leave.leave_type_version SET name=%s WHERE id=%s',('changed',initial['payload']['version_id'])),
        ('UPDATE leave.leave_type SET choice_version_id=%s WHERE id=%s',(foreign['payload']['version_id'],initial['payload']['type_id'])),
        ('DELETE FROM leave.leave_type WHERE id=%s',(initial['payload']['type_id'],)),
        ('UPDATE leave.configuration_change SET reason_code=%s WHERE operation_id=%s',('changed',initial['operation_id'])),
    ]:
        try:
            with psycopg.connect(raw(admin_url)) as c:c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,));c.execute(query,params)
        except psycopg.Error:pass
        else:raise AssertionError('structural_choice_guard_failed')
    with psycopg.connect(raw(admin_url)) as c:
        assert c.execute('SELECT count(*) FROM leave.leave_type_version WHERE leave_type_id=%s',(archived['payload']['type_id'],)).fetchone()==(1,)
    unpublished_type,unpublished_version=str(uuid.uuid4()),str(uuid.uuid4())
    try:
        with psycopg.connect(raw(admin_url)) as c:
            c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,))
            c.execute('INSERT INTO leave.leave_type(id,org_id,code) VALUES(%s,%s,%s)',(unpublished_type,orgs[0],'unpublished_guard'))
            c.execute('INSERT INTO leave.leave_type_version(id,org_id,leave_type_id,version_number,name,permitted_modes,effective_from) VALUES(%s,%s,%s,1,%s,%s,%s)',(unpublished_version,orgs[0],unpublished_type,'Unpublished guard',['hours'],'2099-01-01'))
            c.execute('UPDATE leave.leave_type SET choice_version_id=%s WHERE id=%s',(unpublished_version,unpublished_type))
    except psycopg.Error as e:assert e.sqlstate=='23514'
    else:raise AssertionError('unpublished_pointer_accepted')
    checks.append('original-runtime-RLS-no-raw-writes-evidence-owner-escalation-and-structural-integrity')
    private(out/'choice-command-receipts.json',receipts);private(out/'choice-http-observations.json',observations);private(out/'choice-verification.json',dict(status='passed',checks=checks))
    return dict(**ids,foreign=foreign['payload']['type_id'],archived=archived['payload']['type_id'],checks=checks)

def main(args):
    os.umask(0o077);guard();out=Path(args.output).resolve()/'native';assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-choices') and not out.exists();out.mkdir(parents=True,mode=0o700)
    targets=[Path(args.first).resolve(),Path(args.second).resolve()];previous=Path(args.previous).resolve()
    assert targets[0]==ROOT/'apps/leave' and targets[1].is_relative_to(ROOT/'platform/deployment/.local/e1-choices') and previous.is_relative_to(ROOT/'platform/deployment/.local/e1-choices')
    infra=module('_choices_provider_setup',ROOT/'apps/pts/tests/integration_fixture.py')
    fixture=infra.Fixture.__new__(infra.Fixture);fixture.out=out;fixture.nonce=uuid.uuid4().hex;fixture.containers=[];fixture.processes=[];fixture.checks=[];fixture.refresh_cleanup_reference=False
    fixture.session_owner=module('_choices_session_setup',ROOT/'services/access/tests/qualify_current_session.py');fixture.guard=guard
    def target_sources():
        return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for t in targets for folder in ('api','web/src','web/scripts','deployment') for p in sorted((t/folder).rglob('*')) if p.is_file() and not any(v in ('.venv','__pycache__','.pytest_cache','runtime-bundle') for v in p.relative_to(t).parts)}
    source_before=target_sources();private(out/'targets-before.json',source_before)
    result={'status':'incomplete','checks':fixture.checks,'scope':'fresh synthetic choices only','restricted_logins':{},'shutdown':None}
    def save():
        (out/'result.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
    def command(label,argv,cwd=ROOT,environment=None,expected=0,umask=-1):
        result['phase']=label;save()
        r=subprocess.run(list(map(str,argv)),cwd=cwd,env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1',**(environment or {})},capture_output=True,timeout=300,umask=umask)
        (out/(label+'.log')).write_bytes(r.stdout+r.stderr);private(out/(label+'.json'),{'argv':list(map(str,argv)),'exit_code':r.returncode,'output_sha256':hashlib.sha256(r.stdout+r.stderr).hexdigest()});assert r.returncode==expected,label+'_failed';return r
    def start(path,env,label):
        chosen=port();log=open(out/(label+'.log'),'xb');p=subprocess.Popen([str(path/'.venv/bin/python') if (path/'.venv/bin/python').exists() else sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(chosen),'--no-access-log','--log-level','warning'],cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**env},stdout=log,stderr=log);fixture.processes.append((p,log));origin='http://127.0.0.1:'+str(chosen);fixture.wait(origin);return origin
    save()
    try:
        # Genuine provider startup and owner migration setup only. No historical
        # adoption/profile/current-session qualification suite is invoked.
        fixture.provider();frame=fixture.frame;urls={name:make_url(value).set(drivername='postgresql+psycopg').render_as_string(hide_password=False) for name,value in frame['urls'].items()};subjects=fixture.subjects
        result['fixture_inputs']={'source_template_database':frame['template'],'provider_setup_evidence':str(fixture.provider_out.relative_to(ROOT)),'auth_baseline':json.loads((fixture.provider_out/'provider-baseline-source.json').read_text())}
        import identity_operator,access_operator
        receipts=[]
        with psycopg.connect(raw(urls['admin'])) as c:
            orgs=[str(r[0]) for r in c.execute('SELECT id FROM identity.org ORDER BY id LIMIT 2')];assert len(orgs)==2
            executor=str(c.execute("SELECT executor_actor_id FROM identity.operator_principals WHERE database_login='identity_operator'").fetchone()[0]);access_executor=str(c.execute("SELECT executor_actor_id FROM access.operator_principals WHERE database_login='access_operator'").fetchone()[0])
        def operate(owner,kind,payload,org=None):
            body=dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':org} if org else {'kind':'platform'},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:leave-choices:'+fixture.nonce)
            e=create_engine(urls[owner+'_operator'],hide_parameters=True)
            try:
                with e.connect() as c:r=(identity_operator if owner=='identity' else access_operator).execute(c,json.dumps(body).encode())
            finally:e.dispose()
            from dataclasses import asdict
            receipts.append(dict(owner=owner,command=body,receipt=asdict(r)));return r
        for index,subject in enumerate(subjects):
            person=str(uuid.uuid4());actor=str(uuid.uuid4());subject.update(person_id=person,actor_id=actor)
            with psycopg.connect(raw(urls['identity'])) as c:
                for kind in ('account_actor.ensure','person.create','account.link_person'):
                    c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator',%s,'platform',%s,true,%s,%s) ON CONFLICT DO NOTHING",(uuid.uuid4(),kind,subject['account'] if kind!='person.create' else None,executor,executor))
            operate('identity','account_actor.ensure',dict(account_id=subject['account'],actor_id=actor,display_name='Synthetic choices account',expected_absent=True))
            operate('identity','person.create',dict(person_id=person,expected_absent=True));operate('identity','account.link_person',dict(account_id=subject['account'],person_id=person,actor_id=actor,expected_absent=True))
            for org in orgs:
                with psycopg.connect(raw(urls['identity'])) as c:c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,org_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator','membership.join','organization',%s,%s,true,%s,%s)",(uuid.uuid4(),org,subject['account'],executor,executor))
                membership=str(operate('identity','membership.join',dict(account_id=subject['account'],expected_previous_membership_id=None,is_owner=False),org).result.target.membership_id);subject.setdefault('memberships',{})[org]=membership
                with psycopg.connect(raw(urls['access'])) as c:
                    for kind in ('grant.assign','grant.revoke'):c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'access_operator',%s,'organization',%s,'leave',%s,true,%s,%s)",(uuid.uuid4(),kind,org,subject['account'],access_executor,access_executor))
                for permission in ('leave.request.own.read','leave.request.own.manage'):
                    if index<2:operate('access','grant.assign',dict(account_id=subject['account'],membership_id=membership,permission=permission,expected_absent=True),org)
        for org,name in zip(orgs,('Synthetic charitable organization','Synthetic for-profit organization')):
            with psycopg.connect(raw(urls['identity'])) as c:c.execute('UPDATE identity.org SET name=%s WHERE id=%s',(name,org))
            with psycopg.connect(raw(urls['access'])) as c:
                c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,enabled,created_by,updated_by) VALUES(%s,'access_operator','organization_application.configure','organization',%s,'leave',true,%s,%s) ON CONFLICT DO NOTHING",(uuid.uuid4(),org,access_executor,access_executor))
            with psycopg.connect(raw(urls['admin'])) as c:current=c.execute("SELECT enabled,revision FROM access.organization_applications WHERE org_id=%s AND app_id='leave'",(org,)).fetchone()
            if not current or not current[0]:operate('access','organization_application.configure',dict(app_id='leave',enabled=True,**({'expected_revision':str(current[1])} if current else {'expected_absent':True})),org)
        custody=read_private_json(ROOT/'platform/deployment/.local/e1-a1-role-custody.json');admin=make_url(urls['admin'])
        leave_urls={role:admin.set(drivername='postgresql+psycopg',username=role,password=custody[role]).render_as_string(hide_password=False) for role in ('leave_runtime','leave_migrator')}
        with psycopg.connect(raw(urls['admin']),autocommit=True) as c:
            for role in ('leave_owner','leave_migrator','leave_runtime'):
                assert c.execute("SELECT shobj_description(oid,'pg_authid'),rolsuper,rolbypassrls,rolcreatedb,rolcreaterole FROM pg_roles WHERE rolname=%s",(role,)).fetchone()==('e1-a1:'+RUN,False,False,False,False)
            c.execute('CREATE SCHEMA leave AUTHORIZATION leave_owner');c.execute('GRANT USAGE,CREATE ON SCHEMA leave TO leave_migrator');c.execute('GRANT USAGE ON SCHEMA leave TO leave_runtime')
            c.execute('CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA public');c.execute('GRANT USAGE ON SCHEMA public TO leave_owner,people_migrator')
            c.execute('CREATE SCHEMA people AUTHORIZATION people_migrator')
        bootstrap_choices_roles(urls['admin'],leave_urls,admin,out)
        # Ordinary controlled previous0003 → head and repeat; no custom ledger parser.
        migration_env={'LEAVE_MIGRATION_DATABASE_URL':leave_urls['leave_migrator']}
        command('previous0003',[sys.executable,previous/'api/migrate.py'],previous/'api',migration_env)
        command('people-migrate',[sys.executable,ROOT/'services/people/migrate.py'],ROOT/'services/people',{'PEOPLE_MIGRATION_DATABASE_URL':urls['people_migrator']})
        for index,target in enumerate(targets):command('choices-migrate-'+str(index),[sys.executable,target/'api/migrate.py'],target/'api',migration_env)
        command('restricted-migration-refused',[sys.executable,targets[0]/'api/migrate.py'],targets[0]/'api',{'LEAVE_MIGRATION_DATABASE_URL':leave_urls['leave_runtime']},1)
        with psycopg.connect(raw(urls['admin'])) as c:
            assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone()==('0004_draft_choices',)
            c.execute('REVOKE CREATE ON SCHEMA leave FROM leave_command_owner')
        fixture.checks.append('controlled-previous0003-upgrade-repeat-and-runtime-migration-refusal')
        sys.path.insert(0,str(ROOT/'platform/deployment'));from release import coordinate
        activated=[]
        def rejected(owner):raise RuntimeError('qualified_restricted_migration_failure')
        blocked=coordinate(['leave'],rejected,lambda:activated.append(True),lambda value:None);assert not blocked['activated'] and not activated
        private(out/'failed-activation.json',blocked)

        access_key,session_key,pref_key,people_key,people_access_key,setup_key,directory_key=[secrets.token_urlsafe(40) for _ in range(7)]
        origins=['http://127.0.0.1:'+str(port()) for _ in targets]
        # Transparent /auth/v1 proxy supplies SDK CORS only; all Auth replies are real.
        proxy=out/'proxy';proxy.mkdir();(proxy/'main.py').write_text('''from fastapi import FastAPI,Request
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
import httpx
app=FastAPI(docs_url=None,openapi_url=None)
app.add_middleware(CORSMiddleware,allow_origins='''+repr(origins)+''',allow_methods=['GET','POST','PUT','OPTIONS'],allow_headers=['authorization','apikey','content-type','x-client-info','x-supabase-api-version'])
@app.get('/health')
async def health():return {'status':'ok'}
@app.api_route('/auth/v1/{path:path}',methods=['GET','POST','PUT','OPTIONS'])
async def proxy(path:str,request:Request):
 async with httpx.AsyncClient(timeout=5,trust_env=False) as client:
  response=await client.request(request.method,'''+repr(frame['origin'])+'''+ '/'+path,params=request.query_params,content=await request.body(),headers={k:v for k,v in request.headers.items() if k.lower() in ('authorization','apikey','content-type')})
 return Response(response.content,status_code=response.status_code,headers={k:v for k,v in response.headers.items() if k.lower() in ('content-type','cache-control')})
''');auth=start(proxy,{},'auth-proxy')
        session_url=admin.set(drivername='postgresql+psycopg',username=fixture.session_owner.RUNTIME,password=fixture.session_roles[fixture.session_owner.RUNTIME]).render_as_string(hide_password=False)
        preferences=make_url(read_private_json(ROOT/'.local/leave-id-b-20261026/review-language-native-private.json')['runtime_url']).set(database=frame['database']).render_as_string(hide_password=False)
        access_env=dict(ACCESS_DATABASE_URL=urls['runtime'],CAPABILITY_ACCESS_DATABASE_URL=urls['runtime'],LEAVE_SERVICE_KEY=access_key,LEAVE_CURRENT_SESSION_SERVICE_KEY=session_key,IDENTITY_PREFERENCES_SERVICE_KEY=pref_key,IDENTITY_PREFERENCES_DATABASE_URL=preferences,PEOPLE_SERVICE_KEY=people_access_key,PEOPLE_SETUP_SERVICE_KEY=setup_key,PEOPLE_SETUP_ORG_IDS=','.join(orgs),PEOPLE_SETUP_DATABASE_URL=urls['setup'],DIRECTORY_SERVICE_KEY=directory_key,SUPABASE_URL=auth,SUPABASE_ANON_KEY=infra.mint(frame['secret'],frame['issuer'],aud='authenticated',role='anon'),IDENTITY_CURRENT_SESSION_DATABASE_URL=raw(session_url),IDENTITY_CURRENT_SESSION_AUTH_URL=frame['origin'],IDENTITY_CURRENT_SESSION_ISSUER=frame['issuer'],IDENTITY_CURRENT_SESSION_AUDIENCE='authenticated',IDENTITY_CURRENT_SESSION_POLICY='supabase-auth-2.197.0-default')
        access=start(ROOT/'services/access',access_env,'access')
        people=start(ROOT/'services/people',dict(PEOPLE_DATABASE_URL=urls['people_runtime'],PEOPLE_ACCESS_ORIGIN=access,PEOPLE_ACCESS_SERVICE_KEY=people_access_key,PEOPLE_LEAVE_SERVICE_KEY=people_key,PEOPLE_LEAVE_ORG_IDS=','.join(orgs)),'people')
        # Provision employment through its existing protected owner command and
        # actual Access reference HTTP before any People write transaction.
        # Owner command imports remain isolated in the subprocess below.
        # Import by subprocess to keep owner module names isolated from Access.
        provisioning=out/'provision.py';provisioning.write_text('''import asyncio,json,sys,psycopg
from pathlib import Path
sys.path.insert(0,'''+repr(str(ROOT/'services/people'))+''')
from people_operator import execute
from access_client import AccessClient
f=json.loads(Path(sys.argv[1]).read_text())
async def run():
 for body in f['commands']:
  async with await psycopg.AsyncConnection.connect(f['url']) as c:await execute(c,json.dumps(body).encode(),AccessClient(f['access'],f['key']))
asyncio.run(run())
''')
        employment_commands=[]
        for org in orgs:
            for index,subject in enumerate(subjects[:2]):
                employment=str(uuid.uuid4());subject.setdefault('employments',{})[org]=employment
                with psycopg.connect(raw(urls['admin'])) as c:
                    c.execute('INSERT INTO people.operator_principal(login_name,executor_actor_id) VALUES(%s,%s) ON CONFLICT DO NOTHING',('people_operator',executor))
                    for kind in ('employment.create','employment.period_add'):c.execute('INSERT INTO people.operator_authority(id,login_name,command,org_id,person_id) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),'people_operator',kind,org,subject['person_id']))
                for kind,payload in [('employment.create',dict(employment_id=employment,person_id=subject['person_id'],expected_absent=True)),('employment.period_add',dict(employment_id=employment,period_id=str(uuid.uuid4()),start_date='2020-01-01',end_date=None if index==0 else '2020-01-02',expected_revision='1'))]:employment_commands.append(dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':org},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:choices'))
        private(out/'people-commands-private.json',dict(commands=employment_commands,url=raw(urls['people_operator']),access=access,key=setup_key));command('people-provision',[sys.executable,provisioning,out/'people-commands-private.json'])
        profiles={}
        with psycopg.connect(raw(urls['admin'])) as c:
            c.execute("SELECT set_config('app.actor_id',%s,true)",(executor,))
            for org in orgs:
                profile=str(uuid.uuid4());profiles[org]=profile
                c.execute('INSERT INTO leave.work_profile(id,org_id,display_name) VALUES(%s,%s,%s)',(profile,org,'Synthetic work profile'))
                c.execute('INSERT INTO leave.work_profile_version(id,org_id,profile_id,effective_from,work_timezone) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),org,profile,'2020-01-01T00:00:00Z','Africa/Johannesburg'))
                c.execute('INSERT INTO leave.organization_settings(org_id,default_profile_id) VALUES(%s,%s)',(org,profile))
        api_env=dict(LEAVE_DATABASE_URL=leave_urls['leave_runtime'],LEAVE_ACCESS_ORIGIN=access,LEAVE_SERVICE_KEY=access_key,LEAVE_CURRENT_SESSION_SERVICE_KEY=session_key,LEAVE_PREFERENCES_SERVICE_KEY=pref_key,LEAVE_PEOPLE_ORIGIN=people,LEAVE_PEOPLE_SERVICE_KEY=people_key)
        apis=[start(t/'api',api_env,'leave-'+str(i)) for i,t in enumerate(targets)]
        # The previous Context source must still serve its read after additive upgrade.
        old=start(previous/'api',api_env,'previous-context-service')
        response=httpx.get(old+f'/v1/organizations/{orgs[0]}/me/draft-context',headers={'Authorization':'Bearer '+subjects[0]['access_token']},timeout=12,trust_env=False)
        assert response.status_code==200 and response.json()['status']=='ready'
        fixture.checks.append('previous-Context-read-compatible-after-additive-choices-upgrade')
        result['phase']='choices-native';save()
        choice_data=verify_choices(urls['admin'],leave_urls,orgs,executor,subjects,apis,targets,frame,out)
        fixture.checks.extend(choice_data['checks'])
        directory=start(ROOT/'services/app-directory',dict(ACCESS_URL=access,DIRECTORY_SERVICE_KEY=directory_key,APP_PUBLISH_LEAVE='true',APP_URL_LEAVE=origins[0]+'/',CORS_ORIGINS=json.dumps(origins),SUPABASE_URL=auth,SUPABASE_ANON_KEY=access_env['SUPABASE_ANON_KEY']),'directory')
        for index,target in enumerate(targets):
            config=out/('vite-'+str(index)+'.mjs');config.write_text('import base from '+json.dumps(str(target/'web/vite.config.ts'))+';import {mergeConfig} from '+json.dumps(str(target/'web/node_modules/vite/dist/node/index.js'))+';export default mergeConfig(await base({command:"serve",mode:"development"}),{root:'+json.dumps(str(target/'web'))+',server:{port:'+origins[index].rsplit(':',1)[1]+',proxy:{"/api":{target:'+json.dumps(apis[index])+',rewrite:path=>path.slice(4)}}}});')
            log=open(out/('vite-'+str(index)+'.log'),'xb');p=subprocess.Popen([args.node,target/'web/node_modules/vite/bin/vite.js','--config',config],cwd=target/'web',env={'PATH':str(Path(args.node).parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':auth,'VITE_LEAVE_AUTH_ANON_KEY':access_env['SUPABASE_ANON_KEY'],'VITE_LEAVE_DIRECTORY_ORIGIN':directory},stdout=log,stderr=log);fixture.processes.append((p,log));fixture.wait(origins[index],'/')
        private(out/'browser-private.json',dict(origins=origins,subjects=subjects[:2],orgs=orgs,auth_url=auth,anon_key=access_env['SUPABASE_ANON_KEY'],choices=choice_data,result=str(out/'browser-result.json')))
        command('browser',[args.node,ROOT/'platform/builder-cli/scripts/leave-choices-browser.mjs',out/'browser-private.json'])
        fixture.checks.append('maintained-and-fresh-real-rendered-browser-choices')
        # Package isolated copies of both final owners; verify clean imports,
        # source provenance and nonroot Docker health with no runtime credentials.
        for index,target in enumerate(targets):
            package=out/('package-'+str(index));owner=package/'apps/leave';shutil.copytree(target/'api',owner/'api',ignore=shutil.ignore_patterns('.venv','__pycache__','.pytest_cache','runtime-bundle'));shutil.copytree(target/'deployment',owner/'deployment');api=owner/'api'
            command('package-'+str(index),[sys.executable,api/'package_production.py','--python',sys.executable,'--uv',args.uv,'--cache',args.cache],api,umask=0o022)
            production=api/'runtime-bundle/python/bin/python3.15'
            command('package-verify-'+str(index),[production,api/'verify_bundle.py','--root',api,'--bundle',api/'runtime-bundle'],api)
            command('package-import-'+str(index),[production,'-c',"import main,draft_choices,leave_operator; assert '/v1/organizations/{org_id}/draft-choices' in main.app.openapi()['paths']"],api,{'PYTHONPATH':str(api/'runtime-bundle/site-packages')})
            tag='e1-choices-runtime:'+fixture.nonce+'-'+str(index);command('image-build-'+str(index),['docker','build','-f','apps/leave/deployment/Dockerfile','-t',tag,'.'],package)
            migration_tag='e1-choices-migrations:'+fixture.nonce+'-'+str(index)
            command('migration-image-build-'+str(index),['docker','build','-f','apps/leave/deployment/Migrations.Dockerfile','-t',migration_tag,'.'],package)
            command('migration-image-head-'+str(index),['docker','run','--rm','--network','none','--read-only','--entrypoint','/opt/python/bin/python3.15',migration_tag,'-c',"from alembic.script import ScriptDirectory;from alembic.config import Config;assert ScriptDirectory.from_config(Config('/srv/alembic.ini')).get_current_head()=='0004_draft_choices'"])
            command('migration-image-no-credential-'+str(index),['docker','run','--rm','--network','none','--read-only',migration_tag],expected=1)
            container=command('image-start-'+str(index),['docker','run','-d','--network','none','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges',tag]).stdout.decode().strip();fixture.containers.append(container)
            command('image-verify-'+str(index),['docker','exec',container,'/opt/python/bin/python3.15','-c',"import os,main,draft_choices,time,urllib.request;assert os.getuid()==65532;time.sleep(1);assert urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=5).status==200"])
        fixture.checks.append('maintained-fresh-offline-package-provenance-production-choices-import-nonroot-health')
        private(out/'provisioning-private.json',dict(receipts=receipts,subjects=subjects,profiles=profiles,database=frame['database'],urls=urls,leave_urls=leave_urls));private(out/'targets-after.json',target_sources());assert target_sources()==source_before,'target_sources_changed';result['status']='passed'
    except BaseException as error:
        result['status']='failed';result['failure_type']=type(error).__name__;raise
    finally:
        result['shutdown']=fixture.finish();save()
    assert result['status']=='passed' and all(not s.get('forced',False) for s in result['shutdown'])
    print(json.dumps({'status':'passed','checks':len(fixture.checks),'evidence':str(out/'result.json')}))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('output','first','second','previous','node','uv','cache'):p.add_argument('--'+name,required=True)
    main(p.parse_args())
