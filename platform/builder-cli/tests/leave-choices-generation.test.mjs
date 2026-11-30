import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,mkdtempSync,mkdirSync,existsSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {recoverScaffold} from '../src/scaffold-install.ts';
const root=new URL('../../../',import.meta.url).pathname;
const base=JSON.parse(readFileSync(join(root,'apps/leave.scaffold.json')));base.patterns=base.patterns.filter(p=>!['web.leave-editor-opening.v1','web.leave-organization-switch.v1','web.leave-draft-discard.v1','web.leave-draft-return.v1'].includes(p));base.patterns=base.patterns.filter(p=>!['api.leave-choices.v1','api.leave-drafts.v1','api.leave-draft-input.v1','web.leave-draft-editor.v1'].includes(p));base.contracts=base.contracts.filter(p=>!p.endsWith('/e1-draft-choice-resolution.md')&&!p.endsWith('/e1-controlled-provisioning-and-evidence.md'));
const parent=join(root,'platform/deployment/.local/leave-choices-generation');mkdirSync(parent,{recursive:true});const proof=mkdtempSync(join(parent,'proof-'));
function generate(recipe,name,flags=[]){const config=join(proof,name+'.json');writeFileSync(config,JSON.stringify(recipe));const target=join(proof,name,'apps/leave');return{target,result:spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{encoding:'utf8'})};}
const choices=()=>{const next=structuredClone(base);next.patterns.push('api.leave-choices.v1');return next;};
test('choices is opt-in Leave-only and requires Context without widening prior compositions',()=>{
 const next=choices(),fresh=generate(next,'fresh');assert.equal(fresh.result.status,0,fresh.result.stdout+fresh.result.stderr);
 for(const file of ['api/draft_choices.py','api/leave_operator.py','api/operator_cli.py','api/migrations/versions/0004_draft_choices.py','web/src/DraftChoices.tsx','web/src/draft-input.ts','web/src/choice-selection.ts','web/src/choices-controller.ts','web/scripts/test-choices.mjs'])assert.ok(existsSync(join(fresh.target,file)),file);
 const context=generate(base,'context');assert.equal(context.result.status,0);assert.equal(existsSync(join(context.target,'api/draft_choices.py')),false);
 const invalid=choices();invalid.patterns=invalid.patterns.filter(p=>p!=='api.leave-context.v1');assert.equal(generate(invalid,'invalid').result.status,1);
});
test('exact explicit additive choices adoption preserves all owner seeds and rejects unrelated changes',()=>{
 const first=generate(base,'adopt');assert.equal(first.result.status,0);const file=join(first.target,'api/main.py'),before=readFileSync(file,'utf8')+'\n# owner customization\n';writeFileSync(file,before);
 assert.equal(generate(choices(),'adopt',['--regenerate']).result.status,1);
 const adopted=generate(choices(),'adopt',['--regenerate','--adopt-leave-choices']);assert.equal(adopted.result.status,0,adopted.result.stdout+adopted.result.stderr);assert.equal(readFileSync(file,'utf8'),before);
 assert.equal(generate(choices(),'adopt',['--regenerate']).result.status,0);
 const separate=generate(base,'separate');assert.equal(separate.result.status,0);const bad=choices();bad.display_name='Different';assert.equal(generate(bad,'separate',['--regenerate','--adopt-leave-choices']).result.status,1);
});
test('caught and killed Choices adoption restore prior owner bytes and only remove added files',()=>{
 for(const mode of ['caught','killed']){
  const first=generate(base,'recover-'+mode);assert.equal(first.result.status,0);
  const original=JSON.parse(readFileSync(join(first.target,'.generated-files.json'),'utf8'));
  const customized=join(first.target,'api/main.py');writeFileSync(customized,readFileSync(customized,'utf8')+'\n# retained owner bytes\n');
  const before=Object.fromEntries(Object.keys(original.files).concat('.generated-files.json').map(path=>[path,readFileSync(join(first.target,path),'base64')]));
  const script=`import {readFileSync} from 'node:fs';import {createHash} from 'node:crypto';import {renderLeave} from ${JSON.stringify(new URL('../src/leave-renderer.ts',import.meta.url).href)};import {recipeSchema} from ${JSON.stringify(new URL('../src/recipe.ts',import.meta.url).href)};import {installScaffold} from ${JSON.stringify(new URL('../src/scaffold-install.ts',import.meta.url).href)};const root=${JSON.stringify(root)},target=${JSON.stringify(first.target)},recipe=recipeSchema.parse(${JSON.stringify(choices())}),files=renderLeave(recipe,root),hash=s=>createHash('sha256').update(s).digest('hex'),identity={generator:'builder-v1',template:'leave-entry-v1',recipe:hash(JSON.stringify(recipe)),source:hash(JSON.stringify(files))},before=JSON.parse(readFileSync(target+'/.generated-files.json'));const position=Object.entries(files).filter(([p,f])=>f.classification==='generated'||!before.files[p]).findIndex(([p])=>p==='api/draft_choices.py')+1;try{installScaffold(target,files,identity,{afterWrite(n){if(n===position){${mode==='caught'?"throw Error('injected')":"process.kill(process.pid,'SIGKILL')"};}}},undefined,false,true);}catch(e){if(e.message!=='scaffold_install_failed')throw e;}`;
  const result=spawnSync(process.execPath,['--input-type=module','-e',script],{encoding:'utf8'});
  if(mode==='killed'){assert.equal(result.signal,'SIGKILL');recoverScaffold(first.target);}
  else assert.equal(result.status,0,result.stderr);
  for(const [path,bytes] of Object.entries(before))assert.equal(readFileSync(join(first.target,path),'base64'),bytes,path);
  for(const path of ['api/draft_choices.py','api/leave_operator.py','api/operator_cli.py','api/migrations/versions/0004_draft_choices.py','api/tests/test_draft_choices.py','api/tests/test_leave_operator.py','web/src/DraftChoices.tsx','web/src/draft-input.ts','web/src/choice-selection.ts','web/src/choices-controller.ts','web/scripts/test-choices.mjs'])assert.equal(existsSync(join(first.target,path)),false,path);
  assert.equal(generate(choices(),'recover-'+mode,['--regenerate','--adopt-leave-choices']).result.status,0);
 }
});
