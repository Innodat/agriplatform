import {readFileSync} from 'node:fs';
import {recipeSchema,validateRecipe} from './recipe.ts';
import {renderShell} from './shell-renderer.ts';
import {renderPublicService,type ServiceFile} from './service-renderer.ts';
import {renderAuthPattern} from './auth-pattern.ts';
/** Fixed Leave entry composition. Domain contracts and decisions remain owner seeds. */
export function renderLeave(input:unknown,root:string,allowAbsentExtensions=false):Record<string,ServiceFile>{
 if(!validateRecipe(input,root,allowAbsentExtensions))throw Error('recipe_invalid');
 const recipe=recipeSchema.parse(input);
 if(recipe.owner_id!=='leave'||!recipe.backend||!recipe.local||!recipe.patterns.includes('web.leave-entry.v1'))throw Error('shell_unsupported');
 const context=recipe.patterns.includes('api.leave-context.v1');
 const base={...recipe};delete base.backend;base.patterns=base.patterns.filter(id=>!['web.leave-entry.v1','api.leave-context.v1','api.leave-choices.v1','api.leave-drafts.v1','api.leave-draft-input.v1','web.leave-draft-editor.v1','web.leave-editor-opening.v1','web.leave-organization-switch.v1','web.leave-draft-discard.v1','web.leave-draft-return.v1','auth.organization-account.fixed.v1','db.owner-migrations.v1'].includes(id));
 const files=renderShell(base,root,allowAbsentExtensions);
 const service={...base,launcher:undefined,local:undefined,display_name:undefined,owner_kind:'service',deployment_manifest:'services/leave/deployment/manifest.json',patterns:['api.owner-http.v1','auth.service-owner.v1','errors.safe-envelope.v1','saving.none.v1','db.owner-migrations.v1'],service:{database:'postgresql17',api_origin:recipe.local.api_origin}};
 const shared=renderPublicService(service,root,allowAbsentExtensions);
 const put=(path:string,content:string,classification:'generated'|'seed'='generated')=>{files[path]={content,classification};};
 for(const [path,file] of Object.entries(shared)){
  if(['AGENTS.md','SCAFFOLD.md','generation-inputs.json','local.example.json','local.json','start.py','tests/test_service_contracts.py'].includes(path))continue;
  let content=file.content.replaceAll('services/leave','apps/leave/api');
  if(path.endsWith('.dockerignore'))content=content.replaceAll('!services/','!apps/\n!apps/leave/');
  if(path==='package_production.py')content=content.replace("lines=['**','!services/',","lines=['**','!apps/','!apps/leave/',").replace("root/'deployment'/filename","root.parent/'deployment'/filename");
  put(path.startsWith('deployment/')?path:'api/'+path,content,file.classification);
 }
 delete files['api/migrations/versions/.gitkeep'];delete files['api/migrations/README.md'];
 const load=(path:string)=>readFileSync(new URL('../templates/application/leave/'+path,import.meta.url),'utf8');
 for(const path of ['main.py','contracts.py','access_client.py','leave_entry.py','repository.py','migrations/versions/0002_selection.py','tools/prepare_roles.sql','tests/test_leave_entry.py'])put('api/'+path,load(path),'seed');
 for(const path of ['transaction_context.py','async_transaction_context.py'])put('api/'+path,readFileSync(new URL('../templates/application/write-tools/'+path,import.meta.url),'utf8'));
 put('api/start.py',readFileSync(new URL('../templates/application/owned-write/start.py',import.meta.url),'utf8'));
 files['api/outbound_http.py']!.content=files['api/outbound_http.py']!.content.replace("url.scheme == 'https' or","url.scheme == 'https' or (url.scheme == 'http' and url.netloc == 'access:8000') or");
 files['deployment/Migrations.Dockerfile']!.content=files['deployment/Migrations.Dockerfile']!.content.replace('PYTHONUNBUFFERED=1','PYTHONUNBUFFERED=1 MIGRATION_EVIDENCE_DIR=/evidence');
 const vite=files['web/vite.config.ts']!;
 vite.content=vite.content.replace('const local=configuration();','').replace('export default defineConfig({plugins:[react()],server:',"export default defineConfig(({command})=>{const local=command==='serve'?configuration():null;return {envDir:command==='build'?(process.env.RELEASE_ENV_DIR??false):undefined,plugins:[react()],server:local?").replace("}}});","}}:undefined};});");
 vite.content=vite.content.replace('plugins:[react()]',`plugins:[react(),{name:'leave-public-auth-default',transform(code,id){if(command==='build'&&process.env.VITE_LEAVE_AUTH_URL&&id.includes('/@supabase/auth-js/'))return code.replaceAll('http://localhost:9999',process.env.VITE_LEAVE_AUTH_URL+'/auth/v1');}}]`);
 const migrate=files['api/migrate.py']!;migrate.content=migrate.content.replace("'leave_operator')","'leave_operator', schema_owner='leave_owner')").replace("config.attributes['connection'] = connection","connection.exec_driver_sql('SET LOCAL ROLE leave_owner')\n            config.attributes['connection'] = connection");
 put('api/migrate.py',load('migrate.py'));
 const errors=files['api/safe_errors.py']!;errors.content=errors.content.replace('from pydantic import BaseModel','from pydantic import BaseModel, Field, ConfigDict').replace('class ErrorEnvelope(BaseModel):','class ErrorEnvelope(BaseModel):\n    model_config=ConfigDict(extra="forbid")').replace('    code: int | None = None','    details: dict = Field(default_factory=dict,max_length=0)').replace('error=message, error_id=identifier, code=code','error=message, error_id=identifier');
 files['api/runtime_database.py']!.content=files['api/runtime_database.py']!.content.replace("url = make_url(value)\n        if url.drivername != 'postgresql+psycopg' or url.username != 'leave_runtime' or url.query: raise ValueError()","url = validated_url(value)")+'\n'+'"""Bounded libpq TLS input; no arbitrary connection/session options."""\n\ndef validated_url(value):\n    url=make_url(value)\n    role=url.username or \'\'\n    if url.drivername!=\'postgresql+psycopg\' or role!=\'leave_runtime\':raise ValueError(\'leave_database_configuration_invalid\')\n    if set(url.query)-{\'sslmode\',\'connect_timeout\'}:raise ValueError(\'leave_database_configuration_invalid\')\n    if url.query:\n        if url.query.get(\'sslmode\') not in (\'require\',\'verify-full\'):raise ValueError(\'leave_database_configuration_invalid\')\n        timeout=url.query.get(\'connect_timeout\')\n        if timeout is not None and (not isinstance(timeout,str) or not timeout.isascii() or not timeout.isdigit() or not 1<=int(timeout)<=10):raise ValueError(\'leave_database_configuration_invalid\')\n    return url\n';
 const runtimeTests=files['api/tests/test_runtime.py']!;runtimeTests.content=runtimeTests.content.replace('set(body) == {"error", "error_id"}','set(body) == {"error", "error_id", "details"}').replace('{"error": "safe", "error_id": "known", "code": 17}','{"error": "safe", "error_id": "known", "details": {}}').replace('        assert type(result.json()["code"]) is int','        assert result.json()["details"] == {}');
 const modules=['contracts','access_client','leave_entry','repository','transaction_context','async_transaction_context'];
 files['api/package_production.py']!.content=files['api/package_production.py']!.content.replace("'start.py','local.json',","'start.py',").replace("MANAGED={'main'","MANAGED={"+modules.map(n=>"'"+n+"'").join(',')+",'main'").replace("'uv.lock','main.py'","'uv.lock',"+modules.map(n=>"'"+n+".py'").join(',')+",'main.py'");
 files['deployment/Dockerfile']!.content=files['deployment/Dockerfile']!.content.replace(' /binding/local.json','').replace('/binding/main.py /binding/safe_errors.py',modules.map(n=>'/binding/'+n+'.py').join(' ')+' /binding/main.py /binding/safe_errors.py');
 for(const name of ['Dockerfile.dockerignore','Migrations.Dockerfile.dockerignore'])files['deployment/'+name]!.content+=modules.map(n=>'!apps/leave/api/'+n+'.py').join('\n')+'\n';
 const manifest=JSON.parse(files['deployment/manifest.json']!.content);manifest.dockerfile='apps/leave/deployment/Dockerfile';manifest.frontend={path:'apps/leave/web',base:'/',install:'workspace',publication:'leave',api_variables:{}};manifest.public={prefix:'/leave',paths:['/api/v1/me/organizations','/api/v1/me/preferences/language','/api/v1/organizations/*/context/selection','/api/v1/organizations/*/context/operations/*'],methods:['GET','POST','PUT','OPTIONS'],native_mount:'/api'};manifest.required_env.push('LEAVE_ACCESS_ORIGIN','LEAVE_SERVICE_KEY','LEAVE_CURRENT_SESSION_SERVICE_KEY','LEAVE_PREFERENCES_SERVICE_KEY');put('deployment/manifest.json',JSON.stringify(manifest,null,2)+'\n');
 const group=JSON.parse(files['deployment/migration-group.example.json']!.content);group.dockerfile='apps/leave/deployment/Migrations.Dockerfile';group.compatibility_inputs=group.compatibility_inputs.filter((path:string)=>!path.endsWith('/runtime-bundle/provenance.json'));group.compatibility_inputs.push('apps/leave/api/migrations/versions/0002_selection.py');group.evidence_uid=65532;put('deployment/migration-group.example.json',JSON.stringify(group,null,2)+'\n');
 if(recipe.launcher)files['web/src/Launcher.tsx']!.content=files['web/src/Launcher.tsx']!.content.replace(/baseUrl:([^}]+)/, 'baseUrl:import.meta.env.VITE_LEAVE_DIRECTORY_ORIGIN ?? (import.meta.env.DEV?$1:undefined)');
 Object.assign(files,renderAuthPattern());
 for(const path of ['src/App.tsx','src/styles.css','src/leave-session.ts','src/leave-controller.ts','src/api/leave.ts','src/launcher-session.ts'])put('web/'+path,load('web/'+path),'seed');
 put('web/src/auth-provider-transport.ts',readFileSync(new URL('../templates/application/reference/web/src/auth-provider-transport.ts',import.meta.url),'utf8'),'seed');
 put('web/scripts/test-entry.mjs',load('web/scripts/test-entry.mjs'));
 put('web/scripts/browser-smoke.mjs','// GENERATED Leave browser proof; update the owning native runner.\n'+readFileSync(new URL('../scripts/leave-entry-browser.mjs',import.meta.url),'utf8'));
 const pkg=JSON.parse(files['web/package.json']!.content);pkg.dependencies['@supabase/supabase-js']='2.117.3';pkg.scripts['test:auth']='node --test scripts/test-auth-lifecycle.mjs';pkg.scripts['test:entry']='node --test scripts/test-entry.mjs';put('web/package.json',JSON.stringify(pkg,null,2)+'\n');
 const tsconfig=JSON.parse(files['web/tsconfig.json']!.content);tsconfig.compilerOptions.allowImportingTsExtensions=true;put('web/tsconfig.json',JSON.stringify(tsconfig,null,2)+'\n');
 put('api/runtime.env.example','# GENERATED Leave runtime inputs; keep private values outside source/images.\nLEAVE_DATABASE_URL=\nLEAVE_ACCESS_ORIGIN=\nLEAVE_SERVICE_KEY=\nLEAVE_CURRENT_SESSION_SERVICE_KEY=\nLEAVE_PREFERENCES_SERVICE_KEY=\n');
 put('.gitignore','/api/.venv\n/web/node_modules\n/web/dist\n**/__pycache__/\n**/.pytest_cache/\n','seed');
 const guide=`# Leave authorized entry\n\nGenerated bounded web.leave-entry.v1 owner. Follow repository AGENTS.md and accepted ADRs. Business data uses Leave API; browser Supabase is Auth only, Microsoft azure provider with SDK PKCE. No password fallback. Normal sign-in never creates membership/grants. Entry needs no employment; employee actions retain setup checks. Independent tabs own their context.\n\nNode26.11.1/npm12.2.0/Python3.15.0/uv0.13.1. Root workspace lock and independent api/uv.lock. In api/: uv sync --frozen --group test; uv run --frozen pytest; uv run --frozen python export_openapi.py. Root: npm run api:generate --workspace @scaffold/leave-web; api:check, test:entry, test:auth, type-check, build with the same workspace.\n\nRuntime: LEAVE_DATABASE_URL must be leave_runtime; LEAVE_ACCESS_ORIGIN, LEAVE_SERVICE_KEY, LEAVE_CURRENT_SESSION_SERVICE_KEY and LEAVE_PREFERENCES_SERVICE_KEY are private. Web VITE_LEAVE_AUTH_URL/ANON_KEY are public Auth configuration. Callback is the exact current origin/auth/callback; allowlist deliberately outside generation.\n\nProtected setup api/tools/prepare_roles.sql; separate nonlogin leave_owner, leave_migrator and leave_runtime. Controlled api/migrate.py with LEAVE_MIGRATION_DATABASE_URL before activation through platform release tooling. No startup migration, automatic downgrade or reset. Retain immutable selection events for this increment. Packaging uses api/package_production.py and explicit selected tools.\n\nScaffold: bounded entry composition and neutral Auth/HTTP/migration reuse. Shared UI: platform tokens/launcher; owner-specific picker. Agent context: generated guidance. Documentation: owner commands and evidence. ADR: existing accepted decisions suffice. Local synthetic proof does not establish Entra/device or hosted VERIFY; A1/E1 stay open.\n`;
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])put(path,guide+'\nAuthority inputs:\n'+[...recipe.sources,...recipe.contracts].map(ref=>'- '+ref).join('\n')+'\n',path.endsWith('AGENTS.md')?'generated':'seed');
 if(context)applyLeaveContext(files,load);
 if(recipe.patterns.includes('api.leave-choices.v1'))applyLeaveChoices(files,load);
 if(recipe.patterns.includes('api.leave-drafts.v1'))applyLeaveDrafts(files,load);
 if(recipe.patterns.includes('api.leave-draft-input.v1'))applyLeaveDraftInput(files,load);
 if(recipe.patterns.includes('web.leave-draft-editor.v1'))applyLeaveDraftEditor(files,load);
 if(recipe.patterns.includes('web.leave-editor-opening.v1'))applyLeaveEditorOpening(files,load);
 if(recipe.patterns.includes('web.leave-organization-switch.v1'))applyLeaveOrganizationSwitch(files,load);
 if(recipe.patterns.includes('web.leave-draft-discard.v1'))applyLeaveDraftDiscard(files,load);
 if(recipe.patterns.includes('web.leave-draft-return.v1'))applyLeaveDraftReturn(files,load);
 put('generation-inputs.json',JSON.stringify({generator:'builder-leave-entry-v1',template:'leave-entry-v1',recipe},null,2)+'\n');
 return files;
}

