// GENERATED Reference browser verification; update its owning runner.
/** Real synthetic provider browser journey. No route/session/Access response injection. */
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import http from 'node:http';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
/** Proof success requires observed graceful termination, after all cleanup attempts. */
export function finishBrowserProof(report,shutdown,publish){
 const browser=shutdown.browser,vite=shutdown.vite;
 const browserStopped=browser&&!browser.forced&&browser.exit_code===0&&browser.signal===null;
 const viteStopped=vite&&!vite.forced&&([0,143].includes(vite.exit_code)&&vite.signal===null||vite.exit_code===null&&vite.signal==='SIGTERM');
 const clean=!shutdown.termination_requested&&browserStopped&&viteStopped&&shutdown.proxy_closed===true;
 const result={...report,status:report.status==='passed'&&clean?'passed':'failed',shutdown};publish(result);return result.status==='passed';
}

const expectsLauncher=true;
async function verifyLauncher(page,origin,width){
 if(!expectsLauncher)return;
  phase='current-launcher-'+width;const launcher=page.getByRole('button',{name:'App launcher'});await launcher.click();await expect(page.getByRole('menuitem',{name:'Open Platform verification'})).toBeVisible({timeout:10000});assert.equal(new URL(await page.getByRole('menuitem',{name:'Open Platform verification'}).getAttribute('href')).href,origin+'/');await page.keyboard.press('Escape');await expect(launcher).toBeFocused();
 checks.push('launcher-current-session-'+width);
}
const fixture=process.env.REFERENCE_BROWSER_FIXTURE??process.argv[2];if(!fixture)throw new Error('reference_browser_fixture_required');
const config=JSON.parse(readFileSync(fixture,'utf8'));
const {chromium,expect}=await import(pathToFileURL(join(config.playwright,'index.mjs')).href);
const localPath=join(config.target,'local.json'),original=readFileSync(localPath);
let browser,browserServer,child,proxy,drop=false,hold=false,phase='startup';const processes=[],operations=[],checks=[],held=[];let providerRequests=0,businessRequests=0,dropped=0;
let report={status:'incomplete',phase:'startup'};
let terminationRequested=false;const terminate=()=>{terminationRequested=true;void browserServer?.close().catch(()=>{});child?.kill('SIGTERM');proxy?.closeAllConnections();};process.on('SIGTERM',terminate);process.on('SIGINT',terminate);
const bounded=async(work,milliseconds=5000)=>{let timer;try{return await Promise.race([work.then(()=>true,()=>false),new Promise(resolve=>{timer=setTimeout(()=>resolve(false),milliseconds);})]);}finally{clearTimeout(timer);}};
const freePort=async()=>{const server=http.createServer();await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const port=server.address().port;await new Promise(resolve=>server.close(resolve));return port;};
try{
 proxy=http.createServer((request,response)=>{
  const upstream=http.request(new URL(request.url,config.api),{method:request.method,headers:request.headers,timeout:12000},result=>{
   const chunks=[];result.on('data',chunk=>chunks.push(chunk));result.on('end',()=>{
    if(drop&&request.method==='POST'&&request.url.endsWith('/records')&&result.statusCode===201){drop=false;dropped++;response.destroy();return;}
    const deliver=()=>{if(!response.destroyed){response.writeHead(result.statusCode,result.headers);response.end(Buffer.concat(chunks));}};
    if(hold&&request.method==='GET'&&/\/records\/[^/]+$/.test(request.url)){hold=false;held.push(deliver);return;}deliver();
   });
  });upstream.on('error',()=>{if(!response.destroyed){response.writeHead(503,{'Content-Type':'application/json'});response.end(JSON.stringify({error_id:'authorization_unavailable',error:'Request could not be completed',details:{}}));}});upstream.on('timeout',()=>upstream.destroy());request.pipe(upstream);
 });await new Promise(resolve=>proxy.listen(0,'127.0.0.1',resolve));
 const apiOrigin='http://127.0.0.1:'+proxy.address().port,webPort=config.web_port,origin='http://127.0.0.1:'+webPort;
 writeFileSync(localPath,JSON.stringify({api_origin:apiOrigin,web_port:webPort},null,2)+'\n');
 child=spawn(process.execPath,[config.vite,'--host','127.0.0.1','--port',String(webPort),'--strictPort'],{cwd:join(config.target,'web'),env:{PATH:process.env.PATH,VITE_REFERENCE_AUTH_URL:config.auth_url,VITE_REFERENCE_AUTH_ANON_KEY:config.anon_key,VITE_REFERENCE_DIRECTORY_ORIGIN:config.directory},stdio:'ignore'});processes.push(child);
 let ready=false;for(let i=0;i<300;i++){assert.equal(child.exitCode,null,'vite_start_failed');try{if((await fetch(origin)).ok){ready=true;break;}}catch{}await new Promise(resolve=>setTimeout(resolve,100));}assert.ok(ready,'vite_start_timeout');
 browserServer=await chromium.launchServer({headless:true});browser=await chromium.connect(browserServer.wsEndpoint());writeFileSync(join(config.output,'browser-started-'+config.index+'.json'),JSON.stringify({node_pid:process.pid,vite_pid:child.pid,browser_pid:browserServer.process().pid})+'\n',{mode:0o600});
 for(const width of [1280,390,320]){
  const context=await browser.newContext({viewport:{width,height:900}}),page=await context.newPage();
  page.on('request',request=>{const url=new URL(request.url());if(url.origin===config.auth_url){assert.ok(url.pathname.startsWith('/auth/v1/'),'browser_supabase_auth_only');providerRequests++;}if(url.pathname.startsWith('/api/v1/'))businessRequests++;});
  phase='provider-sign-in-'+width;await page.goto(origin);await page.getByLabel('Email',{exact:true}).fill(config.subject.email);await page.getByLabel('Password',{exact:true}).fill(config.subject.password);await page.getByRole('button',{name:'Sign in',exact:true}).click();
  phase='organization-picker-'+width;const picker=page.getByRole('combobox',{name:'Organization',exact:true});await expect(picker).toBeVisible({timeout:20000});
  // Pagination remains honest; traverse real entry pages until the target appears.
  for(let n=0;n<8&&!await picker.locator(`option[value="${config.org}"]`).count();n++){const more=page.getByRole('button',{name:'Load more organizations'});await expect(more).toBeVisible();await more.click();await expect(more).not.toHaveText('Loading…');}
  await picker.selectOption(config.org);
  phase='explicit-create-read-'+width;const exact=`Browser ${config.index} width${width}  `;
  await page.getByLabel('Label',{exact:true}).fill(exact);await page.getByRole('button',{name:'Create example',exact:true}).click();await expect(page.getByRole('button',{name:'Read example',exact:true})).toBeVisible({timeout:20000});
  let operation=(await page.locator('.reference code').textContent()).trim();operations.push([operation,exact]);await page.getByRole('button',{name:'Read example',exact:true}).click();await expect(page.getByTestId('record-label')).toHaveText(exact);assert.equal(await page.getByTestId('record-label').textContent(),exact);await expect(page.getByRole('article')).toContainText(config.actor);
  await verifyLauncher(page,origin,width);
  if(width===1280){
   phase='lost-response-recovery';await page.getByRole('button',{name:'Create another example'}).click();const lost='Lost response exact  ';await page.getByLabel('Label',{exact:true}).fill(lost);drop=true;await page.getByRole('button',{name:'Create example',exact:true}).click();await expect(page.getByRole('button',{name:'Check result',exact:true})).toBeVisible({timeout:20000});
   const retained=(await page.locator('.reference code').textContent()).trim();await expect(page.getByLabel('Label',{exact:true})).toHaveValue(lost);await expect(page.getByLabel('Label',{exact:true})).toHaveAttribute('readonly','');await page.getByRole('button',{name:'Check result',exact:true}).click();await expect(page.getByRole('button',{name:'Read example',exact:true})).toBeVisible({timeout:20000});assert.equal((await page.locator('.reference code').textContent()).trim(),retained);operations.push([retained,lost]);await page.getByRole('button',{name:'Read example',exact:true}).click();assert.equal(await page.getByTestId('record-label').textContent(),lost);
   await page.evaluate(()=>document.documentElement.style.zoom='2');assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'zoom_overflow');await page.evaluate(()=>document.documentElement.style.zoom='1');checks.push('real-forwarding-proxy-lost-committed-response','same-operation-recovery','desktop200percent-zoom');
  }
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'narrow_overflow');await page.screenshot({path:join(config.output,`reference-${config.index}-${width}.png`)});
  if(width===1280){phase='late-current-read-after-org-switch';hold=true;await page.getByRole('button',{name:'Read example',exact:true}).click();await expect.poll(()=>held.length).toBe(1);await picker.selectOption('');held.shift()();await expect(page.getByTestId('record-label')).toHaveCount(0);await picker.selectOption(config.org);await expect(page.getByLabel('Label',{exact:true})).toHaveValue('');checks.push('actual-http-late-read-rejected-after-org-change');}
  // Switching destroys visible input/results; switching back starts a fresh owner view.
  await picker.selectOption('');await expect(page.getByTestId('record-label')).toHaveCount(0);await expect(page.getByLabel('Label',{exact:true})).toHaveCount(0);await picker.selectOption(config.org);await expect(page.getByLabel('Label',{exact:true})).toHaveValue('');
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await expect(page.getByRole('combobox')).toHaveCount(0);await expect(page.getByRole('button',{name:'Sign in',exact:true})).toBeVisible();await expect(page.getByTestId('record-label')).toHaveCount(0);
  checks.push('normal-provider-sign-in-'+width,'explicit-create-read-'+width,'organization-change-masking-'+width,'sign-out-masking-'+width,'keyboard-and-narrow-'+width);await context.close();
 }
 phase='cross-tab-account-transition';const accountContext=await browser.newContext({viewport:{width:1280,height:900}});const first=await accountContext.newPage();
 await first.goto(origin);await first.getByLabel('Email',{exact:true}).fill(config.subject.email);await first.getByLabel('Password',{exact:true}).fill(config.subject.password);await first.getByRole('button',{name:'Sign in',exact:true}).click();await expect(first.getByRole('combobox',{name:'Organization',exact:true})).toBeVisible({timeout:20000});await first.getByRole('combobox',{name:'Organization',exact:true}).selectOption(config.org);await first.getByLabel('Label',{exact:true}).fill('Unsaved account input');
 const second=await accountContext.newPage();await second.goto(origin);await expect(second.getByRole('button',{name:'Sign out',exact:true})).toBeVisible({timeout:20000});await second.getByRole('button',{name:'Sign out',exact:true}).click();await second.getByLabel('Email',{exact:true}).fill(config.second_subject.email);await second.getByLabel('Password',{exact:true}).fill(config.second_subject.password);await second.getByRole('button',{name:'Sign in',exact:true}).click();await expect(second.getByRole('combobox',{name:'Organization',exact:true})).toBeVisible({timeout:20000});await expect(first.getByLabel('Label',{exact:true})).toHaveCount(0);await expect(first.getByTestId('record-label')).toHaveCount(0);checks.push('normal-provider-cross-tab-account-transition-masks-input');await accountContext.close();
 assert.equal(dropped,1);assert.ok(providerRequests>0&&businessRequests>0);report={status:'passed',normal_provider_sign_in:true,provider_requests:providerRequests,business_requests:businessRequests,operations,checks};
}catch{report={status:'failed',phase};process.exitCode=1; }finally{
 const shutdown={termination_requested:terminationRequested,vite:null,browser:null,proxy_closed:false};
 if(browser)await bounded(browser.close());
 if(browserServer){const process=browserServer.process();let forced=false;if(!await bounded(browserServer.close())){forced=true;await bounded(browserServer.kill());}shutdown.browser={pid:process.pid,exit_code:process.exitCode,signal:process.signalCode,forced};}
 if(child){let forced=false;if(child.exitCode===null&&child.signalCode===null){child.kill('SIGTERM');if(!await bounded(new Promise(resolve=>child.once('exit',resolve)))){forced=true;child.kill('SIGKILL');await bounded(new Promise(resolve=>child.once('exit',resolve)));}}shutdown.vite={pid:child.pid,exit_code:child.exitCode,signal:child.signalCode,forced};}
 if(proxy){proxy.closeAllConnections();shutdown.proxy_closed=await bounded(new Promise(resolve=>proxy.close(resolve)));}writeFileSync(localPath,original);
 writeFileSync(join(config.output,'browser-shutdown-'+config.index+'.json'),JSON.stringify(shutdown,null,2)+'\n',{mode:0o600});process.off('SIGTERM',terminate);process.off('SIGINT',terminate);
 shutdown.termination_requested=terminationRequested;const passed=finishBrowserProof(report,shutdown,result=>writeFileSync(join(config.output,'browser-'+config.index+'.json'),JSON.stringify(result,null,2)+'\n',{mode:0o600}));if(!passed)process.exitCode=1;console.log(JSON.stringify({status:passed?'passed':'failed',target:config.index,checks:passed?checks.length:0,phase}));
}
