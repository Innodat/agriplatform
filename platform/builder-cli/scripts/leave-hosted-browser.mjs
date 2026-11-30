import {readFileSync,writeFileSync} from 'node:fs';
import {chromium,expect} from '@playwright/test';
import assert from 'node:assert/strict';
const f=JSON.parse(readFileSync(process.argv[2],'utf8'));
const browser=await chromium.launch({headless:true,args:['--ignore-certificate-errors-spki-list='+f.spki,'--no-proxy-server']});
try{
 const context=await browser.newContext();
 await context.addInitScript(session=>localStorage.setItem('leave-auth-v1',JSON.stringify(session)),f.session);
 const page=await context.newPage();const errors=[],network=[];page.on('pageerror',()=>errors.push('page-error'));page.on('requestfailed',request=>network.push({path:new URL(request.url()).pathname,failed:true}));page.on('response',response=>network.push({path:new URL(response.url()).pathname,status:response.status()}));
 await page.goto(f.site+'/');await page.waitForTimeout(1500);writeFileSync(f.result.replace('.json','-network.json'),JSON.stringify(network,null,2));await expect(page.getByRole('button',{name:'Sign out'})).toBeVisible();
 const chooser=page.getByRole('combobox',{name:'Choose organization'});await expect(chooser).toBeVisible();await chooser.selectOption(f.org);
 await expect(page.getByText('Welcome to Leave.')).toBeVisible();
 await page.reload();await expect(page.getByText('Welcome to Leave.')).toBeVisible();
 const observed=await page.evaluate(async api=>{
  const headers={Authorization:'Bearer '+JSON.parse(localStorage.getItem('leave-auth-v1')).access_token};
  const directory=await fetch(api+'/directory/api/v2/me/apps',{headers,cache:'no-store'});
  const value=await directory.json();
  const denied=await fetch('/api/v1/me/organizations',{cache:'no-store'});
  const secret=await fetch('/api/v1/secret',{cache:'no-store'});
  return{directory:directory.status,ids:value.apps?.map(v=>v.id),denial:denied.status,denialBody:await denied.json(),undeclared:secret.status};
 },f.api);
 assert.equal(observed.directory,200);assert.ok(observed.ids.includes('leave'));assert.equal(observed.denial,401);assert.equal(observed.denialBody.error_id,'authentication_required');assert.equal(observed.undeclared,404);assert.deepEqual(errors,[]);
 writeFileSync(f.result,JSON.stringify({status:'passed',checks:['built-static-entry','current-organization-selection','deep-link-reload','browser-Directory-Authorization-CORS','same-origin-native-denial','undeclared-route-refusal','no-page-errors']},null,2)+'\n');
}finally{await browser.close();}
