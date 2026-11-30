import { readFileSync } from 'node:fs';
import { validateRecipe, recipeSchema } from './recipe.ts';

export type ServiceFile = { classification: 'seed' | 'generated'; content: string };
const templates = [
  ['main.py', 'seed'], ['export_openapi.py', 'seed'], ['safe_errors.py', 'generated'], ['pyproject.toml', 'generated'],
  ['tests/test_runtime.py', 'generated'], ['README.md', 'generated'], ['AGENTS.md', 'generated'],
] as const;
// Internal candidate renderer only. Literal substitution, no template execution or writes.
export function renderService(input: unknown, root: string): Record<string, ServiceFile> {
  if (!validateRecipe(input, root)) throw new Error('service_bootstrap_unsupported');
  const recipe = recipeSchema.parse(input);
  if (recipe.owner_kind !== 'service' || recipe.extensions.length !== 0) throw new Error('service_bootstrap_unsupported');
  return renderHttpFiles(recipe.owner_id);
}

// Shared HTTP templates only; candidate callers validate their own complete recipes.
export function renderHttpFiles(owner: string): Record<string, ServiceFile> {
  return Object.fromEntries(templates.map(([path, classification]) => [path, {
    classification,
    content: readFileSync(new URL(`../templates/service/${path}`, import.meta.url), 'utf8')
      .replaceAll('{{OWNER}}', owner)
      .replaceAll('{{PACKAGE_NAME}}', owner.replaceAll('_', '-').replace(/-+$/u, '')),
  }]));
}