/** Bounded optional context surface. Existing owner seeds require explicit adoption. */
function applyLeaveContext(files:Record<string,ServiceFile>,load:(path:string)=>string){
 const seed=(path:string,source:string)=>{files[path]={content:load('context/'+source),classification:'seed'};};
 for(const path of ['main.py','access_client.py','draft_context.py','people_client.py','work_timezone.py','migrations/versions/0003_draft_context.py','tests/test_draft_context.py'])seed('api/'+path,path);
 files['api/tests/test_draft_context.py']!.content+=load('context/tests/test_draft_context_access.py');
 for(const path of ['src/App.tsx','src/api/leave.ts','src/DraftContext.tsx','src/context-controller.ts'])seed('web/'+path,'web/'+path);
 files['web/scripts/test-context.mjs']={content:load('context/web/scripts/test-context.mjs'),classification:'generated'};
 const modules=['draft_context','people_client','work_timezone'];
 const pkg=files['api/package_production.py']!;pkg.content=pkg.content.replace("MANAGED={","MANAGED={"+modules.map(n=>"'"+n+"'").join(',')+",").replace("'uv.lock','contracts.py'","'uv.lock',"+modules.map(n=>"'"+n+".py'").join(',')+",'contracts.py'");
 files['deployment/Dockerfile']!.content=files['deployment/Dockerfile']!.content.replace('/binding/main.py',modules.map(n=>'/binding/'+n+'.py').join(' ')+' /binding/main.py');
 for(const name of ['Dockerfile.dockerignore','Migrations.Dockerfile.dockerignore'])files['deployment/'+name]!.content+=modules.map(n=>'!apps/leave/api/'+n+'.py').join('\n')+'\n';
 const outbound=files['api/outbound_http.py']!;outbound.content=outbound.content.replace("url.netloc == 'access:8000'","url.netloc in ('access:8000','people:8000')");
 const migrate=files['api/migrate.py']!;migrate.content=migrate.content.replace('from alembic.config import Config','from alembic.config import Config\nfrom alembic.script import ScriptDirectory').replace("if revision!='0002_selection':raise ValueError()","if revision!=ScriptDirectory.from_config(config).get_current_head():raise ValueError()");
 const manifest=JSON.parse(files['deployment/manifest.json']!.content);manifest.required_env.push('LEAVE_PEOPLE_ORIGIN','LEAVE_PEOPLE_SERVICE_KEY');manifest.public.paths.push('/api/v1/organizations/*/me/draft-context');files['deployment/manifest.json']!.content=JSON.stringify(manifest,null,2)+'\n';
 const group=JSON.parse(files['deployment/migration-group.example.json']!.content);group.compatibility_inputs.push('apps/leave/api/migrations/versions/0003_draft_context.py');files['deployment/migration-group.example.json']!.content=JSON.stringify(group,null,2)+'\n';
 files['api/runtime.env.example']!.content+='LEAVE_PEOPLE_ORIGIN=\nLEAVE_PEOPLE_SERVICE_KEY=\n';
 const web=JSON.parse(files['web/package.json']!.content);web.scripts['test:context']='node --test scripts/test-context.mjs';files['web/package.json']!.content=JSON.stringify(web,null,2)+'\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])files[path]!.content+='\nOptional api.leave-context.v1: protected read-only preparation context uses LEAVE_PEOPLE_ORIGIN and distinct LEAVE_PEOPLE_SERVICE_KEY. Controlled btree_gist setup precedes 0003 migration. No draft persistence, start/save/submission or administration API. Context read is an observation, never future write authority. Run test:context and scripts/prove-leave-context.mjs. Actual hosted/provider/device and full E1 remain open.\n';
}

