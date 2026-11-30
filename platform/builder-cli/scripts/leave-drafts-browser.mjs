/** D1 maintained/fresh rendered actions against genuine synthetic Auth/HTTP/PG. */
import {readFileSync,writeFileSync} from 'node:fs';
import {chromium,expect} from '@playwright/test';
import assert from 'node:assert/strict';
const f=JSON.parse(readFileSync(process.argv[2])),checks=[];
const browser=await chromium.launch({headless:true});
try{
 for(const [index,origin] of f.origins.entries()){
  const context=await browser.newContext({viewport:{width:1280,height:850},timezoneId:'Pacific/Honolulu'}),page=await context.newPage(),errors=[],starts=[];
  page.on('pageerror',()=>errors.push('page-error'));
  page.on('request',request=>{if(request.method()==='POST'&&request.url().endsWith('/me/draft/start'))starts.push(JSON.parse(request.postData()));});
  async function signIn(subject){
   await page.goto(origin+'/');
   await page.evaluate(async({subject,auth,key})=>{
    const source=await(await fetch('/src/leave-session.ts')).text();const path=source.match(/from\s*["']([^"']*supabase[^"']*)["']/)?.[1];if(!path)throw Error('sdk_module_missing');
    const {createClient}=await import(path);const sdk=createClient(auth,key,{auth:{storageKey:'leave-auth-v1',flowType:'pkce',detectSessionInUrl:false,persistSession:true,autoRefreshToken:false}});const result=await sdk.auth.signInWithPassword({email:subject.email,password:subject.password});await sdk.auth.stopAutoRefresh();if(result.error)throw Error('synthetic_signin_failed');
   },{subject,auth:f.auth_url,key:f.anon_key});
   await page.reload();await expect(page.getByRole('button',{name:'Sign out',exact:true})).toBeVisible();
  }
  const choose=org=>page.getByRole('combobox',{name:'Choose organization'}).selectOption(org);
  await signIn(f.subjects[0]);await choose(f.orgs[0]);await expect(page.getByRole('heading',{name:'My Leave',exact:true})).toBeVisible();
  await expect(page.getByText('You have an unfinished application.',{exact:false})).toBeVisible();assert.equal(starts.length,0);
  await page.getByRole('button',{name:'Apply for leave',exact:true}).click();await expect(page.getByRole('heading',{name:'Apply for leave',exact:true})).toBeVisible();
  await expect(page.getByText(f.choices.note,{exact:true})).toBeVisible();await expect(page.getByText('24/09/',{exact:true})).toBeVisible();
  await expect(page).toHaveURL(origin+'/organizations/'+f.orgs[0]+'/drafts/'+f.choices.draft_id);
  assert.equal(starts.length,1);assert.equal(starts[0].expected_scope_generation,'1');assert.equal(await page.getByRole('button',{name:/save|submit|discard/i}).count(),0);assert.equal(await page.getByRole('textbox').count(),0);
  checks.push(`target-${index}-explicit-Apply-resumes-current-saved-input-with-no-editors-or-save-submission-claim`);
  await page.reload();await expect(page.getByText(f.choices.note,{exact:true})).toBeVisible();assert.equal(starts.length,1);
  await page.getByRole('button',{name:'Close',exact:true}).click();await expect(page.getByRole('heading',{name:'My Leave',exact:true})).toBeVisible();
  await page.getByRole('button',{name:'Open application',exact:true}).click();await expect(page.getByText(f.choices.note,{exact:true})).toBeVisible();assert.equal(starts.length,1);
  checks.push(`target-${index}-stable-authorized-URL-reload-and-open-read-never-start`);
  await page.getByRole('button',{name:'Close',exact:true}).click();
  const pattern='**/api/v1/organizations/'+f.orgs[0]+'/me/draft/start';let dropped=false;
  await page.route(pattern,async route=>{if(dropped)return route.continue();dropped=true;const response=await route.fetch();assert.equal(response.status(),200);await route.abort('failed');});
  await page.getByRole('button',{name:'Apply for leave',exact:true}).click();await expect(page.getByText(f.choices.note,{exact:true})).toBeVisible();await page.unroute(pattern);assert.equal(dropped,true);
  checks.push(`target-${index}-real-committed-start-lost-response-resolves-original-operation`);
  await page.getByRole('button',{name:'Close',exact:true}).click();
  const readPattern='**/api/v1/organizations/'+f.orgs[0]+'/drafts/*';let release,started;const held=new Promise(r=>release=r),received=new Promise(r=>started=r);
  await page.route(readPattern,async route=>{const response=await route.fetch();started();await held;try{await route.fulfill({response});}catch{}});
  await page.getByRole('button',{name:'Open application',exact:true}).click();await received;
  await choose(f.orgs[1]);await expect(page.getByRole('heading',{name:'My Leave',exact:true})).toBeVisible();release();await page.unroute(readPattern);
  await expect(page.getByText(f.choices.note,{exact:true})).toHaveCount(0);await expect(page).toHaveURL(origin+'/organizations/'+f.orgs[1]);
  checks.push(`target-${index}-delayed-protected-read-cannot-disclose-or-navigate-after-organization-change`);
  await page.screenshot({path:f.result.replace('.json','-desktop-'+index+'.png'),fullPage:true});
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await expect(page.getByText(f.choices.note,{exact:true})).toHaveCount(0);
  await signIn(f.subjects[1]);await choose(f.orgs[0]);await expect(page.getByText('Your employment has ended. Your saved draft is read only.',{exact:true})).toBeVisible();assert.equal(await page.getByRole('button',{name:'Apply for leave',exact:true}).count(),0);
  await page.setViewportSize({width:390,height:844});await page.evaluate(()=>document.documentElement.style.fontSize='200%');assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1));
  await page.screenshot({path:f.result.replace('.json','-narrow-'+index+'.png'),fullPage:true});assert.deepEqual(errors,[]);
  checks.push(`target-${index}-different-account-read-only-reflow-and-no-page-errors`);
  await context.close();
 }
 writeFileSync(f.result,JSON.stringify({status:'passed',checks,scope:'local Chromium genuine synthetic sessions and D1 actions only; controlled response loss/delay identified; no D2/Entra/device/hosted acceptance'},null,2)+'\n',{mode:0o600});
}catch(error){writeFileSync(f.result,JSON.stringify({status:'failed',checks,failure_type:error?.name??'Error',scope:'partial local D1 Chromium observations'},null,2)+'\n',{mode:0o600});throw error;}finally{await browser.close();}
