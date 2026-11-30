import {readFileSync} from 'node:fs';
import {recipeSchema,validateRecipe} from './recipe.ts';
import {renderOwnedWrite} from './owned-write-renderer.ts';
import {renderAuthPattern} from './auth-pattern.ts';
import type {ServiceFile} from './service-renderer.ts';
/** Internal candidate composition until native proof qualifies public dispatch. */
export function renderReference(input:unknown,root:string,allowAbsentExtensions=false):Record<string,ServiceFile>{
 if(!validateRecipe(input,root,allowAbsentExtensions))throw new Error('recipe_invalid');
 const recipe=recipeSchema.parse(input);
 if(!recipe.backend||recipe.owner_id!=='reference'||!recipe.patterns.includes('web.reference-records.v1'))throw new Error('shell_unsupported');
 const files=renderOwnedWrite(recipe,root,allowAbsentExtensions);
 const put=(path:string,content:string,classification:'generated'|'seed'='generated')=>{files[path]={content,classification};};
 const load=(path:string)=>readFileSync(new URL('../templates/application/reference/'+path,import.meta.url),'utf8');
 for(const path of ['reference_entry.py','tests/test_reference_entry.py'])put('api/'+path,load(path),'seed');
 files['api/main.py']!.content=files['api/main.py']!.content.replace('    tasks=set()','    from reference_entry import entry_router\n    app.include_router(entry_router(access))\n    tasks=set()');
 for(const path of ['src/App.tsx','src/styles.css','src/reference-session.ts','src/auth-provider-transport.ts','src/reference-controller.ts','src/api/reference.ts'])put('web/'+path,load('web/'+path),'seed');
 put('.gitignore','# Local owner environments and proof dependency links are never source artifacts.\n/api/.venv\n/web/node_modules\n/web/dist\n**/__pycache__/\n**/.pytest_cache/\n','seed');
 put('web/scripts/test-reference.mjs',load('web/scripts/test-reference.mjs'));
 const journey=readFileSync(new URL('../scripts/reference-browser.mjs',import.meta.url),'utf8');
 const outcome=readFileSync(new URL('../scripts/reference-proof-outcome.mjs',import.meta.url),'utf8');
 put('web/scripts/browser-smoke.mjs','// GENERATED Reference browser verification; update its owning runner.\n'+journey.replace('const expectsLauncher=true;','const expectsLauncher='+recipe.patterns.includes('web.app-launcher.v1')+';').replace("import {finishBrowserProof} from './reference-proof-outcome.mjs';",outcome));
 Object.assign(files,renderAuthPattern());
 const tsconfig=JSON.parse(files['web/tsconfig.json']!.content);tsconfig.compilerOptions.allowImportingTsExtensions=true;put('web/tsconfig.json',JSON.stringify(tsconfig,null,2)+'\n');
 const pkg=JSON.parse(files['web/package.json']!.content);pkg.dependencies['@supabase/supabase-js']='2.117.3';pkg.scripts['test:auth']='node --test scripts/test-auth-lifecycle.mjs';pkg.scripts['test:reference']='node --test scripts/test-reference.mjs';put('web/package.json',JSON.stringify(pkg,null,2)+'\n');
 if(recipe.launcher){
  files['web/src/Launcher.tsx']!.content=files['web/src/Launcher.tsx']!.content.replace('baseUrl:', 'baseUrl:import.meta.env.VITE_REFERENCE_DIRECTORY_ORIGIN ?? ');
  put('web/src/launcher-session.ts',load('web/src/launcher-session.ts'),'seed');
  files['web/README.md']!.content=files['web/README.md']!.content.replace(/Optional web\.app-launcher\.v1[^\n]*/, 'Optional web.app-launcher.v1 already uses the current admitted referenceSession through its owner adapter. The shared launcher rechecks Directory discovery; each destination API independently rechecks current authority. Owner session and organization transitions mask superseded results.');
  files['web/src/App.tsx']!.content=files['web/src/App.tsx']!.content.replace('// {{LAUNCHER_IMPORT}}',"import {Launcher} from './Launcher';").replace('{/* {{LAUNCHER_COMPONENT}} */}','<Launcher/>');
 }
 const packaging=files['api/package_production.py']!;packaging.content=packaging.content.replace("MANAGED={","MANAGED={'reference_entry',").replace("'uv.lock','contracts.py'","'uv.lock','reference_entry.py','contracts.py'");
 files['deployment/Dockerfile']!.content=files['deployment/Dockerfile']!.content.replace('/binding/contracts.py','/binding/reference_entry.py /binding/contracts.py');
 for(const name of ['Dockerfile.dockerignore','Migrations.Dockerfile.dockerignore'])files['deployment/'+name]!.content+='!apps/reference/api/reference_entry.py\n';
 const guide=`\nAuthenticated Reference profile: ordinary Supabase password sign-in uses explicit public VITE_REFERENCE_AUTH_URL and VITE_REFERENCE_AUTH_ANON_KEY, with reference.auth.v1 session storage. Optional VITE_REFERENCE_DIRECTORY_ORIGIN selects a validated Directory origin; publish only the actual available target and allow its explicit frontend CORS origin. Configure the synthetic local provider only for native fixtures. Missing/invalid settings fail visibly; never supply server keys to web configuration. All business requests go through Reference API. GET /v1/me/organizations forwards current bearer plus server-only Reference key to fixed Access discovery; every create/read/lookup independently rechecks authority.\n\nCreate example is an explicit initial create, not a draft or Submit. Unknown outcomes retain one exact label and operation UUID in memory. Check result/Retry reuse that operation; unresolved never means rollback. Session/token/account/organization transitions clear visible input/results and cancel superseded work. No reload or unsent-input survival promise. Native REF proves synthetic password sign-in. Hosted Reference delivery remains E1-VERIFY; the actual Leave Entra callback/device journey belongs to E1-A1.\n\nRun web test:reference and test:auth, API pytest, OpenAPI export then api:generate/api:check, type-check/build. Run platform/builder-cli/scripts/prove-reference.mjs with protected fixture references for maintained and fresh generated browser/Auth/API/Access/DB proof. Unit mocks are not native authorization evidence.\n\nImpacts: bounded Reference scaffold composition; shared Auth/launcher reuse with owner-local form/picker; generated owner guidance; setup/proof documentation; existing accepted ADRs suffice. API controlled migrations/package rules above remain binding.\n`;
 files['SCAFFOLD.md']!.content=files['SCAFFOLD.md']!.content.replace('existing web remains health only. No Leave domain, employment requirement or browser implementation.','web composes ordinary Auth and owner create/read. No Leave domain or employment requirement.').replace('Shared UI: none.','Shared UI: reuse neutral Auth lifecycle and optional launcher.').replace('E1-REF owns later browser behavior.','E1-REF owns browser behavior.');
 for(const path of ['AGENTS.md','api/AGENTS.md','SCAFFOLD.md','web/README.md'])files[path]!.content+=guide;
 for(const path of ['AGENTS.md','api/AGENTS.md'])files[path]!.content=files[path]!.content.replace('health web is not authenticated acceptance.','authenticated native browser proof remains a separate verification gate.');
 files['web/README.md']!.content+='\nReference test:browser executes the actual Reference browser journey. It requires a protected current fixture from scripts/reference_native_fixture.py and its running synthetic local Auth, Access, Directory and Reference services. Set REFERENCE_BROWSER_FIXTURE to that private browser configuration path (or pass the path as an argument); never place fixture credentials in source or ordinary environment files. The guarded native runner invokes this generated script for both targets. Running without the fixture fails; health-shell assertions and fabricated Auth are not used.\n';
 put('generation-inputs.json',JSON.stringify({generator:'builder-reference-v1',template:'reference-v1',recipe},null,2)+'\n');
 return files;
}
