/** Source-bound maintained/fresh Leave local proof. Real Entra/device/hosted remain open. */
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,cpSync,symlinkSync,globSync,lstatSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const toolchain=join(root,'platform/deployment/.local/kdg-toolchains');
const python=process.env.SCAFFOLD_PYTHON??join(root,'platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python');
const uv=process.env.SCAFFOLD_UV??join(toolchain,'ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/uv/uv');
const npm=process.env.SCAFFOLD_NPM??join(toolchain,'ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/npm/bin/npm-cli.js');
const parent=join(root,'platform/deployment/.local/e1-a1');mkdirSync(parent,{recursive:true,mode:0o700});const out=mkdtempSync(join(parent,'proof-'));const proof={status:'incomplete',scope:'maintained/fresh synthetic Leave entry; no Entra/device/hosted claim',commands:[]};
const digest=path=>createHash('sha256').update(readFileSync(path)).digest('hex');
function sources(){const folders=['platform/builder-cli/src','platform/builder-cli/schema','platform/builder-cli/templates','platform/api-client/src','platform/ui-business/src','platform/app-directory-client/src','services/access','services/app-directory','apps/leave/api','apps/leave/web/src','apps/leave/web/scripts','apps/leave/deployment'];const files=folders.flatMap(folder=>globSync(folder+'/**/*',{cwd:root})).filter(path=>!path.split('/').some(part=>part.startsWith('.')||['node_modules','__pycache__','dist','build','runtime-bundle'].includes(part)));files.push('package.json','package-lock.json','apps/leave.scaffold.json','apps/leave/web/package.json','apps/leave/web/vite.config.ts','apps/leave/.generated-files.json','apps/pts/tests/integration_fixture.py',...globSync('platform/builder-cli/scripts/*leave*',{cwd:root}),...globSync('platform/builder-cli/tests/*.{mjs,py}',{cwd:root}));return Object.fromEntries([...new Set(files)].filter(path=>lstatSync(join(root,path)).isFile()).sort().map(path=>[path,digest(join(root,path))]));}
proof.sources_before=sources();proof.tools=Object.fromEntries([process.execPath,python,uv,npm].map(path=>[path,digest(path)]));

function run(label,command,args,cwd=root,env={}){const result=spawnSync(command,args,{cwd,env:{...process.env,PATH:dirname(process.execPath)+':/usr/bin:/bin',UV_CACHE_DIR:join(root,'platform/deployment/.local/e1-ref-uv-cache'),...env},encoding:'utf8',timeout:300000,maxBuffer:4*1024*1024});writeFileSync(join(out,label+'.log'),(result.stdout??'')+(result.stderr??''),{mode:0o600});proof.commands.push({label,argv:[command,...args],cwd,exit_code:result.status,signal:result.signal});writeFileSync(join(out,'proof.json'),JSON.stringify(proof,null,2)+'\n',{mode:0o600});assert.equal(result.status,0,label+' failed; see private log '+out+'/'+label+'.log');return result.stdout;}
try{
 assert.equal(process.version,'v26.11.1');assert.equal(run('python',python,['-c','import platform;print(platform.python_version())']).trim(),'3.15.0');assert.match(run('uv',uv,['--version']),/^uv 0\.13\.1\b/);
 const fresh=join(out,'fresh/apps/leave');run('fresh-generation',process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',join(root,'apps/leave.scaffold.json'),'--output',fresh]);
 cpSync(join(root,'apps/leave/api/uv.lock'),join(fresh,'api/uv.lock'));symlinkSync(join(root,'apps/leave/web/node_modules'),join(fresh,'web/node_modules'),'dir');
 for(const [name,target] of [['maintained',join(root,'apps/leave')],['fresh',fresh]]){
  run(name+'-sync',uv,['sync','--frozen','--group','test','--python',python,'--offline'],join(target,'api'));
  run(name+'-pytest',uv,['run','--frozen','pytest'],join(target,'api'));
  run(name+'-openapi',uv,['run','--frozen','python','export_openapi.py'],join(target,'api'));
  run(name+'-api-types',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(target,'api/openapi.json'),'--output',join(target,'web/src/api/generated')]);
  run(name+'-api-check',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(target,'api/openapi.json'),'--output',join(target,'web/src/api/generated'),'--check']);
  run(name+'-type-check',process.execPath,[join(root,'node_modules/typescript/bin/tsc'),'--noEmit'],join(target,'web'));
  run(name+'-build',process.execPath,[join(target,'web/node_modules/vite/bin/vite.js'),'build'],join(target,'web'));
  run(name+'-entry',process.execPath,['--test','--test-isolation=none',join(target,'web/scripts/test-entry.mjs')]);
  run(name+'-auth',process.execPath,['--test','--test-isolation=none',join(target,'web/scripts/test-auth-lifecycle.mjs')]);
 }
 run('native',python,[join(root,'platform/builder-cli/scripts/leave_entry_native_fixture.py'),'--output',out,'--first',join(root,'apps/leave'),'--second',fresh,...(process.env.SCAFFOLD_LEAVE_HOSTED_PACKAGE_PROOF?['--hosted-package-proof',process.env.SCAFFOLD_LEAVE_HOSTED_PACKAGE_PROOF]:[])]);
 proof.sources_after=sources();assert.deepEqual(proof.sources_after,proof.sources_before,'qualification_sources_changed');proof.status='passed';writeFileSync(join(out,'proof.json'),JSON.stringify(proof,null,2)+'\n',{mode:0o600});console.log(JSON.stringify({status:'passed',evidence:join(out,'proof.json')}));
}catch(error){console.error(error.message);process.exitCode=1;}
