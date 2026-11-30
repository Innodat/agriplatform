/** Focused rendered D1 bookmarked-read Retry. Auth/HTTP are explicit transport fixtures. */
import {spawn} from 'node:child_process';
import {mkdirSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {createServer} from 'node:net';
import {chromium,expect} from '@playwright/test';
import assert from 'node:assert/strict';
const root=new URL('../../../',import.meta.url).pathname,out=resolve(process.argv[2]);
assert.ok(out.startsWith(join(root,'.local/e1-d1/')));mkdirSync(out,{mode:0o700});
const port=await new Promise(resolve=>{const s=createServer();s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>resolve(p));});});
const child=spawn(process.execPath,[join(root,'apps/leave/web/node_modules/vite/bin/vite.js'),'--host','127.0.0.1','--port',String(port),'--strictPort'],{cwd:join(root,'apps/leave/web'),env:{...process.env,PATH:resolve(process.execPath,'..')+':/usr/bin:/bin'},stdio:['ignore','pipe','pipe']});
function observe(process){
 let selected=process.exitCode!==null||process.signalCode!==null?{exit_code:process.exitCode,signal:process.signalCode}:null;
 const exited=selected?Promise.resolve(selected):new Promise(resolve=>process.once('exit',(exit_code,signal)=>{selected={exit_code,signal};resolve(selected);}));
 return{get selected(){return selected;},exited};
}
async function shutdown(observed,request,force,action){
 const already_exited=observed.selected!==null,requested_actions=[];let forced=false,timed_out=false;
 const wait=ms=>new Promise(resolve=>{const timer=setTimeout(()=>resolve(false),ms);observed.exited.then(()=>{clearTimeout(timer);resolve(true);});});
 if(!already_exited){requested_actions.push(action);request();if(!await wait(5000)){timed_out=true;forced=true;requested_actions.push('SIGKILL');force();await wait(1000);}}
 const selected=observed.selected,confirmed=selected!==null;
 return{requested_actions,already_exited,exit_code:selected?.exit_code??null,signal:selected?.signal??null,forced,timed_out,confirmed,normal:confirmed&&!forced&&(selected.exit_code===0||selected.signal==='SIGTERM'||!already_exited&&action==='SIGTERM'&&selected.exit_code===143)};
}
const viteObserved=observe(child);
let output='';child.stdout.on('data',d=>output+=d);child.stderr.on('data',d=>output+=d);const origin='http://127.0.0.1:'+port;
let browser,browserServer,browserObserved,result={status:'incomplete',scope:'actual React DraftContext and Leave client; controlled Auth lease/API responses; no provider claim'};
try{
 for(let i=0;i<100;i++){try{if((await fetch(origin)).ok)break;}catch{}await new Promise(r=>setTimeout(r,50));}
 browserServer=await chromium.launchServer({headless:true});browserObserved=observe(browserServer.process());browser=await chromium.connect(browserServer.wsEndpoint());const page=await browser.newPage();result.page_errors=[];page.on('pageerror',e=>result.page_errors.push(e.message));
 const org='6a88b25b-b457-4f9b-a9df-68fa17ac62d1',draft='66ebcf3c-9280-4b9d-8cb7-86e305210349',path='/organizations/'+org+'/drafts/'+draft;let starts=0,reads=0;
 await page.route('**/src/leave-session.ts*',route=>route.fulfill({contentType:'text/javascript',body:`import {createLeaveClient} from '/src/api/leave.ts';export const leaveClient=createLeaveClient();const abort=new AbortController();export const leaveSession={acquire:()=>({session:{account_id:'${org}',access_token:'synthetic'},signal:abort.signal,isCurrent:()=>true,release(){}})};`}));
 await page.route(origin+path,route=>route.fulfill({contentType:'text/html',body:`<html><body><div id="root"></div><script type="module">import React from '/node_modules/.vite/deps/react.js';import ReactDOM from '/node_modules/.vite/deps/react-dom_client.js';import RefreshRuntime from '/@react-refresh';RefreshRuntime.injectIntoGlobalHook(window);window.$RefreshReg$=()=>{};window.$RefreshSig$=()=>type=>type;window.__vite_plugin_react_preamble_installed__=true;const {DraftContext}=await import('/src/DraftContext.tsx');ReactDOM.createRoot(document.getElementById('root')).render(React.createElement(DraftContext,{org:'${org}'}));</script></body></html>`}));
 const date=()=>({text:'',format:'dmy_numeric_v1'}),saved={input_version:1,leave_type_id:null,duration_mode:null,full_days:{start:date(),end:date()},half_day:{date:date()},hours:{date:date(),duration:{text:'',format:'decimal_hours_dot_v1'}},note:'Retained bookmarked input'};
 await page.route('**/api/v1/organizations/**',async route=>{
  const request=route.request(),url=new URL(request.url());
  if(url.pathname.endsWith('/me/draft/start')){starts++;result.starts=starts;return route.fulfill({status:500,body:''});}
  if(url.pathname.endsWith('/me/draft-context'))return route.fulfill({json:{status:'ready',org_id:org,employment_id:org,scope_generation:'0',active_draft:{draft_id:draft,revision:'1'},editability:{status:'editable'},setup_notices:[]}});
  if(url.pathname.endsWith('/drafts/'+draft)){reads++;result.reads=reads;return reads===1?route.fulfill({status:503,json:{error_id:'dependency_unavailable',error:'safe',details:{}}}):route.fulfill({json:{org_id:org,draft_id:draft,revision:'1',state:'active',input:saved,editability:{status:'editable'},setup_notices:[],updated_at:'2026-11-08T00:00:00Z'}});}
  return route.fulfill({status:404,body:''});
 });
 await page.goto(origin+path);await expect(page.getByRole('button',{name:'Retry',exact:true})).toBeVisible({timeout:5000});
 await page.getByRole('button',{name:'Retry',exact:true}).click();
 await expect(page.getByText(saved.note,{exact:true})).toBeVisible({timeout:2000});
 assert.equal(reads,2);assert.equal(starts,0);assert.equal(new URL(page.url()).pathname,path);
 result={...result,status:'passed',reads,starts,path_retained:true};await page.screenshot({path:join(out,'browser.png')});
}catch(error){result={...result,status:'failed',failure_type:error.name,failure_message:error.message};process.exitCode=1;}
finally{
 if(browserServer){result.browser_shutdown=await shutdown(browserObserved,()=>{void browserServer.close().catch(()=>{});},()=>{void browserServer.kill().catch(()=>{});},'BrowserServer.close');if(!result.browser_shutdown.normal){result.status='failed';process.exitCode=1;}}
 result.vite_shutdown=await shutdown(viteObserved,()=>child.kill('SIGTERM'),()=>child.kill('SIGKILL'),'SIGTERM');if(!result.vite_shutdown.normal){result.status='failed';process.exitCode=1;}
 writeFileSync(join(out,'vite.log'),output,{mode:0o600});writeFileSync(join(out,'result.json'),JSON.stringify(result,null,2)+'\n',{mode:0o600});console.log(JSON.stringify(result));}
