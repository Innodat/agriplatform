import assert from 'node:assert/strict';
import {test} from 'node:test';
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/leave-generation');mkdirSync(parent,{recursive:true});
const proof=mkdtempSync(join(parent,'proof-'));
const recipe={schema_version:1,owner_id:'leave',owner_kind:'application',sources:['_bmad-output/planning-artifacts/epics.md'],contracts:['platform/docs/architecture/contracts/e1-security-audit-ownership.md'],patterns:['api.owner-http.v1','web.react-shell.v1','errors.safe-envelope.v1','saving.none.v1','db.owner-migrations.v1','auth.organization-account.fixed.v1','web.leave-entry.v1','web.app-launcher.v1'],extensions:[],deployment_manifest:'apps/leave/deployment/manifest.json',backend:{database:'postgresql17'},display_name:'Leave',local:{api_origin:'http://localhost:8190',web_port:5190},launcher:{directory_origin:'http://localhost:8199'}};
function invoke(value,target,flags=[]){const config=join(proof,'recipe.json');writeFileSync(config,JSON.stringify(value));return spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{encoding:'utf8'});}
test('bounded Leave entry generates without Reference records and preserves owner seeds',()=>{
 const target=join(proof,'valid/apps/leave'),r=invoke(recipe,target);assert.equal(r.status,0,r.stdout+r.stderr);
 for(const path of ['api/leave_entry.py','api/tests/test_leave_entry.py','api/migrations/versions/0002_selection.py','web/src/leave-session.ts','web/scripts/test-entry.mjs','web/src/auth/lifecycle.ts'])assert.ok(existsSync(join(target,path)),path);
 assert.equal(readFileSync(join(target,'web/src/leave-session.ts'),'utf8'),readFileSync(join(root,'platform/builder-cli/templates/application/leave/web/src/leave-session.ts'),'utf8'));
 const maintained=JSON.parse(readFileSync(join(root,'apps/leave.scaffold.json'),'utf8'));
 const organizationSwitch=maintained.patterns.includes('web.leave-organization-switch.v1');
 const draftReturn=maintained.patterns.includes('web.leave-draft-return.v1');
 const entryOverlay=draftReturn?'editor-opening/organization-switch/draft-discard/draft-return/web/src/':organizationSwitch?'editor-opening/organization-switch/web/src/':'web/src/';
 const sessionTemplate=entryOverlay+'leave-session.ts';
 assert.equal(readFileSync(join(root,'apps/leave/web/src/leave-session.ts'),'utf8'),readFileSync(join(root,'platform/builder-cli/templates/application/leave',sessionTemplate),'utf8'));
 for(const path of ['App.tsx','styles.css']){
  assert.equal(readFileSync(join(target,'web/src',path),'utf8'),readFileSync(join(root,'platform/builder-cli/templates/application/leave/web/src',path),'utf8'));
  const ownerTemplate=path==='App.tsx'?(organizationSwitch?entryOverlay:maintained.patterns.includes('api.leave-drafts.v1')?'drafts/web/src/':maintained.patterns.includes('api.leave-context.v1')?'context/web/src/':'web/src/'):'web/src/';
  assert.equal(readFileSync(join(root,'apps/leave/web/src',path),'utf8'),readFileSync(join(root,'platform/builder-cli/templates/application/leave',ownerTemplate,path),'utf8'));
 }
 assert.equal(existsSync(join(target,'api/keys.py')),false);assert.equal(existsSync(join(target,'api/reference_entry.py')),false);
 const seed=join(target,'web/src/App.tsx');writeFileSync(seed,readFileSync(seed,'utf8')+'\n// owner retained\n');assert.equal(invoke(recipe,target,['--regenerate']).status,0);assert.match(readFileSync(seed,'utf8'),/owner retained/);
 writeFileSync(join(target,'web/src/auth/lifecycle.ts'),'tamper');assert.equal(JSON.parse(invoke(recipe,target,['--regenerate']).stdout).error,'scaffold_conflict');
});
test('Leave cannot widen Reference or invent another protected owner',()=>{
 for(const change of [r=>r.owner_id='other',r=>r.patterns.push('api.owned-create-read.v1'),r=>r.patterns.push('web.reference-records.v1'),r=>r.patterns=r.patterns.filter(p=>p!=='auth.organization-account.fixed.v1')]){const value=structuredClone(recipe);change(value);const target=join(proof,'invalid/apps/'+value.owner_id);assert.equal(invoke(value,target).status,1);assert.equal(existsSync(target),false);}
});
test('Leave refuses launcher-free composition before any output',()=>{
 const value=structuredClone(recipe);delete value.launcher;value.patterns=value.patterns.filter(id=>id!=='web.app-launcher.v1');
 const target=join(proof,'launcher-free/apps/leave'),result=invoke(value,target);
 assert.equal(result.status,1,result.stdout+result.stderr);assert.equal(JSON.parse(result.stdout).error,'recipe_invalid');assert.equal(existsSync(target),false);
});
test('Leave release generation carries isolated production build and coordinator report contract',()=>{
 const target=join(proof,'hosted/apps/leave'),result=invoke(recipe,target);assert.equal(result.status,0,result.stdout+result.stderr);
 assert.match(readFileSync(join(target,'web/vite.config.ts'),'utf8'),/RELEASE_ENV_DIR/);
 assert.match(readFileSync(join(target,'api/migrate.py'),'utf8'),/migrations.json/);
 const manifest=JSON.parse(readFileSync(join(target,'deployment/manifest.json'),'utf8'));
 assert.equal(manifest.frontend.publication,'leave');assert.equal(manifest.frontend.base,'/');
 assert.equal(manifest.public.native_mount,'/api');
});
