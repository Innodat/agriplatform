/** Sequential source-bound backend proof. Retains all targets and failed attempts. */
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {globSync,mkdtempSync,mkdirSync,readFileSync,writeFileSync,lstatSync} from 'node:fs';
import {join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/e1-write');mkdirSync(parent,{recursive:true});
const out=mkdtempSync(join(parent,'proof-'));
const builder=join(root,'platform/builder-cli');
function sources(){
 const names=['src','schema','templates'].flatMap(directory=>globSync(directory+'/**/*',{cwd:builder}).filter(name=>!name.split('/').includes('__pycache__')&&lstatSync(join(builder,name)).isFile()));
 names.push('examples/owned-write-reference.json','scripts/prove-owned-write.mjs','scripts/owned_write_native_fixture.py','scripts/prove_owned_write_packaging.py','package.json');
 return Object.fromEntries(names.sort().map(name=>[name,createHash('sha256').update(readFileSync(join(builder,name))).digest('hex')]));
}
const sourceBefore=sources();writeFileSync(join(out,'source-before.json'),JSON.stringify(sourceBefore,null,2)+'\n');
const recipe=JSON.parse(readFileSync(join(root,'platform/builder-cli/examples/owned-write-reference.json')));
const extension=join(out,'owner-extension');mkdirSync(extension);writeFileSync(join(extension,'behavior.py'),'VALUE=42\n');
recipe.extensions=[{source:relative(root,extension),destination:'api/custom'}];
let step=0;
function run(executable,args,options={}){
 const started=Date.now(),result=spawnSync(executable,args,{cwd:root,encoding:'utf8',timeout:240000,...options});
 const number=String(++step).padStart(2,'0');
 writeFileSync(join(out,number+'-check.json'),JSON.stringify({executable,args,cwd:options.cwd??root,status:result.status,signal:result.signal,duration_ms:Date.now()-started,stdout:result.stdout,stderr:result.stderr},null,2)+'\n');
 if(result.status!==0)throw new Error('owned_write_proof_failed:'+JSON.stringify({output:out,step:number,status:result.status,signal:result.signal,stdout:result.stdout?.slice(-4000),stderr:result.stderr?.slice(-4000)}));return result.stdout;
}
const targets=[];
for(const name of ['first','second']){
 const target=join(out,name,'apps/reference');targets.push(target);const config=join(out,name+'-recipe.json');writeFileSync(config,JSON.stringify(recipe,null,2)+'\n');
 run(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target]);
 writeFileSync(join(target,'api/main.py'),readFileSync(join(target,'api/main.py'),'utf8')+'\n# preserved owner route seed extension\n');
 writeFileSync(join(target,'api/custom/behavior.py'),'VALUE=43\n');
 run(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,'--regenerate']);
 assert.match(readFileSync(join(target,'api/main.py'),'utf8'),/preserved owner route seed extension/);
 assert.equal(readFileSync(join(target,'api/custom/behavior.py'),'utf8'),'VALUE=43\n');
}
const python=process.env.OWNED_WRITE_PYTHON;if(!python)throw new Error('OWNED_WRITE_PYTHON_required');
const uv=process.env.SCAFFOLD_UV;if(!uv)throw new Error('SCAFFOLD_UV_required');
const cache=process.env.UV_CACHE_DIR;if(!cache)throw new Error('UV_CACHE_DIR_required');
assert.equal(process.version,'v26.11.1');
assert.equal(run(python,['-I','-c','import platform;print(platform.python_version())']).trim(),'3.15.0');
assert.match(run(uv,['--version']),/^uv 0\.13\.1(?:\s|$)/);
const tools=[process.execPath,python,uv];
const toolHashes=()=>Object.fromEntries(tools.map(path=>[path,createHash('sha256').update(readFileSync(path)).digest('hex')]));
const toolBefore=toolHashes();writeFileSync(join(out,'tools-before.json'),JSON.stringify(toolBefore,null,2)+'\n');
for(const target of targets){
 const cwd=join(target,'api'),env={PATH:'/usr/bin:/bin',LC_ALL:'C.UTF-8',UV_CACHE_DIR:cache,UV_PYTHON_DOWNLOADS:'never'};
 run(uv,['lock','--offline','--python',python],{cwd,env});
 run(uv,['sync','--offline','--frozen','--group','test','--python',python],{cwd,env});
 run(join(cwd,'.venv/bin/python'),['-m','pytest','tests','-q'],{cwd,env:{PATH:'/usr/bin:/bin',LC_ALL:'C.UTF-8',PYTHONPATH:cwd}});
}

const native=run(python,[join(root,'platform/builder-cli/scripts/owned_write_native_fixture.py'),'--first',targets[0],'--second',targets[1],'--output',out]);
assert.deepEqual(sources(),sourceBefore,'owned_write_proof_source_drift');
assert.deepEqual(toolHashes(),toolBefore,'owned_write_proof_tool_drift');
writeFileSync(join(out,'source-after.json'),JSON.stringify(sources(),null,2)+'\n');
console.log(JSON.stringify({status:'passed',output:out,native:JSON.parse(native.trim())}));
