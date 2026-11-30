"""Guarded fresh E1-WRITE fixture. Never prepare/reset retained owner databases."""
import argparse,asyncio,base64,hashlib,json,os,secrets,socket,subprocess,sys,time,uuid,threading,struct
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import httpx,psycopg
from datetime import datetime,timedelta
from psycopg import sql
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'services/access/tests'),str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard,RUN
from private_json import read_private_json,write_new_private_json

def raw(url):return url.replace('postgresql+psycopg://','postgresql://',1)
def public_hashes(paths):
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths)) if p.is_file() and '__pycache__' not in p.parts}

class CommitProxy:
    """Disposable PostgreSQL transport: withhold actual COMMIT acknowledgement."""
    def __init__(self):
        self.listener=socket.socket();self.listener.bind(('127.0.0.1',0));self.listener.listen(1)
        self.port=self.listener.getsockname()[1];self.committed=threading.Event();self.stop=threading.Event();self.sockets=[]
        self.thread=threading.Thread(target=self.serve,daemon=True);self.thread.start()
    def exact(self,source,count):
        result=b''
        while len(result)<count:
            chunk=source.recv(count-len(result))
            if not chunk:raise EOFError()
            result+=chunk
        return result
    def serve(self):
        try:
            client,_=self.listener.accept();self.sockets.append(client)
            # Local plaintext proxy explicitly declines SSL/GSS encryption; only
            # synthetic credentials on loopback reach this private test transport.
            while True:
                size=self.exact(client,4);payload=self.exact(client,struct.unpack('!I',size)[0]-4)
                if payload in (struct.pack('!I',80877103),struct.pack('!I',80877104)):client.sendall(b'N');continue
                break
            upstream=socket.create_connection(('127.0.0.1',55582),timeout=3);upstream.settimeout(None);self.sockets.append(upstream);upstream.sendall(size+payload)
            pending=threading.Event()
            def forward():
                try:
                    while True:
                        kind=self.exact(client,1);size=self.exact(client,4);payload=self.exact(client,struct.unpack('!I',size)[0]-4)
                        if kind==b'Q' and payload.rstrip(b'\0').strip().upper()==b'COMMIT':pending.set()
                        upstream.sendall(kind+size+payload)
                except (OSError,EOFError):pass
            threading.Thread(target=forward,daemon=True).start()
            while True:
                kind=self.exact(upstream,1);size=self.exact(upstream,4);payload=self.exact(upstream,struct.unpack('!I',size)[0]-4)
                if pending.is_set() and kind==b'C' and payload.startswith(b'COMMIT'):
                    self.committed.set();self.stop.wait(12)
                client.sendall(kind+size+payload)
        except (OSError,EOFError):pass
    def close(self):
        self.stop.set();self.listener.close()
        for value in self.sockets:
            try:value.shutdown(socket.SHUT_RDWR)
            except OSError:pass
            value.close()