/** E1 form metadata and controlled configuration; no draft persistence. */
function applyLeaveChoices(files:Record<string,ServiceFile>,load:(path:string)=>string){
 const seed=(path:string,source:string)=>{files[path]={content:load('choices/'+source),classification:'seed'};};
 for(const path of ['main.py','access_client.py','draft_choices.py','leave_operator.py','operator_cli.py','migrations/versions/0004_draft_choices.py','tests/test_draft_choices.py','tests/test_leave_operator.py'])seed('api/'+path,path);
 for(const path of ['src/api/leave.ts','src/DraftContext.tsx','src/DraftChoices.tsx','src/draft-input.ts','src/choice-selection.ts','src/choices-controller.ts'])seed('web/'+path,'web/'+path);
 files['web/scripts/test-choices.mjs']={content:load('choices/web/scripts/test-choices.mjs'),classification:'generated'};
 const modules=['draft_choices','leave_operator','operator_cli'];
 const pkg=files['api/package_production.py']!;pkg.content=pkg.content.replace("MANAGED={","MANAGED={"+modules.map(n=>"'"+n+"'").join(',')+",").replace("'uv.lock','draft_context.py'","'uv.lock',"+modules.map(n=>"'"+n+".py'").join(',')+",'draft_context.py'");
 files['deployment/Dockerfile']!.content=files['deployment/Dockerfile']!.content.replace('/binding/main.py',modules.map(n=>'/binding/'+n+'.py').join(' ')+' /binding/main.py');
 for(const name of ['Dockerfile.dockerignore','Migrations.Dockerfile.dockerignore'])files['deployment/'+name]!.content+=modules.map(n=>'!apps/leave/api/'+n+'.py').join('\n')+'\n';
 files['api/tools/prepare_roles.sql']!.content+='\n-- Choices protected setup; never grant owner membership to the operator.\nCREATE ROLE leave_command_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;\nCREATE ROLE leave_operator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;\nGRANT leave_command_owner TO leave_owner;\nGRANT USAGE,CREATE ON SCHEMA leave TO leave_command_owner;\nGRANT USAGE ON SCHEMA leave TO leave_operator;\n-- Revoke command_owner schema CREATE after controlled migration. Bootstrap principal\n-- and exact authorities through protected owner custody using an existing actor.\n';
 const manifest=JSON.parse(files['deployment/manifest.json']!.content);manifest.public.paths.push('/api/v1/organizations/*/draft-choices');files['deployment/manifest.json']!.content=JSON.stringify(manifest,null,2)+'\n';
 const group=JSON.parse(files['deployment/migration-group.example.json']!.content);group.compatibility_inputs.push('apps/leave/api/migrations/versions/0004_draft_choices.py');files['deployment/migration-group.example.json']!.content=JSON.stringify(group,null,2)+'\n';
 const web=JSON.parse(files['web/package.json']!.content);web.scripts['test:choices']='node --test scripts/test-choices.mjs';files['web/package.json']!.content=JSON.stringify(web,null,2)+'\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])files[path]!.content+='\nOptional api.leave-choices.v1 requires Context. GET draft-choices requires current own-read, reads explicit published metadata with scoped pagination and independent selected lookup. Restricted leave_operator commands create/archive through leave_command_owner functions and current mapped actor/command/org/type authority. Runtime SELECT only. Protect bootstrap and revoke schema CREATE after migration. Controls own canonical input-v1 in memory; D1/D2 supply persistence. No saved/submission claim or public administration endpoint. Run test:choices, tests/test_draft_choices.py, tests/test_leave_operator.py and source-bound prove-leave-choices.mjs. Actual guarded save/reopen remains D2 evidence.\n';
}

