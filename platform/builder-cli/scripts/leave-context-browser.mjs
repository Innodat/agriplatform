/** Rendered maintained/fresh E1-CONTEXT using genuine synthetic Auth sessions. */
import {readFileSync,writeFileSync} from 'node:fs';
import {chromium,expect} from '@playwright/test';
import assert from 'node:assert/strict';
const f=JSON.parse(readFileSync(process.argv[2])),checks=[];
const browser=await chromium.launch({headless:true});
try{
 for(const [index,origin] of f.origins.entries()){
  const context=await browser.newContext({viewport:{width:1280,height:850},timezoneId:'Pacific/Honolulu'}),page=await context.newPage();const errors=[];page.on('pageerror',()=>errors.push('page-error'));
  async function signIn(subject){
   await page.goto(origin+'/');
   await page.evaluate(async({subject,auth,key})=>{
    const source=await(await fetch('/src/leave-session.ts')).text();const path=source.match(/from\s*["']([^"']*supabase[^"']*)["']/)?.[1];if(!path)throw Error('sdk_module_missing');
    const {createClient}=await import(path);const sdk=createClient(auth,key,{auth:{storageKey:'leave-auth-v1',flowType:'pkce',detectSessionInUrl:false,persistSession:true,autoRefreshToken:false}});const result=await sdk.auth.signInWithPassword({email:subject.email,password:subject.password});await sdk.auth.stopAutoRefresh();if(result.error)throw Error('synthetic_signin_failed');
   },{subject,auth:f.auth_url,key:f.anon_key});
   await page.reload();await expect(page.getByRole('button',{name:'Sign out',exact:true})).toBeVisible();
  }
  const select=async(org)=>{await page.getByRole('combobox',{name:'Choose organization'}).selectOption(org);};
  await signIn(f.subjects[0]);await select(f.orgs[0]);await expect(page.getByText('You can prepare leave input.',{exact:true})).toBeVisible();
  assert.equal(await page.getByRole('button',{name:/start|save|submit|create.*draft/i}).count(),0);checks.push(`target-${index}-real-current-context-travelling-browser-no-draft-action`);
  let release,received;const held=new Promise(r=>release=r),started=new Promise(r=>received=r);const pattern='**/api/v1/organizations/'+f.orgs[0]+'/me/draft-context';
  await page.route(pattern,async route=>{const response=await route.fetch();assert.equal(response.status(),200);received();await held;try{await route.fulfill({response});}catch{}});
  await select(f.orgs[1]);await expect(page.getByText('You can prepare leave input.',{exact:true})).toBeVisible();
  await select(f.orgs[0]);await started;await expect(page.getByText('Checking whether you can prepare leave input…')).toBeVisible();
  await select(f.orgs[1]);release();await page.unroute(pattern);await expect(page.getByText('You can prepare leave input.',{exact:true})).toBeVisible();assert.equal(new URL(page.url()).pathname,'/organizations/'+f.orgs[1]);checks.push(`target-${index}-real-held-context-response-discarded-after-organization-change`);
  const next='**/api/v1/organizations/'+f.orgs[0]+'/me/draft-context';let failing=true;
  await page.route(next,route=>failing?route.fulfill({status:503,contentType:'application/json',body:JSON.stringify({error_id:'dependency_unavailable',error:'Request could not be completed',details:{}})}):route.continue());await select(f.orgs[0]);await expect(page.getByText('Leave preparation could not be checked.')).toBeVisible();
  failing=false;await page.getByRole('button',{name:'Retry preparation check'}).click();await expect(page.getByText('You can prepare leave input.',{exact:true})).toBeVisible();await page.unroute(next);checks.push(`target-${index}-controlled-transport-outage-accessible-retry-real-current-read`);
  await page.route(next,route=>route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({status:'setup_required',org_id:f.orgs[0],reason:'employment_missing'})}));
  await page.reload();await expect(page.getByText('Employment setup is needed before you can prepare leave input.')).toBeVisible();await expect(page.getByText('You can prepare leave input.',{exact:true})).toHaveCount(0);await page.unroute(next);
  await page.route(next,route=>route.fulfill({status:403,contentType:'application/json',body:JSON.stringify({error_id:'access_denied',error:'Request could not be completed',details:{}})}));
  await page.reload();await expect(page.getByText('You do not currently have access to this Leave context.')).toBeVisible();await expect(page.getByText('You can prepare leave input.',{exact:true})).toHaveCount(0);await page.unroute(next);
  await page.getByRole('button',{name:'Retry preparation check'}).click();await expect(page.getByText('You can prepare leave input.',{exact:true})).toBeVisible();checks.push(`target-${index}-controlled-typed-setup-denial-render-clearance-real-Retry`);
  await page.screenshot({path:f.result.replace('.json','-desktop-'+index+'.png'),fullPage:true});
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await expect(page.getByRole('heading',{name:'Leave preparation'})).toHaveCount(0);
  await signIn(f.subjects[1]);await select(f.orgs[0]);await expect(page.getByText('Your employment has ended. Leave preparation is read only.')).toBeVisible();checks.push(`target-${index}-real-ended-employment-read-only-and-account-clearance`);
  await page.setViewportSize({width:390,height:844});await page.evaluate(()=>document.documentElement.style.fontSize='200%');assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1));await page.screenshot({path:f.result.replace('.json','-narrow-'+index+'.png'),fullPage:true});checks.push(`target-${index}-narrow-accessible-status-and-reflow`);
  assert.equal(errors.length,0);await context.close();
 }
 writeFileSync(f.result,JSON.stringify({status:'passed',checks,scope:'local Chromium with real synthetic sessions; controlled transport failure; no Microsoft/device acceptance'},null,2)+'\n',{mode:0o600});
}finally{await browser.close();}
