"""D2-A qualification: real Auth/HTTP/PG save/read and images; no browser acceptance."""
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

def verify_populated_draft_migration(admin_url,leave_urls,previous,target,out,command):
    """Actual0005 data must be validated before0006 release activation."""
    sys.path.insert(0,str(ROOT/'platform/deployment'));from release import coordinate
    from psycopg.types.json import Jsonb
    checks=[];admin=make_url(admin_url)
    for label,version in [('invalid-float',1.0),('valid-integer',1)]:
        name='idb_88a737ddad7b_d2pop_'+uuid.uuid4().hex[:8]
        report={'status':'incomplete','case':label,'database_created':False,'database_dropped':False}
        scoped=admin.set(database=name).render_as_string(hide_password=False)
        migration=make_url(leave_urls['leave_migrator']).set(database=name).render_as_string(hide_password=False)
        runtime=make_url(leave_urls['leave_runtime']).set(database=name).render_as_string(hide_password=False)
        try:
            with psycopg.connect(raw(admin_url),autocommit=True) as c:
                c.execute(sql.SQL('CREATE DATABASE {} TEMPLATE template0').format(sql.Identifier(name)))
                report['database_created']=True
            with psycopg.connect(raw(scoped),autocommit=True) as c:
                c.execute('CREATE SCHEMA leave AUTHORIZATION leave_owner')
                c.execute('GRANT USAGE,CREATE ON SCHEMA leave TO leave_migrator,leave_command_owner')
                c.execute('GRANT USAGE ON SCHEMA leave TO leave_runtime,leave_operator')
                c.execute('CREATE EXTENSION btree_gist WITH SCHEMA public')
                c.execute('GRANT USAGE ON SCHEMA public TO leave_owner')
            environment={'LEAVE_MIGRATION_DATABASE_URL':migration}
            command('populated-'+label+'-previous0005',[sys.executable,previous/'api/migrate.py'],previous/'api',environment)
            org,employment,draft,creator,updater=[str(uuid.uuid4()) for _ in range(5)]
            date=lambda text='':{'text':text,'format':'dmy_numeric_v1'}
            value={'input_version':1,'leave_type_id':None,'duration_mode':None,'full_days':{'start':date('24/09/'),'end':date()},'half_day':{'date':date()},'hours':{'date':date(),'duration':{'text':'1.','format':'decimal_hours_dot_v1'}},'note':' Synthetic migration e\u0301 😀 input '}
            # Explicit predecessor history through its real restricted writer and
            # attribution/revision triggers, including0005's accepted float value.
            with psycopg.connect(raw(runtime)) as c:
                c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.employment_id',%s,true),set_config('app.mode','own_write',true)",(org,creator,employment))
                c.execute('INSERT INTO leave.draft_scope(org_id,employment_id,generation) VALUES(%s,%s,0)',(org,employment))
                c.execute("INSERT INTO leave.draft(id,org_id,employment_id,revision,state,input) VALUES(%s,%s,%s,1,'active',%s)",(draft,org,employment,Jsonb(value)))
                value['input_version']=version
                c.execute("SELECT set_config('app.actor_id',%s,true)",(updater,))
                c.execute('UPDATE leave.draft SET input=%s,revision=revision+1 WHERE id=%s',(Jsonb(value),draft))
            def snapshot():
                with psycopg.connect(raw(scoped)) as c:
                    revision=c.execute('SELECT version_num FROM leave.alembic_version').fetchone()[0]
                    rows=c.execute('SELECT row_to_json(d)::text,row_to_json(s)::text FROM leave.draft d JOIN leave.draft_scope s USING(org_id,employment_id) WHERE d.id=%s',(draft,)).fetchone()
                    content=c.execute("SELECT input->>'input_version',revision,created_by,updated_by FROM leave.draft WHERE id=%s",(draft,)).fetchone()
                    return revision,rows,content
            before=snapshot();assert before[0]=='0005_drafts'
            assert before[2]==('1.0' if label=='invalid-float' else '1',2,uuid.UUID(creator),uuid.UUID(updater))
            activated=[]
            def upgrade(owner):
                command('populated-'+label+'-actual0006',[sys.executable,target/'api/migrate.py'],target/'api',environment)
                return {'revision':'0006_draft_input_version'}
            release=coordinate(['leave'],upgrade,lambda:activated.append(True))
            after=snapshot()
            report.update(release=release,before_revision=before[0],after_revision=after[0],draft_revision=after[2][1],input_version_text=after[2][0],input_revision_attribution_and_scope_unchanged=after[1:]==before[1:],before_data_sha256=hashlib.sha256(json.dumps(before[1],ensure_ascii=False).encode()).hexdigest(),after_data_sha256=hashlib.sha256(json.dumps(after[1],ensure_ascii=False).encode()).hexdigest())
            assert after[1:]==before[1:],'populated_predecessor_data_changed'
            if label=='invalid-float':
                assert not release['activated'] and not activated and release['owners']['leave']['status']=='failed','invalid_predecessor_activated'
                assert after[0]=='0005_drafts','failed0006_advanced_predecessor'
                checks.append('populated0005-float-input-blocks-actual0006-activation-retains-revision-and-data')
            else:
                assert release['activated'] and activated==[True] and after[0]=='0006_draft_input_version'
                checks.append('populated0005-integer-input-upgrades-with-exact-input-revision-and-attribution')
            report['status']='passed'
        except BaseException as error:
            report.update(status='failed',failure_type=type(error).__name__);raise
        finally:
            try:
                if report['database_created']:
                    with psycopg.connect(raw(admin_url),autocommit=True) as c:c.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(name)))
                    report['database_dropped']=True
            finally:private(out/('populated-'+label+'-migration.json'),report)
    return checks

