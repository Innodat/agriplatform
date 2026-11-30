"""D1 qualification: new Auth/HTTP/PG/browser checks; existing helpers supply custody only."""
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
from leave_choices_native_fixture import bootstrap_choices_roles

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def raw(url):return url.replace('postgresql+psycopg:','postgresql:',1)
def private(path,value):write_new_private_json(path,json.loads(json.dumps(value,default=str)))
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]

def verify_manage_loss_replay(admin_url,apis,subject,org,draft,command,original,saved,operate):
    """Actual owner grant transition and current HTTP replay/read/new-write checks."""
    def request(api,suffix,method='GET',body=None):
        return httpx.request(method,api+f'/v1/organizations/{org}'+suffix,json=body,headers={'Authorization':'Bearer '+subject['access_token']},timeout=13,trust_env=False)
    with psycopg.connect(raw(admin_url)) as c:
        grant=c.execute("SELECT id,revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.manage' AND revoked_at IS NULL",(org,subject['account'])).fetchone()
        before=c.execute('SELECT revision,input FROM leave.draft WHERE id=%s',(draft,)).fetchone()
        count=c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()[0]
    assert grant and before[1]==saved
    revoked=operate('access','grant.revoke',dict(grant_id=grant[0],account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.manage',expected_revision=str(grant[1])),org)
    try:
        for api in apis:
            context=request(api,'/me/draft-context?draft_context_version=1')
            assert context.status_code==200 and context.json()['editability']=={'status':'read_only','reason':'permission_missing'}
            replay=request(api,'/me/draft/start','POST',command)
            assert replay.status_code==200 and replay.json()==original
            current=request(api,'/drafts/'+draft)
            assert current.status_code==200 and current.json()['input']==saved and current.json()['revision']==str(before[0])
            assert current.json()['editability']=={'status':'read_only','reason':'permission_missing'}
            denied=request(api,'/me/draft/start','POST',dict(operation_id=str(uuid.uuid4()),expected_scope_generation=original['result']['scope_generation']))
            assert denied.status_code==403 and denied.json()['error_id']=='access_denied'
        with psycopg.connect(raw(admin_url)) as c:
            assert c.execute('SELECT revision,input FROM leave.draft WHERE id=%s',(draft,)).fetchone()==before
            assert c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()==(count,)
    finally:
        operate('access','grant.assign',dict(account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.manage',expected_revision=revoked.result.revision),org)
    return {'status':'passed','current_read_only_verified':True,'identical_original_acknowledgement':True,'input_revision_and_receipt_count_unchanged':True,'new_operation_denied':True,'management_restored_by_owner_command':True}

def verify_drafts(admin_url,leave_urls,orgs,actor,subjects,apis,targets,frame,out,operate):
    import concurrent.futures,threading,time,copy
    from psycopg.rows import dict_row
    checks=[];subject=subjects[0];org=orgs[0];employment=subject['employments'][org]
    def req(api,path,method='GET',body=None,subject=subject,organization=org):
        response=httpx.request(method,api+f'/v1/organizations/{organization}'+path,json=body,headers={'Authorization':'Bearer '+subject['access_token']},timeout=13,trust_env=False)
        assert response.headers['cache-control']=='private, no-store';return response
    def command(generation='0'):return dict(operation_id=str(uuid.uuid4()),expected_scope_generation=generation)
    def count(table):
        with psycopg.connect(raw(admin_url)) as c:return c.execute('SELECT count(*) FROM leave.'+table).fetchone()[0]
    def scope(c,organization=org,employee=employment,who=subject['actor_id']):
        c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.employment_id',%s,true),set_config('app.mode','own_write',true)",(organization,who,employee))
    runtime=raw(leave_urls['leave_runtime'])
    for api in apis:
        r=req(api,'/me/draft-context?draft_context_version=1');assert r.status_code==200 and r.json()['active_draft'] is None and r.json()['scope_generation']=='0'
        legacy=req(api,'/me/draft-context');assert legacy.status_code==200 and 'active_draft' not in legacy.json()
    assert count('draft')==count('draft_scope')==count('operation_receipt')==0
    checks.append('maintained-fresh-versioned-context-no-write-and-legacy-strict-client')
    # Actual simultaneous clients hit independent API processes and the first-scope race.
    commands=[command(),command()];barrier=threading.Barrier(2)
    def start(index):barrier.wait();return req(apis[index],'/me/draft/start','POST',commands[index])
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(start,range(2)))
    assert all(r.status_code==200 for r in results),[(r.status_code,r.text) for r in results]
    values=[r.json() for r in results];draft=values[0]['result']['draft_id'];assert values[1]['result']['draft_id']==draft
    assert {v['result']['disposition'] for v in values}=={'created','resumed'} and count('draft')==1 and count('draft_scope')==1 and count('operation_receipt')==2
    checks.append('genuine-concurrent-first-start-one-active-draft-two-atomic-outcomes')
    r=req(apis[0],'/drafts/'+draft);assert r.status_code==200;empty=r.json()['input'];assert empty['leave_type_id'] is None and empty['duration_mode'] is None
    # Controlled history seed: D1 has no save endpoint. The test installs a saved
    # input state through the existing attributed owner row boundary, explicitly.
    saved=copy.deepcopy(empty);saved['note']='Synthetic saved <note> retained';saved['full_days']['start']['text']='24/09/'
    with psycopg.connect(runtime) as c:
        scope(c);c.execute('UPDATE leave.draft SET input=%s::jsonb,revision=revision+1 WHERE id=%s',(json.dumps(saved),draft))
    for api in apis:
        resumed=req(api,'/me/draft/start','POST',command());assert resumed.status_code==200 and resumed.json()['result']['disposition']=='resumed' and resumed.json()['result']['revision']=='2'
        current=req(api,'/drafts/'+draft);assert current.json()['input']==saved and current.json()['revision']=='2'
    original=req(apis[1],'/me/draft/start','POST',commands[0]);assert original.json()==values[0]
    mismatch=req(apis[0],'/me/draft/start','POST',{**commands[0],'expected_scope_generation':'1'});assert mismatch.status_code==409 and mismatch.json()['error_id']=='operation_mismatch'
    unresolved=req(apis[0],'/operations/'+str(uuid.uuid4()));assert unresolved.json()['status']=='unresolved' and set(unresolved.json())=={'operation_id','status'}
    with psycopg.connect(raw(admin_url),row_factory=dict_row) as c:
        rows=c.execute('SELECT * FROM leave.operation_receipt').fetchall()
        assert all(len(r['fingerprint'])==32 and r['observation']['kind']=='effective' and 'note' not in json.dumps(r['observation']) and 'input' not in r['result'] for r in rows)
        assert all(str(r['created_by'])==subject['actor_id'] for r in rows)
    checks.append('saved-input-unchanged-resume-original-replay-mismatch-unresolved-and-compact-attribution')
    authority_transition=verify_manage_loss_replay(admin_url,apis,subject,org,draft,commands[0],values[0],saved,operate)
    private(out/'manage-loss-replay.json',authority_transition)
    checks.append('genuine-own-manage-loss-keeps-own-read-original-replay-saved-input-and-new-operation-denial')
    # Change only this newly guarded disposable database's default, so actual
    # API connections (not merely an unrelated test session) read non-UTC stamps.
    clone=make_url(admin_url).database
    assert clone==frame['database']
    with psycopg.connect(raw(admin_url),autocommit=True) as c:c.execute(sql.SQL("ALTER DATABASE {} SET TimeZone TO 'Pacific/Honolulu'").format(sql.Identifier(clone)))
    try:
        with psycopg.connect(runtime) as c:
            scope(c);assert c.execute('SHOW TimeZone').fetchone()==('Pacific/Honolulu',)
            stamp=c.execute('SELECT updated_at FROM leave.draft WHERE id=%s',(draft,)).fetchone()[0]
            assert stamp.utcoffset().total_seconds()==-36000
        assert req(apis[0],'/drafts/'+draft).json()['updated_at'].endswith('+00:00')
    finally:
        with psycopg.connect(raw(admin_url),autocommit=True) as c:c.execute(sql.SQL('ALTER DATABASE {} RESET TimeZone').format(sql.Identifier(clone)))
    checks.append('non-UTC-database-stamp-projected-as-UTC')
    # Close history, advance generation and seed replacement, without adding a D3 API.
    with psycopg.connect(runtime) as c:
        scope(c);c.execute("UPDATE leave.draft SET state='discarded',input=NULL,revision=revision+1 WHERE id=%s",(draft,));c.execute('UPDATE leave.draft_scope SET generation=generation+1 WHERE org_id=%s AND employment_id=%s',(org,employment))
    replacement=req(apis[0],'/me/draft/start','POST',command('1'));assert replacement.status_code==200;replacement_id=replacement.json()['result']['draft_id'];assert replacement_id!=draft
    assert req(apis[1],'/me/draft/start','POST',commands[0]).json()==values[0]
    closed=req(apis[1],'/drafts/'+draft);assert closed.json()['state']=='discarded' and 'input' not in closed.json()
    outdated=req(apis[0],'/me/draft/start','POST',command());assert outdated.status_code==409 and outdated.json()['details']=={'current_scope_generation':'1'}
    with psycopg.connect(runtime) as c:scope(c);c.execute('UPDATE leave.draft SET input=%s::jsonb,revision=revision+1 WHERE id=%s',(json.dumps(saved),replacement_id))
    try:
        with psycopg.connect(runtime) as c:scope(c);c.execute("UPDATE leave.draft SET state='active',input=%s::jsonb,revision=revision+1 WHERE id=%s",(json.dumps(empty),draft))
    except psycopg.Error as error:assert error.sqlstate=='P0001'
    else:raise AssertionError('closed_draft_resurrected')
    checks.append('closed-history-replay-original-target-payload-absence-unseen-old-generation-and-replacement')
    waiting=command('1')
    with psycopg.connect(runtime) as locker:
        scope(locker);locker.execute('SELECT generation FROM leave.draft_scope WHERE org_id=%s AND employment_id=%s FOR UPDATE',(org,employment))
        started=time.monotonic();busy=req(apis[0],'/me/draft/start','POST',waiting);elapsed=time.monotonic()-started
        assert busy.status_code==503 and elapsed<3
        assert req(apis[1],'/operations/'+waiting['operation_id']).json()['status']=='unresolved'
    assert req(apis[1],'/me/draft/start','POST',waiting).status_code==200
    checks.append('actual-coordination-lock-deadline-rollback-unresolved-and-original-retry')
    # New scope: required receipt failure rolls creation and its scope back together.
    org2=orgs[1];emp2=subject['employments'][org2]
    before=tuple(count(t) for t in ('draft_scope','draft','operation_receipt'));failed=command()
    with psycopg.connect(raw(admin_url)) as c:
        c.execute("CREATE FUNCTION leave.fixture_reject_receipt() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN RAISE EXCEPTION 'fixture_required_evidence_failed';END$$")
        c.execute('CREATE TRIGGER fixture_receipt BEFORE INSERT ON leave.operation_receipt FOR EACH ROW EXECUTE FUNCTION leave.fixture_reject_receipt()')
    try:
        r=req(apis[0],'/me/draft/start','POST',failed,organization=org2);assert r.status_code==503
        assert tuple(count(t) for t in ('draft_scope','draft','operation_receipt'))==before
    finally:
        with psycopg.connect(raw(admin_url)) as c:c.execute('DROP TRIGGER fixture_receipt ON leave.operation_receipt');c.execute('DROP FUNCTION leave.fixture_reject_receipt()')
    assert req(apis[0],'/operations/'+failed['operation_id'],organization=org2).json()['status']=='unresolved'
    retry=req(apis[1],'/me/draft/start','POST',failed,organization=org2);assert retry.status_code==200
    checks.append('required-receipt-failure-atomic-rollback-and-identical-original-retry')
    # Null/shape constraints and immutable evidence under the actual restricted login.
    with psycopg.connect(runtime) as c:
        scope(c)
        for broken in ({}, {**empty,'note':None}, {**empty,'full_days':{**empty['full_days'],'start':{'text':'','format':None}}}):
            assert c.execute('SELECT leave.draft_input_valid(%s::jsonb)',(json.dumps(broken),)).fetchone()==(False,)
        assert c.execute("SELECT leave.draft_observation_valid('{}',%s,%s),leave.draft_observation_valid('{\"kind\":null}',%s,%s)",(org,employment,org,employment)).fetchone()==(False,False)
        assert c.execute("SELECT leave.draft_receipt_result_valid('{}','start',%s,1)",(draft,)).fetchone()==(False,)
    for setup,statement,params in [
        (None,'SELECT count(*) FROM leave.draft',()),
        (('malformed',employment),'SELECT count(*) FROM leave.draft',()),
        ((org,str(uuid.uuid4())),'SELECT count(*) FROM leave.draft',())]:
        with psycopg.connect(runtime) as c:
            if setup:scope(c,*setup)
            assert c.execute(statement,params).fetchone()==(0,)
    for statement in ('UPDATE leave.operation_receipt SET command=command','DELETE FROM leave.operation_receipt','CREATE TABLE leave.forbidden(id int)','SELECT * FROM identity.org','SELECT * FROM people.employment','SELECT * FROM leave.alembic_version','SET ROLE leave_owner'):
        try:
            with psycopg.connect(runtime) as c:scope(c);c.execute(statement)
        except psycopg.Error as error:assert error.sqlstate=='42501',(statement,error.sqlstate)
        else:raise AssertionError('restricted_boundary_bypassed:'+statement)
    checks.append('actual-runtime-missing-malformed-wrong-scope-RLS-DDL-owner-ledger-evidence-denials-and-null-shape')
    with psycopg.connect(raw(admin_url)) as c:
        profile=c.execute('SELECT id FROM leave.work_profile WHERE org_id=%s',(org,)).fetchone()[0]
    with psycopg.connect(raw(admin_url)) as guard_conn:
        guard_conn.execute("SELECT pg_advisory_xact_lock_shared(hashtextextended('leave.timezone.configuration',0))")
        try:
            with psycopg.connect(raw(admin_url)) as writer:
                writer.execute("SET LOCAL lock_timeout='100ms'");writer.execute("SELECT set_config('app.actor_id',%s,true)",(actor,));writer.execute('UPDATE leave.work_profile SET display_name=display_name WHERE id=%s',(profile,))
        except psycopg.Error as error:assert error.sqlstate=='55P03'
        else:raise AssertionError('configuration_guard_bypassed_without_org_GUC')
    checks.append('actual-no-org-config-writer-contends-before-row-locks-with-dated-guard')
    # Missing timezone alone uses tagged discovery and still permits start/resume.
    with psycopg.connect(raw(admin_url)) as c:
        c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,));c.execute('UPDATE leave.organization_settings SET default_profile_id=NULL WHERE org_id=%s',(org2,))
    undated=req(apis[0],'/me/draft/start','POST',command(),organization=org2);assert undated.status_code==200
    with psycopg.connect(raw(admin_url)) as c:
        observed=c.execute('SELECT observation FROM leave.operation_receipt WHERE operation_id=%s',(undated.json()['operation_id'],)).fetchone()[0]
        assert observed['kind']=='discovery' and observed['has_periods'] is True and 'as_of_date' not in observed and 'timezone' not in observed
    ended=req(apis[0],'/me/draft/start','POST',command(),subject=subjects[1]);assert ended.status_code==403 and ended.json()['error_id']=='leave.draft_read_only'
    inaccessible=req(apis[0],'/drafts/'+replacement_id,subject=subjects[1]);assert inaccessible.status_code==404
    checks.append('undated-discovery-nonblocking-timezone-ended-read-only-and-other-employee-nondisclosure')
    private(out/'draft-native-result.json',dict(status='passed',checks=checks,concurrent_results=values,closed=closed.json(),replacement=replacement_id,saved_input_seed='controlled attributed SQL fixture; no D2 claim'))
    return dict(checks=checks,draft_id=replacement_id,note=saved['note'],closed_draft_id=draft)

def main(args):
    os.umask(0o077);guard();out=Path(args.output).resolve()/'native';assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-d1') and not out.exists();out.mkdir(parents=True,mode=0o700)
    targets=[Path(args.first).resolve(),Path(args.second).resolve()];previous=Path(args.previous).resolve()
    assert targets[0]==ROOT/'apps/leave' and targets[1].is_relative_to(ROOT/'platform/deployment/.local/e1-d1') and previous.is_relative_to(ROOT/'platform/deployment/.local/e1-d1')
    infra=module('_drafts_provider_setup',ROOT/'apps/pts/tests/integration_fixture.py')
    fixture=infra.Fixture.__new__(infra.Fixture);fixture.out=out;fixture.nonce=uuid.uuid4().hex;fixture.containers=[];fixture.processes=[];fixture.checks=[];fixture.refresh_cleanup_reference=False
    fixture.session_owner=module('_drafts_session_setup',ROOT/'services/access/tests/qualify_current_session.py');fixture.guard=guard
    def target_sources():
        return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for t in targets for folder in ('api','web/src','web/scripts','deployment') for p in sorted((t/folder).rglob('*')) if p.is_file() and not any(v in ('.venv','__pycache__','.pytest_cache','runtime-bundle') for v in p.relative_to(t).parts)}
    source_before=target_sources();private(out/'targets-before.json',source_before)
    result={'status':'incomplete','checks':fixture.checks,'scope':'fresh synthetic D1 only','restricted_logins':{},'shutdown':None}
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
        # Ordinary controlled previous0004 → head and repeat; no custom ledger parser.
        migration_env={'LEAVE_MIGRATION_DATABASE_URL':leave_urls['leave_migrator']}
        command('previous0004',[sys.executable,previous/'api/migrate.py'],previous/'api',migration_env)
        command('people-migrate',[sys.executable,ROOT/'services/people/migrate.py'],ROOT/'services/people',{'PEOPLE_MIGRATION_DATABASE_URL':urls['people_migrator']})
        for index,target in enumerate(targets):command('drafts-migrate-'+str(index),[sys.executable,target/'api/migrate.py'],target/'api',migration_env)
        command('restricted-migration-refused',[sys.executable,targets[0]/'api/migrate.py'],targets[0]/'api',{'LEAVE_MIGRATION_DATABASE_URL':leave_urls['leave_runtime']},1)
        with psycopg.connect(raw(urls['admin'])) as c:
            assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone()==('0005_drafts',)
            c.execute('REVOKE CREATE ON SCHEMA leave FROM leave_command_owner')
        fixture.checks.append('controlled-previous0004-upgrade-repeat-and-runtime-migration-refusal')
        sys.path.insert(0,str(ROOT/'platform/deployment'));from release import coordinate
        activated=[]
        failed_owner=out/'failed-release/apps/leave/api'
        shutil.copytree(targets[0]/'api',failed_owner,ignore=shutil.ignore_patterns('.venv','__pycache__','.pytest_cache','runtime-bundle'))
        (failed_owner/'migrations/versions/0006_fixture_failure.py').write_text("from alembic import op\nrevision='0006_fixture_failure'\ndown_revision='0005_drafts'\nbranch_labels=None\ndepends_on=None\ndef upgrade():\n op.execute('CREATE TABLE leave.fixture_failed_migration(id int)')\n raise RuntimeError('fixture_migration_failed')\n")
        def rejected(owner):command('actual-failed-migration',[sys.executable,failed_owner/'migrate.py'],failed_owner,migration_env)
        blocked=coordinate(['leave'],rejected,lambda:activated.append(True),lambda value:None);assert not blocked['activated'] and not activated
        with psycopg.connect(raw(urls['admin'])) as c:
            assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone()==('0005_drafts',)
            assert c.execute("SELECT to_regclass('leave.fixture_failed_migration')").fetchone()==(None,)
        command('reconciled-migration-repeat',[sys.executable,targets[0]/'api/migrate.py'],targets[0]/'api',migration_env)
        private(out/'failed-activation.json',blocked)
        fixture.checks.append('actual-failed-DDL-rollback-blocked-activation-and-explicit-reconciled-retry')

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
        # The previous Choices0004 source must still serve its read after D1 upgrade.
        old=start(previous/'api',api_env,'previous-context-service')
        response=httpx.get(old+f'/v1/organizations/{orgs[0]}/me/draft-context',headers={'Authorization':'Bearer '+subjects[0]['access_token']},timeout=12,trust_env=False)
        assert response.status_code==200 and response.json()['status']=='ready'
        fixture.checks.append('previous-Choices0004-read-compatible-after-additive-D1-upgrade')
        result['phase']='drafts-native';save()
        choice_data=verify_drafts(urls['admin'],leave_urls,orgs,executor,subjects,apis,targets,frame,out,operate)
        fixture.checks.extend(choice_data['checks'])
        private(out/'races-private.json',dict(api=str(targets[0]/'api'),environment=api_env,org=orgs[0],employment=subjects[0]['employments'][orgs[0]],subject=subjects[0],admin=urls['admin'],result=str(out/'races-result.json')))
        command('source-and-midnight-races',[sys.executable,ROOT/'platform/builder-cli/scripts/leave_drafts_races.py',out/'races-private.json'],environment={'PYTHONPATH':str(ROOT/'platform/builder-cli/examples/owner-fixtures')})
        fixture.checks.append('real-HTTP-reprepare-after-injected-source-change-and-local-midnight')
        private(out/'review-baseline-private.json',dict(urls=urls,leave_urls=leave_urls,database=frame['database']))
        directory=start(ROOT/'services/app-directory',dict(ACCESS_URL=access,DIRECTORY_SERVICE_KEY=directory_key,APP_PUBLISH_LEAVE='true',APP_URL_LEAVE=origins[0]+'/',CORS_ORIGINS=json.dumps(origins),SUPABASE_URL=auth,SUPABASE_ANON_KEY=access_env['SUPABASE_ANON_KEY']),'directory')
        for index,target in enumerate(targets):
            config=out/('vite-'+str(index)+'.mjs');config.write_text('import base from '+json.dumps(str(target/'web/vite.config.ts'))+';import {mergeConfig} from '+json.dumps(str(target/'web/node_modules/vite/dist/node/index.js'))+';export default mergeConfig(await base({command:"serve",mode:"development"}),{root:'+json.dumps(str(target/'web'))+',server:{port:'+origins[index].rsplit(':',1)[1]+',proxy:{"/api":{target:'+json.dumps(apis[index])+',rewrite:path=>path.slice(4)}}}});')
            log=open(out/('vite-'+str(index)+'.log'),'xb');p=subprocess.Popen([args.node,target/'web/node_modules/vite/bin/vite.js','--config',config],cwd=target/'web',env={'PATH':str(Path(args.node).parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':auth,'VITE_LEAVE_AUTH_ANON_KEY':access_env['SUPABASE_ANON_KEY'],'VITE_LEAVE_DIRECTORY_ORIGIN':directory},stdout=log,stderr=log);fixture.processes.append((p,log));fixture.wait(origins[index],'/')
        private(out/'browser-private.json',dict(origins=origins,subjects=subjects[:2],orgs=orgs,auth_url=auth,anon_key=access_env['SUPABASE_ANON_KEY'],choices=choice_data,result=str(out/'browser-result.json')))
        command('browser',[args.node,ROOT/'platform/builder-cli/scripts/leave-drafts-browser.mjs',out/'browser-private.json'])
        fixture.checks.append('maintained-and-fresh-real-rendered-browser-drafts')
        # Package isolated copies of both final owners; verify clean imports,
        # source provenance and nonroot Docker health with no runtime credentials.
        for index,target in enumerate(targets):
            package=out/('package-'+str(index));owner=package/'apps/leave';shutil.copytree(target/'api',owner/'api',ignore=shutil.ignore_patterns('.venv','__pycache__','.pytest_cache','runtime-bundle'));shutil.copytree(target/'deployment',owner/'deployment');api=owner/'api'
            command('package-'+str(index),[sys.executable,api/'package_production.py','--python',sys.executable,'--uv',args.uv,'--cache',args.cache],api,umask=0o022)
            production=api/'runtime-bundle/python/bin/python3.15'
            command('package-verify-'+str(index),[production,api/'verify_bundle.py','--root',api,'--bundle',api/'runtime-bundle'],api)
            command('package-import-'+str(index),[production,'-c',"import main,drafts,command_fingerprint; assert '/v1/organizations/{org_id}/me/draft/start' in main.app.openapi()['paths']"],api,{'PYTHONPATH':str(api/'runtime-bundle/site-packages')})
            tag='e1-d1-runtime:'+fixture.nonce+'-'+str(index);command('image-build-'+str(index),['docker','build','-f','apps/leave/deployment/Dockerfile','-t',tag,'.'],package)
            migration_tag='e1-d1-migrations:'+fixture.nonce+'-'+str(index)
            command('migration-image-build-'+str(index),['docker','build','-f','apps/leave/deployment/Migrations.Dockerfile','-t',migration_tag,'.'],package)
            command('migration-image-head-'+str(index),['docker','run','--rm','--network','none','--read-only','--entrypoint','/opt/python/bin/python3.15',migration_tag,'-c',"from alembic.script import ScriptDirectory;from alembic.config import Config;assert ScriptDirectory.from_config(Config('/srv/alembic.ini')).get_current_head()=='0005_drafts'"])
            command('migration-image-no-credential-'+str(index),['docker','run','--rm','--network','none','--read-only',migration_tag],expected=1)
            container=command('image-start-'+str(index),['docker','run','-d','--network','none','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges',tag]).stdout.decode().strip();fixture.containers.append(container)
            command('image-verify-'+str(index),['docker','exec',container,'/opt/python/bin/python3.15','-c',"import os,main,drafts,time,urllib.request;assert os.getuid()==65532;time.sleep(1);assert urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=5).status==200"])
        fixture.checks.append('maintained-fresh-offline-package-provenance-production-drafts-import-nonroot-health')
        private(out/'provisioning-private.json',dict(receipts=receipts,subjects=subjects,profiles=profiles,database=frame['database'],urls=urls,leave_urls=leave_urls));private(out/'targets-after.json',target_sources());assert target_sources()==source_before,'target_sources_changed';result['local_checks_complete']=True
    except BaseException as error:
        result['status']='failed';result['failure_type']=type(error).__name__;raise
    finally:
        result['shutdown']=fixture.finish();save()
    # Clone-based regressions run after owned service/provider shutdown: active
    # source-database pools must not obstruct CREATE DATABASE TEMPLATE.
    try:
        assert result.get('local_checks_complete') and all(not s.get('forced',False) for s in result['shutdown'])
        focused=ROOT/'.local/e1-d1'/('review-consuming-'+fixture.nonce)
        command('review-boundaries-isolation-and-receipt',[sys.executable,ROOT/'platform/builder-cli/scripts/leave_drafts_guard_check.py','--baseline',out/'review-baseline-private.json','--output',focused,'--review-cases','--isolation-case','--preexisting-d1'])
        fixture.checks.append('actual-runtime-boundary-waits-commit-window-isolation-and-numeric-receipt-regressions')
        command('bookmarked-draft-retry',[args.node,ROOT/'platform/builder-cli/scripts/leave-drafts-bookmark-retry.mjs',ROOT/'.local/e1-d1'/('bookmark-consuming-'+fixture.nonce)])
        fixture.checks.append('rendered-bookmarked-draft-Retry-preserves-target-without-start')
        result['status']='passed';save()
    except BaseException as error:
        result['status']='failed';result['failure_type']=type(error).__name__;save();raise
    print(json.dumps({'status':'passed','checks':len(fixture.checks),'evidence':str(out/'result.json')}))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('output','first','second','previous','node','uv','cache'):p.add_argument('--'+name,required=True)
    main(p.parse_args())
