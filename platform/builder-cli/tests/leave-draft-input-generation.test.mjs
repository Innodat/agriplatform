import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,mkdtempSync,mkdirSync,existsSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {recoverScaffold} from '../src/scaffold-install.ts';
const root=new URL('../../../',import.meta.url).pathname;
const base=JSON.parse(readFileSync(join(root,'apps/leave.scaffold.json')));base.patterns=base.patterns.filter(p=>!['web.leave-editor-opening.v1','web.leave-organization-switch.v1','web.leave-draft-discard.v1','web.leave-draft-return.v1'].includes(p));base.patterns=base.patterns.filter(p=>!['api.leave-draft-input.v1','web.leave-draft-editor.v1'].includes(p));
const parent=join(root,'platform/deployment/.local/leave-draft-input-generation');mkdirSync(parent,{recursive:true});const proof=mkdtempSync(join(parent,'proof-'));
function generate(recipe,name,flags=[]){const config=join(proof,name+'.json');writeFileSync(config,JSON.stringify(recipe));const target=join(proof,name,'apps/leave');return{target,result:spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{encoding:'utf8'})};}
const drafts=()=>{const next=structuredClone(base);next.patterns.push('api.leave-draft-input.v1');return next;};
test('draft input is opt-in Leave-only and requires D1 without widening prior compositions',()=>{
 const next=drafts(),fresh=generate(next,'fresh');assert.equal(fresh.result.status,0,fresh.result.stdout+fresh.result.stderr);
 for(const file of ['api/migrations/versions/0006_draft_input_version.py','api/tests/test_draft_input.py','web/scripts/test-draft-input.mjs'])assert.ok(existsSync(join(fresh.target,file)),file);
 const context=generate(base,'context');assert.equal(context.result.status,0);assert.equal(existsSync(join(context.target,'api/tests/test_draft_input.py')),false);assert.equal(readFileSync(join(context.target,'api/main.py'),'utf8').includes("@app.put('/v1/organizations/{org_id}/drafts/{draft_id}/input'"),false);
 const invalid=drafts();invalid.patterns=invalid.patterns.filter(p=>p!=='api.leave-drafts.v1');assert.equal(generate(invalid,'invalid').result.status,1);
});
test('exact explicit additive input adoption preserves all owner seeds and rejects unrelated changes',()=>{
 const first=generate(base,'adopt');assert.equal(first.result.status,0);const file=join(first.target,'api/main.py'),before=readFileSync(file,'utf8')+'\n# owner customization\n';writeFileSync(file,before);
 assert.equal(generate(drafts(),'adopt',['--regenerate']).result.status,1);
 const adopted=generate(drafts(),'adopt',['--regenerate','--adopt-leave-draft-input']);assert.equal(adopted.result.status,0,adopted.result.stdout+adopted.result.stderr);assert.equal(readFileSync(file,'utf8'),before);
 assert.equal(generate(drafts(),'adopt',['--regenerate']).result.status,0);
 const separate=generate(base,'separate');assert.equal(separate.result.status,0);const bad=drafts();bad.display_name='Different';assert.equal(generate(bad,'separate',['--regenerate','--adopt-leave-draft-input']).result.status,1);
});
test('caught and killed Input adoption restore prior owner bytes and only remove added files',()=>{
 for(const mode of ['caught','killed']){
  const first=generate(base,'recover-'+mode);assert.equal(first.result.status,0);
  const original=JSON.parse(readFileSync(join(first.target,'.generated-files.json'),'utf8'));
  const customized=join(first.target,'api/main.py');writeFileSync(customized,readFileSync(customized,'utf8')+'\n# retained owner bytes\n');
  const before=Object.fromEntries(Object.keys(original.files).concat('.generated-files.json').map(path=>[path,readFileSync(join(first.target,path),'base64')]));
  const script=`import {readFileSync} from 'node:fs';import {createHash} from 'node:crypto';import {renderLeave} from ${JSON.stringify(new URL('../src/leave-renderer.ts',import.meta.url).href)};import {recipeSchema} from ${JSON.stringify(new URL('../src/recipe.ts',import.meta.url).href)};import {installScaffold} from ${JSON.stringify(new URL('../src/scaffold-install.ts',import.meta.url).href)};const root=${JSON.stringify(root)},target=${JSON.stringify(first.target)},recipe=recipeSchema.parse(${JSON.stringify(drafts())}),files=renderLeave(recipe,root),hash=s=>createHash('sha256').update(s).digest('hex'),identity={generator:'builder-v1',template:'leave-entry-v1',recipe:hash(JSON.stringify(recipe)),source:hash(JSON.stringify(files))},before=JSON.parse(readFileSync(target+'/.generated-files.json'));const position=Object.entries(files).filter(([p,f])=>f.classification==='generated'||!before.files[p]).findIndex(([p])=>p==='api/tests/test_draft_input.py')+1;try{installScaffold(target,files,identity,{afterWrite(n){if(n===position){${mode==='caught'?"throw Error('injected')":"process.kill(process.pid,'SIGKILL')"};}}},undefined,false,false,false,true);}catch(e){if(e.message!=='scaffold_install_failed')throw e;}`;
  const result=spawnSync(process.execPath,['--input-type=module','-e',script],{encoding:'utf8'});
  if(mode==='killed'){assert.equal(result.signal,'SIGKILL');recoverScaffold(first.target);}
  else assert.equal(result.status,0,result.stderr);
  for(const [path,bytes] of Object.entries(before))assert.equal(readFileSync(join(first.target,path),'base64'),bytes,path);
  for(const path of ['api/migrations/versions/0006_draft_input_version.py','api/tests/test_draft_input.py','web/scripts/test-draft-input.mjs'])assert.equal(existsSync(join(first.target,path)),false,path);
  assert.equal(generate(drafts(),'recover-'+mode,['--regenerate','--adopt-leave-draft-input']).result.status,0);
 }
});