def verify_input(admin_url,leave_urls,orgs,actor,subjects,apis,targets,frame,out,operate):
    import concurrent.futures,threading,time,copy
    from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
    from psycopg.types.json import Jsonb
    checks=[];subject=subjects[0];org=orgs[0];employment=subject['employments'][org]
    runtime=raw(leave_urls['leave_runtime'])
    def req(api,path,method='GET',body=None,subject=subject,organization=org,content=None):
        options={'content':content} if content is not None else {'json':body}
        response=httpx.request(method,api+f'/v1/organizations/{organization}'+path,**options,headers={'Authorization':'Bearer '+subject['access_token']},timeout=13,trust_env=False)
        assert response.headers['cache-control']=='private, no-store';return response
    def scope(c,organization=org,employee=employment,who=subject['actor_id']):
        c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.employment_id',%s,true),set_config('app.mode','own_write',true)",(organization,who,employee))
    def start(api=apis[0],organization=org,who=subject,generation='0'):
        r=req(api,'/me/draft/start','POST',{'operation_id':str(uuid.uuid4()),'expected_scope_generation':generation},subject=who,organization=organization);assert r.status_code==200,(r.status_code,r.text);return r.json()['result']['draft_id']
    def read(draft,api=apis[0],organization=org,who=subject):
        r=req(api,'/drafts/'+draft,subject=who,organization=organization);assert r.status_code==200;return r.json()
    def command(revision,value):return {'operation_id':str(uuid.uuid4()),'expected_revision':str(revision),'input':copy.deepcopy(value)}
    def put(draft,cmd,api=apis[0],**kw):return req(api,'/drafts/'+draft+'/input','PUT',cmd,**kw)
    draft=start();empty=read(draft)['input'];value=copy.deepcopy(empty)
    value['note']=' 😀 e\u0301 <script>\n '+('😀'*3979)
    value['leave_type_id']=str(uuid.uuid4());value['duration_mode']='hours'
    value['full_days']['start']['text']=' 02/10/2026 ';value['full_days']['end']['text']='01/10/2026'
    value['half_day']['date']['text']='24/09/';value['hours']['date']['text']='31/02/2026';value['hours']['duration']['text']=' 1,5 '
    for api in apis:
        before=read(draft);cmd=command(before['revision'],value);r=put(draft,cmd,api);assert r.status_code==200,(r.status_code,r.text)
        after=read(draft,api);assert after['input']==value and int(after['revision'])==int(before['revision'])+1
        assert r.json()['result']==dict(command='save',draft_id=draft,revision=after['revision'],scope_generation='0',disposition='saved')
        assert put(draft,cmd,apis[1]).json()==r.json() and req(api,'/operations/'+cmd['operation_id']).json()==r.json()
    checks.append('maintained-fresh-exact-Unicode-whitespace-incomplete-invalid-reversed-and-inactive-input-round-trip')
    # Structurally unchanged intentional input is a distinct accepted save.
    before=read(draft);cmd=command(before['revision'],value);r=put(draft,cmd);assert r.status_code==200 and int(read(draft)['revision'])==int(before['revision'])+1
    unchanged=copy.deepcopy(cmd);ack=r.json()
    for mutate in (lambda v:v.update(expected_revision='1'),lambda v:v['input'].update(note='changed'),lambda v:v['input']['hours']['duration'].update(text='1.')):
        changed=copy.deepcopy(cmd);mutate(changed);r=put(draft,changed);assert r.status_code==409 and r.json()['error_id']=='operation_mismatch'
    mismatch=req(apis[0],'/me/draft/start','POST',dict(operation_id=cmd['operation_id'],expected_scope_generation='0'));assert mismatch.status_code==409 and mismatch.json()['error_id']=='operation_mismatch'
    checks.append('intentional-unchanged-input-advances-once-original-replay-and-payload-guard-command-mismatch')
    # Each inclusive/exclusive codepoint boundary is independent of UTF8 bytes.
    limits=[('full_days','start',64),('full_days','end',64),('half_day','date',64),('hours','date',64),('hours','duration',32)]
    limited=copy.deepcopy(empty);limited['note']='😀'*4000
    for group,field,limit in limits:limited[group][field]['text']='😀'*limit
    for api in apis:
        bounded=command(read(draft)['revision'],limited);assert put(draft,bounded,api).status_code==200
        assert read(draft,api)['input']==limited
        for group,field,limit in limits:
            overflow=command(read(draft)['revision'],limited);overflow['input'][group][field]['text']+='😀'
            r=put(draft,overflow,api);assert r.status_code==422
            assert r.json()['details']=={'fields':[{'path':'input.'+group+'.'+field+'.text','rule':'too_long'}]}
            assert read(draft,api)['input']==limited
    checks.append('actual-4000-note-64-date-32-duration-codepoint-inclusive-and-exclusive-boundaries')
    # Raw byte bound, duplicate/unknown/missing keys and unsafe scalar denial must
    # leave both current input/revision and receipt count unchanged.
    stable=read(draft)
    with psycopg.connect(raw(admin_url)) as c:count=c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()[0]
    invalid=[]
    for field,bad in [('input_version',True),('input_version',1.0),('note','x\0y'),('note','\ud800'),('note','😀'*4001)]:
        broken=command(stable['revision'],empty);broken['input'][field]=bad;invalid.append(json.dumps(broken,ensure_ascii=(bad=='\ud800')).encode())
    broken=command(stable['revision'],empty);broken['input'].pop('hours');invalid.append(json.dumps(broken).encode())
    broken=command(stable['revision'],empty);broken['input']['secret_medical_name']='sensitive';invalid.append(json.dumps(broken).encode())
    invalid.extend([b'{',b'[]',b'{"x":1,"x":2}',b'\xff',b'{"input":NaN}'])
    for api in apis:
        for raw_body in invalid:
            r=put(draft,None,api,content=raw_body);assert r.status_code==422 and 'fields' in r.json()['details'] and 'secret_medical_name' not in r.text and 'sensitive' not in r.text
        r=put(draft,None,api,content=b' '*32769);assert r.status_code==413 and r.json()['details']=={'max_bytes':32768}
        assert read(draft,api)==stable
    with psycopg.connect(raw(admin_url)) as c:assert c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()==(count,)
    bounded=command(stable['revision'],empty);raw_body=json.dumps(bounded).encode();r=put(draft,None,content=raw_body+b' '*(32768-len(raw_body)));assert r.status_code==200
    checks.append('32768-UTF8-byte-bound-closed-safe-field-errors-noninteger-versions-unsafe-scalars-no-partial-replacement')
    # Actual concurrent identical retry commits once across the two API owners.
    cmd=command(read(draft)['revision'],value);barrier=threading.Barrier(2)
    def same(i):barrier.wait();return put(draft,cmd,apis[i])
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(same,range(2)))
    assert all(r.status_code==200 for r in results) and results[0].json()==results[1].json()
    assert int(read(draft)['revision'])==int(cmd['expected_revision'])+1
    # Two new operations from the same revision: exactly one commits.
    revision=read(draft)['revision'];commands=[command(revision,{**value,'note':'winner '+str(i)}) for i in range(2)];barrier=threading.Barrier(2)
    def different(i):barrier.wait();return put(draft,commands[i],apis[i])
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(different,range(2)))
    assert sorted(r.status_code for r in results)==[200,409]
    loser=next(r for r in results if r.status_code==409);assert loser.json()['error_id']=='leave.draft_revision_conflict' and loser.json()['details']=={'current_revision':read(draft)['revision']}
    checks.append('genuine-concurrent-identical-operation-once-and-distinct-operation-one-revision-winner')
    # Original delayed HTTP write queues first; reopened read is coherent, and its
    # next guarded write queues second. Inspect PostgreSQL's actual wait state.
    def waiting():
        end=time.monotonic()+2
        while time.monotonic()<end:
            with psycopg.connect(raw(admin_url)) as c:
                if c.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND usename='leave_runtime' AND wait_event_type='Lock' AND query LIKE 'SELECT generation FROM leave.draft_scope%' ").fetchone()[0]:return
            time.sleep(.01)
        raise AssertionError('delayed_save_never_waited')
    before=read(draft);old=command(before['revision'],{**value,'note':'delayed original'});later=command(before['revision'],{**value,'note':'reopened newer'})
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        with psycopg.connect(runtime) as lock:
            scope(lock);lock.execute('SELECT generation FROM leave.draft_scope WHERE org_id=%s AND employment_id=%s FOR UPDATE',(org,employment))
            a=pool.submit(put,draft,old,apis[0]);waiting();assert read(draft,apis[1])==before
            b=pool.submit(put,draft,later,apis[1]);time.sleep(.05)
        first,second=a.result(),b.result()
    assert first.status_code==200 and second.status_code==409 and read(draft)['input']==old['input']
    # Reopened editor wins before the original delayed first arrival.
    before=read(draft);old=command(before['revision'],{**value,'note':'old pending'});new=command(before['revision'],{**value,'note':'new editor acknowledged'})
    assert put(draft,new,apis[1]).status_code==200;assert put(draft,old,apis[0]).status_code==409
    assert read(draft)['input']==new['input']
    checks.append('both-delayed-original-versus-reopened-editor-write-orderings-no-automatic-guard-change')
    # Lose the actual committed HTTP response at a forwarding transport boundary.
    cmd=command(read(draft)['revision'],{**value,'note':'lost response saved'})
    class LostResponse(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_PUT(self):
            body=self.rfile.read(int(self.headers['Content-Length']))
            r=req(apis[0],'/drafts/'+draft+'/input','PUT',content=body);assert r.status_code==200
            self.connection.shutdown(socket.SHUT_RDWR);self.connection.close()
    proxy=ThreadingHTTPServer(('127.0.0.1',0),LostResponse);thread=threading.Thread(target=proxy.serve_forever,daemon=True);thread.start()
    try:
        try:httpx.put('http://127.0.0.1:'+str(proxy.server_port),json=cmd,timeout=13,trust_env=False)
        except httpx.RemoteProtocolError:pass
        else:raise AssertionError('response_was_not_lost')
    finally:proxy.shutdown();proxy.server_close();thread.join(2);assert not thread.is_alive()
    outcome=req(apis[1],'/operations/'+cmd['operation_id']);assert outcome.status_code==200 and outcome.json()['status']=='committed'
    assert put(draft,cmd,apis[1]).json()==outcome.json() and read(draft)['input']==cmd['input']
    checks.append('actual-committed-response-loss-original-outcome-and-identical-retry-without-second-effect')
    # Receipt failure rolls back input, revision and server-managed attribution.
    before=read(draft);cmd=command(before['revision'],{**value,'note':'must rollback'})
    with psycopg.connect(raw(admin_url)) as c:
        original=c.execute('SELECT revision,input,updated_by,updated_at FROM leave.draft WHERE id=%s',(draft,)).fetchone()
        c.execute("CREATE FUNCTION leave.fixture_reject_save_receipt() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN IF NEW.command='save' THEN RAISE EXCEPTION 'fixture_evidence_failure';END IF;RETURN NEW;END$$")
        c.execute('CREATE TRIGGER fixture_save_receipt BEFORE INSERT ON leave.operation_receipt FOR EACH ROW EXECUTE FUNCTION leave.fixture_reject_save_receipt()')
    try:
        assert put(draft,cmd).status_code==503
        with psycopg.connect(raw(admin_url)) as c:assert c.execute('SELECT revision,input,updated_by,updated_at FROM leave.draft WHERE id=%s',(draft,)).fetchone()==original
        assert req(apis[1],'/operations/'+cmd['operation_id']).json()['status']=='unresolved'
    finally:
        with psycopg.connect(raw(admin_url)) as c:c.execute('DROP TRIGGER fixture_save_receipt ON leave.operation_receipt');c.execute('DROP FUNCTION leave.fixture_reject_save_receipt()')
    assert put(draft,cmd,apis[1]).status_code==200
    checks.append('required-save-receipt-failure-atomic-input-revision-attribution-rollback-original-retry')
    # Local transaction budget including waiting receipt insertion: no partial write.
    before=read(draft);cmd=command(before['revision'],value)
    with psycopg.connect(raw(admin_url)) as c:
        c.execute("CREATE FUNCTION leave.fixture_delay_receipt() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN IF NEW.command='save' THEN PERFORM pg_sleep(5);END IF;RETURN NEW;END$$")
        c.execute('CREATE TRIGGER fixture_delayed_receipt BEFORE INSERT ON leave.operation_receipt FOR EACH ROW EXECUTE FUNCTION leave.fixture_delay_receipt()')
    try:
        started=time.monotonic();r=put(draft,cmd);assert r.status_code==503 and time.monotonic()-started<4
        assert read(draft,apis[1])==before and req(apis[1],'/operations/'+cmd['operation_id']).json()['status']=='unresolved'
    finally:
        with psycopg.connect(raw(admin_url)) as c:c.execute('DROP TRIGGER fixture_delayed_receipt ON leave.operation_receipt');c.execute('DROP FUNCTION leave.fixture_delay_receipt()')
    assert put(draft,cmd).status_code==200
    checks.append('actual-post-update-transaction-timeout-rolls-back-entire-save-and-releases-connection')
    # Missing timezone preserves saving; tagged evidence contains no invented date.
    org2=orgs[1];draft2=start(apis[1],org2)
    with psycopg.connect(raw(admin_url)) as c:
        c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,));c.execute('UPDATE leave.organization_settings SET default_profile_id=NULL WHERE org_id=%s',(org2,))
    cmd2=command('1',value);assert put(draft2,cmd2,apis[0],organization=org2).status_code==200
    assert read(draft2,organization=org2)['setup_notices']==[{'code':'work_timezone_missing'}]
    with psycopg.connect(raw(admin_url)) as c:
        observed=c.execute('SELECT observation FROM leave.operation_receipt WHERE operation_id=%s',(cmd2['operation_id'],)).fetchone()[0]
        assert observed['kind']=='discovery' and observed['has_periods'] is True and 'as_of_date' not in observed and 'timezone' not in observed
    checks.append('nonblocking-missing-timezone-save-keeps-tagged-undated-observation-without-fabricated-date')
    # Current management denial permits authorized matching receipt recovery only.
    with psycopg.connect(raw(admin_url)) as c:grant=c.execute("SELECT id,revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.manage' AND revoked_at IS NULL",(org,subject['account'])).fetchone()
    revoked=operate('access','grant.revoke',dict(grant_id=grant[0],account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.manage',expected_revision=str(grant[1])),org)
    try:
        for api in apis:
            assert put(draft,cmd,api).status_code==200
            assert read(draft,api)['editability']=={'status':'read_only','reason':'permission_missing'}
            assert put(draft,command(read(draft)['revision'],empty),api).status_code==403
    finally:operate('access','grant.assign',dict(account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.manage',expected_revision=revoked.result.revision),org)
    # Current own-read revocation with a still-valid real provider token denies both
    # content and historical outcome; restore through the exact owner command.
    with psycopg.connect(raw(admin_url)) as c:grant=c.execute("SELECT id,revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.read' AND revoked_at IS NULL",(org,subject['account'])).fetchone()
    revoked=operate('access','grant.revoke',dict(grant_id=grant[0],account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.read',expected_revision=str(grant[1])),org)
    try:
        for api in apis:
            for suffix in ('/drafts/'+draft,'/operations/'+cmd['operation_id']):assert req(api,suffix).status_code==403
            assert put(draft,cmd,api).status_code==403
    finally:operate('access','grant.assign',dict(account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.read',expected_revision=revoked.result.revision),org)
    checks.append('real-current-management-and-read-revocation-versus-authorized-original-save-replay')
    # Seed retained history only through runtime attributed rows. The setup state
    # is deliberately distinct from missing/foreign ownership.
    for index,who in enumerate(subjects[1:]):
        employee=who['employments'][org];target=str(uuid.uuid4())
        with psycopg.connect(runtime) as c:
            scope(c,org,employee,who['actor_id']);c.execute('INSERT INTO leave.draft_scope(org_id,employment_id,generation) VALUES(%s,%s,0)',(org,employee));c.execute("INSERT INTO leave.draft(id,org_id,employment_id,revision,state,input) VALUES(%s,%s,%s,1,'active',%s)",(target,org,employee,Jsonb(empty)))
        r=put(target,command('1',value),subject=who);assert r.status_code==(403 if index==0 else 409),(r.status_code,r.text)
        assert r.json()['error_id']==('leave.draft_read_only' if index==0 else 'leave.setup_required') and read(target,who=who)['input']==empty
    checks.append('real-ended-employment-and-no-periods-retain-readable-input-with-current-write-restrictions')
    # Close and replace through an explicit attributed fixture, with no D3 route.
    old=copy.deepcopy(cmd);original=req(apis[0],'/operations/'+old['operation_id']).json()
    with psycopg.connect(runtime) as c:
        scope(c);c.execute('SELECT generation FROM leave.draft_scope WHERE org_id=%s AND employment_id=%s FOR UPDATE',(org,employment));c.execute("UPDATE leave.draft SET state='discarded',input=NULL,revision=revision+1 WHERE id=%s",(draft,));c.execute('UPDATE leave.draft_scope SET generation=generation+1 WHERE org_id=%s AND employment_id=%s',(org,employment))
    replacement=start(generation='1');assert replacement!=draft
    for api in apis:
        assert put(draft,old,api).json()==original
        closed=read(draft,api);assert closed['state']=='discarded' and 'input' not in closed
        r=put(draft,command(closed['revision'],value),api);assert r.status_code==409 and r.json()['details']=={'draft_id':draft}
        assert put(replacement,old,api).json()['error_id']=='operation_mismatch'
        assert put(str(uuid.uuid4()),command('1',value),api).status_code==404
        assert put(replacement,command('1',value),api,subject=subjects[1]).status_code==404
        assert put(replacement,command('1',value),api,organization=org2).status_code==404
    assert read(replacement)['input']==empty
    checks.append('closed-original-receipt-replay-no-resurrection-transfer-or-new-draft-foreign-scope-nondisclosure')
    # Actual restricted-role parity and pooled session cleanup after rollback.
    with psycopg.connect(runtime) as c:
        scope(c)
        for version in (True,1.0,'1',None):
            invalid=copy.deepcopy(empty);invalid['input_version']=version
            try:
                with c.transaction():c.execute('UPDATE leave.draft SET input=%s,revision=revision+1 WHERE id=%s',(Jsonb(invalid),replacement))
            except psycopg.errors.CheckViolation:pass
            else:raise AssertionError('alternate_version_write_accepted:'+repr(version))
        c.rollback();assert c.execute('SELECT count(*) FROM leave.draft').fetchone()==(0,)
    for statement in ('UPDATE leave.operation_receipt SET command=command','DELETE FROM leave.operation_receipt','CREATE TABLE leave.forbidden(id int)','SELECT * FROM identity.org','SELECT * FROM people.employment','SELECT * FROM leave.alembic_version','SET ROLE leave_owner'):
        try:
            with psycopg.connect(runtime) as c:scope(c);c.execute(statement)
        except psycopg.Error as error:assert error.sqlstate=='42501',(statement,error.sqlstate)
        else:raise AssertionError('restricted_boundary_bypassed:'+statement)
    with psycopg.connect(raw(admin_url)) as c:
        rows=c.execute("SELECT result,observation,created_by FROM leave.operation_receipt WHERE command='save'").fetchall()
        assert rows and all('input' not in row[0] and 'note' not in json.dumps(row[:2]) for row in rows)
        assert all(str(row[2])==subject['actor_id'] for row in rows)
    checks.append('0006-actual-restricted-alternate-version-denials-rollback-clears-scope-immutable-evidence-and-owner-boundaries')
    private(out/'draft-input-native-result.json',dict(status='passed',checks=checks,closed_draft_id=draft,active_draft_id=replacement))
    return dict(checks=checks,draft_id=replacement)

def main(args,consumer=None,*,organization_switch_finish=None,guarded_scope='e1-d3'):
    organization_switch=organization_switch_finish is not None
    if organization_switch and (consumer is None or args.performance):
        raise ValueError('switch_fixture_requires_correctness_only_consumer')
    if guarded_scope not in ('e1-d3','e1-d4','e1-d5') or guarded_scope!='e1-d3' and not organization_switch:
        raise ValueError('invalid_guarded_consumer_scope')
    fixture_scope=guarded_scope if organization_switch else 'e1-d2-b' if consumer else 'e1-d2-a'
    fixture_root=ROOT/'platform/deployment/.local'/fixture_scope
    os.umask(0o077);guard();out=Path(args.output).resolve()/'native';assert out.is_relative_to(fixture_root) and not out.exists();out.mkdir(parents=True,mode=0o700)
    targets=[Path(args.first).resolve(),Path(args.second).resolve()];previous=Path(args.previous).resolve()
    assert targets[0]==ROOT/'apps/leave' and targets[1].is_relative_to(fixture_root) and previous.is_relative_to(fixture_root)
    infra=module('_drafts_provider_setup',ROOT/'apps/pts/tests/integration_fixture.py')
    fixture=infra.Fixture.__new__(infra.Fixture);fixture.out=out;fixture.nonce=uuid.uuid4().hex;fixture.containers=[];fixture.processes=[];fixture.checks=[];fixture.refresh_cleanup_reference=False
    if consumer:fixture.subject_count=20 if args.performance else 2
    fixture.session_owner=module('_drafts_session_setup',ROOT/'services/access/tests/qualify_current_session.py');fixture.guard=guard
    if consumer and (organization_switch or getattr(args,'probe_provider_cpus',1)!=1 or getattr(args,'provider_pool_size',None) is not None):
        original_prepare=fixture.session_owner.prepare
        def editor_prepare(provider_args):
            provider_args.provider_cpus=getattr(args,'probe_provider_cpus',1)
            provider_args.provider_pool_size=getattr(args,'provider_pool_size',None)
            provider_args.reuse_cluster_roles=organization_switch
            return original_prepare(provider_args)
        fixture.session_owner.prepare=editor_prepare
    def target_sources():
        return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for t in targets for folder in ('api','web/src','web/scripts','deployment') for p in sorted((t/folder).rglob('*')) if p.is_file() and not any(v in ('.venv','__pycache__','.pytest_cache','runtime-bundle') for v in p.relative_to(t).parts)}
    source_before=target_sources();private(out/'targets-before.json',source_before)
    result={'status':'incomplete','checks':fixture.checks,'scope':getattr(args,'consumer_scope','D2-B browser consumer') if consumer else 'focused D2-A cancellation/process interruption' if args.interruptions_only else 'fresh synthetic D2-A only','restricted_logins':{},'shutdown':None}
    def save():
        (out/'result.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
    def command(label,argv,cwd=ROOT,environment=None,expected=0,umask=-1,timeout=300):
        result['phase']=label;save()
        r=subprocess.run(list(map(str,argv)),cwd=cwd,env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1',**(environment or {})},capture_output=True,timeout=timeout,umask=umask)
        (out/(label+'.log')).write_bytes(r.stdout+r.stderr);private(out/(label+'.json'),{'argv':list(map(str,argv)),'exit_code':r.returncode,'output_sha256':hashlib.sha256(r.stdout+r.stderr).hexdigest()});assert r.returncode==expected,label+'_failed';return r
    def start(path,env,label):
        chosen=port();log=open(out/(label+'.log'),'xb');python=str(path/'.venv/bin/python') if (path/'.venv/bin/python').exists() else sys.executable
        argv=[python,*(['-B'] if organization_switch else []),'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(chosen),'--no-access-log','--log-level','warning']
        if consumer and getattr(args,'workload_probe',False):argv=[python,str(ROOT/'platform/builder-cli/scripts/leave_draft_probe_profile.py'),label,str(out/(label+'-dependency-spans.jsonl')),str(chosen),*(['--reuse-verified-context'] if getattr(args,'probe_reuse_ssl_context',False) else [])]
        p=subprocess.Popen(argv,cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**env},stdout=log,stderr=log);fixture.processes.append((p,log));origin='http://127.0.0.1:'+str(chosen);fixture.wait(origin);return origin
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
            label={'e1-d3':'leave-organization-switch','e1-d4':'leave-draft-discard','e1-d5':'leave-draft-recovery'}[guarded_scope] if organization_switch else 'leave-choices'
            body=dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':org} if org else {'kind':'platform'},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:'+label+':'+fixture.nonce)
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
                    if index<(2 if organization_switch else 20 if consumer else 3):operate('access','grant.assign',dict(account_id=subject['account'],membership_id=membership,permission=permission,expected_absent=True),org)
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
                result['restricted_logins'][role]={'superuser':False,'bypassrls':False,'createdb':False,'createrole':False,'catalogue_verified':True}
            c.execute('CREATE SCHEMA leave AUTHORIZATION leave_owner');c.execute('GRANT USAGE,CREATE ON SCHEMA leave TO leave_migrator');c.execute('GRANT USAGE ON SCHEMA leave TO leave_runtime')
            c.execute('CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA public');c.execute('GRANT USAGE ON SCHEMA public TO leave_owner,people_migrator')
            c.execute('CREATE SCHEMA people AUTHORIZATION people_migrator')
        bootstrap_choices_roles(urls['admin'],leave_urls,admin,out,reuse_cluster_roles=organization_switch)
        # Ordinary controlled previous0005 → head and repeat; no custom ledger parser.
        migration_env={'LEAVE_MIGRATION_DATABASE_URL':leave_urls['leave_migrator']}
        if not consumer:
            command('previous0005',[sys.executable,previous/'api/migrate.py'],previous/'api',migration_env)
            fixture.checks.extend(verify_populated_draft_migration(urls['admin'],leave_urls,previous,targets[0],out,command))
        command('people-migrate',[sys.executable,ROOT/'services/people/migrate.py'],ROOT/'services/people',{'PEOPLE_MIGRATION_DATABASE_URL':urls['people_migrator']})
        for index,target in enumerate(targets):command('drafts-migrate-'+str(index),[sys.executable,target/'api/migrate.py'],target/'api',migration_env)
        with psycopg.connect(raw(urls['admin'])) as c:c.execute('REVOKE CREATE ON SCHEMA leave FROM leave_command_owner')
        if not consumer:
            command('restricted-migration-refused',[sys.executable,targets[0]/'api/migrate.py'],targets[0]/'api',{'LEAVE_MIGRATION_DATABASE_URL':leave_urls['leave_runtime']},1)
            with psycopg.connect(raw(urls['admin'])) as c:
                assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone()==('0006_draft_input_version',)
                c.execute('REVOKE CREATE ON SCHEMA leave FROM leave_command_owner')
            fixture.checks.append('controlled-previous0005-upgrade-repeat-and-runtime-migration-refusal')
            sys.path.insert(0,str(ROOT/'platform/deployment'));from release import coordinate
            activated=[]
            failed_owner=out/'failed-release/apps/leave/api'
            shutil.copytree(targets[0]/'api',failed_owner,ignore=shutil.ignore_patterns('.venv','__pycache__','.pytest_cache','runtime-bundle'))
            (failed_owner/'migrations/versions/0007_fixture_failure.py').write_text("from alembic import op\nrevision='0007_fixture_failure'\ndown_revision='0006_draft_input_version'\nbranch_labels=None\ndepends_on=None\ndef upgrade():\n op.execute('CREATE TABLE leave.fixture_failed_migration(id int)')\n raise RuntimeError('fixture_migration_failed')\n")
            def rejected(owner):command('actual-failed-migration',[sys.executable,failed_owner/'migrate.py'],failed_owner,migration_env)
            blocked=coordinate(['leave'],rejected,lambda:activated.append(True),lambda value:None);assert not blocked['activated'] and not activated
            with psycopg.connect(raw(urls['admin'])) as c:
                assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone()==('0006_draft_input_version',)
                assert c.execute("SELECT to_regclass('leave.fixture_failed_migration')").fetchone()==(None,)
            command('reconciled-migration-repeat',[sys.executable,targets[0]/'api/migrate.py'],targets[0]/'api',migration_env)
            private(out/'failed-activation.json',blocked)
            fixture.checks.append('actual-failed-DDL-rollback-blocked-activation-and-explicit-reconciled-retry')
    
        access_key,session_key,pref_key,people_key,people_access_key,setup_key,directory_key=[secrets.token_urlsafe(40) for _ in range(7)]
        origins=['http://127.0.0.1:'+str(port()) for _ in targets]
        production_origins=['http://127.0.0.1:'+str(port())for _ in targets]if consumer and args.performance else[]
        # Transparent /auth/v1 proxy supplies SDK CORS only; all Auth replies are real.
        proxy=out/'proxy';proxy.mkdir();(proxy/'main.py').write_text('''from fastapi import FastAPI,Request
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
import httpx
TLS_CONTEXT=httpx.create_ssl_context(verify=True,trust_env=False)
app=FastAPI(docs_url=None,openapi_url=None)
app.add_middleware(CORSMiddleware,allow_origins='''+repr(origins+production_origins)+''',allow_methods=['GET','POST','PUT','OPTIONS'],allow_headers=['authorization','apikey','content-type','x-client-info','x-supabase-api-version'])
@app.get('/health')
async def health():return {'status':'ok'}
@app.api_route('/auth/v1/{path:path}',methods=['GET','POST','PUT','OPTIONS'])
async def proxy(path:str,request:Request):
 async with httpx.AsyncClient(timeout=5,trust_env=False,verify=TLS_CONTEXT) as client:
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
            for index,subject in enumerate(subjects):
                employment=str(uuid.uuid4());subject.setdefault('employments',{})[org]=employment
                with psycopg.connect(raw(urls['admin'])) as c:
                    c.execute('INSERT INTO people.operator_principal(login_name,executor_actor_id) VALUES(%s,%s) ON CONFLICT DO NOTHING',('people_operator',executor))
                    for kind in ('employment.create','employment.period_add'):c.execute('INSERT INTO people.operator_authority(id,login_name,command,org_id,person_id) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),'people_operator',kind,org,subject['person_id']))
                for kind,payload in [('employment.create',dict(employment_id=employment,person_id=subject['person_id'],expected_absent=True)),*([('employment.period_add',dict(employment_id=employment,period_id=str(uuid.uuid4()),start_date='2020-01-01',end_date=None if index==0 or consumer else '2020-01-02',expected_revision='1'))] if index<(20 if consumer else 2) else [])]:employment_commands.append(dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':org},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:choices'))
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
        if consumer:
            result['phase']={'e1-d3':'organization-switch-browser','e1-d4':'draft-discard-consumer','e1-d5':'draft-recovery-consumer'}[guarded_scope] if organization_switch else 'editor-browser';save()
            consumer(locals())
            private(out/'targets-after.json',target_sources());assert target_sources()==source_before,'target_sources_changed';result['local_checks_complete']=True
        else:
            # The previous D1 source must still serve its read after the additive D2-A upgrade.
            old=start(previous/'api',api_env,'previous-context-service')
            response=httpx.get(old+f'/v1/organizations/{orgs[0]}/me/draft-context',headers={'Authorization':'Bearer '+subjects[0]['access_token']},timeout=12,trust_env=False)
            assert response.status_code==200 and response.json()['status']=='ready'
            fixture.checks.append('previous-D1-read-compatible-after-additive-D2-A-upgrade')
            result['phase']='focused-interruptions' if args.interruptions_only else 'draft-input-native';save()
            if args.interruptions_only:
                response=httpx.post(apis[0]+f'/v1/organizations/{orgs[0]}/me/draft/start',headers={'Authorization':'Bearer '+subjects[0]['access_token']},json={'operation_id':str(uuid.uuid4()),'expected_scope_generation':'0'},timeout=13,trust_env=False)
                assert response.status_code==200
                private(out/'races-private.json',dict(api=str(targets[0]/'api'),environment=api_env,org=orgs[0],employment=subjects[0]['employments'][orgs[0]],subject=subjects[0],admin=urls['admin'],result=str(out/'races-result.json'),draft=response.json()['result']['draft_id'],interruptions_only=True,legacy_poll_probe=args.legacy_poll_probe,interruption_preparation_delay=args.interruption_preparation_delay))
                command('focused-interruptions',[sys.executable,ROOT/'platform/builder-cli/scripts/leave_draft_input_races.py',out/'races-private.json'],environment={'PYTHONPATH':str(ROOT/'platform/builder-cli/examples/owner-fixtures')})
                fixture.checks.extend(json.loads((out/'races-result.json').read_text())['checks'])
                private(out/'targets-after.json',target_sources());assert target_sources()==source_before,'target_sources_changed'
                result['local_checks_complete']=True
            else:
                choice_data=verify_input(urls['admin'],leave_urls,orgs,executor,subjects,apis,targets,frame,out,operate)
                fixture.checks.extend(choice_data['checks'])
                private(out/'races-private.json',dict(api=str(targets[0]/'api'),environment=api_env,org=orgs[0],employment=subjects[0]['employments'][orgs[0]],subject=subjects[0],admin=urls['admin'],result=str(out/'races-result.json'),draft=choice_data['draft_id'],leave_runtime=leave_urls['leave_runtime'],people_operator_url=raw(urls['people_operator']),setup_key=setup_key,provision_script=str(provisioning)))
                command('source-and-midnight-races',[sys.executable,ROOT/'platform/builder-cli/scripts/leave_draft_input_races.py',out/'races-private.json'],environment={'PYTHONPATH':str(ROOT/'platform/builder-cli/examples/owner-fixtures')})
                fixture.checks.append('real-HTTP-reprepare-after-injected-source-change-and-local-midnight')
                private(out/'review-baseline-private.json',dict(urls=urls,leave_urls=leave_urls,database=frame['database']))
                # Package isolated copies of both final owners; verify clean imports,
                # source provenance and nonroot Docker health with no runtime credentials.
                for index,target in enumerate(targets):
                    package=out/('package-'+str(index));owner=package/'apps/leave';shutil.copytree(target/'api',owner/'api',ignore=shutil.ignore_patterns('.venv','__pycache__','.pytest_cache','runtime-bundle'));shutil.copytree(target/'deployment',owner/'deployment');api=owner/'api'
                    command('package-'+str(index),[sys.executable,api/'package_production.py','--python',sys.executable,'--uv',args.uv,'--cache',args.cache],api,umask=0o022)
                    production=api/'runtime-bundle/python/bin/python3.15'
                    command('package-verify-'+str(index),[production,api/'verify_bundle.py','--root',api,'--bundle',api/'runtime-bundle'],api)
                    command('package-import-'+str(index),[production,'-c',"import main,drafts,command_fingerprint; assert '/v1/organizations/{org_id}/me/draft/start' in main.app.openapi()['paths']"],api,{'PYTHONPATH':str(api/'runtime-bundle/site-packages')})
                    tag='e1-d2-a-runtime:'+fixture.nonce+'-'+str(index);command('image-build-'+str(index),['docker','build','-f','apps/leave/deployment/Dockerfile','-t',tag,'.'],package)
                    migration_tag='e1-d2-a-migrations:'+fixture.nonce+'-'+str(index)
                    command('migration-image-build-'+str(index),['docker','build','-f','apps/leave/deployment/Migrations.Dockerfile','-t',migration_tag,'.'],package)
                    command('migration-image-head-'+str(index),['docker','run','--rm','--network','none','--read-only','--entrypoint','/opt/python/bin/python3.15',migration_tag,'-c',"from alembic.script import ScriptDirectory;from alembic.config import Config;assert ScriptDirectory.from_config(Config('/srv/alembic.ini')).get_current_head()=='0006_draft_input_version'"])
                    command('migration-image-no-credential-'+str(index),['docker','run','--rm','--network','none','--read-only',migration_tag],expected=1)
                    container=command('image-start-'+str(index),['docker','run','-d','--network','none','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges',tag]).stdout.decode().strip();fixture.containers.append(container)
                    command('image-verify-'+str(index),['docker','exec',container,'/opt/python/bin/python3.15','-c',"import os,main,drafts,time,urllib.request;assert os.getuid()==65532;time.sleep(1);assert urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=5).status==200"])
                fixture.checks.append('maintained-fresh-offline-package-provenance-production-drafts-import-nonroot-health')
                private(out/'provisioning-private.json',dict(receipts=receipts,subjects=subjects,profiles=profiles,database=frame['database'],urls=urls,leave_urls=leave_urls));private(out/'targets-after.json',target_sources());assert target_sources()==source_before,'target_sources_changed';result['local_checks_complete']=True
    except BaseException as error:
        result['status']='failed';result['failure_type']=type(error).__name__;raise
    finally:
        try:result['shutdown']=organization_switch_finish(fixture) if organization_switch else fixture.finish()
        finally:save()
    if not result.get('local_checks_complete') or any(s.get('forced',False) for s in result['shutdown']):
        result['status']='failed';result['failure_type']='CleanupUnverified';save();raise AssertionError('native_cleanup_unverified')
    result['status']='passed';save()
    print(json.dumps({'status':'passed','checks':len(fixture.checks),'evidence':str(out/'result.json')}))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('output','first','second','previous','node','uv','cache'):p.add_argument('--'+name,required=True)
    p.add_argument('--interruptions-only',action='store_true');p.add_argument('--legacy-poll-probe',action='store_true');p.add_argument('--interruption-preparation-delay',type=float,default=0)
    args=p.parse_args()
    assert 0<=args.interruption_preparation_delay<=3 and (not args.legacy_poll_probe or args.interruptions_only)
    main(args)
