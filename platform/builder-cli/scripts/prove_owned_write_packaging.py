"""Supplemental generated application-layout production proof; never supplies DB secrets."""
import argparse,json,os,subprocess,time
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('--target',type=Path,required=True);parser.add_argument('--python',type=Path,required=True);parser.add_argument('--uv',type=Path,required=True);parser.add_argument('--cache',type=Path,required=True);a=parser.parse_args()
root=Path.cwd();target=a.target.resolve()
base=root/'platform/deployment/.local/e1-write'
assert target.is_relative_to(base) and len(target.relative_to(base).parts)>=4 and target.parts[-2:]==('apps','reference') and target.is_dir() and (target/'api').is_dir(),'packaging_target_invalid'
api=target/'api';out=target.parents[2]/('packaging-'+str(time.time_ns()));out.mkdir()
env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'};steps=[]
def run(label,cmd,expected=0,cwd=api,extra=None):
 start=time.monotonic();r=subprocess.run(list(map(str,cmd)),cwd=cwd,env={**env,**(extra or {})},capture_output=True,text=True,timeout=240)
 record=dict(label=label,command=list(map(str,cmd)),status=r.returncode,stdout=r.stdout,stderr=r.stderr,duration_s=time.monotonic()-start);steps.append(record);(out/'checks.json').write_text(json.dumps(steps,indent=2)+'\n')
 assert r.returncode==expected,label
 return r
package=[a.python,api/'package_production.py','--python',a.python,'--uv',a.uv,'--cache',a.cache]
if (api/'custom').is_dir():package+=['--owner-import','custom']
run('production-package',package)
bundle=api/'runtime-bundle';production=bundle/'python/bin/python3.15'
run('production-bundle-verify',[production,api/'verify_bundle.py','--root',api,'--bundle',bundle])
run('production-imports-and-no-pytest',[production,'-c',"import importlib.util; assert importlib.util.find_spec('pytest') is None; import main,repository,contracts,access_client,keys,command_fingerprint,async_transaction_context; assert len(main.app.routes)>=4; print('production_owner_imports_verified')"],extra={'PYTHONPATH':str(bundle/'site-packages')})
if (api/'custom').is_dir():
 run('production-preserved-extension',[production,'-c',"import custom.behavior; assert custom.behavior.VALUE==43; print('preserved_owner_extension_packaged')"],cwd=bundle/'owner-code',extra={'PYTHONPATH':str(bundle/'site-packages')})
run('existing-bundle-refusal',package,1)
original=(api/'main.py').read_bytes()
try:
 (api/'main.py').write_bytes(original+b'\n# fixture owner source mismatch\n')
 r=run('changed-source-refusal',[production,api/'verify_bundle.py','--root',api,'--bundle',bundle],1);assert r.stderr.strip()=='production_bundle_invalid'
finally:(api/'main.py').write_bytes(original)
run('restored-source-verifies',[production,api/'verify_bundle.py','--root',api,'--bundle',bundle])
layout=target.parents[1];suffix=out.name.replace('packaging-','');runtime='e1-write-runtime:'+suffix;migration='e1-write-migrations:'+suffix
for name,tag in [('Dockerfile',runtime),('Migrations.Dockerfile',migration)]:run('build-'+name,['docker','build','--progress','plain','-f','apps/reference/deployment/'+name,'-t',tag,'.'],cwd=layout)
container=None
try:
 r=run('runtime-container-start',['docker','run','-d','--network','none','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges',runtime],cwd=root);container=r.stdout.strip()
 for attempt in range(40):
  p=subprocess.run(['docker','exec',container,'/opt/python/bin/python3.15','-c',"import urllib.request; assert urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=1).read()==b'{\"status\":\"ok\"}'"],capture_output=True,timeout=5)
  if p.returncode==0:break
  time.sleep(.1)
 else:raise AssertionError('container_health_timeout')
 run('runtime-container-authority',['docker','exec',container,'/opt/python/bin/python3.15','-c',"import os,importlib.util; assert os.getuid()==65532; assert importlib.util.find_spec('pytest') is None; print('nonroot_production_runtime_verified')"],cwd=root)
finally:
 if container:run('runtime-container-stop',['docker','stop','--time','3',container],cwd=root)
r=run('migration-container-explicit-missing-credential-refusal',['docker','run','--rm','--network','none','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges',migration],1,cwd=root)
assert r.stderr.strip()=='owned_migration_failed_requires_reconciliation'
print(json.dumps({'status':'passed','checks':len(steps),'evidence':str(out.relative_to(root))}))
