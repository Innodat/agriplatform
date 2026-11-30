import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync,existsSync,rmSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {recipeSchema} from '../src/recipe.ts';
import {renderShell} from '../src/shell-renderer.ts';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const recipe=JSON.parse(readFileSync(new URL('../examples/application-launcher.json',import.meta.url)));
const parent=join(root,'platform/deployment/.local/launcher-generation');mkdirSync(parent,{recursive:true});const proof=mkdtempSync(join(parent,'proof-'));
function generate(value,target,flags=[]){const config=join(proof,'input.json');writeFileSync(config,JSON.stringify(value));return spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{encoding:'utf8',timeout:30000});}
test('optional launcher composes current public shells and preserves host seeds across two targets',()=>{
 for(const name of ['first','second']){
  const target=join(proof,name,recipe.deployment_manifest.split('/deployment/')[0]);
  const extension=join(proof,name+'-extension');mkdirSync(extension);writeFileSync(join(extension,'module.ts'),'export const fixture=true;\n');
  const value={...recipe,extensions:[{source:extension.slice(root.length),destination:'web/src/fixture-extension'}]};
  let result=generate(value,target,['--check']);assert.equal(result.status,0,result.stdout+result.stderr);assert.equal(existsSync(target),false);
  result=generate(value,target);assert.equal(result.status,0,result.stdout+result.stderr);
  assert.match(readFileSync(join(target,'web/src/App.tsx'),'utf8'),/<Launcher\/>/);
  assert.match(readFileSync(join(target,'web/src/launcher-session.ts'),'utf8'),/session:null/);
  assert.match(readFileSync(join(target,'SCAFFOLD.md'),'utf8'),/grants no authentication/);
  for(const path of ['web/src/App.tsx','web/src/launcher-session.ts','web/src/fixture-extension/module.ts'])writeFileSync(join(target,path),readFileSync(join(target,path),'utf8')+'\n// retained host edit\n');
  result=generate(value,target,['--regenerate']);assert.equal(result.status,0,result.stdout+result.stderr);
  for(const path of ['web/src/App.tsx','web/src/launcher-session.ts','web/src/fixture-extension/module.ts'])assert.match(readFileSync(join(target,path),'utf8'),/retained host edit/);
 }
});
test('launcher recipe and public dispatch reject mismatch and unsafe configuration',()=>{
 for(const change of [r=>delete r.launcher,r=>r.patterns.pop(),r=>r.patterns.push('auth.organization-account.fixed.v1'),r=>r.launcher.directory_origin='javascript:secret',r=>r.launcher.directory_origin='https://user:secret@example.test',r=>r.launcher.directory_origin='https://example.test/?secret=1',r=>r.backend={database:'postgresql17'},r=>r.owner_kind='service']){
  const value=structuredClone(recipe);change(value);assert.equal(recipeSchema.safeParse(value).success,false);
  const target=join(proof,'invalid',recipe.deployment_manifest.split('/deployment/')[0]);assert.equal(generate(value,target).status,1);assert.equal(existsSync(target),false);
 }
 const plain=JSON.parse(readFileSync(new URL('../examples/application-shell.json',import.meta.url)));
 const files=renderShell(plain,root);assert.equal(files['web/src/Launcher.tsx'],undefined);assert.equal(plain.patterns.length,4);
});
test('Directory origin is emitted as a safe JavaScript literal',()=>{
 const value={...recipe,launcher:{directory_origin:"https://exa'ample.test/"}};
 const files=renderShell(value,root);
 assert.ok(files['web/src/Launcher.tsx'].content.includes('baseUrl:'+JSON.stringify(value.launcher.directory_origin)));
});
test.after(()=>rmSync(proof,{recursive:true,force:true}));
