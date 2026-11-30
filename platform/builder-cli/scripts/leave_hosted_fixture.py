"""Local static-build/TLS/gateway/packaged-owner proof; never a hosted or Microsoft pass."""
import base64
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[3]

def port():
    with socket.socket() as value:value.bind(('127.0.0.1',0));return value.getsockname()[1]

def qualify(f,target,api_env,migrator,runtime,directory,auth,start,package_proof,subject,org):
    sys.path.insert(0,str(ROOT/'platform/deployment'))
    import render_gateway
    from apps.pts.tests.tls_acceptance import launch_gateway
    package=json.loads(Path(package_proof).read_text())
    assert package['status']=='passed'
    # Bind the exact packaged source to the current owner before using either image.
    for name,digest in package['sources'].items():
        assert hashlib.sha256((target/name).read_bytes()).hexdigest()==digest,'packaged_owner_source_changed'
    tags={entry['label']:entry['command'][entry['command'].index('-t')+1] for entry in package['checks'] if entry['label'].startswith('build-')}
    out=f.out/'hosted';out.mkdir();tls_port=port();api_port=port()
    api='https://api.localhost:'+str(tls_port);site='https://leave.localhost:'+str(tls_port);auth_site='https://auth.localhost:'+str(tls_port)
    env=out/'runtime.env';env.write_text(''.join(key+'='+value+'\n' for key,value in api_env.items()));env.chmod(0o600)
    name='leave-hosted-'+f.nonce[:16]
    identity=f.docker('create','--name',name,'--network','host','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges:true','--env-file',env,tags['build-Dockerfile'],'/opt/python/bin/python3.15','-m','uvicorn','main:app','--host','127.0.0.1','--port',str(api_port),'--no-access-log','--log-level','warning')
    f.containers.append(name);f.docker('start',name);f.wait('http://127.0.0.1:'+str(api_port))
    migration_checks=[]
    for label,url,expected in [('upgrade',migrator,0),('refusal',runtime,1),('recovery',migrator,0)]:
        evidence=out/label;evidence.mkdir(mode=0o700)
        f.command(['docker','run','--rm','--user','0','--network','none','-v',str(evidence)+':/evidence','--entrypoint','/opt/python/bin/python3.15',tags['build-Migrations.Dockerfile'],'-c','import os;os.chown("/evidence",65532,65532)'],'hosted-'+label+'-custody')
        migration_env=out/(label+'.env');migration_env.write_text('LEAVE_MIGRATION_DATABASE_URL='+url+'\n');migration_env.chmod(0o600)
        f.command(['docker','run','--rm','--network','host','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges:true','--env-file',migration_env,'-v',str(evidence)+':/evidence',tags['build-Migrations.Dockerfile']],'hosted-'+label,expected=expected)
        # Read evidence through a bounded helper; host runner need not gain uid65532 authority.
        report=f.command(['docker','run','--rm','--network','none','--user','0','--entrypoint','/opt/python/bin/python3.15','-v',str(evidence)+':/evidence:ro',tags['build-Migrations.Dockerfile'],'-c','from pathlib import Path;print(Path("/evidence/migrations.json").read_text())'],'hosted-'+label+'-report')
        report=json.loads(report.stdout)
        assert report['complete'] is (expected==0) and report['outcome_requires_reconciliation'] is (expected!=0)
        if expected==0:assert report['owners']['leave']['before']==['0002_selection'] and report['owners']['leave']['revision']=='0002_selection'
        migration_checks.append({'case':label,'report':report,'image':tags['build-Migrations.Dockerfile']})
    gateway=out/'gateway';gateway.mkdir();cert=gateway/'cert.pem';key=gateway/'key.pem'
    f.command(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','2','-keyout',key,'-out',cert,'-subj','/CN=api.localhost','-addext','subjectAltName=DNS:api.localhost,DNS:leave.localhost,DNS:auth.localhost,DNS:localhost,IP:127.0.0.1'],'hosted-cert')
    ui=out/'ui';node=ROOT/'platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node'
    isolated=out/'env';isolated.mkdir()
    # Vite requires owner cwd; no local config or dotenv inputs are loaded for build.
    result=subprocess.run([str(node),str(target/'web/node_modules/vite/bin/vite.js'),'build','--outDir',str(ui)],cwd=target/'web',env={'PATH':str(node.parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':auth_site,'VITE_LEAVE_AUTH_ANON_KEY':f.hosted_anon,'VITE_LEAVE_DIRECTORY_ORIGIN':api+'/directory','RELEASE_ENV_DIR':str(isolated),'NODE_ENV':'production'},capture_output=True,timeout=60)
    (out/'static-build.log').write_bytes(result.stdout+result.stderr);assert result.returncode==0
    # This transparent local adapter implements Netlify's root /api redirect plus SPA fallback.
    web=out/'web';web.mkdir();(web/'main.py').write_text('''from fastapi import FastAPI,Request
from fastapi.responses import FileResponse,Response
from pathlib import Path
import httpx,ssl
app=FastAPI(docs_url=None,openapi_url=None)
@app.get('/health')
async def health():return {'status':'ok'}
@app.api_route('/api/{path:path}',methods=['GET','POST','PUT','OPTIONS'])
async def proxy(path:str,request:Request):
 async with httpx.AsyncClient(verify=ssl.create_default_context(cafile='''+repr(str(cert))+'''),trust_env=False,timeout=10) as client:
  response=await client.request(request.method,''' +repr('https://localhost:'+str(tls_port)+'/leave/api/')+'''+path,headers={k:v for k,v in request.headers.items() if k.lower() in ('authorization','content-type')}|{'Host':'api.localhost'},content=await request.body())
 return Response(response.content,status_code=response.status_code,headers={'Content-Type':response.headers.get('content-type','application/json'),'Cache-Control':'private, no-store'})
@app.get('/{path:path}')
async def static(path:str):
 root=Path('''+repr(str(ui))+''');target=(root/path).resolve()
 return FileResponse(target if target.is_relative_to(root) and target.is_file() else root/'index.html')
''')
    web_origin=start(web,{},'hosted-static')
    manifests=render_gateway.load_manifests();routes=render_gateway.routes('api.localhost','https://scribeswell.fixture.test',manifests)
    for route in routes:
        owner=route['id'];route['upstream']['nodes']={('127.0.0.1:'+str(api_port) if owner=='leave' else directory.replace('http://','') if owner=='directory' else '127.0.0.1:9'):1}
        if owner in ('directory','leave'):route['plugins']['cors']['allow_origins']=site
    for identity,host,upstream,uris in [('static','leave.localhost',web_origin,['/*']),('auth','auth.localhost',auth,['/auth/v1/*'])]:
        routes.append({'id':identity,'host':host,'uris':uris,'plugins':({'cors':{'allow_origins':site,'allow_methods':'GET,POST,PUT,OPTIONS','allow_headers':'authorization,apikey,content-type,x-client-info,x-supabase-api-version'}} if identity=='auth' else {}),'upstream':{'type':'roundrobin','nodes':{upstream.replace('http://',''):1}}})
    launch_gateway(f,gateway,{'routes':routes,'ssls':[{'id':'fixture','snis':['api.localhost','leave.localhost','auth.localhost','localhost'],'cert':cert.read_text(),'key':key.read_text()}]},tls_port)
    for _ in range(100):
        result=subprocess.run(['curl','--silent','--noproxy','*','--cacert',str(cert),'-o','/dev/null','-w','%{http_code}',site+'/'],capture_output=True)
        if result.stdout==b'200':break
        time.sleep(.1)
    else:raise AssertionError('hosted_gateway_start_failed')
    public=subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'],stderr=subprocess.DEVNULL)
    der=subprocess.run(['openssl','pkey','-pubin','-outform','DER'],input=public,capture_output=True,check=True).stdout
    configuration={'site':site,'api':api,'spki':base64.b64encode(hashlib.sha256(der).digest()).decode(),'session':subject['provider_session'],'org':org,'result':str(out/'browser-result.json')}
    fixture=out/'browser-private.json';fixture.write_text(json.dumps(configuration));fixture.chmod(0o600)
    f.command([node,ROOT/'platform/builder-cli/scripts/leave-hosted-browser.mjs',fixture],'hosted-browser')
    (out/'result.json').write_text(json.dumps({'status':'passed','scope':'synthetic static UI/TLS/gateway/packaged Leave/actual Directory; synthetic session bootstrap, no Microsoft or target evidence','runtime_image':tags['build-Dockerfile'],'package_provenance_sha256':package['bundle_provenance_sha256'],'migration_checks':migration_checks,'browser':json.loads((out/'browser-result.json').read_text())},indent=2)+'\n')
    f.checks.append('static-production-shaped-browser-TLS-gateway-packaged-Leave-Directory-and-image-migration-failure-recovery')
