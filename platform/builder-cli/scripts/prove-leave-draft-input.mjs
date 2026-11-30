/** New E1-D2-A proof; retained Context/entry/adoption qualifications are untouched. */
import {spawnSync} from 'node:child_process';
import {runNative} from './leave-context-supervisor.mjs';
import {createHash} from 'node:crypto';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,cpSync,symlinkSync,globSync,lstatSync} from 'node:fs';
import {join,dirname} from 'node:path';
import assert from 'node:assert/strict';
const root=new URL('../../../',import.meta.url).pathname;
const tools=join(root,'platform/deployment/.local/kdg-toolchains');
const python=process.env.SCAFFOLD_PYTHON??join(root,'apps/leave/api/.venv/bin/python');
const uv=process.env.SCAFFOLD_UV??join(tools,'ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/uv/uv');
const npm=join(tools,'ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/npm/bin/npm-cli.js');
const cache=process.env.SCAFFOLD_UV_CACHE??join(root,'platform/deployment/.local/e1-ref-uv-cache');
const parent=join(root,'platform/deployment/.local/e1-d2-a');mkdirSync(parent,{recursive:true,mode:0o700});const out=mkdtempSync(join(parent,'proof-'));
const proof={status:'incomplete',scope:'local synthetic maintained/fresh D2-A only; no full E1/hosted/provider/device acceptance',commands:[]};
function sources(){const paths=['platform/builder-cli/scripts/leave-context-supervisor.mjs','platform/builder-cli/scripts/leave_choices_native_fixture.py','platform/deployment/native_cli.py','platform/deployment/dev.py','platform/deployment/release.py','platform/builder-cli/examples/leave-context.json','platform/builder-cli/package.json','apps/leave.scaffold.json','apps/leave/generation-inputs.json','apps/leave/.generated-files.json','apps/leave/web/package.json','apps/leave/web/vite.config.ts','package-lock.json','apps/pts/tests/integration_fixture.py','platform/builder-cli/examples/owner-fixtures/private_json.py',...['apps/leave/api','apps/leave/web/src','apps/leave/web/scripts','apps/leave/deployment','platform/builder-cli/src','platform/builder-cli/schema','platform/builder-cli/templates/application/leave','platform/builder-cli/templates/application/write-tools','platform/builder-cli/examples/owner-fixtures','services/people','services/access','services/app-directory'].flatMap(folder=>globSync(folder+'/**/*',{cwd:root})),...globSync('platform/builder-cli/scripts/*draft*',{cwd:root}),...globSync('platform/builder-cli/tests/leave*test.mjs',{cwd:root}),...globSync('platform/builder-cli/tests/scaffold*test.mjs',{cwd:root}),...globSync('platform/builder-cli/tests/*fingerprint*',{cwd:root})];return Object.fromEntries([...new Set(paths)].filter(p=>(p==='apps/leave/.generated-files.json'||!p.split('/').some(v=>v.startsWith('.')||['node_modules','__pycache__','dist','runtime-bundle'].includes(v)))&&lstatSync(join(root,p)).isFile()).sort().map(p=>[p,createHash('sha256').update(readFileSync(join(root,p))).digest('hex')]));}
function save(){writeFileSync(join(out,'proof.json'),JSON.stringify(proof,null,2)+'\n',{mode:0o600});}
function run(label,exe,args,cwd=root,environment={}){
 const options={cwd,env:{...process.env,PATH:dirname(process.execPath)+':/usr/bin:/bin',UV_CACHE_DIR:cache,...environment},encoding:'utf8',timeout:600000,maxBuffer:4*1024*1024};
 const native=label==='native'?runNative(exe,args,options):null,r=native?.result??spawnSync(exe,args,options);
 writeFileSync(join(out,label+'.log'),(r.stdout??'')+(r.stderr??''),{mode:0o600});
 const command={label,argv:[exe,...args],cwd,exit_code:r.status,signal:r.signal};
 if(native){
  let cleanup={status:'unconfirmed',reason:'native_result_unavailable'};
  try{const value=JSON.parse(readFileSync(join(out,'native/result.json'),'utf8'));cleanup={status:value.shutdown===null?'unconfirmed':'reported',native_status:value.status,shutdown:value.shutdown};}catch{}
  command.supervision={...native.supervision,cleanup};
  writeFileSync(join(out,'native-supervisor.json'),JSON.stringify(command.supervision,null,2)+'\n',{mode:0o600});
 }
 proof.commands.push(command);save();assert.equal(r.error?.code,undefined,label+' supervisor failed: '+join(out,label+'.log'));assert.equal(r.status,0,label+' failed: '+join(out,label+'.log'));return r.stdout;
}
try{
 assert.equal(process.version,'v26.11.1');assert.equal(run('npm',process.execPath,[npm,'--version']).trim(),'12.2.0');assert.equal(run('python',python,['-c','import platform;print(platform.python_version())']).trim(),'3.15.0');assert.match(run('uv',uv,['--version']),/^uv 0\.13\.1\b/);proof.sources_before=sources();save();
 const fresh=join(out,'fresh/apps/leave');run('generate',process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',join(root,'apps/leave.scaffold.json'),'--output',fresh]);cpSync(join(root,'apps/leave/api/uv.lock'),join(fresh,'api/uv.lock'));symlinkSync(join(root,'apps/leave/web/node_modules'),join(fresh,'web/node_modules'),'dir');
 const previousRecipe=JSON.parse(readFileSync(join(root,'apps/leave.scaffold.json')));previousRecipe.patterns=previousRecipe.patterns.filter(p=>!["api.leave-draft-input.v1", "web.leave-draft-editor.v1", "web.leave-editor-opening.v1", "web.leave-organization-switch.v1", "web.leave-draft-discard.v1"].includes(p));writeFileSync(join(out,'previous-d1.json'),JSON.stringify(previousRecipe));
 const entry=join(out,'previous/apps/leave');run('previous-generate',process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',join(out,'previous-d1.json'),'--output',entry]);
 for(const [name,target] of [['maintained',join(root,'apps/leave')],['fresh',fresh]]){
  run(name+'-api',python,['-m','pytest','tests/test_draft_input.py','tests/test_drafts.py','tests/test_draft_context.py','-q'],join(target,'api'));
  run(name+'-openapi',python,['export_openapi.py'],join(target,'api'));
  run(name+'-types',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(target,'api/openapi.json'),'--output',join(target,'web/src/api/generated')]);
  run(name+'-types-check',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(target,'api/openapi.json'),'--output',join(target,'web/src/api/generated'),'--check']);
  run(name+'-web',process.execPath,['--test','--test-isolation=none','scripts/test-draft-input.mjs','scripts/test-drafts.mjs'],join(target,'web'));
  run(name+'-type-check',process.execPath,[join(root,'node_modules/typescript/bin/tsc'),'--noEmit'],join(target,'web'));
  run(name+'-build',process.execPath,[join(target,'web/node_modules/vite/bin/vite.js'),'build'],join(target,'web'));
 }
 run('native',python,[join(root,'platform/builder-cli/scripts/leave_draft_input_native_fixture.py'),'--output',out,'--first',join(root,'apps/leave'),'--second',fresh,'--previous',entry,'--node',process.execPath,'--uv',uv,'--cache',cache]);
 proof.sources_after=sources();assert.deepEqual(proof.sources_after,proof.sources_before,'proof_sources_changed');proof.status='passed';save();console.log(JSON.stringify({status:'passed',evidence:join(out,'proof.json')}));
}catch(e){proof.status='failed';save();console.error(e.message);process.exitCode=1;}
