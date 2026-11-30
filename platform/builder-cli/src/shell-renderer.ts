import {readFileSync} from 'node:fs';
import {recipeSchema, validateRecipe} from './recipe.ts';
import {renderHttpFiles, type ServiceFile} from './service-renderer.ts';
export const shellPatterns = ['api.owner-http.v1','web.react-shell.v1','errors.safe-envelope.v1','saving.none.v1'];
/** Bounded public composition. Candidate Auth, write and offline helpers stay internal. */
export function renderShell(input: unknown, root: string, allowAbsentExtensions = false): Record<string,ServiceFile> {
 if(!validateRecipe(input,root,allowAbsentExtensions)) throw new Error('recipe_invalid');
 const recipe=recipeSchema.parse(input);
 if(recipe.owner_kind!=='application'||!recipe.display_name||!recipe.local||recipe.patterns.length!==(recipe.launcher?5:4)||shellPatterns.some(id=>!recipe.patterns.some(p=>p===id)))throw new Error('shell_unsupported');
 const files:Record<string,ServiceFile>={};
 const load=(path:string)=>readFileSync(new URL(`../templates/${path}`,import.meta.url),'utf8').replaceAll('{{OWNER}}',recipe.owner_id);
 const add=(path:string,content:string,classification:'generated'|'seed'='generated')=>{files[path]={content,classification};};
 for(const [path,file] of Object.entries(renderHttpFiles(recipe.owner_id)))add(`api/${path}`,file.content,file.classification);
 for(const path of ['index.html','package.json','tsconfig.json','src/App.tsx','src/api/health.ts','src/main.tsx','src/styles.css','scripts/test-health.mjs','scripts/browser-smoke.mjs','scripts/proof-support.mjs']) {
  add(`web/${path}`,load(`application/web/${path}`),['src/App.tsx','src/api/health.ts','src/main.tsx','src/styles.css'].includes(path)?'seed':'generated');
 }
 add('web/scripts/report-progress.mjs', load('application/web/scripts/report-progress.mjs')
  .replace('{{APPLICATION}}', recipe.deployment_manifest.split('/')[1]!));
 files['web/src/App.tsx']!.content=files['web/src/App.tsx']!.content.replace(`<span className="brand">${recipe.owner_id}</span>`,`<span className="brand">${recipe.display_name}</span>`);
 files['web/index.html']!.content=files['web/index.html']!.content.replace(`<title>${recipe.owner_id}</title>`,`<title>${recipe.display_name}</title>`);
 if(recipe.launcher){
  add('web/src/launcher-session.ts',load('application/web/src/launcher-session.ts'),'seed');
  add('web/src/Launcher.tsx',load('application/web/src/Launcher.tsx').replace('{{DIRECTORY_ORIGIN}}',JSON.stringify(recipe.launcher.directory_origin)));
  files['web/src/App.tsx']!.content=files['web/src/App.tsx']!.content.replace("import {getHealth}","import {Launcher} from './Launcher';\nimport {getHealth}").replace('<header>','<header><Launcher/>');
 }
 const pkg=JSON.parse(files['web/package.json']!.content);
 if(recipe.launcher){pkg.dependencies['@platform/ui-business']='0.1.0';pkg.dependencies['@platform/app-directory-client']='0.1.0';}
 delete pkg.scripts['test:auth'];delete pkg.scripts['test:local-storage'];pkg.scripts.dev='vite';
 add('web/package.json',JSON.stringify(pkg,null,2)+'\n');
 add('web/vite.config.ts',load('shell/vite.config.ts'));
 add('api/start.py',load('shell/start.py'));
 add('local.json',JSON.stringify(recipe.local,null,2)+'\n','seed');
 add('local.example.json',JSON.stringify(recipe.local,null,2)+'\n');
 add('api/migrations/versions/.gitkeep','');
 add('api/migrations/README.md',`# Controlled owner migrations\n\nOwner: ${recipe.owner_id}. No revisions or business tables exist. Apply future migrations through a controlled release before activation, never on startup. Follow platform ADR-0020 and platform/docs/development/migration-verification.md.\n`);
 add('SCAFFOLD.md',`# ${recipe.display_name}\n\nGenerated health shell only: no Auth, business data, saving, or service admission.\n\nUse Node 26.11.1/npm 12.2.0/Python 3.15.0/uv 0.13.1. Web dependencies use the repository root workspace lock; never create a web lock. Add this owner's web workspace to the root manifest/lock in the owning delivery item.\n\nSee web/README.md and api/README.md for actual commands. local.json is explicit loopback-only development configuration; local.example.json is its initial example.\n\nControlled migrations are empty and never run during API startup. Generated files belong to their templates; owner seeds and imported extensions are preserved on regeneration.\n`);
 add('web/README.md',`# Setup and run\n\n1. Add this web package to the repository root workspace and update its shared root lock, then run npm ci from the repository root. Never create a nested web lock.\n2. From this owner's api directory run uv lock --python 3.15.0, uv sync --frozen --group test, then uv run --frozen python export_openapi.py. Keep the API's independent uv.lock.\n3. From the repository root run npm run api:generate --workspace @scaffold/${recipe.owner_id}-web, then npm run api:check --workspace @scaffold/${recipe.owner_id}-web.\n4. Run npm run test:client --workspace @scaffold/${recipe.owner_id}-web, npm run type-check --workspace @scaffold/${recipe.owner_id}-web and npm run build --workspace @scaffold/${recipe.owner_id}-web.\n5. Start the API from its directory with uv run --frozen python start.py, then from the repository root run npm run dev --workspace @scaffold/${recipe.owner_id}-web. Both read the explicit local.json configuration.\n`);
 add('api/README.md',`# API commands\n\nFrom this api directory: uv lock --python 3.15.0; uv sync --frozen --group test; uv run --frozen python export_openapi.py; uv run --frozen pytest; uv run --frozen python start.py. Keep this owner's independent uv.lock. Startup reads ../local.json and fails with local_config_invalid for invalid input, with no production fallback. No database, migration or deployment credential is used.\n`);
 add('AGENTS.md',`# ${recipe.display_name} owner guidance\n\nFollow repository AGENTS.md and the authoritative sources/contracts below. Use the commands in SCAFFOLD.md, web/README.md and api/README.md. Owner DTO/routes and UI seeds are create-once code; generated clients belong to platform/api-client. Never hand-edit generated files.\n\n${[...recipe.sources,...recipe.contracts].map(ref=>'- '+ref).join('\n')}\n`);
 const progressGuidance = '\nThe generated web Build and Test commands record their execution in the app’s Builder Studio files when run in this checkout. Declare `application` and the exact `story_key` in the BMAD spec. When a check belongs to that story, set `STUDIO_PROGRESS_STORY` to the same key. See platform/builder-studio/README.md for the scope and release conventions.\n';
 for (const path of ['SCAFFOLD.md', 'AGENTS.md', 'web/README.md']) files[path]!.content += progressGuidance;
 if(recipe.launcher){
  const guidance='\nOptional web.app-launcher.v1 composes current Directory navigation. The create-once web/src/launcher-session.ts adapter defaults to anonymous and grants no authentication. Bind it to the host session in E1-REF/A1; fixture sessions are test inputs only. Directory discovery never authorizes a destination action. Existing App.tsx seeds retain owner edits on regeneration; manually compose Launcher there when adopting into an existing owner shell. Follow platform/docs/architecture/contracts/application-admission-and-discovery.md.\n';
  for(const path of ['SCAFFOLD.md','AGENTS.md','web/README.md'])files[path]!.content+=guidance;
 }
 add('generation-inputs.json',JSON.stringify({generator:'builder-shell-v1',template:'shell-v1',recipe},null,2)+'\n');
 return files;
}
