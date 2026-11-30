"""Local-only frozen nonroot image proof. No deployment or external provider writes."""
import argparse,hashlib,importlib.util,json,os,shutil,socket,subprocess,tempfile,time,uuid
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parents[3]

def main(args):
    owner=ROOT/'services/app-directory';bundle=Path(args.bundle).resolve()
    spec=importlib.util.spec_from_file_location('directory_verify',owner/'deployment/verify_runtime.py');verify=importlib.util.module_from_spec(spec);spec.loader.exec_module(verify)
    provenance=verify.verify(owner,bundle)
    parent=ROOT/'platform/deployment/.local/e1-launcher-image';parent.mkdir(parents=True,exist_ok=True);out=Path(tempfile.mkdtemp(prefix='proof-',dir=parent))
    context=out/'context/services/app-directory';context.mkdir(parents=True)
    for name in verify.INPUTS:
        destination=context/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(owner/name,destination)
    shutil.copytree(bundle,context/'runtime-bundle',symlinks=True)
    tag='agriplatform/launcher-local:'+uuid.uuid4().hex[:12];container='launcher-proof-'+uuid.uuid4().hex[:12]
    def run(command,label):
        result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
        (out/(label+'.log')).write_bytes(result.stdout)
        assert result.returncode==0,label
        return result.stdout
    run(['docker','build','--network=none','-f',str(context/'deployment/Dockerfile'),'-t',tag,str(out/'context')],'image-build')
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    try:
        run(['docker','run','--name',container,'--detach','--publish','127.0.0.1:'+str(port)+':8000','--env','ACCESS_URL=http://127.0.0.1:9','--env','DIRECTORY_SERVICE_KEY=synthetic-private-directory','--env','CORS_ORIGINS=["https://fixture.test"]',tag],'image-start')
        origin='http://127.0.0.1:'+str(port);checks=[]
        with httpx.Client(timeout=2,trust_env=False) as client:
            for _ in range(100):
                try:
                    if client.get(origin+'/health').status_code==200:break
                except httpx.HTTPError:pass
                time.sleep(.05)
            response=client.get(origin+'/api/v2/me/apps',headers={'Origin':'https://fixture.test'})
            assert response.status_code==200 and response.json()=={'apps':[],'protected_access_status':'sign_in_required'};checks.append('anonymous-safe-probe-body')
            assert response.headers['cache-control']=='private, no-store';checks.append('private-no-store')
            assert response.headers['access-control-allow-origin']=='https://fixture.test';checks.append('cors')
            assert client.get(origin+'/api/apps').status_code==404;checks.append('no-catalogue-route')
            response=client.get(origin+'/api/v2/me/apps',headers={'Authorization':'Bearer invalid'})
            assert response.json()=={'apps':[],'protected_access_status':'unavailable'};checks.append('dependency-outage-no-links')
            assert client.get(origin+'/api/me/apps',headers={'Authorization':'Bearer invalid'}).status_code==503;checks.append('v1-retryable-outage')
            assert client.get(origin+'/api/v2/me/apps',headers={'Authorization':'invalid'}).status_code==401;checks.append('malformed-authentication')
        user=run(['docker','exec',container,'/opt/python/bin/python3.15','-B','-c','import os,platform;print(str(os.getuid())+":"+platform.python_version())'],'image-user').decode().strip()
        assert user=='65532:3.15.0';checks.append('nonroot-selected-python')
        image=json.loads(run(['docker','image','inspect',tag],'image-inspect'))[0]
        result={'status':'passed','image_id':image['Id'],'tag':tag,'checks':checks,'bundle_provenance_sha256':hashlib.sha256((bundle/'provenance.json').read_bytes()).hexdigest(),'inputs':provenance['inputs']}
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':'passed','checks':len(checks),'evidence':str(out/'result.json')}))
    finally:
        run(['docker','rm','--force',container],'image-cleanup')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--bundle',required=True);args=parser.parse_args()
    try:main(args)
    except Exception:raise SystemExit('directory_image_proof_failed') from None
