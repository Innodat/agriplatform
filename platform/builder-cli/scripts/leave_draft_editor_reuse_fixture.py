"""Explicit unprofiled development screen or diagnostic on a retained synthetic fixture."""
import argparse,hashlib,json,os,secrets,signal,socket,subprocess,sys,threading,time,platform,shutil
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from datetime import datetime,timezone
import httpx,psycopg
from sqlalchemy.engine import make_url
from leave_draft_editor_frontend import production_frontends
ROOT=Path(__file__).resolve().parents[3]
FRAME='.local/e1-d2-b/20261108T101906Z/'
BASELINE_MODULES=[
 dict(owner_path='apps/leave/api/access_client.py',preimage=FRAME+'backend-owner-preimages/apps/leave/api/access_client.py',sha256='ad3d21ad894e1bd044844e3702dad0f4dbe75edf36224097399261931f21d002'),
 dict(owner_path='apps/leave/api/people_client.py',preimage=FRAME+'backend-owner-preimages/apps/leave/api/people_client.py',sha256='f4eb70942ad17bdd098b668eea6703331ecb9ab37fbdfc6e9bcc90d197cde59e'),
 dict(owner_path='services/people/access_client.py',preimage=FRAME+'preimages/services/people/access_client.py',sha256='f11978c5ebd81dd536b7f1497936c057ea89cc3222c5cebd100fd3bb97158db0'),
 dict(owner_path='services/access/current_session_native.py',preimage=FRAME+'preimages/services/access/current_session_native.py',sha256='d435f375025d18584776f04d8d60ec61d8bb7edbe032453d5f08c80e5dc35ac0'),
 dict(owner_path='services/access/studies_identity.py',preimage=FRAME+'preimages/services/access/studies_identity.py',sha256='579d1b479c5f14562ed3b7d881b900fe537db3a29d0a16e33ff55b3fd5aa826c'),
]
EXCLUDED={'.venv','.git','.local','.pytest_cache','.mypy_cache','.vite','node_modules','__pycache__','dist','runtime-bundle','local.json'}
def copy_exclusions(directory,names):
 return [name for name in names if name in EXCLUDED or name.startswith('.env')or(name.startswith('.production-')and(Path(directory)/name).is_dir())]