/** D1 persistence is an explicit additive Leave-only consumer of Choices. */
function applyLeaveDrafts(files:Record<string,ServiceFile>,load:(path:string)=>string){
 const seed=(path:string)=>{files[path]={content:load('drafts/'+path),classification:'seed'};};
 for(const path of ['api/main.py','api/access_client.py','api/draft_context.py','api/work_timezone.py','api/drafts.py','api/migrations/versions/0005_drafts.py','api/tests/test_drafts.py','web/src/App.tsx','web/src/api/leave.ts','web/src/DraftContext.tsx','web/src/MyLeave.tsx','web/src/draft-controller.ts','web/src/leave-controller.ts'])seed(path);
 files['api/command_fingerprint.py']={content:readFileSync(new URL('../templates/application/write-tools/command_fingerprint.py',import.meta.url),'utf8'),classification:'generated'};
 files['web/scripts/test-drafts.mjs']={content:load('drafts/web/scripts/test-drafts.mjs'),classification:'generated'};
 files['api/pyproject.toml']!.content=files['api/pyproject.toml']!.content.replace('"httpx==0.28.1"','"httpx==0.28.1", "rfc8785==0.1.4"');
 const modules=['drafts','command_fingerprint'];
 const pkg=files['api/package_production.py']!;pkg.content=pkg.content.replace("MANAGED={","MANAGED={"+modules.map(n=>"'"+n+"'").join(',')+",").replace("'uv.lock',","'uv.lock',"+modules.map(n=>"'"+n+".py'").join(',')+",");
 files['deployment/Dockerfile']!.content=files['deployment/Dockerfile']!.content.replace('/binding/main.py',modules.map(n=>'/binding/'+n+'.py').join(' ')+' /binding/main.py');
 for(const name of ['Dockerfile.dockerignore','Migrations.Dockerfile.dockerignore'])files['deployment/'+name]!.content+=modules.map(n=>'!apps/leave/api/'+n+'.py').join('\n')+'\n';
 const manifest=JSON.parse(files['deployment/manifest.json']!.content);manifest.public.paths.push('/api/v1/organizations/*/me/draft/start','/api/v1/organizations/*/drafts/*','/api/v1/organizations/*/operations/*');files['deployment/manifest.json']!.content=JSON.stringify(manifest,null,2)+'\n';
 const group=JSON.parse(files['deployment/migration-group.example.json']!.content);group.compatibility_inputs.push('apps/leave/api/migrations/versions/0005_drafts.py');files['deployment/migration-group.example.json']!.content=JSON.stringify(group,null,2)+'\n';
 const web=JSON.parse(files['web/package.json']!.content);web.scripts['test:drafts']='node --test scripts/test-drafts.mjs';files['web/package.json']!.content=JSON.stringify(web,null,2)+'\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])files[path]!.content+='\nOptional api.leave-drafts.v1 requires Choices. D1 adds atomic explicit start/resume, private current reads and compact retained outcomes under migration0005. Request draft_context_version=1 for the extended read; unversioned context stays compatible. My Leave owns Apply and read-only opening; D2 supplies editing. No save/discard/submission API or reservations. Scoped receipt replay precedes fresh generation/editability guards, with current authority and ownership. Dated writes guard timezone source/date through the two-second transaction; undated preservation has no profile prerequisite. Run test:drafts and prove-leave-drafts.mjs. Existing ADRs suffice; domain UI remains in Leave. Hosted/provider/device/full-E1 remain separate gates.\n';
}

