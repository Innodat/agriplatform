"""Fresh guarded paired provider/Access/Leave proof; no real Microsoft or hosted claim."""
import argparse,asyncio,hashlib,importlib.util,json,os,secrets,socket,subprocess,sys,time,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import httpx,psycopg
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'services/access'),str(ROOT/'services/access/tests'),str(ROOT/'services/access/identity-migrations'),str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard,RUN
from private_json import read_private_json,write_new_private_json

def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value;spec.loader.exec_module(value);return value

def raw(value):return value.replace('postgresql+psycopg:','postgresql:',1)
def private(path,value):write_new_private_json(path,json.loads(json.dumps(value,default=str)))
def sources(targets=()):
 paths=[]
 for folder in ('platform/builder-cli/src','platform/builder-cli/schema','platform/builder-cli/templates/application/leave','apps/leave/api','apps/leave/web/src','services/access','services/app-directory'):
  paths.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and not any(part.startswith('.') or part in ('__pycache__','node_modules','dist','runtime-bundle','build') for part in p.relative_to(ROOT).parts))
 for target in targets:
  paths.extend(p for folder in ('api','web/src','web/scripts','deployment') for p in (target/folder).rglob('*') if p.is_file() and not any(part.startswith('.') or part in ('__pycache__','node_modules','dist') for part in p.relative_to(target).parts))
  paths.append(target/'web/vite.config.ts')
 paths.append(ROOT/'platform/builder-cli/templates/shell/vite.config.ts')
 paths += [ROOT/'apps/pts/tests/integration_fixture.py',ROOT/'platform/builder-cli/examples/owner-fixtures/private_json.py',ROOT/'platform/builder-cli/scripts/leave_entry_browser_control.py',ROOT/'platform/builder-cli/scripts/leave-entry-browser.mjs',ROOT/'platform/builder-cli/scripts/prove-leave-entry.mjs',Path(__file__),ROOT/'package.json',ROOT/'package-lock.json',ROOT/'apps/leave.scaffold.json']
 return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}

