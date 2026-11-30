/** E1-CHOICES rendered maintained/fresh controls with genuine synthetic Auth. */
import {readFileSync,writeFileSync} from 'node:fs';
import {chromium,expect} from '@playwright/test';
import assert from 'node:assert/strict';
const f=JSON.parse(readFileSync(process.argv[2])),checks=[];
const browser=await chromium.launch({headless:true});
try{
 for(const [index,origin] of f.origins.entries()){
  const context=await browser.newContext({viewport:{width:1280,height:850},timezoneId:'Pacific/Honolulu'}),page=await context.newPage(),errors=[];
  page.on('pageerror',()=>errors.push('page-error'));
  async function signIn(subject){
   await page.goto(origin+'/');
   await page.evaluate(async({subject,auth,key})=>{
    const source=await(await fetch('/src/leave-session.ts')).text();const path=source.match(/from\s*["']([^"']*supabase[^"']*)["']/)?.[1];if(!path)throw Error('sdk_module_missing');
    const {createClient}=await import(path);const sdk=createClient(auth,key,{auth:{storageKey:'leave-auth-v1',flowType:'pkce',detectSessionInUrl:false,persistSession:true,autoRefreshToken:false}});const result=await sdk.auth.signInWithPassword({email:subject.email,password:subject.password});await sdk.auth.stopAutoRefresh();if(result.error)throw Error('synthetic_signin_failed');
   },{subject,auth:f.auth_url,key:f.anon_key});
   await page.reload();await expect(page.getByRole('button',{name:'Sign out',exact:true})).toBeVisible();
  }
  const chooseOrg=async org=>page.getByRole('combobox',{name:'Choose organization'}).selectOption(org);
  const type=()=>page.getByLabel('Leave type',{exact:true}),mode=()=>page.getByLabel('Duration',{exact:true});
  await signIn(f.subjects[0]);await chooseOrg(f.orgs[0]);await expect(page.getByRole('heading',{name:'Leave options',exact:true})).toBeVisible();
  await expect(type()).toHaveValue('');await expect(mode()).toHaveValue('');
  await expect(type()).toBeEnabled();await type().focus();await type().press('ArrowDown');await type().press('Enter');
  await expect(type()).toHaveValue(f.choices.annual);await expect(mode()).toHaveValue('full_days');
  assert.equal(await page.getByRole('button',{name:/start|save|submit|create.*draft/i}).count(),0);
  checks.push(`target-${index}-real-scoped-controls-keyboard-first-full-days-no-draft-action`);
  await type().selectOption(f.choices.sick);await expect(mode()).toHaveValue('');
  await page.waitForLoadState('networkidle');await expect(page.getByText('Loading leave options…',{exact:true})).toHaveCount(0);
  await expect(page.getByText('Please choose a duration again.',{exact:true})).toBeVisible();
  assert.equal(await mode().locator('option[value="full_days"]').count(),0);
  await mode().selectOption('hours');await type().selectOption(f.choices.annual);await expect(mode()).toHaveValue('hours');
  await page.waitForLoadState('networkidle');await expect(page.getByText('Loading leave options…',{exact:true})).toHaveCount(0);
  checks.push(`target-${index}-real-restricted-mode-reset-preserves-explicit-permitted-mode`);
  const pattern='**/api/v1/organizations/'+f.orgs[0]+'/draft-choices*';
  let durationRelease,durationReceived,durationCalls=0;
  const durationHeld=new Promise(r=>durationRelease=r),durationStarted=new Promise(r=>durationReceived=r);
  await page.route(pattern,async route=>{durationCalls++;const response=await route.fetch();durationReceived();await durationHeld;try{await route.fulfill({response});}catch{}});
  await page.getByRole('button',{name:'Refresh leave options',exact:true}).click();await durationStarted;
  await expect(page.getByText('Loading leave options…',{exact:true})).toBeVisible();await mode().selectOption('half_day');
  await expect(page.getByText('Loading leave options…',{exact:true})).toHaveCount(0);assert.equal(durationCalls,1);
  durationRelease();await page.unroute(pattern);await expect(mode()).toHaveValue('half_day');
  checks.push(`target-${index}-duration-edit-cancels-held-refresh-and-settles-without-extra-request`);
  await page.route(pattern,async route=>{
   if(new URL(route.request().url()).searchParams.get('selected_type_id')!==f.choices.annual)return route.continue();
   const response=await route.fetch();assert.equal(response.status(),200);const value=await response.json();
   value.choices=value.choices.filter(c=>c.type_id!==f.choices.annual);value.next_cursor=null;value.selected={status:'obsolete'};
   await route.fulfill({response,json:value});
  });
  await page.getByRole('button',{name:'Refresh leave options',exact:true}).click();await expect(type()).toHaveValue('');await expect(mode()).toHaveValue('');
  await page.waitForLoadState('networkidle');await expect(page.getByText('Loading leave options…',{exact:true})).toHaveCount(0);
  await expect(page.getByText('Please choose a leave type again.',{exact:true})).toBeVisible();await page.unroute(pattern);
  await type().selectOption(f.choices.sick);await expect(mode()).toHaveValue('');
  await page.getByRole('button',{name:'Refresh leave options',exact:true}).click();await expect(type()).toHaveValue(f.choices.sick);
  await type().selectOption(f.choices.annual);await expect(mode()).toHaveValue('');
  checks.push(`target-${index}-controlled-obsolete-clears-only-selection-no-default-refill`);
  await page.route(pattern,route=>route.fulfill({status:503,contentType:'application/json',body:JSON.stringify({error_id:'dependency_unavailable',error:'Request could not be completed',details:{}})}));
  await page.getByRole('button',{name:'Refresh leave options',exact:true}).click();await expect(page.getByRole('button',{name:'Retry leave options',exact:true})).toBeVisible();
  await page.unroute(pattern);await page.getByRole('button',{name:'Retry leave options',exact:true}).click();await expect(type()).toHaveValue(f.choices.annual);await expect(mode()).toHaveValue('');
  checks.push(`target-${index}-controlled-outage-preserves-choice-and-null-mode-through-real-Retry`);
  await page.getByRole('button',{name:'More leave types',exact:true}).click();await expect(type().locator('option[value="'+f.choices.beyond+'"]')).toHaveCount(1);
  await type().selectOption(f.choices.beyond);await expect(mode()).toHaveValue('');await mode().selectOption('hours');
  checks.push(`target-${index}-real-pagination-and-explicit-hours-choice`);
  let release,received;const held=new Promise(r=>release=r),started=new Promise(r=>received=r);
  await page.route(pattern,async route=>{const response=await route.fetch();assert.equal(response.status(),200);received();await held;try{await route.fulfill({response});}catch{}});
  await page.getByRole('button',{name:'Refresh leave options',exact:true}).click();await started;
  await chooseOrg(f.orgs[1]);release();await page.unroute(pattern);
  await expect(page.getByRole('heading',{name:'Leave options',exact:true})).toBeVisible();await expect(type()).toHaveValue('');
  await expect(type().locator('option[value="'+f.choices.foreign+'"]')).toHaveCount(1);await expect(type().locator('option[value="'+f.choices.annual+'"]')).toHaveCount(0);
  checks.push(`target-${index}-held-response-discarded-after-real-organization-switch`);
  await page.screenshot({path:f.result.replace('.json','-desktop-'+index+'.png'),fullPage:true});
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await expect(page.getByRole('heading',{name:'Leave options',exact:true})).toHaveCount(0);
  await signIn(f.subjects[1]);await chooseOrg(f.orgs[0]);await expect(page.getByText('Your employment has ended. Leave preparation is read only.',{exact:true})).toBeVisible();
  await expect(type().locator('option[value="'+f.choices.annual+'"]')).toHaveCount(1);
  await expect(page.getByText('Loading leave options…',{exact:true})).toHaveCount(0);
  await expect(type()).toBeDisabled();await expect(mode()).toBeDisabled();
  checks.push(`target-${index}-real-ended-employment-read-only-and-prior-account-clearance`);
  await page.setViewportSize({width:390,height:844});await page.evaluate(()=>document.documentElement.style.fontSize='200%');assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1));
  await page.screenshot({path:f.result.replace('.json','-narrow-'+index+'.png'),fullPage:true});assert.deepEqual(errors,[]);
  checks.push(`target-${index}-narrow-200-percent-reflow-without-page-errors`);
  await context.close();
 }
 writeFileSync(f.result,JSON.stringify({status:'passed',checks,scope:'local Chromium genuine synthetic sessions; controlled obsolete/outage responses identified; no save/reopen, Microsoft or physical-device claim'},null,2)+'\n',{mode:0o600});
}catch(error){writeFileSync(f.result,JSON.stringify({status:'failed',checks,failure_type:error?.name??'Error',scope:'partial local Chromium observations only'},null,2)+'\n',{mode:0o600});throw error;}finally{await browser.close();}
