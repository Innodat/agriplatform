/** Two public generated shells, installed from an isolated extension of the root lock. */
import {spawn,spawnSync} from 'node:child_process';
import {createServer as netServer} from 'node:net';
import {cpSync,existsSync,globSync,mkdirSync,mkdtempSync,lstatSync,readFileSync,writeFileSync} from 'node:fs';
import {dirname,join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {chromium,expect} from '@playwright/test';
import {qualifyWebDependencies} from './application-dependency-proof.mjs';
const root=fileURLToPath(new URL('../../../',import.meta.url)),node=process.execPath;
const npm=process.env.SCAFFOLD_NPM,python=process.env.SCAFFOLD_PYTHON;
assert.ok(npm&&python,'explicit_tools_required');
const parent=join(root,'platform/deployment/.local/e1-launcher-generated');mkdirSync(parent,{recursive:true});
const proof=mkdtempSync(join(parent,'proof-')),copy=join(proof,'root');mkdirSync(copy);
const record={status:'incomplete',scope:'optional-public-launcher-no-Auth',commands:[],targets:[],sources:{}};
const digest=bytes=>createHash('sha256').update(bytes).digest('hex');
function save(){writeFileSync(join(proof,'proof.json'),JSON.stringify(record,null,2)+'\n');}
function run(label,command,args,cwd=root){const result=spawnSync(command,args,{cwd,encoding:'utf8',timeout:180000,env:{...process.env,PATH:dirname(node)+':'+process.env.PATH,NPM_CONFIG_CACHE:process.env.SCAFFOLD_NPM_CACHE??'/home/ck/.npm',NPM_CONFIG_AUDIT:'false',NPM_CONFIG_FUND:'false',PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD:'1'}});writeFileSync(join(proof,label+'.log'),(result.stdout??'')+(result.stderr??''));record.commands.push({label,command:[command,...args],exit_code:result.status,signal:result.signal});save();assert.equal(result.status,0,label);return result.stdout;}
function source(path){const input=join(root,path),dest=join(copy,path);mkdirSync(dirname(dest),{recursive:true});cpSync(input,dest,{recursive:true});if(lstatSync(input).isDirectory()){for(const file of globSync(path+'/**/*',{cwd:root}))if(lstatSync(join(root,file)).isFile())record.sources[file]=digest(readFileSync(join(root,file)));}else record.sources[path]=digest(readFileSync(input));}
async function port(){const server=netServer();await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const value=server.address().port;await new Promise(resolve=>server.close(resolve));return value;}
let browser;const processes=[];
try{
 const pkg=JSON.parse(readFileSync(join(root,'package.json')));source('package-lock.json');record.inherited_root_lock=digest(readFileSync(join(root,'package-lock.json')));
 for(const path of new Set(pkg.workspaces.flatMap(pattern=>globSync(pattern+'/package.json',{cwd:root}))))source(path);
 for(const name of ['api-client','builder-cli','ui-business','app-directory-client']){source('platform/'+name+'/src');if(existsSync(join(root,'platform/'+name+'/tsconfig.json')))source('platform/'+name+'/tsconfig.json');}
 for(const path of ['platform/builder-cli/templates','platform/builder-cli/schema','platform/builder-cli/scripts/prove-launcher.mjs','platform/builder-cli/scripts/application-dependency-proof.mjs'])source(path);
 const targets=[];
 for(const owner of ['launcher_one','launcher_two']){
  const app=join(copy,'apps',owner),recipe={schema_version:1,owner_id:owner,owner_kind:'application',display_name:owner,local:{api_origin:'http://127.0.0.1:'+await port(),web_port:await port()},launcher:{directory_origin:'http://127.0.0.1:8001'},sources:['platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md'],contracts:['platform/docs/architecture/contracts/application-admission-and-discovery.md'],patterns:['api.owner-http.v1','web.react-shell.v1','errors.safe-envelope.v1','saving.none.v1','web.app-launcher.v1'],extensions:[],deployment_manifest:`apps/${owner}/deployment/manifest.json`};
  const extension=join(proof,owner+'-extension');mkdirSync(extension);writeFileSync(join(extension,'module.ts'),'export const fixture=true;\n');recipe.extensions=[{source:relative(root,extension),destination:'web/src/fixture-extension'}];
  const config=join(proof,owner+'.json');writeFileSync(config,JSON.stringify(recipe,null,2)+'\n');
  const cli=join(root,'platform/builder-cli/src/generate.ts');run(owner+'-check',node,[cli,'--config',config,'--output',app,'--check']);assert.equal(existsSync(app),false);run(owner+'-generate',node,[cli,'--config',config,'--output',app]);
  const session=join(app,'web/src/launcher-session.ts');assert.match(readFileSync(session,'utf8'),/session:null/);
  // An explicit fixture adapter supplies host sessions; no generated Auth is claimed.
  const adapter=`import {useState} from 'react';import type {LauncherSession} from '@platform/ui-business';export function useLauncherSession(){const [session,setSession]=useState<LauncherSession|null>(null);Object.assign(window,{setLauncherSession:setSession});return {session,loading:false};}\n`;
  writeFileSync(join(app,'web/src/fixture-extension/module.ts'),'// retained owner extension\n');
  writeFileSync(session,adapter);writeFileSync(join(app,'web/src/App.tsx'),readFileSync(join(app,'web/src/App.tsx'),'utf8')+'\n// retained owner seed\n');
  run(owner+'-regenerate',node,[cli,'--config',config,'--output',app,'--regenerate']);assert.equal(readFileSync(session,'utf8'),adapter);assert.equal(readFileSync(join(app,'web/src/fixture-extension/module.ts'),'utf8'),'// retained owner extension\n');assert.match(readFileSync(join(app,'web/src/App.tsx'),'utf8'),/retained owner seed/);
  pkg.workspaces.push('apps/'+owner+'/web');targets.push({owner,app,recipe});
 }
 writeFileSync(join(copy,'package.json'),JSON.stringify(pkg,null,2)+'\n');
 run('npm-lock',node,[npm,'install','--package-lock-only','--ignore-scripts','--offline','--allow-remote=all'],copy);
 run('npm-ci',node,[npm,'ci','--workspace','apps/launcher_one/web','--workspace','apps/launcher_two/web','--include-workspace-root=false','--offline','--allow-remote=all'],copy);
 browser=await chromium.launch({headless:true});
 for(const {owner,app,recipe} of targets){
  const web=join(app,'web');const dependencies=qualifyWebDependencies(web,copy);
  run(owner+'-openapi',python,['-B',join(app,'api/export_openapi.py')],join(app,'api'));
  run(owner+'-client',node,[join(copy,'platform/api-client/src/cli.mjs'),'--schema',join(app,'api/openapi.json'),'--output',join(web,'src/api/generated')],web);
  run(owner+'-types',node,[dependencies.commands.tsc.path,'--noEmit'],web);
  run(owner+'-build',node,[dependencies.commands.vite.path,'build'],web);
  const child=spawn(node,[dependencies.commands.vite.path,'--host','127.0.0.1'],{cwd:web,env:{...process.env,PATH:dirname(node)+':'+process.env.PATH},stdio:'ignore'});processes.push(child);const origin='http://127.0.0.1:'+recipe.local.web_port;
  let ready=false;for(let i=0;i<100;i++){if(child.exitCode!==null)throw Error('fixture_server_failed');try{if((await fetch(origin)).ok){ready=true;break;}}catch{}await new Promise(resolve=>setTimeout(resolve,50));}assert.ok(ready);
  const observations=[];
  for(const width of [1280,390,320]){
   const page=await browser.newPage({viewport:{width,height:800}});let mode='complete';const pending=[];
   await page.route('**/api/health',r=>r.fulfill({json:{status:'ok'}}));
   await page.route('http://127.0.0.1:8001/api/v2/me/apps',async r=>{if(r.request().headers().authorization==='Bearer old'){await new Promise(resolve=>pending.push(()=>r.fulfill({json:{apps:[{id:'old',name:'Old',url:'https://example.test',icon:'book-open',description:'Old account',enabled:true}],protected_access_status:'complete'}}).then(resolve).catch(resolve)));return;}if(mode==='expired'||mode==='denied')return r.fulfill({status:mode==='expired'?401:403,json:{error_id:mode==='expired'?'authentication_required':'access_denied'}});return r.fulfill({json:{apps:mode==='links'?[{id:'current',name:'Current',url:'https://machon.io/pts/',icon:'book-open',description:'Current app',enabled:true}]:[],protected_access_status:mode==='links'?'complete':mode}});});
   await page.goto(origin);const trigger=page.getByRole('button',{name:'App launcher'});await trigger.click();await expect(page.getByRole('menu').getByRole('status')).toContainText('Sign in');await expect(page.getByRole('menu').getByRole('status')).toBeFocused();await expect(page.getByRole('menuitem')).toHaveCount(0);
   await page.evaluate(()=>window.setLauncherSession({accountId:'old',accessToken:'old'}));await expect(page.getByRole('menu').getByRole('status')).toContainText('Checking');await expect.poll(()=>pending.length).toBe(1);
   mode='unavailable';await page.evaluate(()=>window.setLauncherSession({accountId:'current',accessToken:'current'}));const retry=page.getByRole('menuitem',{name:'Retry'});await expect(retry).toBeVisible();await pending.shift()();await expect(page.getByRole('menuitem',{name:'Open Old'})).toHaveCount(0);mode='complete';await retry.click();await expect(page.getByRole('menu').getByRole('status')).toContainText('No apps');await page.keyboard.press('Home');await page.keyboard.press('Escape');await expect(trigger).toBeFocused();
   await trigger.click();mode='expired';await page.evaluate(()=>window.dispatchEvent(new Event('focus')));await expect(page.getByRole('menu').getByRole('status')).toContainText('expired');await expect(page.getByRole('menu').getByRole('status')).toBeFocused();await expect(page.getByRole('menuitem')).toHaveCount(0);
   mode='denied';await page.evaluate(()=>window.dispatchEvent(new Event('focus')));await expect(page.getByRole('menu').getByRole('status')).toContainText('cannot access');
   mode='links';await page.evaluate(()=>window.setLauncherSession({accountId:'current',accessToken:'refreshed'}));const link=page.getByRole('menuitem',{name:'Open Current'});await expect(link).toBeFocused();await expect(link).toHaveAttribute('target','_blank');await expect(link).toHaveAttribute('href','https://machon.io/pts/');
   if(width===1280){await page.evaluate(()=>document.documentElement.style.zoom='2');const zoomed=await page.getByRole('menu').boundingBox();assert.ok(zoomed.x+zoomed.width<=1280);await page.evaluate(()=>document.documentElement.style.zoom='1');}
   const rect=await page.getByRole('menu').boundingBox();assert.ok(rect.x>=0&&rect.x+rect.width<=width);await page.screenshot({path:join(proof,owner+'-'+width+'.png')});observations.push({width,anonymous:true,loading:true,unavailable:true,retry:true,empty:true,account_race:true,keyboard:true,expired:true,denied:true,current_links:true,token_refresh:true,extensions_preserved:true});await page.close();
  }
  record.targets.push({owner,dependencies,observations,regeneration_preserved:true,fixture_adapter:true});save();child.kill('SIGTERM');await new Promise(resolve=>child.once('exit',resolve));
 }
 assert.equal(digest(readFileSync(join(root,'package-lock.json'))),record.inherited_root_lock);record.extended_lock=digest(readFileSync(join(copy,'package-lock.json')));assert.ok(Object.entries(record.sources).every(([path,hash])=>digest(readFileSync(join(root,path)))===hash),'proof_sources_changed');record.status='passed';save();console.log(JSON.stringify({status:'passed',targets:2,evidence:join(proof,'proof.json')}));
}finally{
 await browser?.close();for(const child of processes)if(child.exitCode===null){child.kill('SIGTERM');await new Promise(resolve=>child.once('exit',resolve));}
}
