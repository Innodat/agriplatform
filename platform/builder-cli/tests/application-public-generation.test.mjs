import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,writeFileSync,readFileSync,mkdirSync,existsSync,rmSync,readdirSync,symlinkSync} from 'node:fs';
import {join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {test} from 'node:test';
import {renderShell} from '../src/shell-renderer.ts';
import {recipeSchema} from '../src/recipe.ts';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/public-generation-tests');mkdirSync(parent,{recursive:true});
const fixture=mkdtempSync(join(parent,'proof-')),output=join(fixture,'apps/public_test'),config=join(fixture,'recipe.json');
const recipe={schema_version:1,owner_id:'public_test',owner_kind:'application',sources:['platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md'],contracts:['platform/docs/architecture/contracts/scaffold-environment-and-generation.md'],patterns:['api.owner-http.v1','web.react-shell.v1','errors.safe-envelope.v1','saving.none.v1'],extensions:[],deployment_manifest:'apps/public_test/deployment/manifest.json',display_name:'Public Test',local:{api_origin:'http://127.0.0.1:8188',web_port:5188}};
const run=(flags=[],value=recipe,target=output)=>{writeFileSync(config,JSON.stringify(value));return spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{cwd:root,encoding:'utf8',timeout:30000});};
const snapshot=path=>Object.fromEntries(readdirSync(path,{recursive:true,withFileTypes:true}).filter(d=>d.isFile()).map(d=>{const p=join(d.parentPath,d.name);return [relative(path,p),readFileSync(p,'base64')];}));
test('public acceptance: read-only preflight, documented owner preservation, deterministic output and regeneration',()=>{
 let result=run(['--check']);assert.equal(result.status,0,result.stdout+result.stderr);assert.equal(existsSync(output),false);
 mkdirSync(output,{recursive:true});writeFileSync(join(output,'README.md'),'Existing owner documentation\n');
 result=run();assert.equal(result.status,0,result.stdout+result.stderr);
 assert.equal(readFileSync(join(output,'README.md'),'utf8'),'Existing owner documentation\n');
 assert.match(readFileSync(join(output,'web/src/App.tsx'),'utf8'),/Public Test/);
 assert.ok(existsSync(join(output,'SCAFFOLD.md')));assert.ok(existsSync(join(output,'api/migrations/versions/.gitkeep')));
 const before=snapshot(output);assert.equal(run(['--check']).status,0);assert.deepEqual(snapshot(output),before);
 const second=join(fixture,'second/apps/public_test');assert.equal(run([],recipe,second).status,0);const two=snapshot(second);delete before['README.md'];assert.deepEqual(two,before);
 writeFileSync(join(output,'web/src/App.tsx'),'// owner edit\n');assert.equal(run(['--regenerate']).status,0);assert.equal(readFileSync(join(output,'web/src/App.tsx'),'utf8'),'// owner edit\n');
 writeFileSync(join(output,'web/package.json'),'managed drift');const drift=snapshot(output);assert.equal(run(['--regenerate']).status,1);assert.deepEqual(snapshot(output),drift);
});
test('public acceptance: unsupported and unsafe input refuses without writes or secret echo',()=>{
 for(const mutate of [r=>r.extra='SECRET_PAYLOAD',r=>r.local.api_origin='https://production.example',r=>r.local.api_origin='http://localhost:99999',r=>r.local.web_port=8188,r=>delete r.display_name,r=>r.patterns.push('auth.organization-account.fixed.v1'),r=>r.owner_kind='service',r=>r.owner_id='../escape']){
  const value=structuredClone(recipe);mutate(value);const target=join(fixture,'invalid/apps/public_test');const result=run([],value,target);assert.equal(result.status,1);assert.equal(existsSync(target),false);assert.equal((result.stdout+result.stderr).includes('SECRET_PAYLOAD'),false);
 }
 for(const target of [join(root,'apps/another-owner'),join(fixture,'outside'),join(root,'platform/builder-cli')])assert.equal(run([],recipe,target).status,1);
 const linked=join(fixture,'linked');symlinkSync(join(fixture,'second'),linked);assert.equal(run([],recipe,join(linked,'apps/public_test')).status,1);
 for(const flags of [['--check','--regenerate'],['--unknown','SECRET_PAYLOAD']])assert.equal(run(flags).status,1);
});
test('public acceptance: collision check leaves prospective output byte-identical',()=>{const target=join(fixture,'collision/apps/public_test');mkdirSync(join(target,'web'),{recursive:true});writeFileSync(join(target,'web/package.json'),'owner');const before=snapshot(target);for(const flags of [[],['--check']]){assert.equal(run(flags,recipe,target).status,1);assert.deepEqual(snapshot(target),before);}});
test('public acceptance: imported custom maintenance survives absent source on check and regenerate',()=>{
 const source=join(fixture,'custom-source');mkdirSync(source);writeFileSync(join(source,'module.ts'),'export const value = 1;\n');
 const value={...recipe,extensions:[{source:relative(root,source),destination:'web/src/custom'}]},target=join(fixture,'extension/apps/public_test');
 assert.equal(run([],value,target).status,0);writeFileSync(join(target,'web/src/custom/module.ts'),'owner edits\n');rmSync(source,{recursive:true});
 assert.equal(run(['--check'],value,target).status,0);assert.equal(run(['--regenerate'],value,target).status,0);
 assert.equal(readFileSync(join(target,'web/src/custom/module.ts'),'utf8'),'owner edits\n');
});
test('invalid local URL validation returns typed failure without throwing',()=>{
 for(const api_origin of ['http://localhost:99999','malformed']) {
  const value={...recipe,local:{...recipe.local,api_origin}};
  assert.equal(recipeSchema.safeParse(value).success,false);
  const result=run([],value,join(fixture,'invalid-url/apps/public_test'));
  assert.equal(result.status,1);assert.deepEqual(JSON.parse(result.stdout),{error:'recipe_invalid'});
 }
});
test('public display branding does not rewrite matching dependency identifiers',()=>{
 const files=renderShell({...recipe,owner_id:'react',deployment_manifest:'apps/react/deployment/manifest.json'},root);
 assert.match(files['web/src/App.tsx'].content,/from 'react'/);
 assert.match(files['web/src/App.tsx'].content,/<span className="brand">Public Test<\/span>/);
 assert.match(files['web/index.html'].content,/<title>Public Test<\/title>/);
 assert.equal(Object.keys(files).some(path=>/auth|offline|write-tools|database-tools/.test(path)),false);
 const scripts=JSON.parse(files['web/package.json'].content).scripts;
 assert.equal(scripts['test:auth'],undefined);assert.equal(scripts['test:local-storage'],undefined);
});
test('public generation preserves authority documents inside the matching documentation-only owner',()=>{
 const target=join(fixture,'documented/apps/public_test');mkdirSync(join(target,'docs'),{recursive:true});
 const authority=join(target,'docs/features.md');writeFileSync(authority,'Owner authority bytes\n');
 const value={...recipe,sources:[relative(root,authority)]};
 assert.equal(run(['--check'],value,target).status,0);assert.equal(run([],value,target).status,0);
 assert.equal(readFileSync(authority,'utf8'),'Owner authority bytes\n');
});
test('public regeneration recovers an interrupted initial installation before its manifest exists',()=>{
 const target=join(fixture,'interrupted/apps/public_test');mkdirSync(target,{recursive:true});writeFileSync(join(target,'README.md'),'Retained documentation\n');
 const installer=new URL('../src/scaffold-install.ts',import.meta.url).href,renderer=new URL('../src/shell-renderer.ts',import.meta.url).href;
 const script=`import {createHash} from 'node:crypto';import {installScaffold} from ${JSON.stringify(installer)};import {renderShell} from ${JSON.stringify(renderer)};import {recipeSchema} from ${JSON.stringify(new URL('../src/recipe.ts',import.meta.url).href)};
 const recipe=recipeSchema.parse(${JSON.stringify(recipe)});const files=renderShell(recipe,${JSON.stringify(root)});const hash=s=>createHash('sha256').update(s).digest('hex');
 installScaffold(${JSON.stringify(target)},files,{generator:'builder-v1',template:'shell-v1',recipe:hash(JSON.stringify(recipe)),source:hash(JSON.stringify(files))},{afterWrite(){process.kill(process.pid,'SIGKILL');}});`;
 const killed=spawnSync(process.execPath,['--input-type=module','-e',script],{timeout:30000});assert.equal(killed.signal,'SIGKILL');assert.equal(existsSync(join(target,'.generated-files.json')),false);
 assert.equal(run(['--check'],recipe,target).status,1);
 const before=snapshot(target);assert.equal(run(['--regenerate'],{...recipe,display_name:'Foreign recipe'},target).status,1);assert.deepEqual(snapshot(target),before);
 const lock=join(target,'.scaffold-install-lock/owner.json'),owner=readFileSync(lock);writeFileSync(lock,JSON.stringify({pid:process.pid}));const live=snapshot(target);assert.deepEqual(JSON.parse(run(['--regenerate'],recipe,target).stdout),{error:'scaffold_busy'});assert.deepEqual(snapshot(target),live);writeFileSync(lock,owner);
 const journal=join(target,'.scaffold-install-state/journal.json'),bytes=readFileSync(journal);writeFileSync(journal,'{"untrusted":true}');const unknown=snapshot(target);assert.equal(run(['--regenerate'],recipe,target).status,1);assert.deepEqual(snapshot(target),unknown);writeFileSync(journal,bytes);
 const recovered=run(['--regenerate'],recipe,target);assert.equal(recovered.status,0,recovered.stdout+recovered.stderr);
 assert.equal(readFileSync(join(target,'README.md'),'utf8'),'Retained documentation\n');assert.ok(existsSync(join(target,'.generated-files.json')));assert.equal(existsSync(join(target,'.scaffold-install-state')),false);
});
test('recipe configuration boundaries match the generated runtime proof matrix',()=>{
 for(const [local,valid] of [[{api_origin:'http://localhost:1024',web_port:65535},true],[{api_origin:'http://127.0.0.1:65535',web_port:1024},true],[{api_origin:'http://localhost:5188',web_port:5188},false],[{api_origin:'http://localhost:8188'},false],[{...recipe.local,unknown:'value'},false],[{...recipe.local,api_origin:42},false],[{...recipe.local,web_port:'5188'},false],[null,false]])assert.equal(recipeSchema.safeParse({...recipe,local}).success,valid);
 const files=renderShell(recipe,root),guide=files['web/README.md'].content;
 assert.ok(guide.indexOf('export_openapi.py')<guide.indexOf('api:generate'));assert.ok(guide.indexOf('api:generate')<guide.indexOf('type-check'));
});
test.after(()=>rmSync(fixture,{recursive:true,force:true}));
