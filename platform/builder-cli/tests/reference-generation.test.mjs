import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {test} from 'node:test';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/reference-generation');mkdirSync(parent,{recursive:true});
const proof=mkdtempSync(join(parent,'proof-'));
const base=JSON.parse(readFileSync(join(root,'platform/builder-cli/examples/owned-write-reference.json'),'utf8'));
const recipe={...base,patterns:[...base.patterns,'auth.organization-account.fixed.v1','web.reference-records.v1']};
const invoke=(value,target,flags=[])=>{const config=join(proof,'recipe.json');writeFileSync(config,JSON.stringify(value));return spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{encoding:'utf8',cwd:root});};
test('authenticated Reference composes ordinary Auth, owner organization API and exact-input records',()=>{
 for(const launcher of [false,true]){
  const value=structuredClone(recipe);if(launcher){value.patterns.push('web.app-launcher.v1');value.launcher={directory_origin:'http://127.0.0.1:8199'};}
  const target=join(proof,launcher?'launcher':'plain','apps/reference');
  const result=invoke(value,target);assert.equal(result.status,0,result.stdout+result.stderr);
  for(const path of ['.gitignore','web/src/auth-provider-transport.ts','api/reference_entry.py','api/tests/test_reference_entry.py','web/src/auth/lifecycle.ts','web/src/reference-session.ts','web/src/api/reference.ts','web/src/reference-controller.ts','web/scripts/test-reference.mjs'])assert.ok(existsSync(join(target,path)),path);
  assert.match(readFileSync(join(target,'web/src/App.tsx'),'utf8'),/Create example/);
  assert.match(readFileSync(join(target,'api/package_production.py'),'utf8'),/reference_entry/);
  const browser=readFileSync(join(target,'web/scripts/browser-smoke.mjs'),'utf8');assert.match(browser,/reference_browser_fixture_required/);assert.match(browser,/finishBrowserProof/);assert.doesNotMatch(browser,/\/api\/health/);assert.match(readFileSync(join(target,'web/README.md'),'utf8'),/requires a protected current fixture/);
  if(launcher){const guidance=readFileSync(join(target,'web/README.md'),'utf8');assert.match(guidance,/current admitted referenceSession/);assert.doesNotMatch(guidance,/adapter defaults to anonymous|Bind it to the host session/);}
  const ignored=join(target,'.gitignore');assert.equal(JSON.parse(readFileSync(join(target,'.generated-files.json'))).files['.gitignore'].classification,'seed');assert.match(readFileSync(ignored,'utf8'),/\/web\/node_modules/);writeFileSync(ignored,readFileSync(ignored,'utf8')+'# preserved owner exclusion\n');
  const seed=join(target,'web/src/App.tsx');writeFileSync(seed,readFileSync(seed,'utf8')+'\n// preserved owner presentation\n');
  assert.equal(invoke(value,target,['--regenerate']).status,0);
  assert.match(readFileSync(seed,'utf8'),/preserved owner presentation/);assert.match(readFileSync(ignored,'utf8'),/preserved owner exclusion/);
  writeFileSync(join(target,'web/src/auth/lifecycle.ts'),'modified managed code');
  assert.deepEqual(JSON.parse(invoke(value,target,['--regenerate']).stdout),{error:'scaffold_conflict'});
 }
});
test('Reference composition refuses partial or unrelated Auth/records profiles',()=>{
 for(const mutate of [r=>r.patterns.pop(),r=>r.patterns.splice(r.patterns.indexOf('auth.organization-account.fixed.v1'),1),r=>delete r.backend,r=>r.owner_id='other']){
  const value=structuredClone(recipe);mutate(value);const target=join(proof,'invalid','apps/reference');assert.equal(invoke(value,target).status,1);assert.equal(existsSync(target),false);
 }
});

test('declared Reference browser verifies the launcher only when its composition includes it',async()=>{
 for(const launcher of [false,true]){
  const value=structuredClone(recipe);if(launcher){value.patterns.push('web.app-launcher.v1');value.launcher={directory_origin:'http://127.0.0.1:8199'};}
  const target=join(proof,launcher?'browser-launcher':'browser-plain','apps/reference');
  const result=invoke(value,target);assert.equal(result.status,0,result.stdout+result.stderr);
  const browser=readFileSync(join(target,'web/scripts/browser-smoke.mjs'),'utf8');
  assert.ok(browser.includes('const expectsLauncher='+launcher+';'),'browser expectation must come from the generated composition');
  const start=browser.indexOf('async function verifyLauncher('),end=browser.indexOf('\n}\n',start);assert.ok(start>=0&&end>start,'generated launcher verification must be independently executable');
  const interactions=[],checks=[],origin='http://127.0.0.1:5198';
  const button={async click(){interactions.push('click');}},item={async getAttribute(name){assert.equal(name,'href');return origin+'/';}};
  const page={getByRole(role,{name}){assert.ok(launcher,'plain Reference must not look for a launcher');if(role==='button'&&name==='App launcher')return button;assert.equal(role,'menuitem');assert.equal(name,'Open Platform verification');return item;},keyboard:{async press(key){assert.equal(key,'Escape');interactions.push('escape');}}};
  const expect=control=>({async toBeVisible(){assert.equal(control,item);interactions.push('visible');},async toBeFocused(){assert.equal(control,button);interactions.push('focused');}});
  const verify=new Function('expect','assert','checks','URL','const expectsLauncher='+launcher+';let phase;'+browser.slice(start,end+2)+';return verifyLauncher;')(expect,assert,checks,URL);
  await verify(page,origin,390);assert.deepEqual(interactions,launcher?['click','visible','escape','focused']:[]);assert.deepEqual(checks,launcher?['launcher-current-session-390']:[]);
  if(launcher){item.getAttribute=async()=>origin+'/wrong';await assert.rejects(verify(page,origin,390),{code:'ERR_ASSERTION'});}
 }
});
