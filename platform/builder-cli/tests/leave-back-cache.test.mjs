/** Real browser history-cache regression with isolated HTTP doubles. No Microsoft,
 * real user session, business API, retained fixture or provider configuration. */
import {before,after,test} from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {once} from 'node:events';
import {mkdtempSync,mkdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {join,extname,resolve} from 'node:path';
import {chromium,expect} from '@playwright/test';

const root=fileURLToPath(new URL('../../../',import.meta.url));
let browser,appServer,providerServer,origin,providerOrigin,dist,output;
let launches=0,exchanges=0;const launchPrompts=[];
const account='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',org='11111111-1111-4111-8111-111111111111';
let admission='allow',organizationReads=0,selections=0;
function session(){const exp=Math.floor(Date.now()/1000)+3600,encode=value=>Buffer.from(JSON.stringify(value)).toString('base64url');return{access_token:encode({alg:'HS256',typ:'JWT'})+'.'+encode({sub:account,exp,role:'authenticated'})+'.controlled',refresh_token:'controlled-refresh',token_type:'bearer',expires_in:3600,expires_at:exp,user:{id:account,aud:'authenticated',role:'authenticated',email:'synthetic@example.invalid',app_metadata:{provider:'azure'},user_metadata:{},created_at:new Date().toISOString()}};}
async function listen(server){server.listen(0,'127.0.0.1');await once(server,'listening');return server.address().port;}
function json(response,value,status=200){response.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store'});response.end(JSON.stringify(value));}
before(async()=>{
 const parent=join(root,'platform/deployment/.local/e1-a1-back-cache');mkdirSync(parent,{recursive:true,mode:0o700});
 output=mkdtempSync(join(parent,'proof-'));dist=join(output,'dist');
 providerServer=createServer((_request,response)=>{response.writeHead(200,{'Content-Type':'text/html'});response.end('<h1>Controlled provider document</h1>');});
 providerOrigin='http://localhost:'+await listen(providerServer);
 appServer=createServer((request,response)=>{
  const url=new URL(request.url,origin);
  if(url.pathname==='/auth/v1/authorize'){
   launches++;launchPrompts.push(url.searchParams.get('prompt'));assert.equal(url.searchParams.get('provider'),'azure');assert.equal(url.searchParams.get('code_challenge_method'),'s256');
   response.writeHead(302,{Location:providerOrigin+'/sign-in'});response.end();return;
  }
  if(url.pathname==='/auth/v1/token'){exchanges++;json(response,{},401);return;}
  if(url.pathname==='/auth/v1/user'){json(response,session().user);return;}
  if(url.pathname==='/api/v1/me/organizations'){
   organizationReads++;
   if(admission!=='allow'){json(response,{error_id:admission==='expired'?'authentication_required':admission==='denied'?'access_denied':'authorization_unavailable',error:'Request could not be completed',details:{}},admission==='expired'?401:admission==='denied'?403:503);return;}
   json(response,{organizations:[{org_id:org,name:'Controlled organization',membership_id:'1'}],next_cursor:null});return;
  }
  if(url.pathname.endsWith('/context/selection')){
   let body='';request.on('data',part=>{body+=part;});request.on('end',()=>{
    selections++;const operation=JSON.parse(body).operation_id;
    json(response,{operation_id:operation,status:'committed',result:{command:'select_organization',org_id:org,event_id:crypto.randomUUID()}});
   });return;
  }
  if(url.pathname==='/api/v1/me/preferences/language'){json(response,{preferred_locale:'en',revision:'0'});return;}
  if(url.pathname==='/v1/me/apps'){json(response,{apps:[]});return;}
  if(url.pathname.startsWith('/api/')||url.pathname.startsWith('/v1/')){json(response,{error_id:'authentication_required'},401);return;}
  const file=resolve(dist,'.'+url.pathname);
  if(!file.startsWith(dist+'/')&&file!==dist){response.writeHead(404);response.end();return;}
  const selected=existsSync(file)&&extname(file)?file:join(dist,'index.html');
  response.writeHead(200,{'Content-Type':({'.js':'text/javascript','.css':'text/css','.html':'text/html'}[extname(selected)]??'application/octet-stream'),'Cache-Control':'public, max-age=60'});
  response.end(readFileSync(selected));
 });
 origin='http://127.0.0.1:'+await listen(appServer);
 const build=spawnSync(process.execPath,[join(root,'apps/leave/web/node_modules/vite/bin/vite.js'),'build','--outDir',dist],{
  cwd:join(root,'apps/leave/web'),env:{...process.env,VITE_LEAVE_AUTH_URL:origin,VITE_LEAVE_AUTH_ANON_KEY:'synthetic-public-key',VITE_LEAVE_DIRECTORY_ORIGIN:origin},encoding:'utf8'});
 writeFileSync(join(output,'build.log'),(build.stdout??'')+(build.stderr??''),{mode:0o600});assert.equal(build.status,0,'isolated static Leave build failed');
 // A headless-shell reload is not cache coverage. Use the selected full browser
 // (or Playwright's installed full Chromium), and prove persisted restoration.
 browser=await chromium.launch({headless:true,executablePath:process.env.SCAFFOLD_CHROMIUM??chromium.executablePath(),ignoreDefaultArgs:['--disable-back-forward-cache']});
});
after(async()=>{
 await browser?.close();
 for(const server of [appServer,providerServer])if(server){server.closeAllConnections();await new Promise(resolve=>server.close(resolve));}
});

for(const selectAccount of [false,true])test(`browser Back restores the actual cached Leave document and permits fresh ${selectAccount?'account selection':'normal sign-in'}`,async()=>{
 const context=await browser.newContext();
 try{
  await context.addInitScript(()=>{
   globalThis.__leaveCacheObservation={document:crypto.randomUUID(),shows:[]};
   addEventListener('pageshow',event=>globalThis.__leaveCacheObservation.shows.push(event.persisted));
  });
  const page=await context.newPage();await page.goto(origin);
  await expect(page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible();
  const document=await page.evaluate(()=>globalThis.__leaveCacheObservation.document),beforeLaunches=launches;
  await page.getByRole('button',{name:selectAccount?'Use another Microsoft account':'Sign in with Microsoft',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Controlled provider document'})).toBeVisible();
  await page.goBack({waitUntil:'commit'});
  const restore=await page.evaluate(()=>globalThis.__leaveCacheObservation);
  writeFileSync(join(output,'restoration.json'),JSON.stringify(restore,null,2)+'\n',{mode:0o600});
  assert.equal(restore.document,document,'the regression must restore the original heap, not reload');
  assert.equal(restore.shows.at(-1),true,'pageshow.persisted must prove actual history-cache restoration');
  await expect(page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible({timeout:3000});
  await expect(page.getByText('Checking current access…')).toHaveCount(0);
  await page.getByRole('button',{name:selectAccount?'Use another Microsoft account':'Sign in with Microsoft',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Controlled provider document'})).toBeVisible();
  assert.equal(launches,beforeLaunches+2);assert.deepEqual(launchPrompts.slice(-2),selectAccount?['select_account','select_account']:[null,null]);assert.equal(exchanges,0);
 }finally{await context.close();}
});

for(const outcome of ['denied','unavailable'])test(`cached Back freshly checks existing session and preserves ${outcome} without cached workspace`,async()=>{
 const context=await browser.newContext();admission='allow';
 try{
  await context.addInitScript(value=>{
   if(!localStorage.getItem('leave-auth-v1'))localStorage.setItem('leave-auth-v1',value);
   globalThis.__leaveCacheObservation={document:crypto.randomUUID(),shows:[]};
   addEventListener('pageshow',event=>globalThis.__leaveCacheObservation.shows.push(event.persisted));
  },JSON.stringify(session()));
  const page=await context.newPage();await page.goto(origin);
  await expect(page.getByText('Welcome to Leave.')).toBeVisible();
  const beforeReads=organizationReads;
  await page.evaluate(()=>{dispatchEvent(new PageTransitionEvent('pageshow',{persisted:false}));dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));});
  await expect(page.getByText('Welcome to Leave.')).toBeVisible();assert.equal(organizationReads,beforeReads,'ordinary/unrelated pageshow must not restart an active adapter');
  admission='expired';await page.getByRole('button',{name:'Refresh organization access'}).click();
  await expect(page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible();
  const document=await page.evaluate(()=>globalThis.__leaveCacheObservation.document);
  await page.getByRole('button',{name:'Sign in with Microsoft'}).click();
  await expect(page.getByRole('heading',{name:'Controlled provider document'})).toBeVisible();
  admission=outcome;const reads=organizationReads,events=selections;
  await page.goBack({waitUntil:'commit'});
  const restore=await page.evaluate(()=>globalThis.__leaveCacheObservation);
  assert.equal(restore.document,document);assert.equal(restore.shows.at(-1),true);
  await expect(page.getByText(outcome==='denied'?'You do not have access to Leave.':'Current access could not be checked.')).toBeVisible();
  await expect(page.getByText('Welcome to Leave.')).toHaveCount(0);
  assert.ok(organizationReads>reads,'restored existing session needs fresh admission');assert.equal(selections,events,'failed restored admission must not select a cached organization');
 }finally{await context.close();admission='allow';}
});
