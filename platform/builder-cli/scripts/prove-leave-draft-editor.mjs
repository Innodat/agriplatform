/** New E1-D2-B browser proof; retained Context/entry/adoption qualifications are untouched. */
import {spawnSync} from 'node:child_process';
import {runNative} from './leave-context-supervisor.mjs';
import {createHash} from 'node:crypto';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,cpSync,symlinkSync,globSync,lstatSync} from 'node:fs';
import {join,dirname} from 'node:path';
import assert from 'node:assert/strict';
import {parseProofOptions} from './leave-draft-proof-policy.mjs';
const options=parseProofOptions(process.argv.slice(2));
const proofStarted=performance.now(),proofStartedAt=new Date().toISOString();
const root=new URL('../../../',import.meta.url).pathname;
const tools=join(root,'platform/deployment/.local/kdg-toolchains');
const python=process.env.SCAFFOLD_PYTHON??join(root,'apps/leave/api/.venv/bin/python');
const uv=process.env.SCAFFOLD_UV??join(tools,'ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/uv/uv');
const npm=join(tools,'ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/npm/bin/npm-cli.js');
const cache=process.env.SCAFFOLD_UV_CACHE??join(root,'platform/deployment/.local/e1-ref-uv-cache');
const parent=join(root,'platform/deployment/.local/e1-d2-b');mkdirSync(parent,{recursive:true,mode:0o700});const out=mkdtempSync(join(parent,'proof-'));
const proof={status:'incomplete',mode:options.mode,performance_qualified:false,started_at:proofStartedAt,scope:'local synthetic maintained/fresh D2-B only; no full E1/hosted/provider/device acceptance',commands:[]};
function sources(){const paths=['platform/builder-cli/tests/test_leave_draft_short_regression.py','platform/builder-cli/scripts/leave-editor-setup-browser.ts','platform/builder-cli/scripts/leave-editor-browser.ts','platform/builder-cli/scripts/leave-context-supervisor.mjs','platform/builder-cli/scripts/leave_choices_native_fixture.py','platform/deployment/native_cli.py','platform/deployment/dev.py','platform/deployment/release.py','platform/builder-cli/examples/leave-context.json','platform/builder-cli/package.json','apps/leave.scaffold.json','apps/leave/generation-inputs.json','apps/leave/.generated-files.json','apps/leave/web/package.json','apps/leave/web/vite.config.ts','package-lock.json','apps/pts/tests/integration_fixture.py','platform/builder-cli/examples/owner-fixtures/private_json.py',...['apps/leave/api','apps/leave/web/src','apps/leave/web/scripts','platform/ui-business/src','apps/leave/deployment','platform/builder-cli/src','platform/builder-cli/schema','platform/builder-cli/templates/application/leave','platform/builder-cli/templates/application/write-tools','platform/builder-cli/examples/owner-fixtures','services/people','services/access','services/app-directory'].flatMap(folder=>globSync(folder+'/**/*',{cwd:root})),...globSync('platform/builder-cli/scripts/*draft*',{cwd:root}),...globSync('platform/builder-cli/tests/leave*test.mjs',{cwd:root}),...globSync('platform/builder-cli/tests/scaffold*test.mjs',{cwd:root}),...globSync('platform/builder-cli/tests/*fingerprint*',{cwd:root})];return Object.fromEntries([...new Set(paths)].filter(p=>(p==='apps/leave/.generated-files.json'||!p.split('/').some(v=>v.startsWith('.')||['node_modules','__pycache__','dist','runtime-bundle'].includes(v)))&&lstatSync(join(root,p)).isFile()).sort().map(p=>[p,createHash('sha256').update(readFileSync(join(root,p))).digest('hex')]));}
function save(){proof.total_wall_seconds=(performance.now()-proofStarted)/1000;writeFileSync(join(out,'proof.json'),JSON.stringify(proof,null,2)+'\n',{mode:0o600});}
function run(label,exe,args,cwd=root,environment={}){
 const options={cwd,env:{...process.env,PATH:dirname(process.execPath)+':/usr/bin:/bin',UV_CACHE_DIR:cache,...environment},encoding:'utf8',timeout:3600000,maxBuffer:4*1024*1024};
 const native=label==='native'?runNative(exe,args,options,3600000):null,r=native?.result??spawnSync(exe,args,options);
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
 const reuse=options.reusePrepared;
 if(reuse){
  const source=join(parent,reuse);proof.reuse_prepared={source,scope:options.mode==='short'?'retained fixture, current proof-owned sources/assets, unprofiled short regression; no tool/dependency qualification replay':'retained prepared synthetic fixture; no generation/build/tool qualification replay'};proof.sources_before=sources();save();
  run('proof-policy-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-proof-policy.test.mjs')]);
  run('cadence-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-cadence.test.mjs'),join(root,'platform/builder-cli/scripts/leave-draft-runner-clock.test.mjs')]);
 run('acknowledgement-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-ack-observer.test.mjs')]);
 run('read-supersession-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-read-observer.test.mjs')]);
  const shortArgs=[];
  if(options.mode==='short'){
   assert.equal(process.version,'v26.11.1');const fresh=join(out,'fresh/apps/leave');run('generate-current-fresh',process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',join(root,'apps/leave.scaffold.json'),'--output',fresh]);cpSync(join(root,'apps/leave/api/uv.lock'),join(fresh,'api/uv.lock'));symlinkSync(join(root,'apps/leave/web/node_modules'),join(fresh,'web/node_modules'),'dir');
   run('fresh-current-openapi',python,['export_openapi.py'],join(fresh,'api'));
   run('fresh-current-types',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(fresh,'api/openapi.json'),'--output',join(fresh,'web/src/api/generated')]);
   shortArgs.push('--short-regression','--fresh',fresh,...(options.slowBaseline?['--short-slow-baseline']:[]));
  }
  run('native',python,[join(root,'platform/builder-cli/scripts/leave_draft_editor_reuse_fixture.py'),'--source-proof',source,'--output',out,'--node',process.execPath,...shortArgs,...(options.setup?['--setup-characterization']:[])]);
  if(options.mode==='short'){const native=JSON.parse(readFileSync(join(out,'native/result.json'),'utf8')),browser=JSON.parse(readFileSync(join(out,'native/editor-browser-result.json'),'utf8'));assert.equal(native.status,'passed');assert.equal(browser.status,'passed');assert.equal(browser.performance_qualified,false);assert.equal(native.environment.diagnostic_span_instrumentation,false);proof.short_regression={arm:options.slowBaseline?'preserved-pre-TLS-baseline':'current',limitations:'12 Open/Close samples are a coarse screen, not reliable tail/stability qualification',native_result:join(out,'native/result.json'),browser_result:join(out,'native/editor-browser-result.json')};}
  proof.sources_after=sources();assert.deepEqual(proof.sources_after,proof.sources_before,'proof_sources_changed');proof.status=options.mode==='short'?'short-regression-passed-performance-pending':options.setup?'setup-characterization-passed-performance-pending':'workload-probe-passed-performance-pending';save();console.log(JSON.stringify({status:proof.status,evidence:join(out,'proof.json')}));
 }else{
 assert.ok((!process.argv.includes('--probe-reuse-ssl-context')&&!process.argv.includes('--probe-provider-cpus=2')&&!process.argv.includes('--probe-provider-pool=20'))||process.argv.includes('--workload-probe'),'verified-context diagnostic requires --workload-probe');
 assert.equal(process.version,'v26.11.1');assert.equal(run('npm',process.execPath,[npm,'--version']).trim(),'12.2.0');assert.equal(run('python',python,['-c','import platform;print(platform.python_version())']).trim(),'3.15.0');assert.match(run('uv',uv,['--version']),/^uv 0\.13\.1\b/);proof.sources_before=sources();save();
 run('proof-policy-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-proof-policy.test.mjs')]);
 run('cadence-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-cadence.test.mjs'),join(root,'platform/builder-cli/scripts/leave-draft-runner-clock.test.mjs')]);
 run('acknowledgement-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-ack-observer.test.mjs')]);
 run('read-supersession-characterization',process.execPath,['--test','--test-isolation=none',join(root,'platform/builder-cli/scripts/leave-draft-read-observer.test.mjs')]);
 const fresh=join(out,'fresh/apps/leave');run('generate',process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',join(root,'apps/leave.scaffold.json'),'--output',fresh]);cpSync(join(root,'apps/leave/api/uv.lock'),join(fresh,'api/uv.lock'));symlinkSync(join(root,'apps/leave/web/node_modules'),join(fresh,'web/node_modules'),'dir');
 for(const [name,target] of [['maintained',join(root,'apps/leave')],['fresh',fresh]]){
  if(name==='fresh')run(name+'-openapi',python,['export_openapi.py'],join(target,'api'));
  if(name==='fresh')run(name+'-types',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(target,'api/openapi.json'),'--output',join(target,'web/src/api/generated')]);
  run(name+'-types-check',process.execPath,[join(root,'platform/api-client/src/cli.mjs'),'--schema',join(target,'api/openapi.json'),'--output',join(target,'web/src/api/generated'),'--check']);
  run(name+'-web',process.execPath,['--test','--test-isolation=none','scripts/test-draft-editor.mjs','scripts/test-draft-input.mjs','scripts/test-drafts.mjs','scripts/test-choices.mjs'],join(target,'web'));
  run(name+'-type-check',process.execPath,[join(root,'node_modules/typescript/bin/tsc'),'--noEmit'],join(target,'web'));
  run(name+'-build',process.execPath,[join(target,'web/node_modules/vite/bin/vite.js'),'build'],join(target,'web'));
 }
 run('native',python,[join(root,'platform/builder-cli/scripts/leave_draft_editor_native_fixture.py'),'--output',out,'--first',join(root,'apps/leave'),'--second',fresh,'--node',process.execPath,'--uv',uv,'--cache',cache,...(process.argv.includes('--probe-provider-pool=20')?['--probe-provider-pool','20']:[]),...(process.argv.includes('--probe-provider-cpus=2')?['--probe-provider-cpus','2']:[]),...(process.argv.includes('--probe-reuse-ssl-context')?['--probe-reuse-ssl-context']:[]),...(process.argv.includes('--scale-seed-smoke')?['--scale-seed-smoke']:process.argv.includes('--workload-probe')?['--workload-probe']:process.argv.includes('--correctness-only')?[]:['--performance'])]);
 proof.sources_after=sources();assert.deepEqual(proof.sources_after,proof.sources_before,'proof_sources_changed');proof.status=process.argv.includes('--scale-seed-smoke')?'scale-seed-smoke-passed-performance-pending':process.argv.includes('--workload-probe')?'workload-probe-passed-performance-pending':process.argv.includes('--correctness-only')?'correctness-passed-performance-pending':'passed';proof.performance_qualified=options.mode==='full';save();console.log(JSON.stringify({status:proof.status,evidence:join(out,'proof.json')}));
}
}catch(e){proof.status='failed';if(proof.sources_before){proof.sources_after=sources();proof.source_custody_matches=JSON.stringify(proof.sources_before)===JSON.stringify(proof.sources_after);}save();console.error(e.message);process.exitCode=1;}
