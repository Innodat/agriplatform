"""Run only the manage-loss replay regression with genuine Auth/Access/People HTTP.

An explicit retained synthetic source is cloned; original resources remain read-only.
No prior qualification suite, browser journey, migration adoption or image proof runs.
"""
import argparse,json,os,secrets,socket,subprocess,sys,time,uuid
from pathlib import Path
import httpx,psycopg
from psycopg import sql
from sqlalchemy.engine import make_url
from sqlalchemy import create_engine
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'services/access'),str(ROOT/'services/access/tests'),str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard,RUN
from private_json import read_private_json,write_new_private_json
from qualify_current_session import IMAGE,IMAGE_ID,RUNTIME
from leave_drafts_native_fixture import verify_manage_loss_replay
import access_operator

def raw(value):return value.replace('postgresql+psycopg:','postgresql:',1)
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def main(args):
    os.umask(0o077);guard();out=Path(args.output).resolve();assert out.is_relative_to(ROOT/'.local/e1-d1') and not out.exists();out.mkdir(mode=0o700)
    base=read_private_json(Path(args.baseline));binding=read_private_json(Path(args.binding));admin=make_url(base['urls']['admin']);clone='idb_88a737ddad7b_d1replay_'+uuid.uuid4().hex[:8];nonce=uuid.uuid4().hex
    result={'status':'incomplete','scope':'only manage-loss replay through genuine Auth/Access/People HTTP and restricted Leave PG','clone_dropped':False,'shutdown':[]};children=[];container=None;created=False
    def command(argv):return subprocess.run(list(map(str,argv)),capture_output=True,text=True,timeout=40,check=True).stdout.strip()
    def wait(origin):
        for _ in range(100):
            try:
                if httpx.get(origin+'/health',timeout=1,trust_env=False).status_code==200:return
            except httpx.HTTPError:pass
            time.sleep(.05)
        raise AssertionError('focused_service_not_ready')
    def start(directory,environment,label):
        chosen=port();log=open(out/(label+'.log'),'xb');p=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(chosen),'--no-access-log','--log-level','warning'],cwd=directory,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**environment},stdout=log,stderr=log);children.append((p,log));origin='http://127.0.0.1:'+str(chosen);wait(origin);return origin
    try:
        assert json.loads(command(['docker','image','inspect',IMAGE]))[0]['Id']==IMAGE_ID
        with psycopg.connect(raw(admin.render_as_string(hide_password=False)),autocommit=True) as c:c.execute(sql.SQL('CREATE DATABASE {} TEMPLATE {}').format(sql.Identifier(clone),sql.Identifier(base['database'])));created=True
        urls={k:make_url(v).set(database=clone).render_as_string(hide_password=False) for k,v in base['urls'].items()};leave={k:make_url(v).set(database=clone).render_as_string(hide_password=False) for k,v in base['leave_urls'].items()};target=make_url(urls['admin'])
        # Same pinned provider image and retained synthetic provider identity, with
        # a new container and cloned Auth schema. No role/reset or source DB change.
        project=binding['network'].removesuffix('-network')
        provider=target.set(drivername='postgresql',username=binding['provider_role'],password=binding['provider_password'],host='supabase_db_'+project,port=5432,query={'sslmode':'disable','search_path':'auth,extensions,public'}).render_as_string(hide_password=False)
        env={'GOTRUE_API_HOST':'0.0.0.0','GOTRUE_API_PORT':'9999','API_EXTERNAL_URL':'http://127.0.0.1:9999','GOTRUE_SITE_URL':'http://127.0.0.1:9999','GOTRUE_DB_DRIVER':'postgres','GOTRUE_DB_DATABASE_URL':provider,'GOTRUE_DB_NAMESPACE':'auth','GOTRUE_DB_MIGRATIONS_PATH':'/usr/local/etc/auth/migrations','GOTRUE_JWT_SECRET':binding['secret'],'GOTRUE_JWT_AUD':'authenticated','GOTRUE_JWT_ISSUER':binding['issuer'],'GOTRUE_JWT_EXP':'3600','GOTRUE_DISABLE_SIGNUP':'true','GOTRUE_EXTERNAL_EMAIL_ENABLED':'true','GOTRUE_MAILER_AUTOCONFIRM':'false','GOTRUE_LOG_LEVEL':'fatal','GOTRUE_SECURITY_REFRESH_TOKEN_ROTATION_ENABLED':'true','GOTRUE_SESSIONS_SINGLE_PER_USER':'false'}
        envfile=out/'provider.env';envfile.write_text(''.join(k+'='+v+'\n' for k,v in env.items()));container=command(['docker','run','-d','--name','d1-replay-'+nonce,'--label','agriplatform.d1-replay='+nonce,'--network',binding['network'],'--restart','no','--log-driver','none','--memory','256m','--cpus','1','--pids-limit','128','--security-opt','no-new-privileges','--env-file',envfile,'-p','127.0.0.1::9999',IMAGE])
        inspected=json.loads(command(['docker','inspect',container]))[0];assert inspected['Config']['Labels']['agriplatform.d1-replay']==nonce and inspected['Image']==IMAGE_ID
        auth='http://127.0.0.1:'+inspected['NetworkSettings']['Ports']['9999/tcp'][0]['HostPort'];wait(auth)
        subject=base['subjects'][0].copy();signed=httpx.post(auth+'/token?grant_type=password',json={'email':subject['email'],'password':subject['password']},timeout=5,trust_env=False);assert signed.status_code==200;subject['access_token']=signed.json()['access_token'];result['fresh_provider_signin']=True
        proxy=out/'proxy';proxy.mkdir();(proxy/'main.py').write_text('''from fastapi import FastAPI,Request
from fastapi.responses import Response
import httpx
app=FastAPI()
@app.get('/health')
async def health():return {'status':'ok'}
@app.api_route('/auth/v1/{path:path}',methods=['GET','POST','PUT'])
async def proxy(path:str,request:Request):
 async with httpx.AsyncClient(timeout=5,trust_env=False) as client:
  r=await client.request(request.method,'''+repr(auth)+'''+ '/'+path,params=request.query_params,content=await request.body(),headers={k:v for k,v in request.headers.items() if k.lower() in ('authorization','apikey','content-type')})
 return Response(r.content,status_code=r.status_code,headers={'content-type':r.headers.get('content-type','application/json')})
''');auth_proxy=start(proxy,{},'auth-proxy')
        key,session,prefs,people_key,people_access,setup=[secrets.token_urlsafe(40) for _ in range(6)]
        custody=read_private_json(ROOT/'platform/deployment/.local/e1-current-session-role-custody.json');session_url=target.set(drivername='postgresql+psycopg',username=RUNTIME,password=custody[RUNTIME]).render_as_string(hide_password=False)
        preference=make_url(read_private_json(ROOT/'.local/leave-id-b-20261026/review-language-native-private.json')['runtime_url']).set(database=clone).render_as_string(hide_password=False)
        access=start(ROOT/'services/access',dict(ACCESS_DATABASE_URL=urls['runtime'],CAPABILITY_ACCESS_DATABASE_URL=urls['runtime'],LEAVE_SERVICE_KEY=key,LEAVE_CURRENT_SESSION_SERVICE_KEY=session,IDENTITY_PREFERENCES_SERVICE_KEY=prefs,IDENTITY_PREFERENCES_DATABASE_URL=preference,PEOPLE_SERVICE_KEY=people_access,SUPABASE_URL=auth_proxy,SUPABASE_ANON_KEY='synthetic',IDENTITY_CURRENT_SESSION_DATABASE_URL=raw(session_url),IDENTITY_CURRENT_SESSION_AUTH_URL=auth,IDENTITY_CURRENT_SESSION_ISSUER=binding['issuer'],IDENTITY_CURRENT_SESSION_AUDIENCE='authenticated',IDENTITY_CURRENT_SESSION_POLICY='supabase-auth-2.197.0-default'),'access')
        org=next(iter(base['profiles']));people=start(ROOT/'services/people',dict(PEOPLE_DATABASE_URL=urls['people_runtime'],PEOPLE_ACCESS_ORIGIN=access,PEOPLE_ACCESS_SERVICE_KEY=people_access,PEOPLE_LEAVE_SERVICE_KEY=people_key,PEOPLE_LEAVE_ORG_IDS=','.join(base['profiles'])),'people')
        api=start(ROOT/'apps/leave/api',dict(LEAVE_DATABASE_URL=leave['leave_runtime'],LEAVE_ACCESS_ORIGIN=access,LEAVE_SERVICE_KEY=key,LEAVE_CURRENT_SESSION_SERVICE_KEY=session,LEAVE_PREFERENCES_SERVICE_KEY=prefs,LEAVE_PEOPLE_ORIGIN=people,LEAVE_PEOPLE_SERVICE_KEY=people_key),'leave')
        headers={'Authorization':'Bearer '+subject['access_token']};context=httpx.get(api+f'/v1/organizations/{org}/me/draft-context?draft_context_version=1',headers=headers,timeout=12,trust_env=False);assert context.status_code==200
        command_body={'operation_id':str(uuid.uuid4()),'expected_scope_generation':context.json()['scope_generation']};started=httpx.post(api+f'/v1/organizations/{org}/me/draft/start',json=command_body,headers=headers,timeout=12,trust_env=False);assert started.status_code==200
        original=started.json();draft=original['result']['draft_id'];saved=httpx.get(api+f'/v1/organizations/{org}/drafts/'+draft,headers=headers,timeout=12,trust_env=False).json()['input']
        def operate(owner,kind,payload,organization):
            body=dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':organization},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:d1-replay:'+nonce);engine=create_engine(urls['access_operator'],hide_parameters=True)
            try:
                with engine.connect() as c:return access_operator.execute(c,json.dumps(body).encode())
            finally:engine.dispose()
        result['transition']=verify_manage_loss_replay(urls['admin'],[api],subject,org,draft,command_body,original,saved,operate);result['status']='passed'
    except BaseException as e:result['status']='failed';result['failure_type']=type(e).__name__
    finally:
        for p,log in reversed(children):
            p.terminate();forced=False
            try:p.wait(timeout=8)
            except subprocess.TimeoutExpired:p.kill();p.wait();forced=True
            log.close();result['shutdown'].append({'exit_code':p.returncode,'forced':forced})
        if container:
            command(['docker','stop','--time','5',container]);inspection=json.loads(command(['docker','inspect',container]))[0];result['shutdown'].append({'provider_exit_code':inspection['State']['ExitCode'],'forced':inspection['State']['ExitCode']==137});command(['docker','rm',container])
        if created:
            with psycopg.connect(raw(admin.render_as_string(hide_password=False)),autocommit=True) as c:c.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(clone)))
            result['clone_dropped']=True
        write_new_private_json(out/'result.json',result)
    print(json.dumps(result));return 0 if result['status']=='passed' and all(not x['forced'] for x in result['shutdown']) else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--baseline',required=True);p.add_argument('--binding',required=True);p.add_argument('--output',required=True);sys.exit(main(p.parse_args()))