/** D2-A adds guarded input replacement without changing the qualified D1 layer. */
function applyLeaveDraftInput(files:Record<string,ServiceFile>,load:(path:string)=>string){
 for(const path of ['api/main.py','api/drafts.py','api/migrations/versions/0006_draft_input_version.py','api/tests/test_drafts.py','api/tests/test_draft_input.py','web/src/api/leave.ts','web/src/draft-controller.ts'])files[path]={content:load('draft-input/'+path),classification:'seed'};
 files['web/scripts/test-draft-input.mjs']={content:load('draft-input/web/scripts/test-draft-input.mjs'),classification:'generated'};
 const group=JSON.parse(files['deployment/migration-group.example.json']!.content);group.compatibility_inputs.push('apps/leave/api/migrations/versions/0006_draft_input_version.py');files['deployment/migration-group.example.json']!.content=JSON.stringify(group,null,2)+'\n';
 const web=JSON.parse(files['web/package.json']!.content);web.scripts['test:draft-input']='node --test scripts/test-draft-input.mjs';files['web/package.json']!.content=JSON.stringify(web,null,2)+'\n';
 const manifest=JSON.parse(files['deployment/manifest.json']!.content);manifest.public.paths.push('/api/v1/organizations/*/drafts/*/input');files['deployment/manifest.json']!.content=JSON.stringify(manifest,null,2)+'\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])files[path]!.content+='\nOptional api.leave-draft-input.v1 requires D1. D2-A adds PUT complete input-v1 replacement, atomic revision/attribution/compact save receipts and command-specific client validation. Controlled compatible migration0006 closes the demonstrated alternate-write input-version gap without rewriting0005. Original ten-second preparation and two-second transaction include commit; fresh executions recheck HTTP authority/People outside locks. Preserve exact bounded text and inactive values; no choice lookup per save, editor/autosave/Close UI, discard or submission. D1-only generation retains its prior surface. Run test:draft-input, tests/test_draft_input.py and scripts/prove-leave-draft-input.mjs. Existing ADRs suffice; hosted/provider/device/full E1 remain open.\n';
}

