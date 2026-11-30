import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {renderLeave} from '../src/leave-renderer.ts';
import {recipeSchema} from '../src/recipe.ts';
import {installScaffold,recoverScaffold} from '../src/scaffold-install.ts';
const root=new URL('../../../',import.meta.url).pathname;
const base=JSON.parse(readFileSync(join(root,'platform/builder-cli/examples/leave-entry.json')));
const parent=join(root,'platform/deployment/.local/leave-context-generation');mkdirSync(parent,{recursive:true});const proof=mkdtempSync(join(parent,'proof-'));
function generate(recipe,name,flags=[]){const config=join(proof,name+'.json');writeFileSync(config,JSON.stringify(recipe));const target=join(proof,name,'apps',recipe.owner_id);const result=spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{encoding:'utf8'});return{target,result};}
test('context is opt-in Leave-only composition requiring entry',()=>{
 const recipe=structuredClone(base);recipe.patterns.push('api.leave-context.v1');const {target,result}=generate(recipe,'context');assert.equal(result.status,0,result.stdout+result.stderr);
 for(const path of ['api/draft_context.py','api/people_client.py','api/work_timezone.py','api/migrations/versions/0003_draft_context.py','web/src/DraftContext.tsx','web/src/context-controller.ts','web/scripts/test-context.mjs'])assert.ok(existsSync(join(target,path)),path);
 const manifest=JSON.parse(readFileSync(join(target,'deployment/manifest.json')));assert.ok(manifest.required_env.includes('LEAVE_PEOPLE_ORIGIN'));assert.ok(manifest.public.paths.includes('/api/v1/organizations/*/me/draft-context'));
 const entry=generate(base,'entry');assert.equal(entry.result.status,0);assert.equal(existsSync(join(entry.target,'api/draft_context.py')),false);assert.equal(existsSync(join(entry.target,'web/src/DraftContext.tsx')),false);
 const bad=structuredClone(recipe);bad.patterns=bad.patterns.filter(p=>p!=='web.leave-entry.v1');const refused=generate(bad,'bad');assert.equal(refused.result.status,1);assert.equal(existsSync(refused.target),false);
});
test('owner context adoption keeps customizations and detects managed tampering',()=>{
 const recipe=structuredClone(base);recipe.patterns.push('api.leave-context.v1');const first=generate(recipe,'preserve');assert.equal(first.result.status,0,first.result.stdout+first.result.stderr);
 const owner=join(first.target,'api/draft_context.py');writeFileSync(owner,readFileSync(owner,'utf8')+'\n# owner customization\n');assert.equal(generate(recipe,'preserve',['--regenerate']).result.status,0);assert.match(readFileSync(owner,'utf8'),/owner customization/);
 writeFileSync(join(first.target,'api/migrate.py'),'tamper');assert.equal(generate(recipe,'preserve',['--regenerate']).result.status,1);
});
test('explicit entry to context adoption preserves owner seeds and refuses other recipe changes',()=>{
 const first=generate(base,'adopt');assert.equal(first.result.status,0);
 const app=join(first.target,'web/src/App.tsx'),original=readFileSync(app,'utf8')+'\n// adopted owner\n';writeFileSync(app,original);
 const next=structuredClone(base);next.patterns.push('api.leave-context.v1');
 assert.equal(generate(next,'adopt',['--regenerate']).result.status,1);
 const result=generate(next,'adopt',['--regenerate','--adopt-leave-context']);assert.equal(result.result.status,0,result.result.stdout+result.result.stderr);
 assert.equal(readFileSync(app,'utf8'),original);assert.ok(existsSync(join(first.target,'api/draft_context.py')));
 const bad=generate(base,'adopt-bad');assert.equal(bad.result.status,0);const widened=structuredClone(next);widened.display_name='Different';assert.equal(generate(widened,'adopt-bad',['--regenerate','--adopt-leave-context']).result.status,1);
});
test('caught and killed context adoption restore the exact entry owner and remove only new files',()=>{
 for(const mode of ['caught','killed']){
  const first=generate(base,'recovery-'+mode);assert.equal(first.result.status,0);
  const manifest=readFileSync(join(first.target,'.generated-files.json'),'utf8'),before=JSON.parse(manifest);
  const next=structuredClone(base);next.patterns.push('api.leave-context.v1');const parsed=recipeSchema.parse(next),files=renderLeave(parsed,root),hash=s=>createHash('sha256').update(s).digest('hex');
  const identity={generator:'builder-v1',template:'leave-entry-v1',recipe:hash(JSON.stringify(parsed)),source:hash(JSON.stringify(files))};
  const position=Object.entries(files).filter(([p,f])=>f.classification==='generated'||!before.files[p]).findIndex(([p])=>p==='api/draft_context.py')+1;assert.ok(position>0);
  if(mode==='caught')assert.throws(()=>installScaffold(first.target,files,identity,{afterWrite(n){if(n===position)throw Error('injected');}},undefined,true),/scaffold_install_failed/);
  else{
   const script=`import {installScaffold} from ${JSON.stringify(new URL('../src/scaffold-install.ts',import.meta.url).href)};import {renderLeave} from ${JSON.stringify(new URL('../src/leave-renderer.ts',import.meta.url).href)};import {recipeSchema} from ${JSON.stringify(new URL('../src/recipe.ts',import.meta.url).href)};installScaffold(${JSON.stringify(first.target)},renderLeave(recipeSchema.parse(${JSON.stringify(next)}),${JSON.stringify(root)}),${JSON.stringify(identity)},{afterWrite(n){if(n===${position})process.kill(process.pid,'SIGKILL');}},undefined,true);`;
   assert.equal(spawnSync(process.execPath,['--input-type=module','-e',script]).signal,'SIGKILL');recoverScaffold(first.target,identity);
  }
  assert.equal(readFileSync(join(first.target,'.generated-files.json'),'utf8'),manifest);assert.equal(existsSync(join(first.target,'api/draft_context.py')),false);
  assert.equal(generate(next,'recovery-'+mode,['--regenerate','--adopt-leave-context']).result.status,0);
 }
});

test('comma-colliding context transition inventory refuses preserving all owner bytes',()=>{
 const first=generate(base,'adopt-comma');assert.equal(first.result.status,0);
 const next=structuredClone(base);next.patterns.push('api.leave-context.v1');const parsed=recipeSchema.parse(next),files=renderLeave(parsed,root),hash=s=>createHash('sha256').update(s).digest('hex');
 const previous=JSON.parse(readFileSync(join(first.target,'.generated-files.json'))),added=Object.keys(files).filter(p=>!previous.files[p]).sort();
 const combined=added[0]+','+added[1];files[combined]=files[added[0]];delete files[added[0]];delete files[added[1]];
 const before=Object.fromEntries(Object.keys(previous.files).concat('.generated-files.json').map(p=>[p,readFileSync(join(first.target,p),'base64')]));
 const identity={generator:'builder-v1',template:'leave-entry-v1',recipe:hash(JSON.stringify(parsed)),source:hash(JSON.stringify(files))};
 assert.throws(()=>installScaffold(first.target,files,identity,undefined,undefined,true),/scaffold_identity_invalid/);
 for(const [path,bytes] of Object.entries(before))assert.equal(readFileSync(join(first.target,path),'base64'),bytes);
 assert.equal(existsSync(join(first.target,combined)),false);
});
