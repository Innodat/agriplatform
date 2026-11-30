// Public generated service qualification; retained artifacts, no shared resource lifecycle.
import {createHash} from 'node:crypto';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,existsSync,readdirSync,cpSync,realpathSync,globSync,lstatSync,renameSync,unlinkSync} from 'node:fs';
import {join,relative,dirname,isAbsolute} from 'node:path';
import {fileURLToPath} from 'node:url';
import {runBounded} from './process-runner.mjs';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/service-public-proof');mkdirSync(parent,{recursive:true,mode:0o700});
const proof=mkdtempSync(join(parent,'proof-')),record={status:'incomplete',commands:[],scope:'service-health-foundation',proof};
const hash=v=>createHash('sha256').update(v).digest('hex');
function refusal(label,exe,args,cwd,env=clean,expectedMessage='production_package_invalid'){const result=runBounded(exe,args,{cwd,env,timeoutMs:120000});const log=(result.stdout??'')+(result.stderr??'');writeFileSync(join(proof,label+'.log'),log,{mode:0o600});record.commands.push({label,command:[exe,...args],cwd,status:result.status,expected_refusal:true,log_sha256:hash(log)});persist();if(result.error||result.status===0||!log.includes(expectedMessage))throw Error('expected_package_refusal_missing:'+label);}
const persist=()=>writeFileSync(join(proof,'proof.json'),JSON.stringify(record,null,2)+'\n',{mode:0o600});
const clean={PATH:'/usr/bin:/bin',LC_ALL:'C.UTF-8'};
function run(label,exe,args,cwd=root,env=clean,timeoutMs=120000){const result=runBounded(exe,args,{cwd,env,timeoutMs});const log=(result.stdout??'')+(result.stderr??'');writeFileSync(join(proof,label+'.log'),log,{mode:0o600});record.commands.push({label,command:[exe,...args],cwd,status:result.status,signal:result.signal,log_sha256:hash(log)});persist();if(result.error||result.status!==0)throw Error('service_proof_stage_failed:'+label);return log.trim();}
function tool(name){const path=process.env[name];if(!path||!isAbsolute(path))throw Error('service_proof_tool_missing');return realpathSync(path);}
try{
 if(process.argv.length!==2)throw Error('arguments_invalid');
 const node=process.execPath,uv=tool('SCAFFOLD_UV'),python=tool('SCAFFOLD_PYTHON');
 const owner=process.env.SCAFFOLD_SERVICE_OWNER||'service_foundation_proof';
 if(!/^[a-z][a-z0-9_]{1,53}$/.test(owner))throw Error('service_proof_owner_invalid');
 record.tools=Object.fromEntries(Object.entries({node,uv,python}).map(([name,path])=>[name,{path,sha256:hash(readFileSync(path))}]));
 record.sources=Object.fromEntries([...globSync('platform/builder-cli/src/*',{cwd:root}),...globSync('platform/builder-cli/templates/**/*',{cwd:root}),...globSync('node_modules/zod/**/*',{cwd:root}),'platform/builder-cli/scripts/prove-public-service.mjs','platform/builder-cli/scripts/process-runner.mjs','platform/builder-cli/scripts/service_native_fixture.py','platform/builder-cli/scripts/test_service_native_fixture.py',...globSync('platform/deployment/*.py',{cwd:root}),'platform/deployment/schema/development-target-v1.json','platform/deployment/schema/leave-development-target-v1.json','platform/deployment/environments/leave-local.json','platform/builder-cli/schema/patterns-v1.json','platform/builder-cli/schema/scaffold-v1.json','package.json','package-lock.json','platform/builder-cli/package.json'].filter(path=>lstatSync(join(root,path)).isFile()).map(path=>[path,hash(readFileSync(join(root,path)))]));
 record.versions={node:process.version,uv:run('uv-version',uv,['--version']),python:run('python-version',python,['-I','-c','import platform;print(platform.python_version())'])};
 if(record.versions.node!=='v26.11.1'||!/^uv 0\.13\.1(?:\s|$)/.test(record.versions.uv)||record.versions.python!=='3.15.0')throw Error('service_proof_tool_version_invalid');
 const recipe={schema_version:1,owner_id:owner,owner_kind:'service',sources:['platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md'],contracts:['platform/docs/architecture/contracts/scaffold-environment-and-generation.md'],patterns:['api.owner-http.v1','auth.service-owner.v1','errors.safe-envelope.v1','saving.none.v1','db.owner-migrations.v1'],extensions:[],deployment_manifest:`services/${owner}/deployment/manifest.json`,service:{database:'postgresql17',api_origin:'http://127.0.0.1:8199'}};
 const config=join(proof,'recipe.json'),output=join(proof,'root/services',owner),second=join(proof,'second/services',owner),cli=join(root,'platform/builder-cli/src/generate.ts');
 writeFileSync(config,JSON.stringify(recipe,null,2)+'\n');
 const generate=(label,target,flags=[])=>run(label,node,[cli,'--config',config,'--output',target,...flags]);
 generate('preflight',output,['--check']);if(existsSync(output))throw Error('service_check_mutated');
 generate('generate',output);generate('second-generate',second);
 const manifest=JSON.parse(readFileSync(join(output,'.generated-files.json')));
 for(const path of [...Object.keys(manifest.files),'.generated-files.json'])if(hash(readFileSync(join(output,path)))!==hash(readFileSync(join(second,path))))throw Error('service_nondeterministic');
 record.output=output;record.recipe=recipe;record.identity=manifest.identity;record.generated_map=manifest.files;record.deterministic_files=Object.keys(manifest.files).length;
 const cache=process.env.UV_CACHE_DIR;if(!cache||!isAbsolute(cache))throw Error('service_proof_cache_missing');
 const env={...clean,UV_CACHE_DIR:cache,UV_PYTHON_DOWNLOADS:'never',UV_OFFLINE:'1'};
 run('lock',uv,['lock','--offline','--python',python],output,env);record.lock_sha256=hash(readFileSync(join(output,'uv.lock')));
 run('sync',uv,['sync','--offline','--frozen','--group','test','--python',python],output,env);
 const installed=join(output,'.venv/bin/python');
 run('initial-health-only',installed,['-c',"from main import app; assert {r.path for r in app.routes}=={'/health'}"],output,clean);
 run('pytest',installed,['-m','pytest','-q'],output,clean);
 run('fixture-guard-tests',installed,['-m','pytest','-q',join(root,'platform/builder-cli/scripts/test_service_native_fixture.py')],output,clean);
 const main=join(output,'main.py');mkdirSync(join(output,'custom'));writeFileSync(join(output,'custom/behavior.py'),'def value(): return 42\n');writeFileSync(main,readFileSync(main,'utf8')+'\nfrom custom.behavior import value\ndef owner_behavior():\n    return value()\n@app.get("/owner/proof")\ndef explicit_owner_route():\n    return {"value": value()}\n');
 const project=join(output,'pyproject.toml');writeFileSync(project,readFileSync(project,'utf8').replace('\"httpx==0.28.1\"','\"httpx==0.28.1\", \"typing-extensions==4.16.0\"'));
 generate('regenerate',output,['--regenerate']);
 if(!readFileSync(project,'utf8').includes('typing-extensions==4.16.0'))throw Error('owner_dependency_lost');
 const initialLock=join(proof,'initial-owner-uv.lock');if(existsSync(initialLock))throw Error('initial_lock_evidence_exists');
 record.initial_lock={path:initialLock,sha256:hash(readFileSync(join(output,'uv.lock')))};
 renameSync(join(output,'uv.lock'),initialLock);persist();
 run('owner-dependency-lock',uv,['lock','--offline','--python',python],output,env);
 run('owner-dependency-sync',uv,['sync','--offline','--frozen','--group','test','--python',python],output,env);
 record.lock_sha256=hash(readFileSync(join(output,'uv.lock')));

 run('custom-behavior',installed,['-c','from main import owner_behavior; assert owner_behavior()==42; print("owner_behavior_preserved")'],output,clean);
 // Startup uses a fresh loopback port and restores the explicit local file.
 const startup=join(proof,'startup.py');writeFileSync(startup,`import json,socket,subprocess,sys,time,urllib.request\nfrom pathlib import Path\np=Path(sys.argv[1]); local=p/'local.json'; before=local.read_bytes()\ns=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()\nlocal.write_text(json.dumps({'api_origin':'http://127.0.0.1:'+str(port)}))\nchild=None\ntry:\n child=subprocess.Popen([sys.executable,str(p/'start.py')],cwd=p,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)\n for i in range(100):\n  try:\n   with urllib.request.urlopen('http://127.0.0.1:'+str(port)+'/health',timeout=.2) as response:\n    assert json.load(response)=={'status':'ok'}\n    break\n  except OSError:time.sleep(.05)\n else:raise RuntimeError('startup_timeout')\n print('independent_health_ok')\nfinally:\n local.write_bytes(before)\n if child:\n  child.terminate();child.wait(timeout=5)\n`);
 run('start-health',installed,[startup,output],output,clean);
 run('author-helper-revision',installed,['-m','alembic','-c','alembic.ini','revision','--rev-id','0002_helper','-m','selected helper'],output,clean);
 const authored=readdirSync(join(output,'migrations/versions')).find(n=>n.startsWith('0002_helper_'));
 if(!authored)throw Error('authored_revision_missing');
 const revision=join(output,'migrations/versions',authored);
 writeFileSync(revision,readFileSync(revision,'utf8').replace('    pass','    from custom.behavior import value\n    assert value() == 42'));
 record.authored_revision=relative(output,revision);
 generate('custom-revision-regenerate',output,['--regenerate']);
 run('pytest-after-customization',installed,['-m','pytest','-q'],output,clean);
 if(process.env.SCAFFOLD_SERVICE_FIXTURE){
  const fixture=process.env.SCAFFOLD_SERVICE_FIXTURE;if(!isAbsolute(fixture))throw Error('service_native_fixture_invalid');
  const native=join(proof,'native.py');writeFileSync(native,`import json,os,subprocess,sys\nfrom pathlib import Path\nfrom sqlalchemy import create_engine\nfrom sqlalchemy.pool import NullPool\nsys.path.insert(0,sys.argv[1])\nfrom migrate import POLICY\nfrom native_migration_checks import check_native_migrations\nsys.path.insert(0,${JSON.stringify(join(root,'platform/builder-cli/scripts'))})\nfrom service_native_fixture import load_fixture\nfixture=load_fixture(sys.argv[2],${JSON.stringify(owner)},${JSON.stringify(root)})\nengines={kind:create_engine(fixture[kind],poolclass=NullPool,hide_parameters=True) for kind in ('migrator','runtime','operator')}\ndef upgrade():\n env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','${owner.toUpperCase()}_MIGRATION_DATABASE_URL':fixture['migrator']}\n result=subprocess.run([sys.executable,str(Path(sys.argv[1])/'migrate.py')],env=env,capture_output=True,text=True,timeout=70)\n return {'ok':result.returncode==0,'safe_failure':result.stderr.strip()=='owned_migration_failed_requires_reconciliation','status':result.returncode}\ntry:\n result=check_native_migrations(engines,POLICY,upgrade,fixture['foreign_schema'],'0002_helper')\n Path(sys.argv[3]).write_text(json.dumps(result,indent=2)+'\\n')\n print('native_owner_migration_checks_passed')\nfinally:\n for engine in engines.values():engine.dispose()\n`);
  run('native',installed,[native,output,fixture,join(proof,'native-result.json')],output,clean,180000);record.native=true;
 } else record.native=false;
 // Reuse the generated, reproducible production packaging command.
 const bundle=join(output,'runtime-bundle');
 const packageArgs=[join(output,'package_production.py'),'--python',python,'--uv',uv,'--cache',cache,'--owner-import','custom'];
 run('production-package',python,packageArgs,output,clean,180000);
 const verifyArgs=[join(output,'verify_bundle.py'),'--root',output,'--bundle',bundle];
 for(const filename of ['new.py','__init__.py','nested/new.py']){
  const added=join(output,'custom',filename);mkdirSync(dirname(added),{recursive:true});writeFileSync(added,'VALUE=99\n');
  refusal('production-selected-addition-'+filename.replaceAll('/','-'),python,verifyArgs,output,clean,'production_bundle_invalid');
  unlinkSync(added);
 }
 for(const name of ['urllib','uuid','dataclasses','ssl','socket','typing']){
  const collision=join(output,name+'.py');writeFileSync(collision,'VALUE=99\n');
  refusal('production-stdlib-collision-'+name,python,[...packageArgs,'--owner-import',name+'.py'],output);unlinkSync(collision);
 }
 const archived=join(output,'runtime-bundle.archive-'+proof.split('/').at(-1));
 record.bundle_archive={path:archived,provenance:hash(readFileSync(join(bundle,'provenance.json')))};
 refusal('production-existing-bundle-refusal',python,packageArgs,output);
 renameSync(bundle,archived);persist();
 const originalProject=readFileSync(project);writeFileSync(project,originalProject.toString().replace('typing-extensions==4.16.0','typing-extensions==4.15.0'));
 refusal('production-lock-mismatch-refusal',python,packageArgs,output);writeFileSync(project,originalProject);
 const emptyCache=join(proof,'empty-offline-cache');mkdirSync(emptyCache);
 refusal('production-unavailable-offline-refusal',python,packageArgs.map((v,i)=>packageArgs[i-1]==='--cache'?emptyCache:v),output);
 refusal('production-managed-collision-refusal',python,[...packageArgs,'--owner-import','caller_context.py'],output);
 refusal('production-framework-collision-refusal',python,[...packageArgs,'--owner-import','fastapi.py'],output);
 if(!existsSync(archived)||existsSync(bundle))throw Error('package_refusal_artifact_loss');
 record.failed_package_work=readdirSync(output).filter(n=>n.startsWith('.production-package-'));
 if(record.failed_package_work.length<3)throw Error('failed_package_work_not_retained');
 run('production-repackage',python,packageArgs,output,clean,180000);
 generate('packaging-seeds-regenerate',output,['--regenerate']);
 const layout=join(proof,'assembled-runtime');mkdirSync(layout);
 for(const name of ['main.py','safe_errors.py','caller_context.py','outbound_http.py','runtime_database.py','start.py','local.json','migrate.py','owned_migration.py','alembic.ini','migrations'])cpSync(join(output,name),join(layout,name),{recursive:true});
 for(const name of readdirSync(join(bundle,'owner-code')))cpSync(join(bundle,'owner-code',name),join(layout,name),{recursive:true});
 const productionPython=join(bundle,'python/bin/python3.15');
 run('production-global-packages-excluded',productionPython,['-I','-B','-c',"import pathlib,sys; root=pathlib.Path(sys.base_prefix); assert not list(root.rglob('site-packages')); assert not list(root.rglob('dist-packages')); print('inherited_global_packages_excluded')"],layout,clean);
 run('production-no-pytest',productionPython,['-c',"import importlib.util,pathlib; assert importlib.util.find_spec('pytest') is None; import main,custom.behavior; root=pathlib.Path.cwd(); assert pathlib.Path(main.__file__).parent==root; assert pathlib.Path(custom.behavior.__file__).is_relative_to(root); assert main.owner_behavior()==42; from alembic.config import Config; from alembic.script import ScriptDirectory; ScriptDirectory.from_config(Config('alembic.ini')).get_revision('0002_helper').module.upgrade(); print('production_pytest_absent_packaged_behavior_and_revision_helper_verified')"],layout,{...clean,PYTHONPATH:join(bundle,'site-packages'),PYTHONDONTWRITEBYTECODE:'1'});
 run('production-bundle-verify',productionPython,[join(output,'verify_bundle.py'),'--root',output,'--bundle',bundle],output,{...clean,PYTHONDONTWRITEBYTECODE:'1'});
 record.bundle={python_version:'3.15.0',locked:true,production_only:true,pytest_absent:true,provenance:hash(readFileSync(join(bundle,'provenance.json')))};
 const outputPaths=[...Object.keys(manifest.files),'.generated-files.json','uv.lock','custom/behavior.py',record.authored_revision];
 record.output_digests=Object.fromEntries(outputPaths.map(path=>[path,hash(readFileSync(join(output,path)))]));
 record.bundle_digests=Object.fromEntries(globSync('**/*',{cwd:bundle}).filter(path=>lstatSync(join(bundle,path)).isFile()).map(path=>[path,hash(readFileSync(join(bundle,path)))]));
 for(const [path,expected] of Object.entries(record.sources))if(hash(readFileSync(join(root,path)))!==expected)throw Error('service_proof_source_drift');
 for(const tool of Object.values(record.tools))if(hash(readFileSync(tool.path))!==tool.sha256)throw Error('service_proof_tool_drift');
 record.source_drift_verified=true;
 record.status='passed';persist();console.log(JSON.stringify({status:record.status,proof,output,native:record.native}));
}catch(error){record.error=error.message;persist();console.error(JSON.stringify({error:error.message,proof}));process.exitCode=1;}