/** D2-A adds guarded full input replacement; the D1-only layer stays qualified. */

/** D2-B opts into browser editing without changing predecessor seeds or API contracts. */
function applyLeaveDraftEditor(files:Record<string,ServiceFile>,load:(path:string)=>string){
 for(const path of ['access_client.py','people_client.py'])files['api/'+path]={content:load('draft-editor/api/'+path),classification:'seed'};
 files['api/tests/test_draft_context.py']!.content=load('context/tests/test_draft_context.py')+load('draft-editor/api/tests/test_draft_context_access.py');
 for(const path of ['src/DraftContext.tsx','src/draft-controller.ts','src/MyLeave.tsx','src/DraftChoices.tsx','src/choices-controller.ts','src/DraftEditor.tsx','src/draft-editor-controller.ts'])files['web/'+path]={content:load('draft-editor/web/'+path),classification:'seed'};
 files['web/scripts/test-draft-editor.mjs']={content:load('draft-editor/web/scripts/test-draft-editor.mjs'),classification:'generated'};
 const web=JSON.parse(files['web/package.json']!.content);web.scripts['test:draft-editor']='node --test --test-isolation=none scripts/test-draft-editor.mjs';files['web/package.json']!.content=JSON.stringify(web,null,2)+'\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])files[path]!.content+='\nOptional web.leave-draft-editor.v1 requires D2-A. D2-B owns exact input-v1 editing, serialized one-second idle/five-second continuous autosave, immutable bounded recovery, explicit saved-state review and safe Close/reopen. First-choice defaults require a matching fresh created start and revision; direct/resumed/restored nulls never default. Neutral task/date/status/exit controls live in ui-business; Leave owns scheduling, lifecycle and authority. Adopt only with exact --adopt-leave-draft-editor, preserving owner seeds. Fresh D2-B Access/People API seeds reuse exact HTTPX verified TLS contexts captured at process start with trust_env=False, while constructing and closing a fresh client for every current protected call. Existing owner API seeds are preserved on adoption and need deliberate owner updates; no automatic patch is claimed. Restart through controlled replacement after trust configuration changes. Run test:draft-editor and prove-leave-draft-editor.mjs. No calculation, submission, discard, custom durable browser recovery or full E1/hosted/provider/device acceptance. Existing ADRs suffice.\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md']){
  const testPath=path.startsWith('api/')?'tests/test_draft_context.py':'api/tests/test_draft_context.py';
  files[path]!.content+='\nThe current draft-editor seed checks Current Session and the combined Leave read and manage decision before People. Confirm the owner client when adopting the seed. Activate the additive Access endpoint before Leave. Roll back Leave before removing the Access endpoint. Verify the HTTP contract with '+testPath+'.\n';
 }
}

