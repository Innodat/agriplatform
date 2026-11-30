import {createHash} from 'node:crypto';
import {existsSync,lstatSync,readFileSync,writeSync} from 'node:fs';
import {dirname,isAbsolute,join,relative,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {renderPublicService} from './service-renderer.ts';
import {renderLeave} from './leave-renderer.ts';
import {renderReference} from './reference-renderer.ts';
import {renderOwnedWrite} from './owned-write-renderer.ts';
import {renderShell} from './shell-renderer.ts';
import {recipeSchema} from './recipe.ts';
import {installScaffold,preflightScaffold,recoverScaffold} from './scaffold-install.ts';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const fail=(code:string):never=>{writeSync(1,JSON.stringify({error:code})+'\n');process.exit(1);};
const args=process.argv.slice(2), values:Record<string,string>=Object.create(null);let mode='';let adoptLeaveContext=false;let adoptLeaveChoices=false;let adoptLeaveDrafts=false;let adoptLeaveDraftInput=false;let adoptLeaveDraftEditor=false;let adoptLeaveEditorOpening=false;let adoptLeaveOrganizationSwitch=false;let adoptLeaveDraftDiscard=false;let adoptLeaveDraftReturn=false;
for(let i=0;i<args.length;i++) {
 const flag=args[i]!;
 if(flag==='--adopt-leave-draft-return'){if(adoptLeaveDraftReturn)fail('arguments_invalid');adoptLeaveDraftReturn=true;continue;}
 if(flag==='--adopt-leave-draft-discard'){if(adoptLeaveDraftDiscard)fail('arguments_invalid');adoptLeaveDraftDiscard=true;continue;}
 if(flag==='--adopt-leave-organization-switch'){if(adoptLeaveOrganizationSwitch)fail('arguments_invalid');adoptLeaveOrganizationSwitch=true;continue;}
 if(flag==='--adopt-leave-editor-opening'){if(adoptLeaveEditorOpening)fail('arguments_invalid');adoptLeaveEditorOpening=true;continue;}
 if(flag==='--adopt-leave-draft-editor'){if(adoptLeaveDraftEditor)fail('arguments_invalid');adoptLeaveDraftEditor=true;continue;}
 if(flag==='--adopt-leave-draft-input'){if(adoptLeaveDraftInput)fail('arguments_invalid');adoptLeaveDraftInput=true;continue;}
 if(flag==='--adopt-leave-drafts'){if(adoptLeaveDrafts)fail('arguments_invalid');adoptLeaveDrafts=true;continue;}
 if(flag==='--adopt-leave-choices'){if(adoptLeaveChoices)fail('arguments_invalid');adoptLeaveChoices=true;continue;}
 if(flag==='--adopt-leave-context'){if(adoptLeaveContext)fail('arguments_invalid');adoptLeaveContext=true;continue;}
 if(flag==='--check'||flag==='--regenerate'){if(mode)fail('arguments_invalid');mode=flag;continue;}
 if(!['--config','--output'].includes(flag)||values[flag]||!args[i+1]||args[i+1]!.startsWith('--'))fail('arguments_invalid');
 values[flag]=args[++i]!;
}
if((adoptLeaveContext||adoptLeaveChoices||adoptLeaveDrafts||adoptLeaveDraftInput||adoptLeaveDraftEditor||adoptLeaveEditorOpening||adoptLeaveOrganizationSwitch||adoptLeaveDraftDiscard||adoptLeaveDraftReturn)&&mode!=='--regenerate'||[adoptLeaveContext,adoptLeaveChoices,adoptLeaveDrafts,adoptLeaveDraftInput,adoptLeaveDraftEditor,adoptLeaveEditorOpening,adoptLeaveOrganizationSwitch,adoptLeaveDraftDiscard,adoptLeaveDraftReturn].filter(Boolean).length>1)fail('arguments_invalid');
if(!values['--config']||!values['--output'])fail('arguments_invalid');
const cwd=process.env.npm_lifecycle_event==='generate'&&process.env.npm_package_name==='@platform/builder-cli'&&process.env.INIT_CWD?process.env.INIT_CWD:process.cwd();
const config=resolve(cwd,values['--config']), output=resolve(cwd,values['--output']);
function safe(path:string){let current='/';for(const segment of path.split('/').filter(Boolean)){current=join(current,segment);try{const stat=lstatSync(current);if(stat.isSymbolicLink()||(current!==path&&!stat.isDirectory()))fail('output_invalid');}catch(error){if((error as NodeJS.ErrnoException).code!=='ENOENT')throw error;}}}
let input:unknown;
try{safe(config);input=JSON.parse(readFileSync(config,'utf8'));}catch{fail('config_unreadable');}
try {
 const parsed=recipeSchema.safeParse(input);if(!parsed.success)fail('recipe_invalid');const recipe=parsed.data!;
 const declaredOwnerPath=recipe.deployment_manifest.slice(0,recipe.deployment_manifest.indexOf('/deployment/')); 
 const rel=relative(root,output);
 const ownerRoot=recipe.owner_kind==='service'?'services':'apps';
 const normal=rel===declaredOwnerPath;
 const disposable=rel.startsWith('platform/deployment/.local/')&&rel.endsWith('/'+declaredOwnerPath);
 if(isAbsolute(rel)||rel.startsWith('..')||(!normal&&!disposable))fail('output_invalid');
 const raw=values['--output']!;if(raw.includes('\\')||raw.split('/').some(part=>part==='.'||part==='..'))fail('output_invalid');
 safe(output);
 const overlaps=(a:string,b:string)=>a===b||a.startsWith(b+'/')||b.startsWith(a+'/');
 if(overlaps(output,config)||recipe.extensions.some(ext=>overlaps(output,resolve(root,ext.source))))fail('output_invalid');
 const manifest=join(output,'.generated-files.json');
 const pending=existsSync(join(output,'.scaffold-install-lock'))&&existsSync(join(output,'.scaffold-install-state'));
 if(mode==='--regenerate'&&!existsSync(manifest)&&!pending)fail('scaffold_manifest_invalid');
 if(mode!== '--check'&&mode!== '--regenerate'&&existsSync(manifest))fail('regenerate_required');
 const catalogue=JSON.parse(readFileSync(new URL('../schema/patterns-v1.json',import.meta.url),'utf8'));
 const publicService=recipe.owner_kind==='service'&&recipe.service!==undefined;
 const ownedWrite=recipe.owner_kind==='application'&&recipe.backend!==undefined;
 if(!publicService&&!ownedWrite&&(recipe.owner_kind!=='application'||recipe.patterns.length!==(recipe.launcher?5:4)||recipe.patterns.some(id=>!catalogue.patterns.some((entry:{id:string;status:string;qualification_scope?:string})=>entry.id===id&&entry.status==='qualified'&&entry.qualification_scope==='application-health-shell-only'))))fail('shell_unsupported');
 if(publicService&&(recipe.patterns.length!==5||recipe.patterns.some(id=>!catalogue.patterns.some((entry:{id:string;status:string;service_qualification_scope?:string})=>entry.id===id&&entry.status==='qualified'&&entry.service_qualification_scope==='service-health-postgresql-hooks-only'))))fail('shell_unsupported');
 const leave=ownedWrite&&recipe.patterns.includes('web.leave-entry.v1');
 const reference=ownedWrite&&recipe.patterns.includes('web.reference-records.v1');
 if(leave&&!catalogue.patterns.some((entry:{id:string;status:string;qualification_scope?:string})=>entry.id==='web.leave-entry.v1'&&entry.status==='qualified'&&entry.qualification_scope==='leave-authorized-entry-only'))fail('shell_unsupported');
 if(reference&&!catalogue.patterns.some((entry:{id:string;status:string})=>entry.id==='web.reference-records.v1'&&entry.status==='qualified'))fail('shell_unsupported');
 if(ownedWrite&&!leave&&(recipe.patterns.length!==(reference?(recipe.launcher?9:8):6)||!recipe.patterns.includes('api.owned-create-read.v1')||!catalogue.patterns.some((entry:{id:string;status:string;qualification_scope?:string})=>entry.id==='api.owned-create-read.v1'&&entry.status==='qualified'&&entry.qualification_scope==='reference-owned-create-read-only')))fail('shell_unsupported');
 const files=leave?renderLeave(recipe,root,existsSync(manifest)):reference?renderReference(recipe,root,existsSync(manifest)):ownedWrite?renderOwnedWrite(recipe,root,existsSync(manifest)):publicService?renderPublicService(recipe,root,existsSync(manifest)):renderShell(recipe,root,existsSync(manifest));
 if (files['web/scripts/report-progress.mjs']) {
  const webPackage = files['web/package.json']!;
  const manifest = JSON.parse(webPackage.content);
  for (const [name, command] of Object.entries(manifest.scripts)) {
   if (name === 'build' || name === 'type-check' || name.startsWith('test:')) {
    const stage = name === 'build' ? 'development' : 'testing';
    const check = name.replace(/^test:/, '');
    manifest.scripts[name] = `node scripts/report-progress.mjs ${stage} ${check} -- ${command}`;
   }
  }
  webPackage.content = JSON.stringify(manifest, null, 2) + '\n';
 }
 if([...recipe.sources,...recipe.contracts].some(ref=>Object.keys(files).some(path=>overlaps(resolve(root,ref),join(output,path)))))fail('output_invalid');
 const hash=(value:string)=>createHash('sha256').update(value).digest('hex');
 const identity={generator:'builder-v1',template:leave?'leave-entry-v1':reference?'reference-v1':ownedWrite?'owned-write-v1':publicService?'service-v1':'shell-v1',recipe:hash(JSON.stringify(recipe)),source:hash(JSON.stringify(files))};
 const extensions={repositoryRoot:root,declarations:recipe.extensions};
 if(mode==='--check')preflightScaffold(output,files,identity,extensions,adoptLeaveContext,adoptLeaveChoices,adoptLeaveDrafts,adoptLeaveDraftInput,adoptLeaveDraftEditor,adoptLeaveEditorOpening,adoptLeaveOrganizationSwitch,adoptLeaveDraftDiscard,adoptLeaveDraftReturn);
 else {
  // Recovery is explicit through regeneration and retains the existing installer's safeguards.
  if(mode==='--regenerate'&&(existsSync(join(output,'.scaffold-install-lock'))||existsSync(join(output,'.scaffold-install-state'))))recoverScaffold(output,identity);
  preflightScaffold(output,files,identity,extensions,adoptLeaveContext,adoptLeaveChoices,adoptLeaveDrafts,adoptLeaveDraftInput,adoptLeaveDraftEditor,adoptLeaveEditorOpening,adoptLeaveOrganizationSwitch,adoptLeaveDraftDiscard,adoptLeaveDraftReturn);
  installScaffold(output,files,identity,undefined,extensions,adoptLeaveContext,adoptLeaveChoices,adoptLeaveDrafts,adoptLeaveDraftInput,adoptLeaveDraftEditor,adoptLeaveEditorOpening,adoptLeaveOrganizationSwitch,adoptLeaveDraftDiscard,adoptLeaveDraftReturn);
 }
 console.log(JSON.stringify({generation_ready:true,status:mode==='--check'?'checked':'generated',owner_id:recipe.owner_id}));
}catch(error){fail(error instanceof Error&&/^(?:scaffold_[a-z_]+|recipe_invalid|shell_unsupported)$/.test(error.message)?error.message:'generation_failed');}
