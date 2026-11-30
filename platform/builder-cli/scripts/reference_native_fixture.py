"""Guarded fresh E1-REF fixture. Never prepare/reset retained owner databases."""
import signal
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

def publish_native_proof(out,report,shutdown):
    if not shutdown or any(item['forced'] or item['returncode'] not in (0,-15,143) for item in shutdown):
        raise AssertionError('native_shutdown_unconfirmed_or_forced')
    write_new_private_json(out/'reference-native-proof.json',report)
    print(json.dumps({'status':'passed','checks':len(report['checks']),'evidence':str((out/'reference-native-proof.json').relative_to(ROOT))}))

def main(args):
    os.umask(0o077)
    guard()
    out=Path(args.output).resolve();targets=[Path(args.first).resolve(),Path(args.second).resolve()]
    assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-ref') and targets[0]==ROOT/'apps/reference' and targets[1].is_relative_to(out) and str(targets[1]).endswith('/apps/reference'),'native_output_invalid'
    fixture=read_private_json(ROOT/'.local/e1-people-20261027/positive-people-private/fixture.json')
    assert fixture['database']=='pep_88a737ddad7b_637fdaa0','native_source_invalid'
    template=fixture['database'];base=fixture['urls'];admin=make_url(base['admin'])
    assert (admin.username,admin.host,admin.port,admin.database)==('supabase_admin','127.0.0.1',55582,template) and not admin.query,'native_source_invalid'
    source_paths=[ROOT/'platform/builder-cli/scripts/reference_native_fixture.py',ROOT/'platform/builder-cli/scripts/reference-browser.mjs',ROOT/'platform/builder-cli/scripts/reference-proof-outcome.mjs',ROOT/'platform/builder-cli/scripts/prove-reference.mjs',ROOT/'platform/builder-cli/src/reference-renderer.ts',Path(__file__),ROOT/'platform/builder-cli/scripts/prove-owned-write.mjs',ROOT/'platform/builder-cli/src/owned-write-renderer.ts',ROOT/'platform/builder-cli/src/recipe.ts',ROOT/'platform/builder-cli/src/generate.ts',ROOT/'platform/builder-cli/schema/scaffold-v1.json',ROOT/'platform/builder-cli/schema/patterns-v1.json']
    source_paths+=list((ROOT/'platform/builder-cli/templates/application/owned-write').rglob('*'))+list((ROOT/'platform/builder-cli/templates/application/write-tools').glob('*.py'))
    source_paths+=list((ROOT/'services/access').glob('*.py'))+list((ROOT/'services/access/migrations').rglob('*.py'))+list((ROOT/'services/app-directory').glob('*.py'))+list((ROOT/'services/app-directory/routers').glob('*.py'))+list((ROOT/'services/app-directory/schemas').glob('*.py'))
    source_paths+=[ROOT/'services/access/tests/identity_native_guard.py',ROOT/'platform/deployment/environments/leave-local.json',ROOT/'platform/deployment/dev.py',ROOT/'platform/deployment/native_cli.py',ROOT/'platform/deployment/release.py']
    for target in targets:
        source_paths+=list((target/'api').glob('*.py'))+list((target/'api/migrations').rglob('*.py'))+list((target/'web/src').rglob('*'))+list((target/'web/scripts').glob('*.mjs'))+[target/'api/pyproject.toml',target/'api/uv.lock',target/'web/package.json',target/'web/vite.config.ts',target/'local.json']
    before=public_hashes(source_paths)
    (out/'native-source-before.json').write_text(json.dumps(before,indent=2)+'\n')
    private=out/'private';private.mkdir(mode=0o700)
    # Names are fixed by the reference contract, so recovery credentials and role
    # custody are retained separately across fresh database attempts.
    custody=ROOT/'platform/deployment/.local/e1-write-private';custody.mkdir(mode=0o700,exist_ok=True)
    role_path=custody/'roles.json'
    if role_path.exists():roles=read_private_json(role_path)
    else:
        roles={name:secrets.token_urlsafe(32) for name in ('reference_migrator','reference_runtime')}
        write_new_private_json(role_path,roles)
    name='ref_88a737ddad7b_'+uuid.uuid4().hex[:8]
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
    migrate(targets[0]);migrate(targets[1]);checks+=['controlled-migration-before-runtime','compatible-generated-consumer-repeat']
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
        process=subprocess.Popen([str(path/'.venv/bin/python') if (path/'.venv/bin/python').exists() else sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(port),'--no-access-log','--log-level','warning'],cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**environment},stdout=log,stderr=log);processes.append(process)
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
            value={'schema_version':1,'operation_id':str(uuid.uuid4()),'command':command,'scope':{'kind':'platform'} if org is None else {'kind':'organization','org_id':org},'payload':payload,'reason_code':'synthetic_fixture','evidence_ref':'fixture:e1-ref'}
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
            command={'schema_version':1,'operation_id':str(uuid.uuid4()),'command':'membership.join','scope':{'kind':'organization','org_id':same_org},'payload':{'account_id':second_subject['id'],'expected_previous_membership_id':str(previous[0]) if previous else None,'is_owner':False},'reason_code':'synthetic_fixture','evidence_ref':'fixture:e1-ref-two-accounts'}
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
        # Directory publication is explicit and limited to this synthetic local run.
        directory_key=secrets.token_urlsafe(32)
        # Access must recognize Directory independently of the Reference caller.
        # Restart the isolated Access process with both server-only caller keys.
        access_process=processes[0];access_process.terminate();access_process.wait(timeout=5)
        origin=start(ROOT/'services/access',{'ACCESS_DATABASE_URL':urls['runtime'],'CAPABILITY_ACCESS_DATABASE_URL':urls['runtime'],'REFERENCE_SERVICE_KEY':access_key,'DIRECTORY_SERVICE_KEY':directory_key,'SUPABASE_URL':'http://127.0.0.1:55581','SUPABASE_ANON_KEY':auth['anon_key']},'access-with-directory')
        environment['REFERENCE_ACCESS_ORIGIN']=origin
        for process in processes[1:3]:process.terminate();process.wait(timeout=5)
        apis=[start(t/'api',environment,'reference-current-'+str(i)) for i,t in enumerate(targets)]
        def free_port():
            with socket.socket() as listener:listener.bind(('127.0.0.1',0));return listener.getsockname()[1]
        frontend_ports=[free_port(),free_port()]
        directory=start(ROOT/'services/app-directory',{'ACCESS_URL':origin,'DIRECTORY_SERVICE_KEY':directory_key,'APP_PUBLISH_REFERENCE':'true','APP_URL_REFERENCE':'http://127.0.0.1:'+str(frontend_ports[0]),'CORS_ORIGINS':json.dumps(['http://127.0.0.1:'+str(frontend_ports[0])]),'SUPABASE_URL':'http://127.0.0.1:55581','SUPABASE_ANON_KEY':auth['anon_key']},'directory')
        # Direct API evidence complements, but never substitutes for browser sign-in.
        headers={'Authorization':'Bearer '+token};org=orgs[0];other=orgs[1]
        with psycopg.connect(raw(urls['admin'])) as c:assert c.execute("SELECT count(*) FROM identity.org WHERE id=ANY(%s::uuid[]) AND settings->>'fixture_type'='for_profit'",(orgs,)).fetchone()[0]>=1,'for_profit_organization_required'
        checks+=['two-organizations-including-for-profit']
        unavailable='http://127.0.0.1:'+str(free_port())
        outage=start(targets[1]/'api',{**environment,'REFERENCE_ACCESS_ORIGIN':unavailable},'reference-access-outage')
        invalid_service=start(targets[1]/'api',{**environment,'REFERENCE_SERVICE_KEY':'synthetic-invalid-service-key'},'reference-service-denied')
        with httpx.Client(timeout=12,trust_env=False) as client:
            for endpoint,status,error_id in [(outage,503,'authorization_unavailable'),(invalid_service,403,'service_access_denied')]:
                for method,route,data in [('GET','/v1/me/organizations',None),('POST','/v1/organizations/'+org+'/records',{'operation_id':str(uuid.uuid4()),'label':'Must not write'})]:
                    result=client.request(method,endpoint+route,headers=headers,json=data);assert result.status_code==status and result.json()['error_id']==error_id,'actual_http_dependency_failure'
        with psycopg.connect(raw(urls['admin'])) as c:assert c.execute('SELECT count(*) FROM reference.record').fetchone()==(0,),'dependency_failure_no_write'
        checks+=['actual-access-http-outage','actual-service-key-denial-no-effects']
        with httpx.Client(timeout=12,trust_env=False) as client:
            for api in apis:
                path=api+'/v1/organizations/'+org
                response=client.get(api+'/v1/me/organizations',headers=headers);assert response.status_code==200 and org in [o['org_id'] for o in response.json()['organizations']],'current_entry'
                for query in ('?application=leave','?cursor=bad','?cursor=bad&cursor=bad'):
                    r=client.get(api+'/v1/me/organizations'+query,headers=headers);assert r.status_code==422,'entry_query_validation'
                assert client.get(api+'/v1/me/organizations',headers={'Authorization':'Bearer invalid-provider-token'}).status_code==401,'entry_real_authentication'
                operation=str(uuid.uuid4());body={'operation_id':operation,'label':'Direct exact  label '}
                r=client.post(path+'/records',headers=headers,json=body);assert r.status_code==201,'direct_create';receipt=r.json()
                r=client.get(path+'/records/'+receipt['record_id'],headers=headers);assert r.status_code==200 and r.json()['label']==body['label'] and r.json()['created_by_actor_id']==actor,'exact_read_attribution'
                assert client.post(path+'/records',headers=headers,json=body).json()==receipt,'exact_replay'
                changed=client.post(path+'/records',headers=headers,json={**body,'label':'Changed'});assert changed.status_code==409 and changed.json()['error_id']=='operation_payload_mismatch','changed_payload'
                assert client.get(api+'/v1/organizations/'+other+'/records/'+receipt['record_id'],headers=headers).status_code==404,'foreign_record'
                assert client.get(api+'/v1/organizations/'+str(uuid.uuid4())+'/records/'+receipt['record_id'],headers=headers).status_code==403,'foreign_organization'
                assert client.get(path+'/operations/'+operation,headers={'Authorization':'Bearer '+second_token}).status_code==202,'account_receipt_isolation'
                for value in ('',' leading','é','x'*81):
                    assert client.post(path+'/records',headers=headers,json={'operation_id':str(uuid.uuid4()),'label':value}).status_code==422,'label_validation'
                assert client.post(path+'/records',headers=headers,json={'operation_id':str(uuid.uuid4()),'label':'Spoof','created_by_actor_id':actor}).status_code==422,'spoofed_attribution'
            checks+=['real-provider-entry','entry-closed-query','exact-create-read-attribution','replay-and-changed-payload','foreign-org-record-and-account-key','invalid-label-and-attribution-refusal']
        # Read-only/create-only/denied states use explicit current grant commands in
        # this clone; the independent account is never a fabricated positive session.
        def grant_row(permission):
            with psycopg.connect(raw(urls['admin'])) as c:return c.execute('SELECT id,revision,revoked_at FROM access.grants WHERE org_id=%s AND user_id=%s AND permission=%s',(org,second_subject['id'],permission)).fetchone()
        def revoke(permission):
            row=grant_row(permission);assert row and row[2] is None
            provision('grant.revoke',{'grant_id':str(row[0]),'account_id':second_subject['id'],'membership_id':str(second_member[0]),'permission':permission,'expected_revision':str(row[1])},org)
        def restore(permission):
            row=grant_row(permission)
            provision('grant.assign',{'account_id':second_subject['id'],'membership_id':str(second_member[0]),'permission':permission,'expected_revision':str(row[1])},org)
        second_headers={'Authorization':'Bearer '+second_token};path=apis[0]+'/v1/organizations/'+org
        revoke('reference.record.create')
        with httpx.Client(timeout=12,trust_env=False) as client:
            assert client.post(path+'/records',headers=second_headers,json={'operation_id':str(uuid.uuid4()),'label':'Read only must fail'}).status_code==403,'read_only_create_denial'
            assert client.get(path+'/records/'+receipt['record_id'],headers=second_headers).status_code==200,'read_only_read'
        restore('reference.record.create');revoke('reference.record.read')
        with httpx.Client(timeout=12,trust_env=False) as client:
            created=client.post(path+'/records',headers=second_headers,json={'operation_id':str(uuid.uuid4()),'label':'Create only'});assert created.status_code==201
            assert client.get(path+'/records/'+created.json()['record_id'],headers=second_headers).status_code==403,'create_only_read_denial'
        revoke('reference.record.create')
        with httpx.Client(timeout=12,trust_env=False) as client:
            listed=client.get(apis[0]+'/v1/me/organizations',headers=second_headers);assert listed.status_code==200 and org not in [item['org_id'] for item in listed.json()['organizations']],'denied_entry_not_listed'
            assert client.get(path+'/operations/'+operation,headers=second_headers).status_code==403,'revoked_lookup'
        restore('reference.record.read');restore('reference.record.create');checks+=['read-only-create-denied','create-only-read-denied','current-revocation-denies-recovery']
        with psycopg.connect(raw(urls['admin'])) as c:enabled=c.execute("SELECT revision FROM access.organization_applications WHERE org_id=%s AND app_id='reference'",(org,)).fetchone()
        provision('organization_application.configure',{'app_id':'reference','enabled':False,'expected_revision':str(enabled[0])},org)
        with httpx.Client(timeout=12,trust_env=False) as client:
            assert client.get(path+'/records/'+receipt['record_id'],headers=headers).status_code==403,'disable_current_read'
            listed=client.get(apis[0]+'/v1/me/organizations',headers=headers);assert org not in [o['org_id'] for o in listed.json()['organizations']],'disable_current_entry'
        with psycopg.connect(raw(urls['admin'])) as c:enabled=c.execute("SELECT revision FROM access.organization_applications WHERE org_id=%s AND app_id='reference'",(org,)).fetchone()
        provision('organization_application.configure',{'app_id':'reference','enabled':True,'expected_revision':str(enabled[0])},org);checks+=['disable-current-entry-and-action']
        for index,target in enumerate(targets):
            if index:
                directory=start(ROOT/'services/app-directory',{'ACCESS_URL':origin,'DIRECTORY_SERVICE_KEY':directory_key,'APP_PUBLISH_REFERENCE':'true','APP_URL_REFERENCE':'http://127.0.0.1:'+str(frontend_ports[index]),'CORS_ORIGINS':json.dumps(['http://127.0.0.1:'+str(frontend_ports[index])]),'SUPABASE_URL':'http://127.0.0.1:55581','SUPABASE_ANON_KEY':auth['anon_key']},'directory-'+str(index))
            config=private/('browser-'+str(index)+'.json')
            write_new_private_json(config,{'target':str(target),'api':apis[index],'directory':directory,'auth_url':'http://127.0.0.1:55581','anon_key':auth['anon_key'],'subject':subject,'second_subject':second_subject,'org':org,'other_org':other,'actor':actor,'output':str(out),'index':index,'web_port':frontend_ports[index],'vite':os.environ['REFERENCE_VITE'],'playwright':os.environ['REFERENCE_PLAYWRIGHT']})
            browser_process=subprocess.Popen([os.environ['REFERENCE_NODE'],str(target/'web/scripts/browser-smoke.mjs'),str(config)],cwd=ROOT,env={'PATH':str(Path(os.environ['REFERENCE_NODE']).parent)+':/usr/bin:/bin','LC_ALL':'C.UTF-8'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
            timed_out=False;forced=False
            try:stdout,stderr=browser_process.communicate(timeout=180)
            except subprocess.TimeoutExpired:
                timed_out=True;os.killpg(browser_process.pid,signal.SIGTERM)
                try:stdout,stderr=browser_process.communicate(timeout=15)
                except subprocess.TimeoutExpired:
                    forced=True;os.killpg(browser_process.pid,signal.SIGKILL);stdout,stderr=browser_process.communicate(timeout=5)
                    started=out/('browser-started-'+str(index)+'.json')
                    if started.exists():
                        browser_pid=json.loads(started.read_text())['browser_pid']
                        try:
                            if os.getpgid(browser_pid)==browser_pid:os.killpg(browser_pid,signal.SIGKILL)
                        except ProcessLookupError:pass
            (out/('browser-process-'+str(index)+'.json')).write_text(json.dumps({'pid':browser_process.pid,'returncode':browser_process.returncode,'timeout':timed_out,'forced':forced})+'\n')
            (out/('browser-'+str(index)+'.log')).write_text(stdout+stderr)
            assert browser_process.returncode==0 and not timed_out,'native_browser_failed:'+str(index)
            report=json.loads((out/('browser-'+str(index)+'.json')).read_text());assert report['status']=='passed' and report['normal_provider_sign_in'] is True
            for operation_id,label in report['operations']:
                # Fresh restricted-role observation independently proves one effect.
                with psycopg.connect(raw(urls['reference_runtime'])) as c:
                    c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.account_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.mode','all_write',true)",(org,subject['id'],actor))
                    rows=c.execute('SELECT r.label,o.operation_id FROM reference.record r JOIN reference.operation_outcome o ON o.record_id=r.id AND o.org_id=r.org_id WHERE o.org_id=%s AND o.account_id=%s AND o.operation_id=%s',(org,subject['id'],operation_id)).fetchall()
                    assert rows==[(label,uuid.UUID(operation_id))],'browser_one_exact_effect'
            checks+=['browser-provider-password-ui-'+str(index),'browser-api-access-db-'+str(index),'browser-loss-recovery-one-effect-'+str(index)]
        write_new_private_json(private/'access-all-command-receipts.json',{'receipts':receipts})
        assert before==public_hashes(source_paths),'native_source_changed_during_proof'
        (out/'native-source-after.json').write_text(json.dumps(public_hashes(source_paths),indent=2)+'\n')
        report={'status':'passed','database':name,'run_id':RUN,'checks':checks,'source_sha256':before,'private_ref':'private/fixture.json','browser_targets':2,'remaining':[]}
        # Publish only after the finally block confirms all runtime processes stopped.
    finally:
        shutdown=[]
        for process in processes:
            forced=False
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    forced=True;process.kill()
                    try:process.wait(timeout=5)
                    except subprocess.TimeoutExpired:pass
            shutdown.append({'pid':process.pid,'returncode':process.returncode,'forced':forced})
        for log in logs:log.close()
        (out/'shutdown.json').write_text(json.dumps(shutdown,indent=2)+'\n')
    publish_native_proof(out,report,shutdown)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--first',required=True);parser.add_argument('--second',required=True);parser.add_argument('--output',required=True)
    try:main(parser.parse_args())
    except Exception as error:
        import traceback
        print(json.dumps({'status':'failed','exception':type(error).__name__,'sqlstate':getattr(error,'sqlstate',None),'guard':str(error) if type(error) is AssertionError else None,'locations':[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__)]}))
        raise SystemExit(1)