/** Composed initial editor data is an explicit additive variant; predecessor bytes stay intact. */
function applyLeaveEditorOpening(files:Record<string,ServiceFile>,load:(path:string)=>string){
 for(const path of ['api/main.py','api/drafts.py','api/tests/test_editor_opening.py','web/src/api/leave.ts','web/src/draft-controller.ts','web/src/DraftContext.tsx','web/src/DraftEditor.tsx','web/src/DraftChoices.tsx','web/src/choices-controller.ts'])files[path]={content:load('editor-opening/'+path),classification:'seed'};
 for(const name of ['test-editor-opening.mjs','test-drafts.mjs','test-draft-input.mjs','test-draft-editor.mjs'])files['web/scripts/'+name]={content:load('editor-opening/web/scripts/'+name),classification:'generated'};
 const web=JSON.parse(files['web/package.json']!.content);web.scripts['test:editor-opening']='node --test --test-isolation=none scripts/test-editor-opening.mjs';files['web/package.json']!.content=JSON.stringify(web,null,2)+'\n';
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md'])files[path]!.content+='\nOptional web.leave-editor-opening.v1 requires the existing editor. One current preparation composes read-only draft/background/options opening; options seed the exact editor generation without a mount read. Existing context/read/choices and save/Review contracts remain compatible. Adopt only with --adopt-leave-editor-opening, preserving owner seeds for deliberate owner updates. See e1-editor-opening.md and platform ADR-0066; API activates before consumer and consumer rolls back first. Run test:editor-opening and tests/test_editor_opening.py. No migration, shared-owner contract change or performance claim follows from composition.\n';
}

