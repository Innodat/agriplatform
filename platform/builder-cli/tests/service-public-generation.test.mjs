import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,mkdirSync,writeFileSync,readFileSync,existsSync,readdirSync,rmSync,symlinkSync} from 'node:fs';
import {join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {test} from 'node:test';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const parent=join(root,'platform/deployment/.local/service-public-tests');mkdirSync(parent,{recursive:true});
const fixture=mkdtempSync(join(parent,'proof-')),config=join(fixture,'recipe.json'),output=join(fixture,'services/service_proof');
const recipe={schema_version:1,owner_id:'service_proof',owner_kind:'service',sources:['platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md'],contracts:['platform/docs/architecture/contracts/scaffold-environment-and-generation.md'],patterns:['api.owner-http.v1','auth.service-owner.v1','errors.safe-envelope.v1','saving.none.v1','db.owner-migrations.v1'],extensions:[],deployment_manifest:'services/service_proof/deployment/manifest.json',service:{database:'postgresql17',api_origin:'http://127.0.0.1:8199'}};
const run=(flags=[],value=recipe,target=output)=>{writeFileSync(config,JSON.stringify(value));return spawnSync(process.execPath,[join(root,'platform/builder-cli/src/generate.ts'),'--config',config,'--output',target,...flags],{cwd:root,encoding:'utf8',timeout:30000});};
const snapshot=path=>Object.fromEntries(readdirSync(path,{recursive:true,withFileTypes:true}).filter(d=>d.isFile()).map(d=>{const p=join(d.parentPath,d.name);return [relative(path,p),readFileSync(p,'base64')];}));
test('service public acceptance: deterministic independent PostgreSQL foundation and owner preservation',()=>{
 let result=run(['--check']);assert.equal(result.status,0,result.stdout+result.stderr);assert.equal(existsSync(output),false);
 mkdirSync(output,{recursive:true});writeFileSync(join(output,'README.md'),'Existing owner docs\n');
 result=run();assert.equal(result.status,0,result.stdout+result.stderr);assert.equal(readFileSync(join(output,'README.md'),'utf8'),'Existing owner docs\n');
 for(const name of ['main.py','caller_context.py','outbound_http.py','migrate.py','alembic.ini','migrations/env.py','migrations/versions/0001_baseline.py','deployment/manifest.json','deployment/Dockerfile','deployment/Migrations.Dockerfile','deployment/migration-group.example.json','deployment/Dockerfile.dockerignore','deployment/Migrations.Dockerfile.dockerignore','start.py','tests/test_service_contracts.py'])assert.ok(existsSync(join(output,name)),name);
 assert.equal(existsSync(join(output,'web')),false);
 const first=snapshot(output);delete first['README.md'];const second=join(fixture,'second/services/service_proof');assert.equal(run([],recipe,second).status,0);assert.deepEqual(snapshot(second),first);
 writeFileSync(join(output,'main.py'),readFileSync(join(output,'main.py'),'utf8')+'\ndef owner_behavior():\n    return 42\n');
 assert.equal(run(['--regenerate']).status,0);assert.match(readFileSync(join(output,'main.py'),'utf8'),/return 42/);
 const manifest=JSON.parse(readFileSync(join(output,'deployment/manifest.json')));assert.equal(manifest.migration.role,'service_proof_migrator');assert.equal(manifest.database_roles.SERVICE_PROOF_DATABASE_URL,'service_proof_runtime');
 writeFileSync(join(output,'caller_context.py'),'managed drift');const before=snapshot(output);assert.deepEqual(JSON.parse(run(['--regenerate']).stdout),{error:'scaffold_conflict'});assert.deepEqual(snapshot(output),before);
});
test('service public refusal: secrets, missing profile, unsupported database and target scope',()=>{
 for(const change of [r=>delete r.service,r=>r.service.database='sqlite',r=>r.service.api_origin='https://production.invalid',r=>r.service.secret='SECRET_SENTINEL',r=>r.owner_id='a'.repeat(64),r=>r.patterns.pop()]){const value=structuredClone(recipe);change(value);const target=join(fixture,'invalid/services/service_proof');const result=run([],value,target);assert.equal(result.status,1);assert.equal(existsSync(target),false);assert.equal((result.stdout+result.stderr).includes('SECRET_SENTINEL'),false);}
 assert.equal(run([],recipe,join(fixture,'apps/service_proof')).status,1);
});

test('service ownership safeguards: collisions, foreign targets, symlinks, explicit imports and pending recovery',()=>{
 const target=join(fixture,'collision/services/service_proof');mkdirSync(target,{recursive:true});writeFileSync(join(target,'pyproject.toml'),'owner');const before=snapshot(target);
 for(const flags of [[],['--check']]){assert.deepEqual(JSON.parse(run(flags,recipe,target).stdout),{error:'scaffold_conflict'});assert.deepEqual(snapshot(target),before);}
 const linked=join(fixture,'linked');symlinkSync(join(fixture,'second'),linked);
 assert.deepEqual(JSON.parse(run([],recipe,join(linked,'services/service_proof')).stdout),{error:'output_invalid'});
 const source=join(fixture,'custom');mkdirSync(source);writeFileSync(join(source,'behavior.py'),'def value(): return 42\n');
 const imported={...recipe,extensions:[{source:relative(root,source),destination:'custom'}]},dest=join(fixture,'imports/services/service_proof');
 assert.equal(run([],imported,dest).status,0);writeFileSync(join(dest,'custom/behavior.py'),'def value(): return 43\n');writeFileSync(join(dest,'custom/added.py'),'owner addition\n');rmSync(source,{recursive:true});
 assert.equal(run(['--check'],imported,dest).status,0);assert.equal(run(['--regenerate'],imported,dest).status,0);assert.match(readFileSync(join(dest,'custom/behavior.py'),'utf8'),/return 43/);assert.equal(readFileSync(join(dest,'custom/added.py'),'utf8'),'owner addition\n');
 rmSync(join(dest,'custom/behavior.py'));assert.equal(run(['--regenerate'],imported,dest).status,0);assert.equal(existsSync(join(dest,'custom/behavior.py')),false);
 const interrupted=join(fixture,'interrupted/services/service_proof');
 const installer=new URL('../src/scaffold-install.ts',import.meta.url).href,renderer=new URL('../src/service-renderer.ts',import.meta.url).href;
 const script=`import {createHash} from 'node:crypto';import {installScaffold} from ${JSON.stringify(installer)};import {renderPublicService} from ${JSON.stringify(renderer)};import {recipeSchema} from ${JSON.stringify(new URL('../src/recipe.ts',import.meta.url).href)};
 const recipe=recipeSchema.parse(${JSON.stringify(recipe)});const files=renderPublicService(recipe,${JSON.stringify(root)});const hash=s=>createHash('sha256').update(s).digest('hex');
 installScaffold(${JSON.stringify(interrupted)},files,{generator:'builder-v1',template:'service-v1',recipe:hash(JSON.stringify(recipe)),source:hash(JSON.stringify(files))},{afterWrite(){process.kill(process.pid,'SIGKILL');}});`;
 const killed=spawnSync(process.execPath,['--input-type=module','-e',script],{timeout:30000});assert.equal(killed.signal,'SIGKILL');
 assert.equal(run(['--check'],recipe,interrupted).status,1);const stopped=snapshot(interrupted);
 assert.equal(run(['--regenerate'],{...recipe,service:{...recipe.service,api_origin:'http://localhost:8299'}},interrupted).status,1);assert.deepEqual(snapshot(interrupted),stopped);
 const journal=join(interrupted,'.scaffold-install-state/journal.json'),bytes=readFileSync(journal);writeFileSync(journal,'{"unknown":true}');const unknown=snapshot(interrupted);assert.equal(run(['--regenerate'],recipe,interrupted).status,1);assert.deepEqual(snapshot(interrupted),unknown);writeFileSync(journal,bytes);
 const recovered=run(['--regenerate'],recipe,interrupted);assert.equal(recovered.status,0,recovered.stdout+recovered.stderr);assert.ok(existsSync(join(interrupted,'.generated-files.json')));
});

test('service owner path aliases bind to declared deployment owner path',()=>{const target=join(fixture,'alias/services/service-proof');assert.deepEqual(JSON.parse(run([],recipe,target).stdout),{error:'output_invalid'});assert.equal(existsSync(target),false);const matched={...recipe,deployment_manifest:'services/service-proof/deployment/manifest.json'};assert.equal(run([],matched,target).status,0);assert.match(readFileSync(join(target,'deployment/Dockerfile'),'utf8'),/COPY .*services\/service-proof\/runtime-bundle/);});

test('review: owner dependency seed, ordinary revision template, packaging and normalized package',()=>{
 const value={...recipe,owner_id:'sample_',deployment_manifest:'services/sample_/deployment/manifest.json'};
 const dest=join(fixture,'review/services/sample_');assert.equal(run([],value,dest).status,0);
 assert.match(readFileSync(join(dest,'pyproject.toml'),'utf8'),/name = "sample"/);
 assert.ok(existsSync(join(dest,'migrations/script.py.mako')));
 assert.ok(existsSync(join(dest,'package_production.py')));
 const project=join(dest,'pyproject.toml');writeFileSync(project,readFileSync(project,'utf8').replace('"httpx==0.28.1"','"httpx==0.28.1", "typing-extensions==4.15.0"'));
 assert.equal(run(['--regenerate'],value,dest).status,0);assert.match(readFileSync(project,'utf8'),/typing-extensions/);
});
test('review: PostgreSQL reserved service owner refuses before publication',()=>{
 const value={...recipe,owner_id:'pg_service',deployment_manifest:'services/pg_service/deployment/manifest.json'};
 const dest=join(fixture,'reserved/services/pg_service');assert.equal(run([],value,dest).status,1);assert.equal(existsSync(dest),false);
});
