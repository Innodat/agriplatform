/** Composed frontend fixtures only. Auth and entry responses are mocked, never native evidence. */
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {createServer} from 'node:net';
import {mkdirSync,mkdtempSync,writeFileSync,readFileSync,readdirSync,realpathSync,openSync,closeSync} from 'node:fs';
import {dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium,expect} from '@playwright/test';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const vite=process.env.REFERENCE_VITE;assert.ok(vite,'explicit_qualified_vite_required');
const parent=join(root,'platform/deployment/.local/e1-ref-ui');mkdirSync(parent,{recursive:true});
const output=mkdtempSync(join(parent,'proof-'));
const hash=path=>createHash('sha256').update(readFileSync(path)).digest('hex');
function sources(){
 const result={};
 const walk=(path,key)=>{for(const entry of readdirSync(path,{withFileTypes:true})){const file=join(path,entry.name),name=key+'/'+entry.name;if(entry.isDirectory())walk(file,name);else if(entry.isFile())result[name]=hash(file);}};
 walk(join(root,'apps/reference/web/src'),'apps/reference/web/src');
 for(const path of ['package.json','package-lock.json','apps/reference/web/package.json','apps/reference/web/vite.config.ts','apps/reference/local.json','platform/builder-cli/scripts/reference-ui-fixtures.mjs'])result[path]=hash(join(root,path));
 for(const owner of ['ui-business','app-directory-client'])walk(join(realpathSync(join(root,'apps/reference/web/node_modules/@platform',owner)),'src'),'installed-'+owner+'/src');
 return result;
}
const report={status:'incomplete',scope:'frontend-only-mocked-Auth-and-entry',checks:[],shutdown:{},sources:sources(),tools:{node:process.version,vite, vite_sha256:hash(vite)}};
const save=()=>writeFileSync(join(output,'result.json'),JSON.stringify(report,null,2)+'\n');
const org=index=>'00000000-0000-4000-8000-'+index.toString(16).padStart(12,'0');
const first=Array.from({length:100},(_,index)=>({org_id:org(index+1),name:'Fixture organization '+String(index+1).padStart(3,'0'),membership_id:String(index+1)}));
const after=Buffer.from(org(100)).toString('base64url');
const account='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
const encode=value=>Buffer.from(JSON.stringify(value)).toString('base64url');
const token=encode({alg:'HS256',typ:'JWT'})+'.'+encode({sub:account,aud:'authenticated',role:'authenticated',exp:Math.floor(Date.now()/1000)+3600})+'.fixture';
const user={id:account,aud:'authenticated',role:'authenticated',email:'frontend-fixture@example.invalid',app_metadata:{provider:'email',providers:['email']},user_metadata:{},identities:[],created_at:'2026-10-28T00:00:00Z'};
let browser,child,phase='startup';const log=openSync(join(output,'vite.log'),'w');
async function freePort(){const server=createServer();await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const port=server.address().port;await new Promise(resolve=>server.close(resolve));return port;}
async function stop(child,label){
 if(!child)return;let forced=false;
 if(child.exitCode===null&&child.signalCode===null){child.kill('SIGTERM');await Promise.race([new Promise(resolve=>child.once('exit',resolve)),new Promise(resolve=>setTimeout(resolve,5000))]);}
 if(child.exitCode===null&&child.signalCode===null){forced=true;child.kill('SIGKILL');await new Promise(resolve=>child.once('exit',resolve));}
 report.shutdown[label]={exit_code:child.exitCode,signal:child.signalCode,forced};
}
try{
 const port=await freePort(),origin='http://127.0.0.1:'+port;
 child=spawn(process.execPath,[vite,'--host','127.0.0.1','--port',String(port),'--strictPort'],{cwd:join(root,'apps/reference/web'),env:{PATH:dirname(process.execPath)+':/usr/bin:/bin',VITE_REFERENCE_AUTH_URL:'https://reference-ui-fixture.invalid',VITE_REFERENCE_AUTH_ANON_KEY:'fixture-public-key'},stdio:['ignore',log,log]});
 let ready=false;for(let i=0;i<200;i++){assert.equal(child.exitCode,null,'frontend_fixture_start_failed');try{if((await fetch(origin)).ok){ready=true;break;}}catch{}await new Promise(resolve=>setTimeout(resolve,100));}assert.ok(ready,'frontend_fixture_start_timeout');
 browser=await chromium.launchServer({headless:true});
 const connection=await chromium.connect(browser.wsEndpoint());
 const reviewOnly=process.argv.includes('--incorrect-password-only')||process.argv.includes('--blocked-storage-only');
 for(const width of process.argv.includes('--auth-stall-only')||reviewOnly?[]:[1280,390,320]){
  const context=await connection.newContext({viewport:{width,height:900}}),page=await context.newPage();let mode='paged';const requested=[];
  await page.route('https://reference-ui-fixture.invalid/auth/v1/**',route=>{
   const path=new URL(route.request().url()).pathname;
   if(path.endsWith('/token'))return route.fulfill({json:{access_token:token,refresh_token:'frontend-fixture-refresh',token_type:'bearer',expires_in:3600,user}});
   if(path.endsWith('/user'))return route.fulfill({json:user});
   if(path.endsWith('/logout'))return route.fulfill({status:204});
   return route.fulfill({status:400,json:{code:'fixture_unsupported',msg:'Fixture endpoint unavailable'}});
  });
  await page.route('**/api/v2/me/apps',route=>route.fulfill({json:{apps:[],protected_access_status:'complete'}}));
  await page.route('**/api/v1/**',route=>{
   const url=new URL(route.request().url());assert.equal(url.pathname,'/api/v1/me/organizations');requested.push(url.search);
   if(mode==='empty')return route.fulfill({json:{organizations:[],next_cursor:null}});
   if(mode!=='paged')return route.fulfill({status:mode==='expired'?401:mode==='denied'?403:503,json:{error_id:mode==='expired'?'authentication_required':mode==='denied'?'access_denied':'authorization_unavailable',error:'Request could not be completed',details:{}}});
   if(url.searchParams.has('cursor')){assert.equal(url.searchParams.get('cursor'),after);return route.fulfill({json:{organizations:[{org_id:org(101),name:'Fixture organization 101',membership_id:'101'}],next_cursor:null}});}
   return route.fulfill({json:{organizations:first,next_cursor:after}});
  });
  phase='sign-in-'+width;await page.goto(origin);await page.getByLabel('Email',{exact:true}).fill(user.email);await page.getByLabel('Password',{exact:true}).fill('frontend-fixture');await page.getByRole('button',{name:'Sign in',exact:true}).click();
  const picker=page.getByRole('combobox',{name:'Organization',exact:true});await expect(picker).toBeVisible();await expect(picker.locator('option')).toHaveCount(101);
  phase='pagination-keyboard-'+width;await picker.focus();await page.keyboard.press('Tab');const more=page.getByRole('button',{name:'Load more organizations'});await expect(more).toBeFocused();await page.keyboard.press('Enter');await expect(picker.locator('option')).toHaveCount(102);await expect(more).toHaveCount(0);assert.ok(requested.includes('?cursor='+after));await picker.selectOption(org(101));
  const label=page.getByLabel('Label',{exact:true});await label.fill('Visible fixture input');await label.press('Tab');await expect(page.getByRole('button',{name:'Create example',exact:true})).toBeFocused();
  for(const control of await page.locator('button,input,select').all()){if(await control.isVisible()){const box=await control.boundingBox();assert.ok(box.height>=44,'control_minimum_44px');}}
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));report.checks.push('pagination-keyboard-controls-'+width);
  phase='empty-'+width;mode='empty';await page.getByRole('button',{name:'Retry organization access'}).click();await expect(page.getByText('No authorized organizations are available.')).toBeVisible();await expect(picker).toHaveCount(0);await expect(label).toHaveCount(0);await expect(page.getByRole('button',{name:'Sign in',exact:true})).toHaveCount(0);report.checks.push('empty-success-'+width);
  phase='unavailable-retry-'+width;mode='outage';await page.getByRole('button',{name:'Retry organization access'}).click();await expect(page.getByRole('alert')).toContainText('Access is temporarily unavailable.');await expect(picker).toHaveCount(0);mode='paged';await page.getByRole('button',{name:'Retry access',exact:true}).click();await expect(picker).toBeVisible();report.checks.push('unavailable-retry-'+width);
  phase='expired-'+width;mode='expired';await page.getByRole('button',{name:'Retry organization access'}).click();await expect(page.getByRole('button',{name:'Sign in',exact:true})).toBeVisible();await expect(picker).toHaveCount(0);mode='paged';await page.getByRole('button',{name:'Retry access',exact:true}).click();await expect(picker).toBeVisible();report.checks.push('expired-retry-'+width);
  phase='denied-'+width;mode='denied';await page.getByRole('button',{name:'Retry organization access'}).click();await expect(page.getByRole('alert')).toContainText('You do not have access');await expect(picker).toHaveCount(0);report.checks.push('denied-'+width);await page.screenshot({path:join(output,'entry-'+width+'.png')});await context.close();
 }
 if(!process.argv.includes('--auth-stall-only')&&!process.argv.includes('--blocked-storage-only')){
  phase='incorrect-password-feedback';const context=await connection.newContext(),page=await context.newPage();let entryRequests=0;
  await page.route('https://reference-ui-fixture.invalid/auth/v1/**',route=>new URL(route.request().url()).pathname.endsWith('/token')?route.fulfill({status:400,json:{code:'invalid_credentials',msg:'Invalid login credentials'}}):route.fulfill({status:204}));
  await page.route('**/api/v1/me/organizations',route=>{entryRequests++;return route.fulfill({json:{organizations:first,next_cursor:after}});});
  await page.goto(origin);await page.getByLabel('Email',{exact:true}).fill(user.email);await page.getByLabel('Password',{exact:true}).fill('wrong-fixture-password');await page.getByRole('button',{name:'Sign in',exact:true}).click();
  await expect(page.getByRole('alert')).toHaveText('Sign-in failed. Check your details and try again.');await expect(page.getByRole('button',{name:'Sign in',exact:true})).toBeEnabled();assert.equal(entryRequests,0);await expect(page.getByText('Access is temporarily unavailable.')).toHaveCount(0);report.checks.push('incorrect-password-feedback-survives-checking');await context.close();
 }
 if(!process.argv.includes('--auth-stall-only')&&!process.argv.includes('--incorrect-password-only')){
  phase='blocked-storage-safe-surface';const context=await connection.newContext();await context.addInitScript(()=>Object.defineProperty(window,'localStorage',{configurable:true,get(){throw new DOMException('Blocked storage','SecurityError');}}));const page=await context.newPage();
  await page.goto(origin);await expect(page.getByRole('heading',{name:'Authenticated reference application'})).toBeVisible();await expect(page.getByRole('alert')).toContainText('Authentication configuration is unavailable.');await expect(page.getByRole('button',{name:'Sign in',exact:true})).toHaveCount(0);report.checks.push('blocked-storage-safe-surface');await context.close();
 }
 if(!reviewOnly){
 phase='bounded-provider-sign-in';
 const stalledContext=await connection.newContext({viewport:{width:390,height:900}}),stalled=await stalledContext.newPage();let held;
 await stalled.route('https://reference-ui-fixture.invalid/auth/v1/**',route=>{
  if(new URL(route.request().url()).pathname.endsWith('/token')){held=route;return;}
  return route.fulfill({status:204});
 });
 await stalled.route('**/api/v1/me/organizations',route=>route.fulfill({json:{organizations:first,next_cursor:after}}));
 await stalled.route('**/api/v2/me/apps',route=>route.fulfill({json:{apps:[],protected_access_status:'complete'}}));
 await stalled.goto(origin);await stalled.getByLabel('Email',{exact:true}).fill(user.email);await stalled.getByLabel('Password',{exact:true}).fill('frontend-fixture');await stalled.getByRole('button',{name:'Sign in',exact:true}).click();await expect.poll(()=>!!held).toBe(true);
 await expect(stalled.getByRole('button',{name:'Sign in',exact:true})).toBeEnabled({timeout:12000});await expect(stalled.getByRole('button',{name:'Retry access',exact:true})).toBeVisible();
 await held.fulfill({json:{access_token:token,refresh_token:'frontend-fixture-refresh',token_type:'bearer',expires_in:3600,user}}).catch(()=>{});
 // Observe the late provider delivery across browser tasks; a synchronous absence is insufficient.
 await stalled.waitForTimeout(500);
 await expect(stalled.getByRole('combobox')).toHaveCount(0);await expect(stalled.getByRole('button',{name:'Retry access',exact:true})).toBeVisible();report.checks.push('provider-stall-bounded-without-late-entry');await stalledContext.close();
 }
 assert.deepEqual(sources(),report.sources,'frontend_fixture_source_changed');await connection.close();report.status='passed';
}catch(error){report.status='failed';report.failure={phase,kind:error.constructor.name};process.exitCode=1;}
finally{
 if(browser){const process=browser.process();let forced=false;await Promise.race([browser.close().catch(()=>{}),new Promise(resolve=>setTimeout(resolve,5000))]);if(process.exitCode===null&&process.signalCode===null){forced=true;process.kill('SIGKILL');await new Promise(resolve=>process.once('exit',resolve));}report.shutdown.browser={exit_code:process.exitCode,signal:process.signalCode,forced};}
 await stop(child,'vite');closeSync(log);if(Object.values(report.shutdown).some(value=>value.forced)){report.status='failed';process.exitCode=1;}save();console.log(JSON.stringify({status:report.status,scope:report.scope,checks:report.checks.length,evidence:output}));
}
