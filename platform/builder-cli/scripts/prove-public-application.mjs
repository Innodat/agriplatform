// Public P1 shell qualification. All writes belong to a fresh retained proof root.
import {runBounded} from './process-runner.mjs';
import {qualifyWebDependencies,recordInstallationManifests,verifyInstallationManifests} from './application-dependency-proof.mjs';
import {createHash} from 'node:crypto';
import {createServer} from 'node:net';
import {accessSync,constants,existsSync,globSync,lstatSync,mkdirSync,mkdtempSync,readFileSync,realpathSync,writeFileSync} from 'node:fs';
import {dirname,isAbsolute,join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const digest=path=>hash(readFileSync(path));
const clean={PATH:'/usr/bin:/bin',LC_ALL:'C.UTF-8',CI:'1'};
let proof,record;
function persist(){if(record)writeFileSync(join(proof,'proof.json'),JSON.stringify(record,null,2)+'\n',{mode:0o600});}
function fail(code){throw new Error(code);}
function safe(path,kind){
 if(!path||!isAbsolute(path))fail('configured_path_invalid');
 let current='/';for(const part of path.split('/').filter(Boolean)){current=join(current,part);if(lstatSync(current).isSymbolicLink())fail('configured_path_invalid');}
 const info=lstatSync(path);if(kind==='directory'?!info.isDirectory():!info.isFile())fail('configured_path_invalid');return path;
}
function tool(name,executable=true){const path=process.env[name];if(!path||!isAbsolute(path)||!existsSync(path))fail('configured_tool_invalid');const actual=realpathSync(path);safe(actual,'file');if(executable)accessSync(actual,constants.X_OK);return actual;}
function run(label,executable,args,env=clean,cwd=root,timeoutMs=120000,expected){
 const result=runBounded(executable,args,{cwd,env,timeoutMs});
 const log=(result.stdout??'')+(result.stderr??'');
 record.commands.push({label,command:[executable,...args],cwd,exit_code:result.status,signal:result.signal,error_code:result.error?.code??null,group_termination:result.groupTermination,log_sha256:hash(log),...(expected?{expected_failure:expected}:{})});
 writeFileSync(join(proof,label+'.log'),log,{mode:0o600});persist();
 if(expected){if(result.error||result.status===0||!log.includes(expected))fail('expected_failure_missing');}
 else if(result.error||result.status!==0)fail('proof_stage_failed');
 return log.trim();
}
// Runs in the installed generated web so imports resolve from its locked workspace.
async function configurationBoundaries(){
 const {readFileSync,writeFileSync}=await import('node:fs');const {pathToFileURL}=await import('node:url');const {spawnSync}=await import('node:child_process');const assert=(await import('node:assert/strict')).default;
 const [root,app,python,recipePath]=process.argv.slice(2),recipe=JSON.parse(readFileSync(recipePath)),localPath=app+'/local.json',original=readFileSync(localPath);
 const {recipeSchema}=await import(pathToFileURL(root+'/platform/builder-cli/src/recipe.ts'));
 const cases=[['localhost-min',{api_origin:'http://localhost:1024',web_port:65535},true],['loopback-max',{api_origin:'http://127.0.0.1:65535',web_port:1024},true],['equal',{api_origin:'http://localhost:5188',web_port:5188},false],['missing',{api_origin:'http://localhost:8188'},false],['extra',{...recipe.local,unknown:'value'},false],['malformed','{',false],['origin-type',{...recipe.local,api_origin:42},false],['port-type',{...recipe.local,web_port:'5188'},false],['null',null,false],['production',{...recipe.local,api_origin:'https://production.invalid'},false]];
 try{for(const [name,value,valid] of cases){
  const bytes=typeof value==='string'?value:JSON.stringify(value);writeFileSync(localPath,bytes);
  let accepted=false;try{accepted=recipeSchema.safeParse({...recipe,local:JSON.parse(bytes)}).success;}catch{}assert.equal(accepted,valid,name+':recipe');
  const code="import runpy,sys\ntry:\n runpy.run_path(sys.argv[1])['configuration']()\n print('accepted')\nexcept ValueError:\n print('local_config_invalid')\n sys.exit(1)";
  const result=spawnSync(python,['-I','-O','-B','-c',code,app+'/api/start.py'],{encoding:'utf8',timeout:15000,env:{PATH:'/usr/bin:/bin',LC_ALL:'C.UTF-8'}});assert.ifError(result.error);assert.equal(result.status,valid?0:1,name+':api');assert.equal(result.stdout.trim(),valid?'accepted':'local_config_invalid');assert.equal(result.stderr,'');
  let vite=false;try{await import(pathToFileURL(app+'/web/vite.config.ts').href+'?boundary='+name);vite=true;}catch(error){assert.match(error.message,/local_config_invalid/);}assert.equal(vite,valid,name+':vite');
 }}finally{writeFileSync(localPath,original);}
 console.log('configuration_boundaries_passed:'+cases.length);
}
async function developmentJourney(){
 const {spawn}=await import('node:child_process');const {readFileSync,writeFileSync}=await import('node:fs');const {chromium,expect}=await import('@playwright/test');const assert=(await import('node:assert/strict')).default;
 const [node,npm,python,app,workspace,executable,proof,brand]=process.argv.slice(2),local=JSON.parse(readFileSync(app+'/local.json')),origin='http://127.0.0.1:'+local.web_port;
 const children=[],cleanup={};let browserServer,browser;
 const bounded=async(promise,ms=15000)=>{let timer;try{return await Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('development_stage_timeout')),ms);})]);}finally{clearTimeout(timer);}};
 function start(name,command,args,cwd){const child=spawn(command,args,{cwd,env:{...process.env,PATH:process.env.PATH},detached:true,stdio:['ignore','ignore','ignore']});children.push([name,child]);child.on('error',()=>{});return child;}
 async function stop(name,child){const exited=()=>child.exitCode!==null||child.signalCode!==null;const wait=async()=>{if(exited())return;await bounded(new Promise(resolve=>child.once('exit',resolve)),5000);};let forced=false;try{process.kill(-child.pid,'SIGTERM');await wait();}catch{forced=true;try{process.kill(-child.pid,'SIGKILL');}catch{}await wait();}cleanup[name]={exit_confirmed:exited(),forced};assert.equal(forced,false,name+':forced_shutdown');assert.equal(exited(),true);}
 async function ready(url,child){const deadline=Date.now()+15000;while(Date.now()<deadline){if(child.exitCode!==null||child.signalCode!==null)throw Error('development_start_failed');try{const response=await fetch(url,{signal:AbortSignal.timeout(1000)});if(response.status===200)return response;}catch{}await new Promise(resolve=>setTimeout(resolve,50));}throw Error('development_start_timeout');}
 try{
  const api=start('api',python,['-I','-B',app+'/api/start.py'],app+'/api');await ready(local.api_origin+'/health',api);
  const dev=start('dev',node,[npm,'run','dev','--workspace',workspace],app+'/../..');await ready(origin,dev);
  const health=await ready(origin+'/api/health',dev);assert.deepEqual(await health.json(),{status:'ok'});
  browserServer=await chromium.launchServer({headless:true,executablePath:executable,timeout:15000});browser=await chromium.connect(browserServer.wsEndpoint(),{timeout:15000});
  for(const [name,viewport] of [['desktop',{width:1280,height:800}],['mobile',{width:390,height:844}]]){const page=await browser.newPage({viewport});page.setDefaultTimeout(10000);const errors=[];page.on('pageerror',()=>errors.push('page_error'));await page.goto(origin,{timeout:15000});await expect(page.getByRole('status')).toHaveText('API available');await expect(page.locator('.brand')).toHaveText(brand);await expect(page).toHaveTitle(brand);assert.deepEqual(errors,[]);await page.screenshot({path:proof+'/dev-'+name+'.png',fullPage:true});await page.close();}
 }finally{
  try{try{if(browser)await bounded(browser.close());}finally{if(browserServer){try{await bounded(browserServer.close());}catch(error){cleanup.browser_forced=true;await bounded(browserServer.kill());throw error;}}}cleanup.browser_closed=true;}
  finally{let failure;try{for(const [name,child] of children.reverse()){try{await stop(name,child);}catch(error){failure=error;}}}finally{writeFileSync(proof+'/development-cleanup.json',JSON.stringify(cleanup,null,2)+'\n');}if(failure)throw failure;}
 }
 writeFileSync(proof+'/development-result.json',JSON.stringify({status:'passed',proxy_health:true,brand,title:brand,viewports:['desktop','mobile'],cleanup},null,2)+'\n');
}
try{
 if(process.argv.length!==2)fail('arguments_invalid');
 const tools={node:realpathSync(process.execPath),npm:tool('SCAFFOLD_NPM',false),uv:tool('SCAFFOLD_UV'),python:tool('SCAFFOLD_PYTHON'),chromium:tool('SCAFFOLD_CHROMIUM')};
 const npmCache=safe(process.env.SCAFFOLD_NPM_CACHE,'directory'),pythonCache=safe(process.env.UV_CACHE_DIR,'directory');
 const parent=join(root,'platform/deployment/.local/scaffold-public');mkdirSync(parent,{recursive:true,mode:0o700});proof=mkdtempSync(join(parent,'proof-'));
 record={schema_version:1,scope:'public-application-shell',status:'incomplete',qualification_host:{platform:process.platform,architecture:process.arch},tools:Object.fromEntries(Object.entries(tools).map(([name,path])=>[name,{path,sha256:digest(path)}])),commands:[],sources:{}};persist();
 const {node,npm,uv,python,chromium}=tools;
 const versions={node:process.version,npm:run('npm-version',node,[npm,'--version']),uv:run('uv-version',uv,['--version']),python:run('python-version',python,['-I','-B','-c','import platform;print(platform.python_version())']),chromium:run('browser-version',chromium,['--version'])};
 if(versions.node!=='v26.11.1'||versions.npm!=='12.2.0'||!/^uv 0\.13\.1(?:\s|$)/.test(versions.uv)||versions.python!=='3.15.0'||!/^(?:Chromium|Google Chrome for Testing) \d+\./.test(versions.chromium))fail('configured_tool_version_invalid');record.versions=versions;
 for(const path of [...globSync('platform/builder-cli/templates/**/*',{cwd:root}),...globSync('platform/builder-cli/src/*',{cwd:root}),...globSync('platform/builder-cli/schema/*',{cwd:root}), 'platform/builder-cli/scripts/prove-public-application.mjs','platform/builder-cli/scripts/process-runner.mjs','platform/builder-cli/scripts/application-dependency-proof.mjs'])if(lstatSync(join(root,path)).isFile())record.sources[path]=digest(join(root,path));
 const copy=join(proof,'root'),appRelative='apps/public-shell-proof',webRelative=appRelative+'/web',app=join(copy,appRelative),api=join(app,'api'),web=join(app,'web');mkdirSync(copy,{mode:0o700});
 const source=path=>{const bytes=readFileSync(join(root,path));record.sources[path]=hash(bytes);return bytes;};
 const copySource=path=>{const dest=join(copy,path);mkdirSync(dirname(dest),{recursive:true,mode:0o700});writeFileSync(dest,source(path),{mode:0o600});};
 const pkg=JSON.parse(source('package.json'));copySource('package-lock.json');
 const workspaces=[...new Set(pkg.workspaces.flatMap(pattern=>globSync(pattern+'/package.json',{cwd:root})))].sort();
 for(const path of workspaces)copySource(path);
 for(const owner of ['api-client','builder-cli'])for(const path of globSync(`platform/${owner}/src/*`,{cwd:root}))copySource(path);
 pkg.workspaces.push(webRelative);writeFileSync(join(copy,'package.json'),JSON.stringify(pkg,null,2)+'\n');
 async function freePort(){const server=createServer();await new Promise((yes,no)=>{server.once('error',no);server.listen(0,'127.0.0.1',yes);});const port=server.address().port;await new Promise((yes,no)=>server.close(error=>error?no(error):yes()));return port;}
 const apiPort=await freePort();let webPort=await freePort();while(webPort===apiPort)webPort=await freePort();
 const recipe={schema_version:1,owner_id:'public_shell_proof',owner_kind:'application',display_name:'Public Shell Proof',local:{api_origin:'http://127.0.0.1:'+apiPort,web_port:webPort},sources:['platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md'],contracts:['platform/docs/architecture/contracts/scaffold-environment-and-generation.md'],patterns:['api.owner-http.v1','web.react-shell.v1','errors.safe-envelope.v1','saving.none.v1'],extensions:[],deployment_manifest:appRelative+'/deployment/manifest.json'};
 const config=join(proof,'recipe.json');writeFileSync(config,JSON.stringify(recipe,null,2)+'\n',{mode:0o600});
 const cli=join(root,'platform/builder-cli/src/generate.ts');
 run('generate-check',node,[cli,'--config',config,'--output',app,'--check']);if(existsSync(app))fail('check_mutated_output');
 mkdirSync(join(app,'docs'),{recursive:true,mode:0o700});writeFileSync(join(app,'README.md'),'Existing owner documentation.\n');writeFileSync(join(app,'docs/planning.md'),'Authoritative existing plan.\n');
 const docs=['README.md','docs/planning.md'];const preserved=Object.fromEntries(docs.map(name=>[name,digest(join(app,name))]));
 run('generate',node,[cli,'--config',config,'--output',app]);
 const ownership=JSON.parse(readFileSync(join(app,'.generated-files.json')));record.generated={identity:ownership.identity,files:ownership.files,recipe};
 const other=join(proof,'second/apps/public-shell-proof');run('generate-second',node,[cli,'--config',config,'--output',other]);
 for(const path of [...Object.keys(ownership.files),'.generated-files.json'])if(digest(join(app,path))!==digest(join(other,path)))fail('generation_nondeterministic');record.reproducibility={files:Object.keys(ownership.files).length,manifest_equal:true};
 for(const path of docs)if(digest(join(app,path))!==preserved[path])fail('documentation_changed');
 const seed=join(app,'web/src/App.tsx');const before=readFileSync(seed,'utf8');writeFileSync(seed,before+'\n// Preserved owner extension.\n');
 run('regenerate-check',node,[cli,'--config',config,'--output',app,'--check']);run('regenerate',node,[cli,'--config',config,'--output',app,'--regenerate']);if(!readFileSync(seed,'utf8').endsWith('// Preserved owner extension.\n'))fail('seed_changed');
 record.installation_manifests=recordInstallationManifests(copy,['package.json',...workspaces,webRelative+'/package.json']);record.root_lock={base_sha256:record.sources['package-lock.json']};
 const configs=join(proof,'npm-config');mkdirSync(configs);for(const name of ['user','global'])writeFileSync(join(configs,name),'');
 const npmEnv={...clean,PATH:dirname(node)+':/usr/bin:/bin',NPM_CONFIG_USERCONFIG:join(configs,'user'),NPM_CONFIG_GLOBALCONFIG:join(configs,'global'),NPM_CONFIG_CACHE:npmCache,NPM_CONFIG_REGISTRY:'https://registry.npmjs.org/',NPM_CONFIG_AUDIT:'false',NPM_CONFIG_FUND:'false',NPM_CONFIG_FETCH_RETRIES:'0',NPM_CONFIG_FETCH_TIMEOUT:'30000',PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD:'1'};
 run('npm-lock',node,[npm,'install','--package-lock-only','--ignore-scripts','--offline','--allow-remote=all'],npmEnv,copy,300000);record.root_lock.extended_sha256=digest(join(copy,'package-lock.json'));persist();
 run('npm-ci',node,[npm,'ci','--workspace',webRelative,'--include-workspace-root=false','--offline','--allow-remote=all'],npmEnv,copy,300000);record.dependencies=qualifyWebDependencies(web,copy);
 const uvEnv={...clean,UV_CACHE_DIR:pythonCache},common=['--project',api,'--python',python,'--offline','--no-config','--no-python-downloads','--default-index','https://pypi.org/simple'];
 run('api-lock',uv,['lock',...common],uvEnv,api);run('api-lock-check',uv,['lock','--check',...common],uvEnv,api);record.python_lock={independently_resolved:true,sha256:digest(join(api,'uv.lock'))};
 const environment=join(proof,'python/venv');run('api-sync',uv,['sync','--frozen','--no-build','--no-install-project','--group','test','--link-mode','copy',...common],{...uvEnv,UV_PROJECT_ENVIRONMENT:environment},api);
 const interpreter=join(environment,'bin/python');run('api-tests',interpreter,['-I','-B','-m','pytest','-q','-s','--tb=no','-p','no:cacheprovider','-c',join(api,'pyproject.toml'),'--confcutdir',api,'--basetemp',join(proof,'python/pytest-tmp'),join(api,'tests')],{...clean,PYTEST_DISABLE_PLUGIN_AUTOLOAD:'1'},api);
 const localPath=join(app,'local.json'),localBefore=readFileSync(localPath);
 try{writeFileSync(localPath,JSON.stringify({...recipe.local,api_origin:'https://production.invalid'}));
  run('api-invalid-start',interpreter,['-I','-B',join(api,'start.py')],clean,api,120000,'local_config_invalid');
  run('api-invalid-start-optimized',interpreter,['-I','-O','-B',join(api,'start.py')],clean,api,120000,'local_config_invalid');
  run('web-invalid-config',node,[npm,'run','build','--workspace',webRelative],npmEnv,copy,120000,'local_config_invalid');
 }finally{writeFileSync(localPath,localBefore);}
 const startupProbe=`import json,subprocess,sys,time,urllib.request
p=subprocess.Popen([sys.executable,'-I','-B',sys.argv[1]],cwd=sys.argv[2],env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 deadline=time.monotonic()+15
 while True:
  if p.poll() is not None: raise RuntimeError('documented_start_failed')
  try:
   with urllib.request.urlopen(sys.argv[3]+'/health',timeout=1) as r:
    assert r.status==200 and json.load(r)=={'status':'ok'}
   break
  except OSError:
   if time.monotonic()>deadline: raise RuntimeError('documented_start_timeout')
   time.sleep(.05)
 print('documented_start_health_passed')
finally:
 p.terminate()
 try: p.wait(timeout=5)
 except subprocess.TimeoutExpired:
  p.kill();p.wait(timeout=5);raise RuntimeError('documented_start_forced_termination')
`;
 run('api-documented-start',interpreter,['-I','-B','-c',startupProbe,join(api,'start.py'),api,recipe.local.api_origin],clean,api);
 const boundaryScript=join(web,'scripts/public-config-boundaries.mjs');writeFileSync(boundaryScript,'('+configurationBoundaries.toString()+')().catch(()=>{console.error("configuration_boundary_failed");process.exitCode=1;});');
 run('configuration-boundaries',node,[boundaryScript,root,app,interpreter,config],npmEnv,web);
 const developmentScript=join(web,'scripts/public-development-journey.mjs');writeFileSync(developmentScript,'('+developmentJourney.toString()+')().catch(()=>{console.error("development_journey_failed");process.exitCode=1;});');
 run('web-development-journey',node,[developmentScript,node,npm,interpreter,app,webRelative,chromium,proof,recipe.display_name],npmEnv,web,120000);
 record.development=JSON.parse(readFileSync(join(proof,'development-result.json')));

 run('api-export',interpreter,['-I','-B','-c',"import sys;sys.path.insert(0,sys.argv.pop(1));import export_openapi;raise SystemExit(export_openapi.main())",api],clean,api);
 for(const script of ['api:generate','api:check','test:client','type-check','build'])run('web-'+script.replaceAll(':','-'),node,[npm,'run',script,'--workspace',webRelative],npmEnv,copy);
 run('web-browser',node,[npm,'run','test:browser','--workspace',webRelative],{...npmEnv,SCAFFOLD_CHROMIUM:chromium,SCAFFOLD_API_PYTHON:interpreter,SCAFFOLD_SCREENSHOTS:proof,SCAFFOLD_EXPECTED_TEXT:recipe.display_name},copy);
 record.browser=JSON.parse(readFileSync(join(proof,'browser-result.json')));if(record.browser.status!=='passed'||!record.browser.unavailability_verified||record.browser.health_responses<4||record.browser.browser.sha256!==record.tools.chromium.sha256)fail('browser_proof_invalid');
 verifyInstallationManifests(copy,record.installation_manifests);if(digest(join(copy,'package-lock.json'))!==record.root_lock.extended_sha256||existsSync(join(web,'package-lock.json')))fail('dependency_lock_changed');
 for(const [path,beforeHash] of Object.entries(record.sources))if(digest(join(root,path))!==beforeHash)fail('proof_source_changed');
 record.output_files=Object.fromEntries(globSync('**/*',{cwd:app}).filter(path=>!path.includes('node_modules')&&!path.includes('dist/')&&!path.includes('__pycache__')&&lstatSync(join(app,path)).isFile()).map(path=>[path,digest(join(app,path))]));
 record.status='passed';persist();console.log(JSON.stringify({status:'passed',scope:record.scope,proof}));
}catch(error){if(record){record.status='failed';record.error=['arguments_invalid','configured_tool_invalid','configured_path_invalid','configured_tool_version_invalid','proof_stage_failed','expected_failure_missing','check_mutated_output','generation_nondeterministic','documentation_changed','seed_changed','browser_proof_invalid','dependency_lock_changed','proof_source_changed','dependency_provenance_invalid','installation_manifest_drift'].includes(error.message)?error.message:'public_proof_failed';persist();}console.log(JSON.stringify({error:record?.error??'public_proof_failed',...(proof?{proof}:{})}));process.exitCode=1;}
