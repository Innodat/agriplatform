/** Source-bound local Reference proof. Candidate bootstrap is private to this harness. */
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {cpSync,globSync,lstatSync,mkdirSync,mkdtempSync,readFileSync,writeFileSync,existsSync,symlinkSync,readlinkSync,unlinkSync} from 'node:fs';
import {dirname,join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {renderReference} from '../src/reference-renderer.ts';
import {recipeSchema} from '../src/recipe.ts';
import {installScaffold} from '../src/scaffold-install.ts';
import {qualifyWebDependencies} from './application-dependency-proof.mjs';
const root=fileURLToPath(new URL('../../../',import.meta.url)),node=process.execPath;
const python=process.env.SCAFFOLD_PYTHON,uv=process.env.SCAFFOLD_UV,npm=process.env.SCAFFOLD_NPM,cache=process.env.UV_CACHE_DIR;
assert.ok(python&&uv&&npm&&cache,'explicit_selected_tools_required');
const parent=join(root,'platform/deployment/.local/e1-ref');mkdirSync(parent,{recursive:true,mode:0o700});const proof=mkdtempSync(join(parent,'proof-')),copy=join(proof,'root');mkdirSync(copy,{mode:0o700});
const hash=value=>createHash('sha256').update(value).digest('hex');
const record={status:'incomplete',scope:'maintained-and-fresh-Reference-local',commands:[],targets:[],sources:{},tools:{}};
const save=()=>writeFileSync(join(proof,'proof.json'),JSON.stringify(record,null,2)+'\n',{mode:0o600});
function sources(){const paths=['package.json','package-lock.json','apps/reference.scaffold.json',...globSync('platform/builder-cli/{src,schema,templates}/**/*',{cwd:root}),...globSync('platform/builder-cli/scripts/*reference*',{cwd:root}),...globSync('apps/reference/{api,web,deployment}/**/*',{cwd:root}).filter(p=>!p.includes('/.venv/')&&!p.includes('/node_modules/')&&!p.includes('/dist/')&&!p.includes('/__pycache__/')&&!p.includes('/.pytest_cache/'))];return Object.fromEntries([...new Set(paths)].filter(p=>lstatSync(join(root,p)).isFile()).sort().map(p=>[p,hash(readFileSync(join(root,p)))]));}
function run(label,command,args,cwd=root,extra={}){const started=Date.now(),result=spawnSync(command,args,{cwd,encoding:'utf8',timeout:300000,maxBuffer:4*1024*1024,env:{...process.env,PATH:dirname(node)+':/usr/bin:/bin',NPM_CONFIG_LOGS_DIR:join(proof,'npm-logs'),NPM_CONFIG_CACHE:process.env.SCAFFOLD_NPM_CACHE??'/home/ck/.npm',NPM_CONFIG_AUDIT:'false',NPM_CONFIG_FUND:'false',PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD:'1',...extra}});writeFileSync(join(proof,label+'.log'),(result.stdout??'')+(result.stderr??''),{mode:0o600});record.commands.push({label,command:[command,...args],cwd,status:result.status,signal:result.signal,duration_ms:Date.now()-started});save();assert.equal(result.status,0,label+': '+(result.stdout??'').slice(-1000)+(result.stderr??'').slice(-1000));return result.stdout;}
function source(path){const dest=join(copy,path);mkdirSync(dirname(dest),{recursive:true});cpSync(join(root,path),dest,{recursive:true});}
try{
 assert.equal(process.version,'v26.11.1');assert.equal(run('python-version',python,['-I','-c','import platform;print(platform.python_version())']).trim(),'3.15.0');assert.match(run('uv-version',uv,['--version']),/^uv 0\.13\.1\b/);
 for(const path of [node,python,uv,npm])record.tools[path]=hash(readFileSync(path));
 const pkg=JSON.parse(readFileSync(join(root,'package.json')));source('package-lock.json');for(const path of new Set(pkg.workspaces.flatMap(pattern=>globSync(pattern+'/package.json',{cwd:root}))))if(path!=='apps/reference/web/package.json')source(path);
 for(const owner of ['api-client','builder-cli','ui-business','app-directory-client']){source('platform/'+owner+'/src');if(existsSync(join(root,'platform/'+owner+'/tsconfig.json')))source('platform/'+owner+'/tsconfig.json');}
 const fresh=join(copy,'apps/reference'),recipe=recipeSchema.parse(JSON.parse(readFileSync(join(root,'apps/reference.scaffold.json')))),files=renderReference(recipe,root);
 const identity={generator:'builder-v1',template:'reference-v1',recipe:hash(JSON.stringify(recipe)),source:hash(JSON.stringify(files))};
 const qualified=JSON.parse(readFileSync(join(root,'platform/builder-cli/schema/patterns-v1.json'))).patterns.some(entry=>entry.id==='web.reference-records.v1'&&entry.status==='qualified');
 const publicCli=join(root,'platform/builder-cli/src/generate.ts'),publicArgs=['--config',join(root,'apps/reference.scaffold.json'),'--output',fresh];
 if(qualified){run('public-generate-check',node,[publicCli,...publicArgs,'--check']);run('public-generate',node,[publicCli,...publicArgs]);}else installScaffold(fresh,files,identity,undefined,{repositoryRoot:root,declarations:recipe.extensions});
 const seed=join(fresh,'web/src/App.tsx');writeFileSync(seed,readFileSync(seed,'utf8')+'\n// Retained generated consumer owner presentation.\n');
 const extension=join(fresh,'api/custom');mkdirSync(extension);writeFileSync(join(extension,'example.py'),'VALUE=43\n');
 if(qualified)run('public-regenerate',node,[publicCli,...publicArgs,'--regenerate']);else installScaffold(fresh,files,identity,undefined,{repositoryRoot:root,declarations:recipe.extensions});assert.match(readFileSync(seed,'utf8'),/Retained generated consumer/);assert.equal(readFileSync(join(extension,'example.py'),'utf8'),'VALUE=43\n');
 const managed=join(fresh,'api/transaction_context.py'),original=readFileSync(managed);writeFileSync(managed,'modified');assert.throws(()=>installScaffold(fresh,files,identity),/scaffold_conflict/);writeFileSync(managed,original);record.regeneration={seed:true,extension:true,modified_managed_refused:true};
 writeFileSync(join(copy,'package.json'),JSON.stringify(pkg,null,2)+'\n');
 run('npm-lock',node,[npm,'install','--package-lock-only','--ignore-scripts','--offline','--allow-remote=all'],copy);
 run('npm-ci',node,[npm,'ci','--workspace','apps/reference/web','--include-workspace-root=false','--offline','--allow-remote=all'],copy);
 const maintained=join(root,'apps/reference'),targets=[maintained,fresh];
 const ownerModules=join(maintained,'web/node_modules');if(existsSync(ownerModules)){assert.ok(lstatSync(ownerModules).isSymbolicLink()&&readlinkSync(ownerModules).startsWith(parent+'/proof-'),'owner_installation_refused');unlinkSync(ownerModules);}symlinkSync(join(copy,'node_modules'),ownerModules,'dir');
 const dependencies=qualifyWebDependencies(join(fresh,'web'),copy);record.dependencies=dependencies;
 for(const [index,target] of targets.entries()){
  const api=join(target,'api'),web=join(target,'web'),label=index===0?'maintained':'fresh';
  run(label+'-lock',uv,['lock','--offline','--default-index','https://pypi.org/simple','--python',python],api);
  run(label+'-sync',uv,['sync','--offline','--frozen','--group','test','--link-mode','copy','--default-index','https://pypi.org/simple','--python',python],api);
  const interpreter=join(api,'.venv/bin/python');run(label+'-api-tests',interpreter,['-m','pytest','tests','-q'],api,{PYTHONPATH:api});
  run(label+'-openapi',interpreter,['export_openapi.py'],api);
  const codegen=join(copy,'platform/api-client/src/cli.mjs');run(label+'-client',node,[codegen,'--schema',join(api,'openapi.json'),'--output',join(web,'src/api/generated')]);run(label+'-client-check',node,[codegen,'--schema',join(api,'openapi.json'),'--output',join(web,'src/api/generated'),'--check']);
  for(const name of ['test-reference.mjs','test-auth-lifecycle.mjs'])run(label+'-'+name,node,[join(web,'scripts',name)],web);
  run(label+'-types',node,[dependencies.commands.tsc.path,'--noEmit'],web);run(label+'-build',node,[dependencies.commands.vite.path,'build'],web);
  record.targets.push({owner:label,path:relative(root,target),lock_sha256:hash(readFileSync(join(api,'uv.lock')))});save();
 }
 record.sources=sources();save();
 const browser=join(copy,'node_modules/@playwright/test');
 run('native',python,[join(root,'platform/builder-cli/scripts/reference_native_fixture.py'),'--first',maintained,'--second',fresh,'--output',proof],root,{REFERENCE_NODE:node,REFERENCE_NPM:npm,REFERENCE_VITE:dependencies.commands.vite.path,REFERENCE_PLAYWRIGHT:browser});
 assert.deepEqual(sources(),record.sources,'reference_source_drift');for(const [path,digest] of Object.entries(record.tools))assert.equal(hash(readFileSync(path)),digest,'tool_drift');record.status='passed';save();console.log(JSON.stringify({status:'passed',proof}));
}catch(error){record.status='failed';record.failed_check=error.code==='ERR_ASSERTION'?String(error.message).slice(0,1500):/^(scaffold_[a-z_]+|recipe_invalid|dependency_provenance_invalid)$/.test(error.message)?error.message:'reference_proof_failed';save();console.log(JSON.stringify({status:'failed',proof,check:record.failed_check}));process.exitCode=1;}