/** Public PostgreSQL service composition; candidate bootstrap output stays unchanged. */
export function renderPublicService(input:unknown, root:string, allowAbsentExtensions=false):Record<string,ServiceFile> {
 if(!validateRecipe(input,root,allowAbsentExtensions))throw new Error('recipe_invalid');
 const recipe=recipeSchema.parse(input);
 if(recipe.owner_kind!=='service'||!recipe.service)throw new Error('shell_unsupported');
 const files:Record<string,ServiceFile>={};
 const ownerPath=recipe.deployment_manifest.slice(0,recipe.deployment_manifest.indexOf('/deployment/'));
 const subst=(s:string)=>s.replaceAll('{{OWNER}}',recipe.owner_id).replaceAll('{{ENV}}',recipe.owner_id.toUpperCase()).replaceAll('{{OWNER_PATH}}',ownerPath).replaceAll('{{PACKAGE_NAME}}',recipe.owner_id.replaceAll('_','-').replace(/-+$/u,''));
 const add=(path:string,content:string,classification:'seed'|'generated'='generated')=>{files[path]={content,classification};};
 for(const [path,file] of Object.entries(renderHttpFiles(recipe.owner_id)))if(!['README.md','AGENTS.md'].includes(path))add(path,file.content,file.classification);
 for(const path of ['caller_context.py','outbound_http.py','runtime_database.py','start.py','migrate.py','pyproject.toml','alembic.ini','migrations/env.py','migrations/script.py.mako','migrations/versions/0001_baseline.py','tests/test_service_contracts.py','package_production.py','verify_bundle.py','tests/test_packaging.py','deployment/Dockerfile','deployment/Migrations.Dockerfile'])add(path,subst(readFileSync(new URL(`../templates/public-service/${path}`,import.meta.url),'utf8')),(path.startsWith('migrations/')||path==='pyproject.toml')?'seed':'generated');
 if (recipe.owner_id === 'people') {
   const outbound = files['outbound_http.py']!;
   outbound.content = outbound.content.replace(
     "url.scheme == 'https' or",
     "url.scheme == 'https' or self.origin == 'http://access:8000' or",
   );
   const database = files['runtime_database.py']!;
   database.content = database.content.replace(
     "        url = make_url(value)\n        if url.drivername != 'postgresql+psycopg' or url.username != 'people_runtime' or url.query: raise ValueError()",
     '        url = validated_url(value)',
   ) + `

def validated_url(value):
    """Restricted People login with optional bounded TLS settings."""
    url = make_url(value)
    if url.drivername != 'postgresql+psycopg' or url.username != 'people_runtime':
        raise ValueError('people_database_configuration_invalid')
    if url.query:
        if set(url.query) - {'sslmode', 'connect_timeout'} or url.query.get('sslmode') not in ('require', 'verify-full'):
            raise ValueError('people_database_configuration_invalid')
        timeout = url.query.get('connect_timeout')
        if timeout is not None and (not isinstance(timeout, str) or not timeout.isascii()
                                    or not timeout.isdecimal() or not 1 <= int(timeout) <= 10):
            raise ValueError('people_database_configuration_invalid')
    return url
`;
 }
 for(const [target,template] of [['owned_migration.py','database-tools/owned_migration.py'],['tests/test_owned_migration.py','database-tools/test_owned_migration.py'],['native_migration_checks.py','native-database-tools/native_migration_checks.py'],['tests/test_native_migration_checks.py','native-database-tools/test_native_migration_checks.py']])add(target!,readFileSync(new URL(`../templates/application/${template}`,import.meta.url),'utf8'));
 add('.dockerignore',readFileSync(new URL('../templates/public-service/deployment/dockerignore',import.meta.url),'utf8'));
 add('local.json',JSON.stringify({api_origin:recipe.service.api_origin},null,2)+'\n','seed');
 add('local.example.json',JSON.stringify({api_origin:recipe.service.api_origin},null,2)+'\n');
 const env=recipe.owner_id.toUpperCase();
 add('deployment/manifest.json',JSON.stringify({id:recipe.owner_id.replaceAll('_','-'),depends_on:[],dockerfile:ownerPath+'/deployment/Dockerfile',env_file:recipe.owner_id.replaceAll('_','-')+'.env',health_path:'/health',migration:{owner:recipe.owner_id,config:ownerPath+'/alembic.ini',url_env:env+'_MIGRATION_DATABASE_URL',role:recipe.owner_id+'_migrator'},required_env:[env+'_DATABASE_URL'],database_roles:{[env+'_DATABASE_URL']:recipe.owner_id+'_runtime'},smoke_env:{[env+'_DATABASE_URL']:`postgresql+psycopg://${recipe.owner_id}_runtime:fixture@localhost/fixture`},smoke_artifacts:[]},null,2)+'\n');
 const imageInputs=['main.py','safe_errors.py','caller_context.py','outbound_http.py','runtime_database.py','start.py','local.json','migrate.py','owned_migration.py','alembic.ini','migrations/**','pyproject.toml','uv.lock','verify_bundle.py','runtime-bundle/**'];
 for(const filename of ['Dockerfile.dockerignore','Migrations.Dockerfile.dockerignore'])add('deployment/'+filename,'**\n!services/\n!'+ownerPath+'/\n'+imageInputs.map(path=>'!'+ownerPath+'/'+path).join('\n')+'\n','seed');
 add('deployment/migration-group.example.json',JSON.stringify({id:recipe.owner_id.replaceAll('_','-')+'-owned',dockerfile:ownerPath+'/deployment/Migrations.Dockerfile',env_file:recipe.owner_id.replaceAll('_','-')+'-migrations.env',owners:[recipe.owner_id],compatibility_inputs:['migrate.py','owned_migration.py','alembic.ini','migrations/env.py','migrations/script.py.mako','migrations/versions/0001_baseline.py','pyproject.toml','uv.lock','runtime-bundle/provenance.json'].map(path=>ownerPath+'/'+path)},null,2)+'\n');
 add('runtime.env.example',`${env}_DATABASE_URL=\n# Supply only this owner's restricted runtime credential outside source/image.\n`);
 add('migration.env.example',`${env}_MIGRATION_DATABASE_URL=\n# Controlled release credential; never provide it to API/container startup.\n`);
 add('AGENTS.md',`# ${recipe.owner_id} service guidance\n\nFollow repository AGENTS.md, BMAD and platform ADRs0020/0022/0023/0031/0053/0059. Use SCAFFOLD.md commands. Health only; caller hooks are fail-closed integration points, not Access qualification. Owner routes/migrations/extensions are create-once seeds. Never hand-edit generated files.\n\n${[...recipe.sources,...recipe.contracts].map(ref=>'- '+ref).join('\n')}\n`);
 add('SCAFFOLD.md',`# ${recipe.owner_id} internal service\n\nHealth only; no browser, grants, business objects or domain routes. Independent Python3.15.0/uv0.13.1 owner. From this directory run:\n\n    uv lock --python 3.15.0\n    uv sync --frozen --group test\n    uv run --frozen pytest\n    uv run --frozen python start.py\n\nKeep the independent uv.lock. Startup reads explicit loopback local.json and never migrates. No database credential is needed for public health. runtime_database.runtime_engine loads only ${env}_DATABASE_URL when an owner explicitly uses persistence. Caller verification must be injected through app.state.caller_verifier; raw headers confer no authority. Typed verified user/scope is an integration contract only. OwnerDependency requires an explicit owner-specific credential and bounded total wait. get_json may explicitly forward a VerifiedCaller with its matching expected VerifiedScope; dicts, missing context halves and wrong typed scopes refuse before HTTP. Receiving owners verify service credentials before interpreting forwarded assertions and recheck their own authorization. These integration hooks do not qualify domain/provider admission. Never wait on external services under write locks.\n\nProvision PostgreSQL17 schema ${recipe.owner_id} owned by ${recipe.owner_id}_migrator; separate restricted LOGIN roles ${recipe.owner_id}_runtime and ${recipe.owner_id}_operator. No role is a database owner, administrator, or member of the migrator. Runtime/operator cannot CREATE in owned/foreign schemas or read/change the private ledger. Do not grant default table privileges on the ledger. Setup is an explicit operator prerequisite, not startup.\n\nLoad ${env}_MIGRATION_DATABASE_URL explicitly from protected operator storage and run uv run --frozen python migrate.py as a controlled release before activation. Empty baseline creates only owner Alembic history; no business tables/RLS proof. Failures block activation and require reconciliation; never automatically downgrade. platform/deployment/release.py remains the release coordinator. Manifest is an isolated adapter input, not production registration.\n\nFor a container, run the generated packaging command with explicit absolute selected tool/cache inputs: python package_production.py --python /selected/python/bin/python3.15 --uv /selected/uv --cache /explicit/cache --owner-import custom (repeat --owner-import for each required import, omit if none). Use the selected Python3.15 executable to invoke it. It checks Python3.15.0/uv0.13.1, uses the frozen owner lock offline with production-only dependencies, preserves failed artifacts and refuses an existing runtime-bundle. No runtime or migrator environment is inherited. Bundle provenance binds owner pyproject/lock, source files and all packaged files and is verified in both image builds; after inputs change, explicitly archive the existing bundle to a unique retained path and rebuild in this same owner output: mv runtime-bundle runtime-bundle.archive-<unique-run-id>, then repeat the packaging command. Never delete the previous bundle or failed .production-package-* work. Record both identities. Packaging maintains deployment/Dockerfile.dockerignore and deployment/Migrations.Dockerfile.dockerignore as owner seeds with exact safe selected source paths. Their build contexts bind selected raw imports in the discarded verification stage; regeneration preserves these updates. Only Python source imports are allowed, and framework/module collisions refuse. Owner imports cannot collide with managed modules. Then build from the containing repository/isolated root using this owner’s deployment/Dockerfile. Its COPY paths match the existing release build adapter. Build deployment/Migrations.Dockerfile separately from that same root for the controlled migration group. deployment/migration-group.example.json declares the actual group inputs; its uv.lock compatibility input becomes available only after the documented independent locked install. Neither example registers production. The immutable carrier does not supply the runtime. Run non-root, read-only, cap-drop ALL, no-new-privileges and bounded tmpfs; provide runtime environment outside the image, never migrator credentials.\n\nCreate ordinary revisions explicitly with uv run --frozen alembic -c alembic.ini revision -m "describe change"; inspect and qualify the owned migration before controlled upgrade. No revision runs at startup.\n\nTemplates own generated files. pyproject.toml, main.py, migrations and explicit imports are owner code; regeneration preserves their edits/additions/deletions. README.md and existing docs remain owner-controlled.\n`);
 add('generation-inputs.json',JSON.stringify({generator:'builder-service-v1',template:'service-v1',recipe},null,2)+'\n');
 return files;
}