function applyLeaveOrganizationSwitch(files:Record<string,ServiceFile>,load:(path:string)=>string){
 const template='editor-opening/organization-switch/web/';
 for(const path of ['App.tsx','DraftContext.tsx','DraftEditor.tsx','draft-controller.ts','leave-controller.ts','leave-session.ts']){
  files['web/src/'+path]={content:load(template+'src/'+path),classification:'seed'};
 }
 files['web/scripts/test-entry.mjs']!.content+=load(template+'scripts/selection-switch.test.mjs');
 for(const path of ['AGENTS.md','SCAFFOLD.md','web/README.md']){
  files[path]!.content+='\nOptional web.leave-organization-switch.v1 requires web.leave-editor-opening.v1. The editor preserves the source draft before target selection. The target uses its own current audited acknowledgement, and a return checks source access afresh. Adopt with --adopt-leave-organization-switch and deliberately update the owner web seeds. Run test:entry and the builder organization-switch browser and generation tests. Native correctness and hosted/device evidence are scoped separately.\n';
 }
}


function applyLeaveDraftDiscard(files:Record<string,ServiceFile>,load:(path:string)=>string){
 const template='editor-opening/organization-switch/draft-discard/';
 for(const path of ['api/main.py','api/drafts.py','api/tests/test_draft_discard.py','api/tests/test_drafts.py','web/src/api/leave.ts','web/src/draft-editor-controller.ts','web/src/DraftContext.tsx','web/src/DraftEditor.tsx']){
  files[path]={content:load(template+path),classification:'seed'};
 }
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','api/README.md','web/README.md']){
  const test=path.startsWith('api/')?'tests/test_draft_discard.py':'api/tests/test_draft_discard.py';
  files[path]!.content+='\nOptional web.leave-draft-discard.v1 extends the organization-switch editor with explicit whole-draft discard. Current own-read and manage guard new commands and the committed operation UUID references immutable closure evidence. Adopt with --adopt-leave-draft-discard and deliberately update the existing owner seeds. Run '+test+' and the builder discard browser and generation tests. Use the existing controlled migration state. Native, hosted and device acceptance require their own evidence.\n';
 }
}

function applyLeaveDraftReturn(files:Record<string,ServiceFile>,load:(path:string)=>string){
 const template='editor-opening/organization-switch/draft-discard/draft-return/web/src/';
 for(const path of ['App.tsx','DraftChoices.tsx','DraftContext.tsx','DraftEditor.tsx','draft-controller.ts','draft-editor-controller.ts','leave-controller.ts','leave-session.ts']){
  files['web/src/'+path]={content:load(template+path),classification:'seed'};
 }
 for(const path of ['AGENTS.md','SCAFFOLD.md','web/README.md']){
  files[path]!.content+='\nOptional web.leave-draft-return.v1 resumes draft work after bounded SDK renewal and returns the same authorized account to the current saved draft after interactive Microsoft sign-in. The existing one-use OAuth flow carries only the account, organization and draft identity. Pending operation memory belongs to the live editor. Follow platform ADR-0032. Adopt with --adopt-leave-draft-return and deliberately update the existing owner seeds. Run test:auth, test:entry, and the builder session browser and draft-return generation tests. Hosted/provider/device evidence requires its own verification.\n';
 }
}
