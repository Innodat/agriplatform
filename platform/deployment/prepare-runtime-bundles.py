"""Explicit online frozen-cache preparation followed by owner-owned offline packaging.

Installers run only in the CI tool-acquisition step. Docker and runtime receive
verified bundles, never installers, dependency resolution or network fallbacks.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile

import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from release import load_registry

ROOT=Path(__file__).resolve().parents[2]
OWNER_PACKAGERS={'apps/leave/api','services/people'}
PEOPLE_IMPORTS=('access_client.py','contracts.py','employment.py','repository.py')


def packaging(root,owner):
 return ('package_production.py','verify_bundle.py') if owner in OWNER_PACKAGERS else ('deployment/package_runtime.py','deployment/verify_runtime.py')


def owners(root,*,profile=None):
 registry=load_registry(root,profile=profile);selected=[]
 for name in registry['manifests']:
  manifest=json.loads((root/name).read_text())
  if 'runtime-bundle' not in (root/manifest['dockerfile']).read_text():continue
  owner=Path(name).parent.parent.as_posix()
  if manifest['id']=='leave':owner+='/api'
  packager,verifier=packaging(root,owner)
  if any(not (root/owner/required).is_file() for required in ('pyproject.toml','uv.lock',packager,verifier)):
   raise ValueError('runtime_bundle_owner_prerequisite_missing')
  selected.append(owner)
 for group in registry.get('migration_groups',[]):
  source=(root/group['dockerfile']).read_text()
  if 'runtime-bundle' in source and not any(('COPY '+owner+' ' in source or owner+'/runtime-bundle' in source) for owner in selected):
   raise ValueError('runtime_migration_bundle_owner_unknown')
 return selected


def environment(cache,offline):
 result={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1',
         'UV_CACHE_DIR':str(cache),'UV_PYTHON_DOWNLOADS':'never','UV_NO_PROGRESS':'1'}
 if offline:result['UV_OFFLINE']='1'
 return result


def run(argv,root,env):
 result=subprocess.run([str(value) for value in argv],cwd=root,env=env,capture_output=True,text=True,timeout=600)
 if result.returncode:raise ValueError('runtime_preparation_tool_failed')
 return result.stdout.strip()


def tools(python,uv,cache,root):
 if not python.is_absolute() or not uv.is_absolute() or not cache.is_absolute() or not python.is_file() or not uv.is_file():
  raise ValueError('runtime_selected_tool_missing')
 cache.mkdir(parents=True,exist_ok=True)
 clean=environment(cache,True)
 if run([python,'-I','-B','-c','import platform;print(platform.python_version())'],root,clean)!='3.15.0' or run([uv,'--version'],root,clean).split()[:2]!=['uv','0.13.1']:
  raise ValueError('runtime_selected_tool_version_invalid')


def prepare(root,python,uv,cache,*,allow_network=False,profile=None):
 if not allow_network:raise ValueError('runtime_network_preparation_not_authorized')
 tools(python,uv,cache,root)
 results=[]
 for owner in owners(root,profile=profile):
  lock=root/owner/'uv.lock';before=sha256(lock.read_bytes()).hexdigest()
  with tempfile.TemporaryDirectory(prefix='frozen-cache-',dir=cache) as temporary:
   clean={**environment(cache,False),'UV_PROJECT_ENVIRONMENT':str(Path(temporary)/'environment')}
   run([uv,'sync','--frozen','--no-dev','--python',python,'--project',root/owner],root,clean)
  if sha256(lock.read_bytes()).hexdigest()!=before:raise ValueError('runtime_frozen_lock_changed')
  results.append({'owner':owner,'lock_sha256':before})
 return results


def package_owner(root,owner,python,uv,cache):
 output=root/owner/'runtime-bundle'
 if output.exists() or output.is_symlink():raise ValueError('runtime_bundle_already_exists')
 clean=environment(cache,True)
 arguments=[python,*([] if owner in OWNER_PACKAGERS else ['-I']),'-B',root/owner/packaging(root,owner)[0],'--python',python,'--uv',uv,'--cache',cache]
 if owner not in OWNER_PACKAGERS:arguments+=['--output',output]
 if owner=='services/people':
  for name in PEOPLE_IMPORTS:arguments+=['--owner-import',name]
 run(arguments,root,clean)
 run([python,'-I','-B',root/owner/packaging(root,owner)[1],'--root',root/owner,'--bundle',output],root,clean)
 return {'owner':owner,'provenance_sha256':sha256((output/'provenance.json').read_bytes()).hexdigest()}


def verify(root,python,uv,cache,*,profile=None):
 tools(python,uv,cache,root)
 results=[]
 for owner in owners(root,profile=profile):
  output=root/owner/'runtime-bundle'
  run([python,'-I','-B',root/owner/packaging(root,owner)[1],'--root',root/owner,'--bundle',output],root,environment(cache,True))
  results.append({'owner':owner,'provenance_sha256':sha256((output/'provenance.json').read_bytes()).hexdigest()})
 return results


def main():
 parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=ROOT);parser.add_argument('--python',type=Path,required=True);parser.add_argument('--uv',type=Path,required=True);parser.add_argument('--cache',type=Path,required=True)
 stage=parser.add_mutually_exclusive_group(required=True);stage.add_argument('--prepare-cache',action='store_true');stage.add_argument('--package-offline',action='store_true');stage.add_argument('--verify',action='store_true')
 parser.add_argument('--profile');parser.add_argument('--allow-network',action='store_true');parser.add_argument('--output',type=Path);args=parser.parse_args()
 try:
  root=args.root.resolve()
  if args.prepare_cache:results=prepare(root,args.python,args.uv,args.cache,allow_network=args.allow_network,profile=args.profile)
  else:
   if args.allow_network:raise ValueError('runtime_offline_network_flag_invalid')
   tools(args.python,args.uv,args.cache,root)
   results=[package_owner(root,owner,args.python,args.uv,args.cache) for owner in owners(root,profile=args.profile)] if args.package_offline else verify(root,args.python,args.uv,args.cache,profile=args.profile)
  receipt={'schema_version':1,'python_version':'3.15.0','uv_version':'0.13.1','stage':'network-cache' if args.prepare_cache else 'offline-package' if args.package_offline else 'verify','owners':results}
  if args.output:
   with args.output.open('x') as handle:handle.write(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 except Exception as error:
  safe=str(error) if isinstance(error,ValueError) and str(error).startswith('runtime_') else 'runtime_bundle_preparation_failed'
  raise SystemExit(safe) from None
 print('runtime_bundles_prepared')


if __name__=='__main__':main()
