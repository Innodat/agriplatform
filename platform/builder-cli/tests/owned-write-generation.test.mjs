import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,mkdirSync,writeFileSync,readFileSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {test} from 'node:test';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/owned-write-generation');mkdirSync(parent,{recursive:true});
const fixture=mkdtempSync(join(parent,'proof-')),config=join(fixture,'recipe.json');
const recipe={schema_version:1,owner_id:'reference',owner_kind:'application',sources:['platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md'],contracts:['platform/docs/architecture/contracts/generated-owned-write-reference.md'],patterns:['api.owner-http.v1','web.react-shell.v1','errors.safe-envelope.v1','saving.none.v1','api.owned-create-read.v1','db.owner-migrations.v1'],extensions:[],deployment_manifest:'apps/reference/deployment/manifest.json',backend:{database:'postgresql17'},display_name:'Reference',local:{api_origin:'http://127.0.0.1:8198',web_port:5198}};
const run=(flags=[],value=recipe,target=join(fixture,'apps/reference'))=>{writeFileSync(config,JSON.stringify(value));return spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{cwd:root,encoding:'utf8',timeout:30000});};
test('owned-write profile generates two preserved restricted create/read backends',()=>{
 const first=join(fixture,'apps/reference'),second=join(fixture,'second/apps/reference');
 for(const output of [first,second]){
  let result=run(['--check'],recipe,output);assert.equal(result.status,0,result.stdout+result.stderr);assert.equal(existsSync(output),false);
  result=run([],recipe,output);assert.equal(result.status,0,result.stdout+result.stderr);
  for(const path of ['api/main.py','api/contracts.py','api/access_client.py','api/repository.py','api/transaction_context.py','api/command_fingerprint.py','api/migrations/versions/0002_owned_record.py','api/tests/test_owned_write.py','api/tools/prepare_roles.sql','api/package_production.py','api/pyproject.toml','deployment/manifest.json'])assert.ok(existsSync(join(output,path)),path);
 }
 const seed=join(first,'api/main.py');writeFileSync(seed,readFileSync(seed,'utf8')+'\n# owner extension\n');assert.equal(run(['--regenerate']).status,0);assert.match(readFileSync(seed,'utf8'),/owner extension/);
 const managed=join(first,'api/transaction_context.py');writeFileSync(managed,'changed');assert.deepEqual(JSON.parse(run(['--regenerate']).stdout),{error:'scaffold_conflict'});
});
test('owned-write profile refuses expansion and secrets',()=>{
 for(const change of [r=>r.owner_id='other',r=>r.backend.secret='SENTINEL',r=>r.backend.database='sqlite',r=>delete r.backend,r=>r.patterns.pop()]){
  const value=structuredClone(recipe);change(value);const target=join(fixture,'invalid/apps/reference');const result=run([],value,target);assert.equal(result.status,1);assert.equal(existsSync(target),false);assert.equal((result.stdout+result.stderr).includes('SENTINEL'),false);
 }
});