def source_hashes(paths):
 inventory={}
 for path in paths:
  for directory,folders,files in os.walk(path,followlinks=False):
   ignored=set(copy_exclusions(directory,[*folders,*files]));folders[:]=sorted(name for name in folders if name not in ignored)
   for name in sorted(files):
    p=Path(directory)/name
    if name not in ignored and p.is_file():inventory[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 return dict(sorted(inventory.items()))
def validate_short_options(args):
 assert not args.short_slow_baseline or args.short_regression,'baseline_requires_short_regression'
 assert not args.short_regression or(args.fresh and not args.setup_characterization),'short_requires_fresh_and_unprofiled_workload'
 assert args.short_regression or not args.fresh,'fresh_is_short_only'
def short_sources(root,out,fresh,baseline):
 """All comparison arms execute isolated copies; retained sources remain untouched."""
 assert fresh.resolve().is_relative_to(out.resolve()),'fresh_source_outside_proof'
 overlays=[]
 if baseline:
  # The preserved five-file overlay predates neutral Access owners. It cannot
  # reconstruct its old provider/adapter behavior in an extracted module graph.
  assert not any((root/'services/access'/name).exists()for name in ('access_errors.py','account_identity.py','database.py')),'preserved_baseline_module_graph_changed'
  # Validate every original byte before creating any overlay or starting a process.
  for entry in BASELINE_MODULES:
   path=root/entry['preimage'];assert not path.is_symlink()and hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256'],'preserved_baseline_source_mismatch'
 isolated=out/'short-sources'
 for owner in ('apps/leave','services/people','services/access','services/app-directory'):
  shutil.copytree(root/owner,isolated/owner,ignore=copy_exclusions)
 targets=[isolated/'apps/leave',fresh];services={name:isolated/'services'/name for name in ('people','access','app-directory')}
 (targets[0]/'web/node_modules').symlink_to(root/'apps/leave/web/node_modules',target_is_directory=True)
 dependencies=[]
 for destination,owner in [(targets[0]/'api',root/'apps/leave/api'),(fresh/'api',root/'apps/leave/api'),*((services[name],root/'services'/name)for name in services)]:
  environment=owner/'.venv';assert(environment/'bin/python').is_file(),'qualified_owner_interpreter_missing'
  (destination/'.venv').symlink_to(environment,target_is_directory=True)
  executable=environment/'bin/python';dependencies.append(dict(owner=str(owner),executing_source=str(destination),interpreter=str(destination/'.venv/bin/python'),retained_environment=str(environment),resolved_binary=str(executable.resolve()),binary_sha256=hashlib.sha256(executable.read_bytes()).hexdigest()))
 if baseline:
  for entry in BASELINE_MODULES:
   destinations=[isolated/entry['owner_path']]
   if entry['owner_path'].startswith('apps/leave/'):
    destinations.append(fresh/Path(entry['owner_path']).relative_to('apps/leave'))
   for destination in destinations:
    before=hashlib.sha256(destination.read_bytes()).hexdigest();shutil.copyfile(root/entry['preimage'],destination);assert hashlib.sha256(destination.read_bytes()).hexdigest()==entry['sha256'];overlays.append(dict(**entry,destination=str(destination),current_sha256=before))
 manifest=dict(arm='preserved-pre-TLS-baseline'if baseline else'current',baseline_overlays=overlays,qualified_dependencies=dependencies,scope='proof-owned maintained/fresh and shared-service source copies; corresponding owner qualified dependencies reused; only exact five preserved modules differ in baseline arm',sources=source_hashes([*targets,*services.values()]))
 return targets,services,manifest
def private(path,value):path.write_text(json.dumps(value,indent=2)+'\n');path.chmod(0o600)
def port():
 with socket.socket()as sock:sock.bind(('127.0.0.1',0));return sock.getsockname()[1]
def docker(*args):return subprocess.check_output(['docker',*map(str,args)],text=True,stderr=subprocess.DEVNULL,timeout=30)
def raw(value):return make_url(value).set(drivername='postgresql').render_as_string(hide_password=False)
def main(args):
 validate_short_options(args)
 os.umask(0o077);source=Path(args.source_proof).resolve();out=Path(args.output).resolve()/'native';assert source.is_relative_to(ROOT/'platform/deployment/.local/e1-d2-b')and not out.exists();out.mkdir(parents=True)
 previous=json.loads((source/'native/editor-browser-private.json').read_text());provision=json.loads((source/'native/editor-provisioning-private.json').read_text());prior=json.loads((source/'native/result.json').read_text());provider_dir=ROOT/prior['fixture_inputs']['provider_setup_evidence'];frame=json.loads((provider_dir/'private.json').read_text())
 assert provision['database']==frame['database']and frame['database'].startswith('ids_88a737ddad7b_')
 retained_targets=json.loads((source/'native/targets-after.json').read_text())
 if not args.short_regression:
  for path,expected in retained_targets.items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected,'prepared_owner_changed'
 retained_before={path:hashlib.sha256(Path(path).read_bytes()).hexdigest()for path in retained_targets}
 before=json.loads(docker('inspect',frame['container']))[0];assert not before['State']['Running']and before['State']['ExitCode']==0 and not before['State']['OOMKilled'];assert before['Image']==previous['environment']['provider_resources']['image_id']
 processes=[];shutdown=[];result=dict(status='incomplete',performance_qualified=False,scope='short development regression only; no performance qualification'if args.short_regression else'retained prepared synthetic fixture steady-cadence diagnostic only; no qualification replay',source_proof=str(source),database=frame['database'],checks=[],shutdown=None,setup_started_at=datetime.now(timezone.utc).isoformat());private(out/'result.json',result);setup_start=time.monotonic()
 def wait(origin):
  with httpx.Client(timeout=1,trust_env=False)as client:
   for _ in range(200):
    try:
     if client.get(origin+'/health').status_code==200:return
    except httpx.HTTPError:pass
    time.sleep(.1)
  raise AssertionError('reused_service_not_healthy')
 def start(path,env,label):
  selected=port();log=(out/(label+'.log')).open('xb');python=str(path/'.venv/bin/python')if(path/'.venv/bin/python').exists()else sys.executable
  command=[python,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(selected),'--no-access-log','--log-level','warning']if args.short_regression else[python,str(ROOT/'platform/builder-cli/scripts/leave_draft_probe_profile.py'),label,str(out/(label+'-dependency-spans.jsonl')),str(selected)]
  result.setdefault('service_processes',[]).append(dict(label=label,source=str(path),interpreter=python,resolved_binary=str(Path(python).resolve()),binary_sha256=hashlib.sha256(Path(python).read_bytes()).hexdigest(),instrumented=not args.short_regression));private(out/'result.json',result)
  process=subprocess.Popen(command,cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1',**env},stdout=log,stderr=log);processes.append((process,log));origin='http://127.0.0.1:'+str(selected);wait(origin);return origin
 control=None
 try:
  if args.short_regression:
   targets,services,manifest=short_sources(ROOT,out.parent,Path(args.fresh).resolve(),args.short_slow_baseline);private(out/'short-source-manifest.json',manifest)
  else:targets=[ROOT/'apps/leave',source/'fresh/apps/leave'];services={name:ROOT/'services'/name for name in ('people','access','app-directory')}
  docker('start',frame['container']);running=json.loads(docker('inspect',frame['container']))[0];provider='http://127.0.0.1:'+running['NetworkSettings']['Ports']['9999/tcp'][0]['HostPort'];wait(provider)
  if args.short_regression:
   assert running['HostConfig']['NanoCpus']==1000000000 and running['HostConfig']['Memory']==268435456,'short_provider_resource_mismatch'
   pool={name:value for entry in running['Config']['Env']for name,_,value in [entry.partition('=')]if name in ('GOTRUE_DB_MAX_POOL_SIZE','GOTRUE_DB_MAX_IDLE_POOL_SIZE')};assert pool==dict(GOTRUE_DB_MAX_POOL_SIZE='20',GOTRUE_DB_MAX_IDLE_POOL_SIZE='20'),'short_provider_pool_mismatch'
  subjects=previous['subjects'][:20];assert len(subjects)==20 and len({subject['account']for subject in subjects})==20,'twenty_distinct_real_subjects_required';fresh_started=time.monotonic()
  with httpx.Client(timeout=10,trust_env=False)as client:
   for subject in subjects:
    response=client.post(provider+'/token?grant_type=password',headers={'apikey':previous['anon_key']},json={'email':subject['email'],'password':subject['password']});assert response.status_code==200,'real_session_refresh_failed';issued=response.json();assert issued['user']['id']==subject['account'];subject.update(issued)
  fresh_seconds=time.monotonic()-fresh_started
  urls,leave_urls=provision['urls'],provision['leave_urls'];orgs=previous['orgs'];origins=['http://127.0.0.1:'+str(port())for _ in range(2)];production_origins=['http://127.0.0.1:'+str(port())for _ in range(2)]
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
 async with httpx.AsyncClient(timeout=5,trust_env=False,verify=TLS_CONTEXT)as client:
  response=await client.request(request.method,'''+repr(provider)+'''+ '/'+path,params=request.query_params,content=await request.body(),headers={k:v for k,v in request.headers.items()if k.lower()in('authorization','apikey','content-type')})
 return Response(response.content,status_code=response.status_code,headers={k:v for k,v in response.headers.items()if k.lower()in('content-type','cache-control')})
''');auth=start(proxy,{},'auth-proxy')
  key,session_key,preference_key,people_access_key,people_key,directory_key,setup_key=[secrets.token_urlsafe(32)for _ in range(7)]
  roles=json.loads((ROOT/'platform/deployment/.local/e1-current-session-role-custody.json').read_text());session_url=make_url(urls['admin']).set(drivername='postgresql+psycopg',username='identity_current_session_runtime',password=roles['identity_current_session_runtime']).render_as_string(hide_password=False)
  preferences=make_url(json.loads((ROOT/'.local/leave-id-b-20261026/review-language-native-private.json').read_text())['runtime_url']).set(database=frame['database']).render_as_string(hide_password=False)
  access_env=dict(ACCESS_DATABASE_URL=urls['runtime'],CAPABILITY_ACCESS_DATABASE_URL=urls['runtime'],LEAVE_SERVICE_KEY=key,LEAVE_CURRENT_SESSION_SERVICE_KEY=session_key,IDENTITY_PREFERENCES_SERVICE_KEY=preference_key,IDENTITY_PREFERENCES_DATABASE_URL=preferences,PEOPLE_SERVICE_KEY=people_access_key,PEOPLE_SETUP_SERVICE_KEY=setup_key,PEOPLE_SETUP_ORG_IDS=','.join(orgs),PEOPLE_SETUP_DATABASE_URL=urls['setup'],DIRECTORY_SERVICE_KEY=directory_key,SUPABASE_URL=auth,SUPABASE_ANON_KEY=previous['anon_key'],IDENTITY_CURRENT_SESSION_DATABASE_URL=raw(session_url),IDENTITY_CURRENT_SESSION_AUTH_URL=provider,IDENTITY_CURRENT_SESSION_ISSUER=frame['issuer'],IDENTITY_CURRENT_SESSION_AUDIENCE='authenticated',IDENTITY_CURRENT_SESSION_POLICY='supabase-auth-2.197.0-default')
  access=start(services['access'],access_env,'access');people=start(services['people'],dict(PEOPLE_DATABASE_URL=urls['people_runtime'],PEOPLE_ACCESS_ORIGIN=access,PEOPLE_ACCESS_SERVICE_KEY=people_access_key,PEOPLE_LEAVE_SERVICE_KEY=people_key,PEOPLE_LEAVE_ORG_IDS=','.join(orgs)),'people')
  api_env=dict(LEAVE_DATABASE_URL=leave_urls['leave_runtime'],LEAVE_ACCESS_ORIGIN=access,LEAVE_SERVICE_KEY=key,LEAVE_CURRENT_SESSION_SERVICE_KEY=session_key,LEAVE_PREFERENCES_SERVICE_KEY=preference_key,LEAVE_PEOPLE_ORIGIN=people,LEAVE_PEOPLE_SERVICE_KEY=people_key);apis=[start(target/'api',api_env,'leave-'+str(n))for n,target in enumerate(targets)]
  directory=start(services['app-directory'],dict(ACCESS_URL=access,DIRECTORY_SERVICE_KEY=directory_key,APP_PUBLISH_LEAVE='true',APP_URL_LEAVE=(production_origins[0]if not args.setup_characterization else origins[0])+'/',CORS_ORIGINS=json.dumps(origins+production_origins),SUPABASE_URL=auth,SUPABASE_ANON_KEY=previous['anon_key']),'editor-directory')
  control_key=secrets.token_urlsafe(32)
  class Control(BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def do_POST(self):
    assert self.headers.get('X-Fixture-Key')==control_key;body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));assert body=={'action':'scale','employees':500}
    with psycopg.connect(raw(urls['admin']))as c:
     count=c.execute('SELECT count(*) FROM people.employment WHERE org_id=%s',(orgs[0],)).fetchone()[0];history=c.execute('SELECT count(*) FROM leave.operation_receipt WHERE org_id=%s',(orgs[0],)).fetchone()[0];scopes=c.execute('SELECT count(*) FROM leave.draft_scope WHERE org_id=%s',(orgs[0],)).fetchone()[0];active=c.execute("SELECT count(*) FROM leave.draft WHERE org_id=%s AND state='active'",(orgs[0],)).fetchone()[0];assert count==500 and scopes==500 and active==500 and history>=100000
    data=json.dumps(dict(employees=count,scopes=scopes,active_drafts=active,retained_outcomes=history,preparation='reused exact retained synthetic employees/drafts/history; no provisioning replay')).encode();self.send_response(200);self.end_headers();self.wfile.write(data)
  control=ThreadingHTTPServer(('127.0.0.1',0),Control);thread=threading.Thread(target=control.serve_forever,daemon=True);thread.start()
  for n,target in ([]if args.short_regression else enumerate(targets)):
   config=out/('editor-vite-'+str(n)+'.mjs');config.write_text('import base from '+json.dumps(str(target/'web/vite.config.ts'))+';import {mergeConfig} from '+json.dumps(str(target/'web/node_modules/vite/dist/node/index.js'))+';export default mergeConfig(await base({command:"serve",mode:"development"}),{root:'+json.dumps(str(target/'web'))+',server:{port:'+origins[n].rsplit(':',1)[1]+',proxy:{"/api":{target:'+json.dumps(apis[n])+',rewrite:path=>path.slice(4)}}}});')
   log=(out/('editor-vite-'+str(n)+'.log')).open('xb');process=subprocess.Popen([args.node,str(target/'web/node_modules/vite/bin/vite.js'),'--config',str(config)],cwd=target/'web',env={'PATH':str(Path(args.node).parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':auth,'VITE_LEAVE_AUTH_ANON_KEY':previous['anon_key'],'VITE_LEAVE_DIRECTORY_ORIGIN':directory},stdout=log,stderr=log);processes.append((process,log))
   with httpx.Client(timeout=1,trust_env=False)as client:
    for _ in range(100):
     try:
      if client.get(origins[n]+'/').status_code==200:break
     except httpx.HTTPError:pass
     time.sleep(.1)
    else:raise AssertionError('reused_vite_not_healthy')
  assets=production_frontends(targets,args.node,out,production_origins,apis,auth,previous['anon_key'],directory,lambda process,log:processes.append((process,log)))if not args.setup_characterization else[]
  # Short arms run ordinary uvicorn; the separate legacy probe keeps its profiling wrapper.
  environment=previous['environment'];environment['production_assets']=assets;environment['diagnostic_reuse_verified_context']=False;environment['diagnostic_span_instrumentation']=not args.short_regression;environment['prepared_fixture_reuse']=dict(source_proof=str(source),fresh_real_sessions=len(subjects),session_issue_seconds=fresh_seconds,setup_wall_seconds=time.monotonic()-setup_start,skipped=['database clone','500 employee provisioning','toolchain/dependency qualification']+([]if args.short_regression else['generation','schema/type/build replay']),current_source_generation=args.short_regression,current_production_build=not args.setup_characterization);environment['machine_current_run']=dict(observed_at=datetime.now(timezone.utc).isoformat(),logical_cpus=os.cpu_count(),affinity_cpus=len(os.sched_getaffinity(0)),os=platform.system(),release=platform.release(),load_average=os.getloadavg(),memory_available_bytes=int(next(line.split()[1]for line in Path('/proc/meminfo').read_text().splitlines()if line.startswith('MemAvailable:')))*1024)
  environment['access_pool']='Measured capability/organization-context and current-session paths use dedicated unpooled Psycopg connections';environment['provider_resources']['image_id']=running['Image'];environment['provider_resources']['nano_cpus']=running['HostConfig']['NanoCpus'];environment['provider_resources']['memory_bytes']=running['HostConfig']['Memory'];environment['provider_resources']['pool_environment']={name:value for entry in running['Config']['Env']for name,_,value in [entry.partition('=')]if name in ('GOTRUE_DB_MAX_POOL_SIZE','GOTRUE_DB_MAX_IDLE_POOL_SIZE')}
  if args.short_regression:
   environment['fixture_auth_proxy']=dict(source_sha256=hashlib.sha256((proxy/'main.py').read_bytes()).hexdigest(),trust_env=False,verified_context='exact HTTPX default captured once at proxy startup',fresh_client_per_request=True,identical_policy_for_both_arms=True);environment['short_sources']=dict(manifest=str(out/'short-source-manifest.json'),manifest_sha256=hashlib.sha256((out/'short-source-manifest.json').read_bytes()).hexdigest(),arm=manifest['arm']);environment['vite_development_processes']=0;environment['production_preview_processes']=2;result['environment']=environment
  private(out/'editor-browser-private.json',dict(short_regression=args.short_regression,short_slow_baseline=args.short_slow_baseline,performance_origins=production_origins,production_assets=assets,origins=origins,subjects=subjects,orgs=orgs,auth_url=auth,anon_key=previous['anon_key'],types=previous['types'],control='http://127.0.0.1:'+str(control.server_port),control_key=control_key,result=str(out/'editor-browser-result.json'),performance=True,workload_probe=not args.short_regression,environment=environment));private(out/'result.json',result)
  script='leave-editor-setup-browser.ts'if args.setup_characterization else'leave-editor-browser.ts'
  completed=subprocess.run([args.node,str(ROOT/'platform/builder-cli/scripts'/script),str(out/'editor-browser-private.json')],capture_output=True,timeout=900);(out/'editor-browser.log').write_bytes(completed.stdout+completed.stderr);assert completed.returncode==0,'reused_editor_browser_failed';result['checks']=json.loads((out/'editor-browser-result.json').read_text()).get('checks',['same-server-shaped-unshaped-fresh-cache-warm-reload-setup-attribution']);result['status']='passed'
  if args.short_regression:
   after=source_hashes([*targets,*services.values()]);assert after==manifest['sources'],'short_executed_sources_changed';assert not list(out.glob('*dependency-spans*')),'short_profiling_artifact_forbidden'
 except BaseException as error:result.update(status='failed',failure_type=type(error).__name__);raise
 finally:
  if control:control.shutdown();control.server_close()
  for process,log in reversed(processes):
   forced=False;requested=process.poll()is None
   if process.poll()is None:
    process.terminate()
    try:process.wait(timeout=10)
    except subprocess.TimeoutExpired:forced=True;process.kill();process.wait(timeout=5)
   shutdown.append(dict(pid=process.pid,exit_code=process.returncode,forced=forced,termination_requested=requested));log.close()
  docker('stop','--time','10',frame['container']);terminal=json.loads(docker('inspect',frame['container']))[0];shutdown.append(dict(container_id=terminal['Id'],exit_code=terminal['State']['ExitCode'],oom_killed=terminal['State']['OOMKilled'],forced=False));result['shutdown']=shutdown;result['total_wall_seconds']=time.monotonic()-setup_start;result['completed_at']=datetime.now(timezone.utc).isoformat();result['retained_source_custody_matches']={path:hashlib.sha256(Path(path).read_bytes()).hexdigest()for path in retained_targets}==retained_before;private(out/'result.json',result)
  terminal_clean=all(not item.get('forced',False)and not item.get('oom_killed',False)and(item['exit_code']==0 if 'container_id'in item else item['exit_code']==0 or item.get('termination_requested')and item['exit_code']in(-15,143))for item in shutdown);result['terminal_clean']=terminal_clean
  if not result['retained_source_custody_matches']or not terminal_clean:result.update(status='failed',terminal_failure='retained_source_changed'if not result['retained_source_custody_matches']else'unclean_terminal_state')
  private(out/'result.json',result)
  assert result['retained_source_custody_matches'],'retained_source_changed'
  if result['status']=='failed'and result.get('terminal_failure'):raise AssertionError(result['terminal_failure'])
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--short-regression',action='store_true');parser.add_argument('--short-slow-baseline',action='store_true');parser.add_argument('--fresh');parser.add_argument('--setup-characterization',action='store_true');parser.add_argument('--source-proof',required=True);parser.add_argument('--output',required=True);parser.add_argument('--node',required=True);main(parser.parse_args())