def main(args):
 os.umask(0o077);guard();out=Path(args.output).resolve();targets=[Path(args.first).resolve(),Path(args.second).resolve()]
 assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-a1') and not (out/'native').exists()
 assert targets[0]==ROOT/'apps/leave' and targets[1].is_relative_to(out) and str(targets[1]).endswith('/apps/leave')
 out=out/'native';out.mkdir(mode=0o700);before=sources(targets);private(out/'sources-before.json',before)
 # Reuse only the existing genuine-provider test setup, never another app server.
 infra=module('_leave_provider_test_infra',ROOT/'apps/pts/tests/integration_fixture.py')
 fixture=infra.Fixture.__new__(infra.Fixture);fixture.out=out;fixture.nonce=uuid.uuid4().hex;fixture.containers=[];fixture.processes=[];fixture.checks=[];fixture.refresh_cleanup_reference=False
 fixture.session_owner=module('_leave_session_test_infra',ROOT/'services/access/tests/qualify_current_session.py');fixture.guard=guard
 stops=[];passed=False
 def command(argv,label,environment=None,cwd=ROOT,expected=0):
  result=subprocess.run([str(v) for v in argv],cwd=cwd,env=environment,capture_output=True,timeout=120)
  (out/(label+'.log')).write_bytes(result.stdout+result.stderr)
  private(out/(label+'.json'),{'argv':[str(v) for v in argv],'exit_code':result.returncode,'output_sha256':hashlib.sha256(result.stdout+result.stderr).hexdigest()})
  assert result.returncode==expected,label+'_failed'
  return result
 def start(path,environment,label):
  with socket.socket() as listener:listener.bind(('127.0.0.1',0));port=listener.getsockname()[1]
  log=open(out/(label+'.log'),'xb');process=subprocess.Popen([str(path/'.venv/bin/python') if (path/'.venv/bin/python').exists() else sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(port),'--no-access-log','--log-level','warning'],cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**environment},stdout=log,stderr=log)
  fixture.processes.append((process,log));origin='http://127.0.0.1:'+str(port);fixture.wait(origin);return origin
 try:
  fixture.provider();frame=fixture.frame;urls=frame['urls'];subjects=fixture.subjects
  checks=fixture.checks
  def free_port():
   with socket.socket() as listener:listener.bind(('127.0.0.1',0));return listener.getsockname()[1]
  frontend_ports=[free_port(),free_port()];frontend_origins=['http://127.0.0.1:'+str(port) for port in frontend_ports]
  # Existing paired-provider setup proves current owner head30 using controlled
  # upgrade/repeat and its actual schema-bound predecessor reference.
  with psycopg.connect(raw(urls['admin'])) as c:
   assert c.execute('SELECT version_num FROM identity.alembic_version').fetchall()==[('identity_0030',)]
   orgs=[str(row[0]) for row in c.execute('SELECT id FROM identity.org ORDER BY id LIMIT 2').fetchall()]
   assert len(orgs)==2
   executor=c.execute("SELECT executor_actor_id FROM identity.operator_principals WHERE database_login='identity_operator'").fetchone()[0]
   access_executor=c.execute("SELECT executor_actor_id FROM access.operator_principals WHERE database_login='access_operator'").fetchone()[0]
  import identity_operator,access_operator
  receipts=[]
  def operate(owner,command,payload,org=None):
   doc=dict(schema_version=1,operation_id=str(uuid.uuid4()),command=command,scope={'kind':'organization','org_id':org} if org else {'kind':'platform'},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:leave-entry:'+fixture.nonce)
   engine=create_engine(urls[owner+'_operator'],hide_parameters=True)
   try:
    with engine.connect() as c:receipt=(identity_operator if owner=='identity' else access_operator).execute(c,json.dumps(doc).encode())
   finally:engine.dispose()
   from dataclasses import asdict
   receipts.append({'owner':owner,'command':doc,'receipt':asdict(receipt)})
   return receipt
  for subject in subjects:
   with psycopg.connect(raw(urls['identity'])) as c:
    c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator','account_actor.ensure','platform',%s,true,%s,%s)",(uuid.uuid4(),subject['account'],executor,executor))
   receipt=operate('identity','account_actor.ensure',{'account_id':subject['account'],'actor_id':str(uuid.uuid4()),'display_name':'Synthetic Leave account','expected_absent':True})
   subject['actor_id']=str(receipt.result.target.actor_id)
   for org in orgs:
    with psycopg.connect(raw(urls['identity'])) as c:
     c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,org_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator','membership.join','organization',%s,%s,true,%s,%s)",(uuid.uuid4(),org,subject['account'],executor,executor))
    member=operate('identity','membership.join',{'account_id':subject['account'],'expected_previous_membership_id':None,'is_owner':False},org)
    subject.setdefault('memberships',{})[org]=str(member.result.target.membership_id)
    with psycopg.connect(raw(urls['access'])) as c:
     for cmd in ('grant.assign','grant.revoke'):
      c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'access_operator',%s,'organization',%s,'leave',%s,true,%s,%s)",(uuid.uuid4(),cmd,org,subject['account'],access_executor,access_executor))
    if not subject['absent_grants']:operate('access','grant.assign',{'account_id':subject['account'],'membership_id':subject['memberships'][org],'permission':'leave.request.own.read','expected_absent':True},org)
  for org,name in zip(orgs,('Synthetic charitable organization','Synthetic for-profit organization with a deliberately long display name for small screens and growing controls')):
   with psycopg.connect(raw(urls['identity'])) as c:c.execute('UPDATE identity.org SET name=%s WHERE id=%s',(name,org))
   with psycopg.connect(raw(urls['admin'])) as c:
    found=c.execute("SELECT enabled FROM access.operator_authorities WHERE database_login='access_operator' AND command='organization_application.configure' AND org_id=%s AND application_id='leave'",(org,)).fetchall()
    if not found:c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,enabled,created_by,updated_by) VALUES(%s,'access_operator','organization_application.configure','organization',%s,'leave',true,%s,%s)",(uuid.uuid4(),org,access_executor,access_executor))
    previous=c.execute("SELECT enabled,revision FROM access.organization_applications WHERE org_id=%s AND app_id='leave'",(org,)).fetchone()
   if not previous:operate('access','organization_application.configure',{'app_id':'leave','enabled':True,'expected_absent':True},org)
   elif not previous[0]:operate('access','organization_application.configure',{'app_id':'leave','enabled':True,'expected_revision':str(previous[1])},org)
  private(out/'provisioning-private.json',{'receipts':receipts,'subjects':subjects,'orgs':orgs,'organization_fixture_descriptions':dict(zip(orgs,('charitable','for_profit')))})
  with psycopg.connect(raw(urls['admin'])) as c:
   assert c.execute('SELECT count(*) FROM identity.account_person WHERE account_id=ANY(%s::uuid[])',([s['account'] for s in subjects],)).fetchone()[0]==0
  checks.append('two-organizations-including-for-profit-current-entry-without-person')
  # Never reset global roles. New roles have private retained custody markers.
  custody=ROOT/'platform/deployment/.local/e1-a1-role-custody.json'
  if custody.exists():roles=read_private_json(custody)
  else:roles={name:secrets.token_urlsafe(36) for name in ('leave_migrator','leave_runtime')};private(custody,roles)
  with psycopg.connect(raw(urls['admin']),autocommit=True) as c:
   for role in ('leave_owner','leave_migrator','leave_runtime'):
    row=c.execute("SELECT shobj_description(oid,'pg_authid'),rolsuper,rolbypassrls,rolcreatedb,rolcreaterole FROM pg_roles WHERE rolname=%s",(role,)).fetchone()
    if row:assert row==('e1-a1:'+RUN,False,False,False,False),'leave_role_custody_changed'
    else:
     c.execute(sql.SQL('CREATE ROLE {} '+('NOLOGIN' if role=='leave_owner' else 'LOGIN')+' NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS').format(sql.Identifier(role)))
     if role in roles:c.execute(sql.SQL('ALTER ROLE {} PASSWORD {}').format(sql.Identifier(role),sql.Literal(roles[role])))
     c.execute(sql.SQL('COMMENT ON ROLE {} IS {}').format(sql.Identifier(role),sql.Literal('e1-a1:'+RUN)))
   c.execute('GRANT leave_owner TO leave_migrator');c.execute('CREATE SCHEMA leave AUTHORIZATION leave_owner');c.execute('GRANT USAGE,CREATE ON SCHEMA leave TO leave_migrator');c.execute('GRANT USAGE ON SCHEMA leave TO leave_runtime');c.execute('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
  admin=make_url(urls['admin']);runtime=admin.set(username='leave_runtime',password=roles['leave_runtime'],drivername='postgresql+psycopg').render_as_string(hide_password=False);migrator=admin.set(username='leave_migrator',password=roles['leave_migrator'],drivername='postgresql+psycopg').render_as_string(hide_password=False)
  sys.path.insert(0,str(ROOT/'platform/deployment'));from release import coordinate
  releases=[]
  def migrate(target,index):
   activation=[]
   def upgrade(owner):command([sys.executable,target/'api/migrate.py'],'leave-migration-'+str(index),{'PATH':'/usr/bin:/bin','LEAVE_MIGRATION_DATABASE_URL':migrator},cwd=target/'api');return {'status':'upgraded'}
   value=coordinate(['leave'],upgrade,lambda:activation.append(True),lambda v:None);assert value['activated'] and activation;releases.append(value)
  migrate(targets[0],0);migrate(targets[1],1)
  activation=[]
  def failing_upgrade(owner):
   command([sys.executable,targets[0]/'api/migrate.py'],'restricted-runtime-migration-failure',{'PATH':'/usr/bin:/bin','LEAVE_MIGRATION_DATABASE_URL':runtime},cwd=targets[0]/'api',expected=1)
   raise RuntimeError('qualified_migration_failure')
  failed=coordinate(['leave'],failing_upgrade,lambda:activation.append(True),lambda v:None)
  assert not failed['activated'] and not activation
  releases.append(failed);migrate(targets[0],2);checks.append('migration-failure-blocks-activation-forward-recovery-without-downgrade')
  private(out/'controlled-release.json',releases);checks.append('controlled-upgrade-and-repeat-compatible-consumer')
  access_key,session_key,pref_key,directory_key,pts_session_key=[secrets.token_urlsafe(40) for _ in range(5)]
  session_url=admin.set(username=fixture.session_owner.RUNTIME,password=fixture.session_roles[fixture.session_owner.RUNTIME]).render_as_string(hide_password=False)
  # Preference credentials are the existing narrowly owned role, not Access runtime.
  preference_custody=ROOT/'platform/deployment/.local/e1-people-20261027'
  with psycopg.connect(raw(urls['admin'])) as c:preference_role=c.execute("SELECT rolname FROM pg_roles WHERE rolname='identity_preferences_runtime'").fetchone()
  assert preference_role,'identity_preference_role_missing'
  # Existing fixture URLs carry the dedicated preference login when qualified.
  preference_source=read_private_json(ROOT/'.local/leave-id-b-20261026/review-language-native-private.json')
  preference_binding=make_url(preference_source['runtime_url'])
  assert preference_binding.username=='identity_preferences_runtime' and preference_binding.host=='127.0.0.1' and preference_binding.port==55582
  preference_url=preference_binding.set(database=frame['database']).render_as_string(hide_password=False)
  proxy_folder=out/'auth-path-proxy';proxy_folder.mkdir()
  proxy_source="""from fastapi import FastAPI,Request
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
import httpx
app=FastAPI(docs_url=None,openapi_url=None)
app.add_middleware(CORSMiddleware,allow_origins="""+repr(frontend_origins)+""",allow_methods=['GET','POST','PUT','OPTIONS'],allow_headers=['authorization','apikey','content-type','x-client-info','x-supabase-api-version'])
@app.get('/health')
async def health():return {'status':'ok'}
@app.api_route('/auth/v1/{path:path}',methods=['GET','POST','PUT','OPTIONS'])
async def proxy(path:str,request:Request):
 async with httpx.AsyncClient(timeout=5,trust_env=False,follow_redirects=False) as client:
  response=await client.request(request.method,"""+repr(frame['origin'])+"""+'/'+path,params=request.query_params,content=await request.body(),headers={k:v for k,v in request.headers.items() if k.lower() in ('authorization','apikey','content-type')})
 return Response(response.content,status_code=response.status_code,headers={k:v for k,v in response.headers.items() if k.lower() in ('content-type','cache-control')})
"""
  (proxy_folder/'main.py').write_text(proxy_source);auth_proxy={'origin':start(proxy_folder,{},'auth-path-proxy')}
  private(out/'auth-path-proxy-source.json',{'sha256':hashlib.sha256(proxy_source.encode()).hexdigest(),'scope':'transparent path and exact synthetic browser CORS adapter; provider responses unchanged'})
  environment={'ACCESS_DATABASE_URL':urls['runtime'],'CAPABILITY_ACCESS_DATABASE_URL':urls['runtime'],'DIRECTORY_SERVICE_KEY':directory_key,'LEAVE_SERVICE_KEY':access_key,'LEAVE_CURRENT_SESSION_SERVICE_KEY':session_key,'PTS_CURRENT_SESSION_SERVICE_KEY':pts_session_key,'IDENTITY_PREFERENCES_SERVICE_KEY':pref_key,'IDENTITY_PREFERENCES_DATABASE_URL':preference_url,'SUPABASE_URL':auth_proxy['origin'],'SUPABASE_ANON_KEY':infra.mint(frame['secret'],frame['issuer'],aud='authenticated',role='anon'),'IDENTITY_CURRENT_SESSION_DATABASE_URL':raw(session_url),'IDENTITY_CURRENT_SESSION_AUTH_URL':frame['origin'],'IDENTITY_CURRENT_SESSION_ISSUER':frame['issuer'],'IDENTITY_CURRENT_SESSION_AUDIENCE':'authenticated','IDENTITY_CURRENT_SESSION_POLICY':'supabase-auth-2.197.0-default'}
  access=start(ROOT/'services/access',environment,'access')
  api_env={'LEAVE_DATABASE_URL':runtime,'LEAVE_ACCESS_ORIGIN':access,'LEAVE_SERVICE_KEY':access_key,'LEAVE_CURRENT_SESSION_SERVICE_KEY':session_key,'LEAVE_PREFERENCES_SERVICE_KEY':pref_key}
  apis=[start(target/'api',api_env,'leave-'+str(index)) for index,target in enumerate(targets)]
  directory=start(ROOT/'services/app-directory',{'ACCESS_URL':access,'DIRECTORY_SERVICE_KEY':directory_key,'APP_PUBLISH_LEAVE':'true','APP_URL_LEAVE':frontend_origins[0]+'/','CORS_ORIGINS':json.dumps(frontend_origins),'SUPABASE_URL':auth_proxy['origin'],'SUPABASE_ANON_KEY':environment['SUPABASE_ANON_KEY']},'directory')
  # Native browser serves the actual maintained/fresh source through its inherited
  # Vite config. Only ephemeral API/port binding is overridden in this private host.
  node=ROOT/'platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node'
  for index,target in enumerate(targets):
   config=out/('vite-'+str(index)+'.mjs')
   config.write_text("import base from "+json.dumps(str(target/'web/vite.config.ts'))+";import {mergeConfig} from "+json.dumps(str(target/'web/node_modules/vite/dist/node/index.js'))+";export default mergeConfig(typeof base==='function'?await base({command:'serve',mode:'development'}):base,{root:"+json.dumps(str(target/'web'))+",server:{port:"+str(frontend_ports[index])+",proxy:{'/api':{target:"+json.dumps(apis[index])+",rewrite:path=>path.slice(4)}}}});\n")
   log=open(out/('vite-'+str(index)+'.log'),'xb')
   process=subprocess.Popen([str(node),str(target/'web/node_modules/vite/bin/vite.js'),'--config',str(config)],cwd=target/'web',env={'PATH':str(node.parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':auth_proxy['origin'],'VITE_LEAVE_AUTH_ANON_KEY':environment['SUPABASE_ANON_KEY'],'VITE_LEAVE_DIRECTORY_ORIGIN':directory},stdout=log,stderr=log);fixture.processes.append((process,log));fixture.wait(frontend_origins[index],'/')
  # Only newly created dummy files are requested. Never probe real credential
  # paths: workspace siblings must be excluded, and Vite's .env deny remains.
  probe_folder=out/'vite-private-probes';probe_folder.mkdir(mode=0o700)
  probe_results=[]
  for index,target in enumerate(targets):
   default_folder=target/'web/node_modules'/('.e1-private-probe-'+fixture.nonce+'-'+str(index));default_folder.mkdir(mode=0o700)
   paths=[probe_folder/('entra-local-'+str(index)+'.env'),probe_folder/('fixture-'+str(index)+'.json'),default_folder/'.env']
   for path in paths:
    content='SYNTHETIC_PRIVATE_PROBE_'+uuid.uuid4().hex;path.write_text(content);path.chmod(0o600)
    response=httpx.get(frontend_origins[index]+'/@fs/'+str(path),timeout=10,trust_env=False)
    assert response.status_code==403 and content not in response.text,'vite_private_file_exposed'
    probe_results.append({'target':index,'path':str(path.relative_to(ROOT)),'status':response.status_code,'response_sha256':hashlib.sha256(response.content).hexdigest()})
   checks.append(f'target-{index}-Vite-private-sibling-env-JSON-refusal-and-default-env-deny')
  private(out/'vite-private-probes.json',{'scope':'new synthetic probes only; no actual credential files requested','checks':probe_results})
  # The second account has exactly one admitted organization for the browser case.
  with psycopg.connect(raw(urls['admin'])) as c:single=c.execute("SELECT id,revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.read'",(orgs[1],subjects[1]['account'])).fetchone()
  operate('access','grant.revoke',{'grant_id':str(single[0]),'account_id':subjects[1]['account'],'membership_id':subjects[1]['memberships'][orgs[1]],'permission':'leave.request.own.read','expected_revision':str(single[1])},orgs[1])
  with psycopg.connect(raw(urls['admin'])) as c:names=[c.execute('SELECT name FROM identity.org WHERE id=%s',(org,)).fetchone()[0] for org in orgs]
  browser_fixture=out/'browser-private.json'
  private(browser_fixture,{'run_id':RUN,'database':frame['database'],'admin_url':urls['admin'],'python':sys.executable,'control':str(ROOT/'platform/builder-cli/scripts/leave_entry_browser_control.py'),'origins':frontend_origins,'orgs':orgs,'names':names,'subjects':[{**subject,'provider_session':{key:subject[key] for key in ('access_token','refresh_token','token_type','expires_in','expires_at','user') if key in subject}} for subject in subjects],'auth_url':auth_proxy['origin'],'anon_key':environment['SUPABASE_ANON_KEY'],'result':str(out/'browser-proof.json')})
  command([node,targets[0]/'web/scripts/browser-smoke.mjs',browser_fixture],'browser-protected-path')
  checks.extend(json.loads((out/'browser-proof.json').read_text())['checks'])
  if args.hosted_package_proof:
   hosted=module('_leave_hosted_fixture',ROOT/'platform/builder-cli/scripts/leave_hosted_fixture.py')
   fixture.hosted_anon=environment['SUPABASE_ANON_KEY']
   hosted.qualify(fixture,targets[0],api_env,migrator,runtime,directory,auth_proxy['origin'],start,args.hosted_package_proof,{**subjects[0],'provider_session':{key:subjects[0][key] for key in ('access_token','refresh_token','token_type','expires_in','expires_at','user') if key in subjects[0]}},orgs[0])
  with psycopg.connect(raw(urls['admin'])) as c:single_revision=c.execute("SELECT revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.read'",(orgs[1],subjects[1]['account'])).fetchone()[0]
  operate('access','grant.assign',{'account_id':subjects[1]['account'],'membership_id':subjects[1]['memberships'][orgs[1]],'permission':'leave.request.own.read','expected_revision':str(single_revision)},orgs[1])
  checks.append('explicit-owner-command-restores-second-synthetic-org-after-single-org-browser-case')
  subject=subjects[0];headers={'Authorization':'Bearer '+subject['access_token']};org=orgs[0]
  with httpx.Client(timeout=15,trust_env=False) as client:
   for session_caller in (session_key,pts_session_key):
    assert client.post(access+'/v2/identity/current-session',headers=headers|{'X-Service-Key':session_caller}).status_code==200
   for path in ('prepare','check'):
    assert client.post(access+'/v2/identity/file-cleanup/'+path,headers=headers|{'X-Service-Key':session_key}).status_code==403
   assert client.post(access+'/v2/identity/file-cleanup/prepare',headers=headers|{'X-Service-Key':pts_session_key}).status_code==200
   assert client.post(access+'/v2/identity/file-cleanup/check',headers=headers|{'X-Service-Key':pts_session_key}).json()['provider_session']=='present'
   checks.append('distinct-PtS-and-Leave-current-session-allow-PtS-only-genuine-cleanup-present')
   for index,api in enumerate(apis):
    response=client.get(api+'/v1/me/organizations',headers=headers);assert response.status_code==200 and set(o['org_id'] for o in response.json()['organizations'])==set(orgs),'current_organization_discovery_failed'
    operation=str(uuid.uuid4());path=api+'/v1/organizations/'+org+'/context/selection'
    def select():return httpx.post(path,headers=headers,json={'operation_id':operation},timeout=15,trust_env=False)
    with ThreadPoolExecutor(max_workers=4) as pool:responses=list(pool.map(lambda _:select(),range(4)))
    assert all(r.status_code==200 for r in responses) and len({r.text for r in responses})==1,'concurrent_selection_not_original_receipt'
    receipt=responses[0].json();recovered=client.get(api+f'/v1/organizations/{org}/context/operations/{operation}',headers=headers)
    assert recovered.json()==receipt,'lost_response_recovery_failed'
    assert client.get(api+f'/v1/organizations/{org}/context/operations/{uuid.uuid4()}',headers=headers).status_code==202
    with psycopg.connect(raw(urls['admin'])) as c:
     event=c.execute('SELECT event_type,event_version,membership_id,decision_id,checked_at,count(*) OVER() FROM leave.organization_selection WHERE org_id=%s AND actor_id=%s AND operation_id=%s',(org,subject['actor_id'],operation)).fetchone()
     assert event[0:3]==('leave.organization_context_selected',1,int(subject['memberships'][org])) and event[3] and event[4] and event[5]==1
    checks += [f'target-{index}-real-discovery-concurrency-original-event-receipt-and-lost-response']
   denied=client.get(apis[0]+'/v1/me/organizations',headers={'Authorization':'Bearer '+subjects[-1]['access_token']});assert denied.status_code==200 and denied.json()['organizations']==[]
   # Both organizations use exactly the same current admission and scope rules.
   for scope in orgs:
    operation_for_scope=str(uuid.uuid4())
    response=client.post(apis[0]+f'/v1/organizations/{scope}/context/selection',headers=headers,json={'operation_id':operation_for_scope});assert response.status_code==200
    assert response.json()['result']['org_id']==scope
    assert client.get(apis[0]+f'/v1/organizations/{scope}/context/operations/{operation_for_scope}',headers={'Authorization':'Bearer '+subjects[1]['access_token']}).status_code==202
   checks.append('bound-charitable-and-for-profit-identical-positive-and-cross-account-negative-isolation')
   # Actual permissions and pooled context rollback, no owner/table access claims from mocks.
   with psycopg.connect(raw(runtime),autocommit=True) as c:
    assert c.execute('SELECT count(*) FROM leave.organization_selection').fetchone()[0]==0
    for scope in orgs:
     with c.transaction():
      c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.account_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.mode','all_write',true)",(scope,subject['account'],subject['actor_id']))
      assert c.execute('SELECT count(*) FROM leave.organization_selection WHERE org_id<>%s',(scope,)).fetchone()[0]==0
      assert c.execute('SELECT count(*) FROM leave.organization_selection WHERE org_id=%s',(scope,)).fetchone()[0]>0
     assert c.execute('SELECT count(*) FROM leave.organization_selection').fetchone()[0]==0
    for query in ('UPDATE leave.organization_selection SET event_version=1','DELETE FROM leave.organization_selection','CREATE TABLE leave.forbidden(id int)','SELECT * FROM identity.users','SELECT * FROM access.grants'):
     try:
      with c.transaction():c.execute(query)
     except psycopg.Error as error:assert error.sqlstate=='42501'
     else:raise AssertionError('runtime_forbidden_operation_allowed')
   checks.append('restricted-runtime-mutation-DDL-cross-owner-and-unscoped-reuse-denials')
   # Actual local audit insert failure cannot acknowledge, then forward recovery.
   fault=str(uuid.uuid4())
   with psycopg.connect(raw(urls['admin'])) as c:
    c.execute("CREATE FUNCTION leave.fixture_fail_selection() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION USING ERRCODE='P0001', MESSAGE='synthetic_audit_failure'; END $$")
    c.execute('CREATE TRIGGER fixture_fail_selection BEFORE INSERT ON leave.organization_selection FOR EACH ROW EXECUTE FUNCTION leave.fixture_fail_selection()')
   failed=client.post(apis[0]+f'/v1/organizations/{org}/context/selection',headers=headers,json={'operation_id':fault});assert failed.status_code==503
   with psycopg.connect(raw(urls['admin'])) as c:
    assert c.execute('SELECT count(*) FROM leave.organization_selection WHERE operation_id=%s',(fault,)).fetchone()[0]==0
    c.execute('DROP TRIGGER fixture_fail_selection ON leave.organization_selection');c.execute('DROP FUNCTION leave.fixture_fail_selection()')
   recovered=client.post(apis[0]+f'/v1/organizations/{org}/context/selection',headers=headers,json={'operation_id':fault});assert recovered.status_code==200
   checks.append('actual-audit-insert-failure-no-acknowledgement-and-same-operation-forward-recovery')
   # Forward once, await the actual committed HTTP response, then drop the client
   # socket without acknowledgement. A genuine transport loss is recovered by GET.
   from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
   import threading
   forwarded=[]
   class DropAcknowledgement(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
     body=self.rfile.read(int(self.headers['Content-Length']))
     response=httpx.post(apis[0]+self.path,content=body,headers={'Authorization':self.headers['Authorization'],'Content-Type':'application/json'},timeout=15,trust_env=False)
     assert response.status_code==200;forwarded.append(response.json())
     self.connection.shutdown(socket.SHUT_RDWR);self.connection.close()
   proxy=ThreadingHTTPServer(('127.0.0.1',0),DropAcknowledgement);thread=threading.Thread(target=proxy.serve_forever,daemon=True);thread.start();lost=str(uuid.uuid4())
   try:
    try:client.post('http://127.0.0.1:'+str(proxy.server_port)+f'/v1/organizations/{org}/context/selection',headers=headers,json={'operation_id':lost})
    except httpx.RemoteProtocolError:pass
    else:raise AssertionError('lost_acknowledgement_was_not_dropped')
   finally:proxy.shutdown();proxy.server_close();thread.join(timeout=2)
   assert len(forwarded)==1
   assert client.get(apis[0]+f'/v1/organizations/{org}/context/operations/{lost}',headers=headers).json()==forwarded[0]
   assert client.post(apis[1]+f'/v1/organizations/{org}/context/selection',headers=headers,json={'operation_id':lost}).json()==forwarded[0]
   checks.append('actual-forwarded-commit-dropped-acknowledgement-original-receipt-recovery')
   # Independent organization admission denial and restoration before membership/grant tests.
   for enabled in (False,True):
    with psycopg.connect(raw(urls['admin'])) as c:revision=c.execute("SELECT revision FROM access.organization_applications WHERE org_id=%s AND app_id='leave'",(org,)).fetchone()[0]
    operate('access','organization_application.configure',{'app_id':'leave','enabled':enabled,'expected_revision':str(revision)},org)
    response=client.get(apis[0]+f'/v1/organizations/{org}/context/operations/{lost}',headers=headers)
    assert response.status_code==(200 if enabled else 403)
   checks.append('independent-organization-admission-disable-denies-historical-outcome-and-reenable-rechecks')
   second=subjects[1]
   with psycopg.connect(raw(urls['identity'])) as c:
    c.execute("INSERT INTO identity.operator_authorities(id,database_login,command,scope_kind,org_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'identity_operator','membership.retire','organization',%s,%s,true,%s,%s)",(uuid.uuid4(),org,second['account'],executor,executor))
   with psycopg.connect(raw(urls['admin'])) as c:revision=c.execute('SELECT revision FROM identity.org_member WHERE id=%s',(int(second['memberships'][org]),)).fetchone()[0]
   operate('identity','membership.retire',{'account_id':second['account'],'membership_id':second['memberships'][org],'expected_revision':str(revision)},org)
   assert client.post(apis[0]+f'/v1/organizations/{org}/context/selection',headers={'Authorization':'Bearer '+second['access_token']},json={'operation_id':str(uuid.uuid4())}).status_code==403
   checks.append('independent-current-membership-retirement-denies-entry')
   # Remove current capability in the fresh clone; historical receipt grants no recovery access.
   with psycopg.connect(raw(urls['admin'])) as c:
    row=c.execute("SELECT id,revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.read'",(org,subject['account'])).fetchone()
   operate('access','grant.revoke',{'grant_id':str(row[0]),'account_id':subject['account'],'membership_id':subject['memberships'][org],'permission':'leave.request.own.read','expected_revision':str(row[1])},org)
   assert client.get(apis[-1]+f'/v1/organizations/{org}/context/operations/{operation}',headers=headers).status_code==403
   checks.append('revoked-grant-denies-current-recovery-before-receipt-disclosure')
   # Provider token stays valid at /user while deleted session is denied at current-session.
   import base64
   claims=json.loads(base64.urlsafe_b64decode(subject['access_token'].split('.')[1]+'='*(-len(subject['access_token'].split('.')[1])%4)))
   with psycopg.connect(raw(urls['admin'])) as c:c.execute('DELETE FROM auth.sessions WHERE id=%s',(claims['session_id'],))
   assert client.get(apis[-1]+'/v1/me/organizations',headers=headers).status_code==401
   assert client.post(access+'/v2/identity/file-cleanup/check',headers=headers|{'X-Service-Key':pts_session_key}).json()['provider_session']=='absent'
   checks.append('existing-PtS-cleanup-genuine-provider-session-absence-after-revocation')
   checks.append('genuine-provider-current-session-revocation-denies-protected-request')
  private(out/'api-native-checks.json',{'checks':checks,'database':frame['database'],'scope':'paired synthetic Auth/session, Access and Leave DB only; no real Microsoft/device claim'})
  private(out/'operational-fixture-commands-private.json',receipts)
  assert sources(targets)==before,'sources_changed_during_native_proof';private(out/'sources-after.json',sources(targets));passed=True
 finally:
  stops=fixture.finish()
  assert stops and not any(s['forced'] for s in stops),'forced_or_unconfirmed_shutdown'
  if passed:private(out/'leave-native-proof.json',{'status':'passed','checks':checks,'sources':before,'controlled_oauth_evidence':'browser-proof.json','shutdown':stops,'scope':'local synthetic protected entry; provider Microsoft/browser journey separately qualified'})
 print(json.dumps({'status':'passed','checks':len(checks),'evidence':str((out/'leave-native-proof.json').relative_to(ROOT))}))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--hosted-package-proof');parser.add_argument('--output',required=True);parser.add_argument('--first',required=True);parser.add_argument('--second',required=True);main(parser.parse_args())