def main(args):
    guard()
    out=Path(args.output).resolve();targets=[Path(args.first).resolve(),Path(args.second).resolve()]
    assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-write') and all(t.is_relative_to(out) and str(t).endswith('/apps/reference') for t in targets),'native_output_invalid'
    fixture=read_private_json(ROOT/'.local/e1-people-20261027/positive-people-private/fixture.json')
    assert fixture['database']=='pep_88a737ddad7b_637fdaa0','native_source_invalid'
    template=fixture['database'];base=fixture['urls'];admin=make_url(base['admin'])
    assert (admin.username,admin.host,admin.port,admin.database)==('supabase_admin','127.0.0.1',55582,template) and not admin.query,'native_source_invalid'
    source_paths=[Path(__file__),ROOT/'platform/builder-cli/scripts/prove-owned-write.mjs',ROOT/'platform/builder-cli/src/owned-write-renderer.ts',ROOT/'platform/builder-cli/src/recipe.ts',ROOT/'platform/builder-cli/src/generate.ts',ROOT/'platform/builder-cli/schema/scaffold-v1.json',ROOT/'platform/builder-cli/schema/patterns-v1.json']
    source_paths+=list((ROOT/'platform/builder-cli/templates/application/owned-write').rglob('*'))+list((ROOT/'platform/builder-cli/templates/application/write-tools').glob('*.py'))
    before=public_hashes(source_paths)
    private=out/'private';private.mkdir(mode=0o700)
    # Names are fixed by the reference contract, so recovery credentials and role
    # custody are retained separately across fresh database attempts.
    custody=ROOT/'platform/deployment/.local/e1-write-private';custody.mkdir(mode=0o700,exist_ok=True)
    role_path=custody/'roles.json'
    if role_path.exists():roles=read_private_json(role_path)
    else:
        roles={name:secrets.token_urlsafe(32) for name in ('reference_migrator','reference_runtime')}
        write_new_private_json(role_path,roles)
    name='owr_88a737ddad7b_'+uuid.uuid4().hex[:8]
    urls={key:make_url(value).set(database=name).render_as_string(hide_password=False) for key,value in base.items()}
    for role,password in roles.items():urls[role]=admin.set(database=name,username=role,password=password,drivername='postgresql+psycopg').render_as_string(hide_password=False)
    keyring={'old':base64.b64encode(secrets.token_bytes(32)).decode()}
    write_new_private_json(private/'fixture.json',{'database':name,'template':template,'urls':urls,'keys':keyring})
    with psycopg.connect(raw(base['admin']),autocommit=True) as c:
        assert c.execute('SELECT count(*) FROM access.applications').fetchone()[0]<=128,'positive_catalogue_bound'
        for role in ('reference_owner','reference_migrator','reference_runtime'):
            found=c.execute("SELECT shobj_description(oid,'pg_authid'),rolsuper,rolbypassrls,rolcreatedb,rolcreaterole FROM pg_roles WHERE rolname=%s",(role,)).fetchone()
            if found is not None:assert found==('e1-write:'+RUN,False,False,False,False),'reference_role_custody_invalid'
            else:
                login='NOLOGIN' if role=='reference_owner' else 'LOGIN'
                c.execute(sql.SQL('CREATE ROLE {} '+login+' NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS').format(sql.Identifier(role)))
                if role in roles:c.execute(sql.SQL('ALTER ROLE {} PASSWORD {}').format(sql.Identifier(role),sql.Literal(roles[role])))
                c.execute(sql.SQL('COMMENT ON ROLE {} IS {}').format(sql.Identifier(role),sql.Literal('e1-write:'+RUN)))
        c.execute('GRANT reference_owner TO reference_migrator')
        c.execute(sql.SQL('CREATE DATABASE {} WITH TEMPLATE {} OWNER postgres').format(sql.Identifier(name),sql.Identifier(template)))
    checks=[]
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute('CREATE SCHEMA reference AUTHORIZATION reference_owner');c.execute('GRANT USAGE,CREATE ON SCHEMA reference TO reference_migrator');c.execute('GRANT USAGE ON SCHEMA reference TO reference_runtime');c.execute('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
        c.execute(sql.SQL("ALTER ROLE reference_runtime IN DATABASE {} SET timezone='Africa/Johannesburg'").format(sql.Identifier(name)))
        columns=c.execute("SELECT table_name,column_name FROM information_schema.columns WHERE table_schema='access' AND table_name IN ('applications','application_organizations','user_capability_grants','grants','capability_grants') ORDER BY table_name,ordinal_position").fetchall()
        # Private introspection is retained, never dumped with credentials/content.
        write_new_private_json(private/'access-columns.json',{'columns':columns})
    sys.path.insert(0,str(ROOT/'platform/deployment'))
    from release import coordinate
    releases=[]
    def migrate(target,expected=0):
        activation=[];states=[]
        def upgrade(owner):
            assert owner=='reference'
            result=subprocess.run([sys.executable,'migrate.py'],cwd=target/'api',env={'PATH':'/usr/bin:/bin','REFERENCE_MIGRATION_DATABASE_URL':urls['reference_migrator']},capture_output=True,timeout=30)
            if result.returncode:raise RuntimeError('fixture_migration_failed')
            return {'status':'upgraded'}
        result=coordinate(['reference'],upgrade,lambda:activation.append('activated'),lambda state:states.append(json.loads(json.dumps(state))))
        assert result['activated']==(expected==0) and len(activation)==(1 if expected==0 else 0),'release_activation_boundary'
        assert result['owners']['reference']['status']==('succeeded' if expected==0 else 'failed'),'controlled_migration_result'
        releases.append({'expected_exit':expected,'states':states,'activation_calls':len(activation)})
        (out/'release-coordinator-checks.json').write_text(json.dumps(releases,indent=2)+'\n')
        return result
    migrate(targets[0]);migrate(targets[0]);checks+=['clean-controlled-migration','repeat-controlled-migration']
    # Inject an ordinary revision into an owner-seed extension path. Preserve it on
    # failed upgrade; same-target forward repair follows actual rolled-back state.
    failed=targets[0]/'api/migrations/versions/0003_fixture_failure.py'
    failed.write_text("from alembic import op\nrevision='0003_fixture_failure'\ndown_revision='0002_owned_record'\nbranch_labels=None\ndepends_on=None\ndef upgrade():\n op.execute('CREATE TABLE reference.failed_partial(id integer)')\n op.execute('SELECT 1/0')\ndef downgrade():raise RuntimeError('forward_only')\n")
    migrate(targets[0],1)
    with psycopg.connect(raw(urls['admin'])) as c:assert c.execute("SELECT to_regclass('reference.failed_partial'),(SELECT version_num FROM reference.alembic_version)").fetchone()==(None,'0002_owned_record')
    failed.rename(out/'failed-migration-attempt.py')
    failed.write_text("from alembic import op\nrevision='0003_fixture_failure'\ndown_revision='0002_owned_record'\nbranch_labels=None\ndepends_on=None\ndef upgrade():\n op.execute('CREATE TABLE reference.recovered_fixture(id integer)')\ndef downgrade():raise RuntimeError('forward_only')\n")
    migrate(targets[0]);checks+=['release-coordinator-failed-upgrade-blocks-activation-callback','failed-upgrade-no-partial-ddl','same-target-forward-recovery']
    # Second target is a previous consumer, before the compatible forward fixture.
    sys.path.insert(0,str(targets[0]/'api'))
    from repository import Repository
    from keys import Keyring
    from transaction_context import VerifiedContext,Budget,OutcomeKey,outcome_lock_key,WriteError
    from async_transaction_context import transaction,execute
    from main import create_app
    auth=read_private_json(ROOT/'.local/leave-discovery-20261027/qualified-v3/review-v1-positive/auth-private-current.json')
    subject=auth['subjects']['account'];second_subject=auth['subjects']['same_person']
    assert subject['email'].endswith('@example.invalid') and second_subject['email'].endswith('@example.invalid') and subject['id']!=second_subject['id']
    with httpx.Client(timeout=10,trust_env=False) as client:
        response=client.post('http://127.0.0.1:55581/auth/v1/token?grant_type=password',headers={'apikey':auth['anon_key']},json={'email':subject['email'],'password':subject['password']})
        assert response.status_code==200 and response.json()['user']['id']==subject['id'],'synthetic_provider_authentication'
        token=response.json()['access_token']
        response=client.post('http://127.0.0.1:55581/auth/v1/token?grant_type=password',headers={'apikey':auth['anon_key']},json={'email':second_subject['email'],'password':second_subject['password']})
        assert response.status_code==200 and response.json()['user']['id']==second_subject['id'],'second_synthetic_provider_authentication'
        second_token=response.json()['access_token']
    processes=[];logs=[]
    def start(path,environment,label):
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        log=open(out/(label+'.log'),'xb');logs.append(log)
        process=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(port),'--no-access-log','--log-level','warning'],cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**environment},stdout=log,stderr=log);processes.append(process)
        origin='http://127.0.0.1:'+str(port)
        with httpx.Client(timeout=1,trust_env=False) as client:
            for _ in range(100):
                assert process.poll() is None,'api_start_failed'
                try:
                    if client.get(origin+'/health').status_code==200:return origin
                except httpx.ConnectError:time.sleep(.05)
        raise AssertionError('api_health_failed')
    try:
        # Provision only explicit synthetic capabilities in the fresh clone through
        # delivered protected Access commands, never by replacing HTTP decisions.
        from sqlalchemy import create_engine
        sys.path.insert(0,str(ROOT/'services/access'))
        import access_operator
        from dataclasses import asdict
        receipts=[]
        def provision(command,payload,org=None):
            value={'schema_version':1,'operation_id':str(uuid.uuid4()),'command':command,'scope':{'kind':'platform'} if org is None else {'kind':'organization','org_id':org},'payload':payload,'reason_code':'synthetic_fixture','evidence_ref':'fixture:e1-write'}
            engine=create_engine(urls['access_operator'].replace('postgresql://','postgresql+psycopg://',1),hide_parameters=True)
            try:
                with engine.connect() as connection:result=access_operator.execute(connection,json.dumps(value).encode())
            finally:engine.dispose()
            receipts.append({'command':value,'receipt':json.loads(json.dumps(asdict(result),default=lambda item:item.isoformat()))})
            return result
        with psycopg.connect(raw(urls['admin'])) as c:
            members=c.execute('SELECT org_id,id FROM identity.org_member WHERE user_id=%s AND deleted_at IS NULL ORDER BY org_id',(subject['id'],)).fetchall()
            assert len(members)>=2,'two_synthetic_organizations_required'
            executor=c.execute("SELECT executor_actor_id FROM access.operator_principals WHERE database_login='access_operator'").fetchone()[0]
        with psycopg.connect(raw(urls['access'])) as c:
            for organization,member in members:
                for command in ('organization_application.configure','grant.assign','grant.revoke'):
                    target=subject['id'] if command.startswith('grant.') else None
                    existing=c.execute("SELECT enabled FROM access.operator_authorities WHERE database_login='access_operator' AND command=%s AND scope_kind='organization' AND org_id=%s AND application_id='reference' AND target_account_id IS NOT DISTINCT FROM %s",(command,organization,target)).fetchall()
                    if existing:assert all(row[0] for row in existing),'synthetic_authority_disabled'
                    else:c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'access_operator',%s,'organization',%s,'reference',%s,true,%s,%s)",(uuid.uuid4(),command,organization,target,executor,executor))
        cohort=read_private_json(ROOT/'.local/leave-discovery-20261027/qualified-v3/review-v1-positive/discovery-cohort-private.json')
        order={value:index for index,value in enumerate(cohort['org_ids'])}
        members.sort(key=lambda row:order.get(str(row[0]),999))
        same_org=str(members[0][0])
        with psycopg.connect(raw(urls['admin'])) as c:
            second_member=c.execute('SELECT id FROM identity.org_member WHERE org_id=%s AND user_id=%s AND deleted_at IS NULL',(same_org,second_subject['id'])).fetchone()
            previous=c.execute('SELECT id FROM identity.org_member WHERE org_id=%s AND user_id=%s ORDER BY id DESC LIMIT 1',(same_org,second_subject['id'])).fetchone()
        if second_member is None:
            import identity_operator
            command={'schema_version':1,'operation_id':str(uuid.uuid4()),'command':'membership.join','scope':{'kind':'organization','org_id':same_org},'payload':{'account_id':second_subject['id'],'expected_previous_membership_id':str(previous[0]) if previous else None,'is_owner':False},'reason_code':'synthetic_fixture','evidence_ref':'fixture:e1-write-two-accounts'}
            engine=create_engine(urls['identity_operator'].replace('postgresql://','postgresql+psycopg://',1),hide_parameters=True)
            try:
                with engine.connect() as c:joined=identity_operator.execute(c,json.dumps(command).encode())
            finally:engine.dispose()
            second_member=(joined.result.target.membership_id,)
            receipts.append({'owner':'identity','command':command,'receipt':json.loads(json.dumps(asdict(joined),default=lambda item:item.isoformat()))})
        with psycopg.connect(raw(urls['access'])) as c:
            for command in ('grant.assign','grant.revoke'):
                exists=c.execute("SELECT enabled FROM access.operator_authorities WHERE database_login='access_operator' AND command=%s AND scope_kind='organization' AND org_id=%s AND application_id='reference' AND target_account_id=%s",(command,same_org,second_subject['id'])).fetchall()
                if exists:assert all(row[0] for row in exists),'second_authority_disabled'
                else:c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'access_operator',%s,'organization',%s,'reference',%s,true,%s,%s)",(uuid.uuid4(),command,same_org,second_subject['id'],executor,executor))
        for organization,member in members:
            with psycopg.connect(raw(urls['admin'])) as c:
                existing=c.execute("SELECT enabled,revision FROM access.organization_applications WHERE org_id=%s AND app_id='reference'",(organization,)).fetchone()
            if existing is None:provision('organization_application.configure',{'app_id':'reference','enabled':True,'expected_absent':True},str(organization))
            elif not existing[0]:provision('organization_application.configure',{'app_id':'reference','enabled':True,'expected_revision':str(existing[1])},str(organization))
            for permission in ('reference.record.create','reference.record.read'):
                with psycopg.connect(raw(urls['admin'])) as c:existing=c.execute('SELECT id,revision,revoked_at FROM access.grants WHERE org_id=%s AND user_id=%s AND permission=%s',(organization,subject['id'],permission)).fetchone()
                if existing is None:provision('grant.assign',{'account_id':subject['id'],'membership_id':str(member),'permission':permission,'expected_absent':True},str(organization))
                else:assert existing[2] is None,'retired_fixture_grant_requires_explicit_recovery'
        for permission in ('reference.record.create','reference.record.read'):
            with psycopg.connect(raw(urls['admin'])) as c:existing=c.execute('SELECT revision,revoked_at FROM access.grants WHERE org_id=%s AND user_id=%s AND permission=%s',(same_org,second_subject['id'],permission)).fetchone()
            if existing is None:provision('grant.assign',{'account_id':second_subject['id'],'membership_id':str(second_member[0]),'permission':permission,'expected_absent':True},same_org)
            else:assert existing[1] is None,'second_grant_retired'
        write_new_private_json(private/'access-provisioning.json',{'receipts':receipts})
        access_key=secrets.token_urlsafe(32)
        origin=start(ROOT/'services/access',{'ACCESS_DATABASE_URL':urls['runtime'],'CAPABILITY_ACCESS_DATABASE_URL':urls['runtime'],'REFERENCE_SERVICE_KEY':access_key,'SUPABASE_URL':'http://127.0.0.1:55581','SUPABASE_ANON_KEY':auth['anon_key']},'access')
        # Discover current positive fixture organizations through Identity membership;
        # then provision explicit Reference admission/grants through existing owner
        # protected commands (the command shape is determined below).
        with psycopg.connect(raw(urls['admin'])) as c:
            orgs=[str(r[0]) for r in members]
            assert len(orgs)>=2,'two_synthetic_organizations_required'
            write_new_private_json(private/'cohort.json',{'account_id':subject['id'],'org_ids':orgs})
        # Required current authority is checked before any reference effect. Existing
        # positive fixture grants are inspected by the public API, never injected.
        with httpx.Client(base_url=origin,timeout=4,trust_env=False) as client:
            response=client.post('/v2/check',headers={'Authorization':'Bearer '+token,'X-Service-Key':access_key},json={'permission':'reference.record.create','authorization_scope':{'kind':'organization','org_id':orgs[0]}})
            assert response.status_code==200,'reference_fixture_grant_missing'
            decision=response.json();actor=decision['actor_id']
            response=client.post('/v2/check',headers={'Authorization':'Bearer '+second_token,'X-Service-Key':access_key},json={'permission':'reference.record.create','authorization_scope':{'kind':'organization','org_id':orgs[0]}})
            assert response.status_code==200 and response.json()['account_id']==second_subject['id'],'second_current_organization_capability'
            second_actor=response.json()['actor_id']
        environment={'REFERENCE_DATABASE_URL':urls['reference_runtime'],'REFERENCE_ACCESS_ORIGIN':origin,'REFERENCE_SERVICE_KEY':access_key,'REFERENCE_FINGERPRINT_ACTIVE_KEY_ID':'old','REFERENCE_FINGERPRINT_KEYS':json.dumps(keyring)}
        apis=[start(t/'api',environment,'reference-'+str(i)) for i,t in enumerate(targets)]
        headers={'Authorization':'Bearer '+token};org=orgs[0];other=orgs[1];operation=str(uuid.uuid4());body={'operation_id':operation,'label':'Exact Label  '};basepath='/v1/organizations/'+org
        bad_service=start(targets[1]/'api',{**environment,'REFERENCE_SERVICE_KEY':'synthetic-invalid-key'},'reference-service-denied')
        with socket.socket() as unused:unused.bind(('127.0.0.1',0));unavailable='http://127.0.0.1:'+str(unused.getsockname()[1])
        outage=start(targets[1]/'api',{**environment,'REFERENCE_ACCESS_ORIGIN':unavailable},'reference-access-outage')
        negative_results=[]
        for endpoint,auth_header,status,error in [(apis[0],{},401,'authentication_required'),(apis[0],{'Authorization':'Bearer synthetic-invalid-provider-token'},401,'authentication_required'),(bad_service,headers,403,'service_access_denied'),(outage,headers,503,'authorization_unavailable')]:
            with httpx.Client(base_url=endpoint,timeout=12,trust_env=False) as client:
                r=client.post(basepath+'/records',headers=auth_header,json={'operation_id':str(uuid.uuid4()),'label':'Must not write'})
                observed=r.json().get('error_id')
                safe=observed if observed in {'authentication_required','service_access_denied','access_denied','authorization_unavailable','internal_error','validation_failed','operation_verification_unavailable'} else 'unrecognized'
                negative_results.append({'case':len(negative_results)+1,'expected_status':status,'expected_error_id':error,'actual_status':r.status_code,'actual_error_id':safe})
                (out/'authorization-negative-checks.json').write_text(json.dumps(negative_results,indent=2)+'\n')
                assert r.status_code==status and observed==error,'authorization_negative_contract:'+str(len(negative_results))+':'+str(r.status_code)+':'+safe
            with psycopg.connect(raw(urls['admin'])) as c:assert c.execute('SELECT (SELECT count(*) FROM reference.record),(SELECT count(*) FROM reference.operation_outcome)').fetchone()==(0,0),'authorization_negative_mutation'
        checks+=['missing-and-real-provider-invalid-token-denied','actual-service-key-denial-before-write','actual-access-http-outage-before-write']
        with psycopg.connect(raw(urls['reference_runtime'])) as c:assert c.execute('SHOW timezone').fetchone()==('Africa/Johannesburg',),'non_utc_session_required'
        def business_count():
            with psycopg.connect(raw(urls['admin'])) as c:return c.execute('SELECT count(*) FROM reference.record WHERE org_id=%s',(org,)).fetchone()[0]
        def one_effect(before_count,operation_id,labels,account=subject['id']):
            with psycopg.connect(raw(urls['admin'])) as c:
                assert c.execute('SELECT count(*) FROM reference.record WHERE org_id=%s',(org,)).fetchone()==(before_count+1,),'exact_business_effect_count'
                assert c.execute('SELECT count(*) FROM reference.record WHERE org_id=%s AND label=ANY(%s)',(org,labels)).fetchone()==(1,),'exact_label_effect_count'
                assert c.execute("SELECT count(*) FROM reference.operation_outcome WHERE org_id=%s AND account_id=%s AND command_type='reference.record.create' AND operation_id=%s",(org,account,operation_id)).fetchone()==(1,),'exact_outcome_count'
        held=str(uuid.uuid4());held_body={'operation_id':held,'label':'Held lock '+held[:8]};held_before=business_count()
        with psycopg.connect(raw(urls['admin'])) as locker:
            locker.execute('SELECT pg_advisory_xact_lock(%s)',(outcome_lock_key(OutcomeKey('reference',org,subject['id'],'reference.record.create',held)),))
            with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as client:
                started=time.monotonic();r=client.post(basepath+'/records',headers=headers,json=held_body)
                assert r.status_code==409 and r.json()['error_id']=='operation_busy' and time.monotonic()-started<3.5,'native_held_lock_timeout'
            assert business_count()==held_before,'held_lock_effect'
            with psycopg.connect(raw(urls['admin'])) as c:assert c.execute('SELECT count(*) FROM reference.operation_outcome WHERE operation_id=%s',(held,)).fetchone()==(0,)
            locker.rollback()
        with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as client:assert client.post(basepath+'/records',headers=headers,json=held_body).status_code==201
        one_effect(held_before,held,[held_body['label']]);checks+=['actual-held-operation-lock-timeout-busy-no-effect','held-operation-retry-after-release-one-effect']
        with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as client:
            initial_count=business_count()
            r=client.post(basepath+'/records',headers=headers,json=body);assert r.status_code==201,'first_create';receipt=r.json()
            assert set(receipt)=={'result_version','command_type','operation_id','org_id','record_id','created_by_actor_id','created_at'} and receipt['created_by_actor_id']==actor
            assert r.headers['cache-control']=='private, no-store'
            assert client.post(basepath+'/records',headers=headers,json=body).json()==receipt
            one_effect(initial_count,operation,[body['label']])
            r=client.post(basepath+'/records',headers=headers,json={**body,'label':'changed'});assert r.status_code==409 and r.json()['error_id']=='operation_payload_mismatch'
            assert client.get(basepath+'/operations/'+operation,headers=headers).json()==receipt
            record=client.get(basepath+'/records/'+receipt['record_id'],headers=headers).json()
            assert record['label']==body['label'] and record['created_by_actor_id']==record['updated_by_actor_id']==actor and record['created_at']==record['updated_at']==receipt['created_at']
            assert datetime.fromisoformat(receipt['created_at']).utcoffset()==timedelta(0)
            missing=str(uuid.uuid4());r=client.get(basepath+'/operations/'+missing,headers=headers);assert r.status_code==202 and r.json()=={'status':'unresolved','operation_id':missing}
            checks+=['real-provider-access-reference-http','exact-capability-no-employment','compact-receipt-actor-utc-attribution','identical-replay-recovery','changed-label-mismatch','absent-outcome-unresolved']
            checks+=['non-utc-session-create-read-recovery-serialize-utc','identical-retry-exact-persisted-cardinality']
            shared_operation=str(uuid.uuid4());shared_labels=['Account one '+shared_operation[:8],'Account two '+shared_operation[:8]]
            shared_headers=[headers,{'Authorization':'Bearer '+second_token}];shared_receipts=[];shared_before=business_count()
            for account_index,account_headers in enumerate(shared_headers):
                absent=client.get(basepath+'/operations/'+shared_operation,headers=account_headers)
                assert absent.status_code==202,'other_account_receipt_disclosed'
                r=client.post(basepath+'/records',headers=account_headers,json={'operation_id':shared_operation,'label':shared_labels[account_index]})
                assert r.status_code==201 and r.json()['created_by_actor_id']==[actor,second_actor][account_index]
                shared_receipts.append(r.json())
            assert shared_receipts[0]['record_id']!=shared_receipts[1]['record_id'],'two_accounts_shared_operation_collided'
            for index,account_headers in enumerate(shared_headers):
                assert client.get(basepath+'/operations/'+shared_operation,headers=account_headers).json()==shared_receipts[index]
                assert client.post(basepath+'/records',headers=account_headers,json={'operation_id':shared_operation,'label':shared_labels[index]}).json()==shared_receipts[index]
            with psycopg.connect(raw(urls['admin'])) as c:
                assert c.execute('SELECT count(*) FROM reference.record WHERE org_id=%s',(org,)).fetchone()==(shared_before+2,)
                assert c.execute('SELECT count(*) FROM reference.record WHERE org_id=%s AND label=ANY(%s)',(org,shared_labels)).fetchone()==(2,)
                assert c.execute('SELECT account_id,count(*) FROM reference.operation_outcome WHERE org_id=%s AND operation_id=%s GROUP BY account_id ORDER BY account_id',(org,shared_operation)).fetchall()==sorted([(uuid.UUID(subject['id']),1),(uuid.UUID(second_subject['id']),1)])
            checks+=['two-current-authorized-accounts-shared-operation-distinct-effects','two-account-recovery-isolation-and-exact-cardinality']
            def post(data):
                with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as c:
                    result=c.post(basepath+'/records',headers=headers,json=data);return result.status_code,result.json()
            race={'operation_id':str(uuid.uuid4()),'label':'Concurrent'}
            before_race=business_count()
            with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(post,[race,race]))
            assert sorted(s for s,_ in results)==[200,201] and results[0][1]==results[1][1]
            one_effect(before_race,race['operation_id'],[race['label']])
            race={'operation_id':str(uuid.uuid4()),'label':'Race A'}
            before_race=business_count()
            with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(post,[race,{**race,'label':'Race B'}]))
            assert sorted(s for s,_ in results)==[201,409]
            one_effect(before_race,race['operation_id'],['Race A','Race B'])
            checks+=['concurrent-identical-one-effect','concurrent-changed-one-winner']
            # Previous/second generated consumer reads and replays original result.
            with httpx.Client(base_url=apis[1],timeout=12,trust_env=False) as second:
                assert second.post(basepath+'/records',headers=headers,json=body).json()==receipt
                assert second.get(basepath+'/records/'+receipt['record_id'],headers=headers).json()==record
                second_body={'operation_id':str(uuid.uuid4()),'label':'Second target'}
                assert second.post(basepath+'/records',headers=headers,json=second_body).status_code==201
            checks+=['second-generated-target-same-contract','previous-consumer-forward-migration-compatible']
            with psycopg.connect(raw(urls['admin'])) as c:c.execute('ALTER TABLE reference.operation_outcome ADD CONSTRAINT fixture_reject CHECK(false) NOT VALID')
            rollback={'operation_id':str(uuid.uuid4()),'label':'Rollback'};r=client.post(basepath+'/records',headers=headers,json=rollback);assert r.status_code==500
            with psycopg.connect(raw(urls['admin'])) as c:
                assert c.execute('SELECT count(*) FROM reference.record WHERE label=%s',('Rollback',)).fetchone()==(0,)
                assert c.execute('SELECT count(*) FROM reference.operation_outcome WHERE operation_id=%s',(rollback['operation_id'],)).fetchone()==(0,)
                c.execute('ALTER TABLE reference.operation_outcome DROP CONSTRAINT fixture_reject')
            checks+=['precommit-receipt-failure-atomic-rollback']
            # Simulate lost API response by closing an actual TCP request after send;
            # observe the same retained operation through independent lookup.
            lost={'operation_id':str(uuid.uuid4()),'label':'Lost response'}
            with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as c:
                with c.stream('POST',basepath+'/records',headers=headers,json=lost) as response:assert response.status_code==201
            found=client.get(basepath+'/operations/'+lost['operation_id'],headers=headers);assert found.status_code==200
            assert client.post(basepath+'/records',headers=headers,json=lost).json()==found.json()
            checks+=['discarded-response-durable-recovery']
        with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as client:
            # Organization scope and for-profit eligibility use the same current
            # admission/capability contract, with no employment prerequisite.
            r=client.get('/v1/organizations/'+other+'/records/'+receipt['record_id'],headers=headers);assert r.status_code==404
            r=client.get('/v1/organizations/'+other+'/operations/'+operation,headers=headers);assert r.status_code==202
            r=client.post('/v1/organizations/'+other+'/records',headers=headers,json=body);assert r.status_code==201 and r.json()['org_id']==other
            foreign_record=r.json()['record_id']
            checks+=['foreign-resource-not-disclosed','organization-operation-key-isolation','second-for-profit-organization-create']
            with psycopg.connect(raw(urls['admin'])) as c:
                assert c.execute("SELECT count(*) FROM reference.record WHERE org_id=%s",(other,)).fetchone()[0]>=1
                assert c.execute("SELECT settings->>'fixture_type' FROM identity.org WHERE id=%s",(other,)).fetchone()[0]=='for_profit','for_profit_fixture_required'
                assert c.execute("SELECT to_regclass('people.employment')").fetchone()==(None,),'no_employment_fixture_required'
            # Current revocation and enablement precede receipt disclosure/replay.
            def admission(enabled):
                with psycopg.connect(raw(urls['admin'])) as c:revision=c.execute("SELECT revision FROM access.organization_applications WHERE org_id=%s AND app_id='reference'",(org,)).fetchone()[0]
                provision('organization_application.configure',{'app_id':'reference','enabled':enabled,'expected_revision':str(revision)},org)
            admission(False)
            for path,method in [(basepath+'/operations/'+operation,'GET'),(basepath+'/records','POST')]:
                r=client.request(method,path,headers=headers,json=body if method=='POST' else None);assert r.status_code==403 and r.json()['error_id']=='access_denied'
            admission(True)
            with psycopg.connect(raw(urls['admin'])) as c:grant=c.execute("SELECT id,membership_id,revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='reference.record.create'",(org,subject['id'])).fetchone()
            provision('grant.revoke',{'grant_id':grant[0],'account_id':subject['id'],'membership_id':str(grant[1]),'permission':'reference.record.create','expected_revision':str(grant[2])},org)
            r=client.get(basepath+'/operations/'+operation,headers=headers);assert r.status_code==403
            with psycopg.connect(raw(urls['admin'])) as c:revision=c.execute("SELECT revision FROM access.grants WHERE id=%s",(grant[0],)).fetchone()[0]
            provision('grant.assign',{'account_id':subject['id'],'membership_id':str(grant[1]),'permission':'reference.record.create','expected_revision':str(revision)},org)
            checks+=['disable-blocks-replay-and-recovery','revocation-blocks-existing-receipt','reenable-rechecks-valid-authority']
            with psycopg.connect(raw(urls['admin'])) as c:
                original=c.execute('SELECT fingerprint_version,fingerprint_algorithm,result FROM reference.operation_outcome WHERE org_id=%s AND operation_id=%s',(org,operation)).fetchone()
            for column,value in [('fingerprint_version',99),('fingerprint_algorithm','unsupported'),('result',json.dumps({**receipt,'result_version':99})),('result',json.dumps({**receipt,'label':'PRIVATE_SENTINEL'}))]:
                with psycopg.connect(raw(urls['admin'])) as c:c.execute(sql.SQL('UPDATE reference.operation_outcome SET {}={} WHERE org_id=%s AND operation_id=%s').format(sql.Identifier(column),sql.SQL('%s::jsonb' if column=='result' else '%s')),(value,org,operation))
                r=client.get(basepath+'/operations/'+operation,headers=headers);assert r.status_code==503 and r.json()['error_id']=='operation_verification_unavailable' and 'PRIVATE_SENTINEL' not in r.text
                with psycopg.connect(raw(urls['admin'])) as c:c.execute('UPDATE reference.operation_outcome SET fingerprint_version=%s,fingerprint_algorithm=%s,result=%s::jsonb WHERE org_id=%s AND operation_id=%s',(original[0],original[1],json.dumps(original[2]),org,operation))
            checks+=['unsupported-history-and-malformed-result-fail-closed-retained']
        # Direct restricted role protection and transaction-local scope reuse.
        from psycopg.rows import dict_row
        async def local_checks():
            c=await psycopg.AsyncConnection.connect(raw(urls['reference_runtime']),row_factory=dict_row)
            try:
                budget=Budget();context=VerifiedContext(org,subject['id'],actor,'all_write',time.monotonic())
                async with transaction(c,budget,context):
                    cursor=await execute(c,budget,'SELECT count(*) AS count FROM reference.record');assert (await cursor.fetchone())['count']>=1
                cursor=await c.execute("SELECT current_setting('app.org_id',true) AS org,current_setting('app.account_id',true) AS account,current_setting('app.actor_id',true) AS actor,current_setting('app.mode',true) AS mode");assert all(v in ('',None) for v in (await cursor.fetchone()).values());await c.rollback()
                try:
                    budget=Budget();context=VerifiedContext(org,subject['id'],actor,'all_write',time.monotonic())
                    async with transaction(c,budget,context):raise RuntimeError('fixture_rollback')
                except RuntimeError:pass
                cursor=await c.execute('SELECT count(*) AS count FROM reference.record');assert (await cursor.fetchone())['count']==0;await c.rollback()
                budget=Budget();context=VerifiedContext(org,str(uuid.uuid4()),actor,'all_write',time.monotonic())
                async with transaction(c,budget,context):
                    cursor=await execute(c,budget,'SELECT count(*) AS count FROM reference.operation_outcome');assert (await cursor.fetchone())['count']==0
                class ExpectedDenial(Exception):pass
                async def refuses(statement,parameters,state,mode='all_write'):
                    try:
                        async with transaction(c,Budget(),VerifiedContext(org,subject['id'],actor,mode,time.monotonic())):
                            try:await c.execute(statement,parameters)
                            except psycopg.Error as error:
                                assert error.sqlstate==state,'alternate_sql_wrong_failure'
                                raise ExpectedDenial() from None
                            else:raise AssertionError('alternate_sql_constraint_missing')
                    except ExpectedDenial:pass
                insert='INSERT INTO reference.record(id,org_id,label) VALUES(%s,%s,%s)'
                await refuses(insert,(uuid.uuid4(),org,' invalid'), '23514')
                await refuses(insert,('00000000-0000-0000-0000-000000000000',org,'Nil'), '23514')
                await refuses(insert,(uuid.uuid4(),other,'Foreign'), '42501')
                await refuses(insert,(uuid.uuid4(),org,'Read mode'), '42501',mode='all_read')
                await refuses('INSERT INTO reference.operation_outcome SELECT * FROM reference.operation_outcome WHERE org_id=%s AND operation_id=%s',(org,operation),'23505')
                await refuses("INSERT INTO reference.operation_outcome(org_id,account_id,command_type,operation_id,record_id,fingerprint_version,fingerprint_algorithm,fingerprint_key_id,fingerprint_digest,result) VALUES(%s,%s,'reference.record.create',%s,%s,1,'hmac-sha256','old',%s,'{}'::jsonb)",(org,subject['id'],uuid.uuid4(),foreign_record,b'x'*32),'23502')
                async with transaction(c,Budget(),VerifiedContext(org,subject['id'],actor,'all_write',time.monotonic())):
                    cursor=await c.execute("INSERT INTO reference.record(id,org_id,label,created_by_actor_id,created_at,updated_by_actor_id,updated_at) VALUES(%s,%s,'Attribution override',%s,'2000-01-01T00:00:00Z',%s,'2000-01-01T00:00:00Z') RETURNING created_by_actor_id,updated_by_actor_id,created_at,updated_at",(uuid.uuid4(),org,uuid.uuid4(),uuid.uuid4()))
                    attributed=await cursor.fetchone()
                    assert str(attributed['created_by_actor_id'])==str(attributed['updated_by_actor_id'])==actor and attributed['created_at']==attributed['updated_at'] and attributed['created_at'].year>2000,'server_attribution_override'
            finally:await c.close()
        asyncio.run(local_checks());checks+=['reused-connection-commit-context-cleared','reused-connection-rollback-context-cleared','missing-scope-denial','receipt-account-isolation']
        checks+=['alternate-sql-label-and-nonnil-id-constraints','alternate-sql-foreign-org-and-read-mode-write-denials','database-operation-uniqueness-without-advisory-lock','same-org-resource-foreign-key-enforced','server-attribution-overrides-supplied-values']
        # Isolate the ordinary FK from the runtime attribution trigger's earlier
        # missing-record rejection. This protected scratch-only transaction rolls
        # back its trigger disable together with the deliberately invalid insert.
        with psycopg.connect(raw(urls['admin'])) as c:
            try:
                c.execute('ALTER TABLE reference.operation_outcome DISABLE TRIGGER stamp_outcome')
                c.execute("INSERT INTO reference.operation_outcome(org_id,account_id,command_type,operation_id,record_id,fingerprint_version,fingerprint_algorithm,fingerprint_key_id,fingerprint_digest,result,created_by_actor_id,created_at) VALUES(%s,%s,'reference.record.create',%s,%s,1,'hmac-sha256','old',%s,'{}'::jsonb,%s,statement_timestamp())",(org,subject['id'],uuid.uuid4(),foreign_record,b'x'*32,actor))
            except psycopg.Error as error:
                assert error.sqlstate=='23503','same_org_fk_wrong_failure'
                c.rollback()
            else:raise AssertionError('same_org_fk_missing')
        denials=['CREATE TABLE reference.denied(id int)','CREATE TABLE public.denied(id int)','UPDATE reference.record SET label=label','DELETE FROM reference.record','TRUNCATE reference.record','SELECT * FROM reference.alembic_version','SELECT * FROM identity.org_member','SELECT * FROM access.applications','SET ROLE reference_owner','SET ROLE reference_migrator']
        for statement in denials:
            with psycopg.connect(raw(urls['reference_runtime'])) as c:
                try:c.execute(statement)
                except psycopg.Error as e:assert e.sqlstate=='42501'
                else:raise AssertionError('restricted_runtime_action_allowed')
        checks+=['runtime-no-ddl-update-delete-truncate-ledger-cross-owner-escalation']
        # A real server commit succeeds while this dedicated network connection
        # withholds its acknowledgement beyond the original ten-second budget.
        from access_client import AccessClient
        proxy=CommitProxy();late_operation=str(uuid.uuid4())
        async def late_commit():
            budget=Budget();context=await AccessClient(origin,access_key).authorize('Bearer '+token,org,'reference.record.create',budget,str(uuid.uuid4()))
            repository=Repository(make_url(urls['reference_runtime']).set(port=proxy.port).render_as_string(hide_password=False),Keyring('old',json.dumps(keyring)))
            started=time.monotonic()
            try:await repository.run('create',context,budget,late_operation,'Late acknowledgement')
            except WriteError as error:assert str(error)=='outcome_unresolved','late_commit_requires_uncertainty'
            else:raise AssertionError('late_commit_reported_success')
            assert time.monotonic()-started<10.5 and proxy.committed.is_set(),'transport_deadline_not_bounded'
        try:asyncio.run(late_commit())
        finally:proxy.close()
        with httpx.Client(base_url=apis[0],timeout=12,trust_env=False) as client:
            r=client.get(basepath+'/operations/'+late_operation,headers=headers);assert r.status_code==200,'late_committed_outcome_missing'
        checks+=['actual-late-commit-acknowledgement-unresolved','original-deadline-bounds-transport-and-cleanup','late-commit-recovered-after-reconnect']
        # Real Access HTTP and restricted PostgreSQL execute through the generated
        # application while bounded async diagnostics fail independently.
        async def diagnostics():
            captured=[];events=[]
            class Recording(httpx.AsyncBaseTransport):
                def __init__(self):self.inner=httpx.AsyncHTTPTransport()
                async def handle_async_request(self,request):
                    captured.append({'trace_id':request.headers['x-trace-id'],'permission':json.loads(request.content)['permission']})
                    return await self.inner.handle_async_request(request)
            transport=Recording()
            async def exporter(fields):events.append(fields);raise RuntimeError('DIAGNOSTIC_PRIVATE_SENTINEL')
            repository=Repository(urls['reference_runtime'],Keyring('old',json.dumps(keyring)))
            app=create_app(repository,AccessClient(origin,access_key,transport=transport),environment={},exporter=exporter)
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as client:
                r=await client.post(basepath+'/records',headers=headers,json={'operation_id':str(uuid.uuid4()),'label':'Diagnostic success'})
                assert r.status_code==201;await asyncio.sleep(.02)
                assert events and captured and events[0]['trace_id']==captured[0]['trace_id'] and events[0]['trace_id']!=events[0]['operation_id']
                assert set(events[0])=={'event','trace_id','operation_id'} and captured[0]['permission']=='reference.record.create'
            await transport.inner.aclose()
        asyncio.run(diagnostics());checks+=['api-access-trace-link','bounded-diagnostic-export-failure-preserves-business-success']
        # Explicit restart/rotation keeps old retained keys; removal fails closed.
        rotated={**keyring,'new':base64.b64encode(secrets.token_bytes(32)).decode()}
        rotated_api=start(targets[1]/'api',{**environment,'REFERENCE_FINGERPRINT_ACTIVE_KEY_ID':'new','REFERENCE_FINGERPRINT_KEYS':json.dumps(rotated)},'reference-rotation')
        with httpx.Client(base_url=rotated_api,timeout=12,trust_env=False) as client:assert client.post(basepath+'/records',headers=headers,json=body).json()==receipt
        missing_api=start(targets[1]/'api',{**environment,'REFERENCE_FINGERPRINT_ACTIVE_KEY_ID':'new','REFERENCE_FINGERPRINT_KEYS':json.dumps({'new':rotated['new']})},'reference-missing-key')
        with httpx.Client(base_url=missing_api,timeout=12,trust_env=False) as client:
            for method,path,data in [('GET',basepath+'/operations/'+operation,None),('POST',basepath+'/records',body)]:
                r=client.request(method,path,headers=headers,json=data);assert r.status_code==503 and r.json()['error_id']=='operation_verification_unavailable'
        write_new_private_json(private/'rotated-keys.json',rotated);checks+=['process-restart-key-rotation-retained-old-key','missing-key-refuses-without-overwrite']
        write_new_private_json(private/'access-all-command-receipts.json',{'receipts':receipts})
        assert before==public_hashes(source_paths),'source_changed_during_proof'
        generated=public_hashes([p for t in targets for p in t.rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.venv' not in p.parts])
        report={'status':'passed','database':name,'run_id':RUN,'checks':checks,'source_sha256':before,'generated_sha256':generated,'private_ref':'private/fixture.json','remaining':[]}
        write_new_private_json(out/'owned-write-native-proof.json',report)
        print(json.dumps({'status':'passed','checks':len(checks),'evidence':str((out/'owned-write-native-proof.json').relative_to(ROOT))}))
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=5)
                except subprocess.TimeoutExpired:process.kill();process.wait()
        for log in logs:log.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--first',required=True);parser.add_argument('--second',required=True);parser.add_argument('--output',required=True)
    try:main(parser.parse_args())
    except Exception as error:
        import traceback
        print(json.dumps({'status':'failed','exception':type(error).__name__,'sqlstate':getattr(error,'sqlstate',None),'guard':str(error) if type(error) is AssertionError else None,'locations':[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__)]}))
        raise SystemExit(1)
