/** Controlled full-document OAuth adapter tests. All provider/business responses are
 * explicit doubles; this does not qualify real Entra or native authorization. */
import {before,after,test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,mkdirSync,writeFileSync} from 'node:fs';
import {spawn} from 'node:child_process';
import {createServer} from 'node:net';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {chromium,expect} from '@playwright/test';
const root=fileURLToPath(new URL('../../../',import.meta.url)),web=process.env.LEAVE_SESSION_WEB_DIR??join(root,'apps/leave/web');
let browser,server,origin,output;
const account='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',foreign='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',org='11111111-1111-4111-8111-111111111111',second='22222222-2222-4222-8222-222222222222';
before(async()=>{
 const parent=join(root,'platform/deployment/.local/e1-a1-review');mkdirSync(parent,{recursive:true});output=mkdtempSync(join(parent,'browser-'));
 const reserve=createServer();reserve.listen(0,'127.0.0.1');await once(reserve,'listening');const port=reserve.address().port;await new Promise(r=>reserve.close(r));origin='http://127.0.0.1:'+port;
 const config=join(output,'vite.config.mjs');writeFileSync(config,`import {mergeConfig} from ${JSON.stringify(join(web,'node_modules/vite/dist/node/index.js'))};import base from ${JSON.stringify(join(web,'vite.config.ts'))};export default mergeConfig(typeof base==='function'?await base({command:'serve',mode:'development'}):base,{root:${JSON.stringify(web)},cacheDir:${JSON.stringify(join(output,'vite-cache'))},oxc:{tsconfig:${JSON.stringify(join(web,'tsconfig.json'))}},optimizeDeps:{rolldownOptions:{transform:{tsconfig:${JSON.stringify(join(web,'tsconfig.json'))}}}},server:{port:${port}},define:{'import.meta.env.VITE_LEAVE_AUTH_URL':${JSON.stringify(JSON.stringify(origin))},'import.meta.env.VITE_LEAVE_AUTH_ANON_KEY':${JSON.stringify(JSON.stringify('synthetic-public-key'))}}});`);
 server=spawn(process.execPath,[join(web,'node_modules/vite/bin/vite.js'),'--config',config],{cwd:web,stdio:['ignore','pipe','pipe']});let log='';for(const stream of [server.stdout,server.stderr])stream.on('data',data=>{log+=data;writeFileSync(join(output,'vite.log'),log);});
 for(let i=0;i<80;i++){if(server.exitCode!==null)throw Error('controlled_vite_start_failed');try{if((await fetch(origin)).ok)break;}catch{}await new Promise(r=>setTimeout(r,50));}
 assert.ok((await fetch(origin)).ok);browser=await chromium.launch({headless:true});
});
after(async()=>{await browser?.close();if(server&&server.exitCode===null){server.kill('SIGTERM');await once(server,'exit');}});
function session(subject,version=0){const exp=Math.floor(Date.now()/1000)+3600,encode=value=>Buffer.from(JSON.stringify(value)).toString('base64url');return{access_token:encode({alg:'HS256',typ:'JWT'})+'.'+encode({sub:subject,exp,role:'authenticated',version})+'.controlled',refresh_token:'controlled-refresh',token_type:'bearer',expires_in:3600,expires_at:exp,user:{id:subject,aud:'authenticated',role:'authenticated',email:'synthetic@example.invalid',app_metadata:{provider:'azure'},user_metadata:{},created_at:new Date().toISOString()}};}
const draftId='33333333-3333-4333-8333-333333333333', previousDraftPath='/organizations/'+second+'/drafts/'+draftId;
const date={text:'',format:'dmy_numeric_v1'};
const savedInput={input_version:1,leave_type_id:null,duration_mode:null,note:'Saved before expiry',full_days:{start:date,end:date},half_day:{date},hours:{date,duration:{text:'',format:'decimal_hours_dot_v1'}}};
const noteField=page=>page.getByRole('textbox',{name:'Note (optional)'});
const signInAction=page=>page.getByRole('button',{name:'Sign in with Microsoft',exact:true});
const interactive=page=>expect(signInAction(page)).toBeVisible({timeout:15000});
const noMutations=state=>{assert.deepEqual(state.mutations,[]);assert.deepEqual(state.errors,[]);};
async function fixture(){
 const context=await browser.newContext(),page=await context.newPage(),state={account,deny:false,noOrganizations:false,launches:0,prompts:[],exchanges:0,refreshes:0,selections:[],editorReads:[],errors:[],draftEnabled:false,refreshFailure:null,expireSave:false,revision:'1',input:savedInput,saves:[],lookups:[],mutations:[],receipts:new Map()};page.on('pageerror',e=>state.errors.push(e.message));
 await context.route(origin+'/auth/v1/**',async route=>{const url=new URL(route.request().url());
  if(url.pathname==='/auth/v1/authorize'){state.launches++;state.prompts.push(url.searchParams.get('prompt'));assert.equal(url.searchParams.get('provider'),'azure');assert.equal(url.searchParams.get('code_challenge_method'),'s256');await route.fulfill({contentType:'text/html',body:'<p>Controlled provider document</p>'});return;}
  if(url.pathname==='/auth/v1/token'){
   if(url.searchParams.get('grant_type')==='refresh_token'){
    state.refreshes++;
    if(state.holdRefresh)await state.holdRefresh;
    if(state.refreshFailure){await route.fulfill(state.refreshFailure);return;}
    state.beforeRefresh?.();
   }else state.exchanges++;
   await route.fulfill({json:session(state.account,state.refreshes)});return;
  }
  if(url.pathname==='/auth/v1/logout'){await route.fulfill({status:204});return;}
  await route.fulfill({json:session(state.account).user});
 });
 await context.route('**/api/v1/**',async route=>{const path=new URL(route.request().url()).pathname;
  if(path==='/api/v1/me/organizations'){
   state.organizationReads=(state.organizationReads??0)+1;
   if(state.organizationReads===state.failOrganizationRead)return route.fulfill({status:503,json:{error_id:'api_unavailable',error:'Synthetic organization outage',details:{}}});
   await route.fulfill(state.deny?{status:state.deny==='access'?403:401,json:{error_id:state.deny==='access'?'access_denied':'authentication_required',error:'Current access refused',details:{}}}:{json:{organizations:state.noOrganizations?[]:[{org_id:org,name:'First organization',membership_id:'1'},{org_id:second,name:'Second organization',membership_id:'2'}].filter(value=>(!state.hideSecond||value.org_id!==second)&&(!state.onlySecond||value.org_id===second)),next_cursor:null}});return;
  }
  if(path.endsWith('/context/selection')){
   const operation=route.request().postDataJSON().operation_id,scope=path.split('/')[4];state.selections.push({operation,scope});
   if(state.holdSelection&&scope===second)await state.holdSelection;
   await route.fulfill({json:{operation_id:operation,status:'committed',result:{command:'select_organization',org_id:scope,event_id:crypto.randomUUID()}}});return;
  }
  if(path.endsWith('/editor'))state.editorReads.push(path);
  if(state.draftEnabled){
   const editability=state.readOnly?{status:'read_only',reason:'permission_missing'}:{status:'editable'};
   const scope=path.split('/')[4],context={status:'ready',org_id:scope,employment_id:scope,editability,setup_notices:[],scope_generation:state.closed?'1':'0',active_draft:state.closed||scope!==second?null:{draft_id:draftId,revision:state.revision}};
   const draft={org_id:second,draft_id:draftId,revision:state.revision,...(state.closed?{state:'discarded',discarded_at:'2026-11-25T00:00:00Z'}:{state:'active',editability,setup_notices:[],updated_at:'2026-11-25T00:00:00Z',input:state.input})};
   const choicesFor=selected=>{
    const choice=state.choice,matching=choice&&choice.type_id===selected;
    return {choices:choice?[choice]:[],next_cursor:null,selected:matching?{status:'available',choice}:{status:selected?'obsolete':'not_requested'}};
   };
   const failure=(status,error_id,details={})=>route.fulfill({status,json:{error_id,error:'Synthetic owner response',details}});
   if(path.endsWith('/me/draft-context'))return route.fulfill({json:context});
   if(path.endsWith('/editor')){
    if(state.holdEditor)await state.holdEditor;
    if(state.editorError)return failure(state.editorError==='authentication_required'?401:404,state.editorError);
    return route.fulfill({json:state.closed?{context,draft}:{context,draft,choices:choicesFor(state.input.leave_type_id)}});
   }
   if(path.includes('/operations/')){
    const operation=path.split('/').at(-1);state.lookups.push(operation);
    if(state.rejectLookup){state.rejectLookup=false;return failure(401,'authentication_required');}
    return route.fulfill({json:state.receipts.get(operation)??{status:'unresolved',operation_id:operation}});
   }
   if(path.endsWith('/input')){
    const saved=route.request().postDataJSON();state.saves.push(saved);
    if(state.expireSave==='before')return failure(401,'authentication_required');
    if(saved.expected_revision!==state.revision)return failure(409,'leave.draft_revision_conflict',{current_revision:state.revision});
    state.revision=String(BigInt(state.revision)+1n);state.input=saved.input;
    const receipt={status:'committed',operation_id:saved.operation_id,result:{command:'save',disposition:'saved',draft_id:draftId,revision:state.revision,scope_generation:'0'}};
    state.receipts.set(saved.operation_id,receipt);
    if(state.holdSave)await state.holdSave;
    if(state.expireSave==='after'){
     state.expireSave=false;state.rejectLookup=true;
     return route.abort('failed');
    }
    return route.fulfill({json:receipt});
   }
   if(path.endsWith('/discard')){
    const command=route.request().postDataJSON();(state.discards??=[]).push(command);
    if(state.discardMode==='unresolved'){state.discardMode=null;return failure(401,'authentication_required');}
    assert.equal(command.expected_revision,state.revision);
    state.closed=true;state.revision=String(BigInt(state.revision)+1n);
    const receipt={status:'committed',operation_id:command.operation_id,result:{command:'discard',disposition:'discarded',draft_id:draftId,revision:state.revision,scope_generation:'1'}};
    if(state.discardMode!=='missing-receipt')state.receipts.set(command.operation_id,receipt);
    if(state.discardMode){state.rejectLookup=true;return route.abort('failed');}
    return route.fulfill({json:receipt});
   }
   if(path.endsWith('/drafts/'+draftId))return route.fulfill({json:draft});
   if(path.endsWith('/draft-choices')){
    const selected=new URL(route.request().url()).searchParams.get('selected_type_id');
    (state.choiceReads??=[]).push({selected,refreshes:state.refreshes});
    return route.fulfill({json:choicesFor(selected)});
   }
   if(route.request().method()!=='GET')state.mutations.push(path);
  }
  await route.fulfill({json:{preferred_locale:'en',revision:'0'}});
 });
 await context.route('**/v1/me/apps**',route=>route.fulfill({json:{apps:[]}}));
 async function launch(selectAccount=false){await page.getByRole('button',{name:selectAccount?'Use another Microsoft account':'Sign in with Microsoft',exact:true}).click();await expect(page.getByText('Controlled provider document')).toBeVisible();assert.equal(state.prompts.at(-1),selectAccount?'select_account':null);}
 async function callback(code='controlled'){await page.goto(origin+'/auth/callback?code='+code);}
 async function establish(){await page.goto(origin);await launch();await callback();await page.getByRole('combobox',{name:'Choose organization'}).selectOption(second);await expect(page.getByRole('heading',{name:'Second organization',exact:true})).toBeVisible();assert.equal(state.selections.length,1);}
 async function requireSignIn(){state.deny=true;await page.getByRole('button',{name:'Refresh organization access'}).click();await expect(page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible();state.deny=false;}
 async function openDraft(){state.draftEnabled=true;await establish();await page.getByRole('button',{name:'Open application',exact:true}).click();await expect(noteField(page)).toHaveValue(savedInput.note);}
 return{page,context,state,launch,callback,establish,requireSignIn,openDraft};
}
const expiredRefresh={status:400,headers:{'x-supabase-api-version':'2024-01-01'},json:{code:'refresh_token_not_found',msg:'Refresh token is invalid'}};
test('draft sign-in restores only current saved input after a committed Save loses its response',async()=>{
 const f=await fixture();try{
  await f.openDraft();f.state.expireSave='after';f.state.refreshFailure=expiredRefresh;
  let release;f.state.holdSave=new Promise(resolve=>{release=resolve;});
  const note=noteField(f.page);
  try{
   await note.fill('Committed before sign-in');
   await expect.poll(()=>f.state.saves.length).toBe(1);
   await note.fill('Newer unsent typing');
  }finally{release();}
  await interactive(f.page);
  await expect(f.page.getByText(/Saving is paused.*changes may be lost/)).toBeVisible();
  assert.equal(f.state.refreshes,1);
  await f.launch();
  const flow=await f.page.evaluate(()=>JSON.parse(sessionStorage.getItem('leave.oauth.v1')));
  assert.deepEqual(flow.return_intent,{account_id:account,scope_id:second,draft_id:draftId});
  assert.doesNotMatch(JSON.stringify(flow),/Committed before|Newer unsent/);
  assert.ok(!JSON.stringify(flow).includes(f.state.saves[0].operation_id));
  f.state.expireSave=false;await f.callback('draft-same-user');
  await expect(note).toHaveValue('Committed before sign-in');
  await expect(f.page.getByText('Only your saved changes were restored.')).toBeVisible();
  assert.equal(new URL(f.page.url()).pathname,previousDraftPath);
  assert.equal(f.state.selections.length,2);
  assert.equal(await f.page.evaluate(()=>sessionStorage.getItem('leave.oauth.v1')),null);
  assert.equal(f.state.saves.length,1);assert.deepEqual(f.state.lookups,[f.state.saves[0].operation_id]);assert.deepEqual(f.state.mutations,[]);
  await note.fill('New edit after return');
  await expect.poll(()=>f.state.revision).toBe('3');
  assert.equal(f.state.saves[1].expected_revision,'2');
  assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});
async function reachDraftSignIn(f){
 await f.openDraft();f.state.expireSave='before';f.state.refreshFailure=expiredRefresh;
 await noteField(f.page).fill('Unsent during expiry');
 await interactive(f.page);
 assert.equal(f.state.refreshes,1);
 await expect(noteField(f.page)).toHaveCount(0);
 await f.launch();
 f.state.expireSave=false;
}
const announceToken=async(page,value)=>page.evaluate(value=>{
 localStorage.setItem('leave-auth-v1',JSON.stringify(value));
 const channel=new BroadcastChannel('leave-auth-v1');
 channel.postMessage({event:'TOKEN_REFRESHED',session:value});channel.close();
},value);
test('return mode survives SDK lease replacement during a held composed editor open',async()=>{
 const f=await fixture();let release;try{
  await reachDraftSignIn(f);f.state.input={...savedInput,leave_type_id:org,duration_mode:'half_day'};
  f.state.holdEditor=new Promise(resolve=>{release=resolve;});
  await f.callback('replace-after-return-selection');
  await expect.poll(()=>f.state.editorReads.length).toBe(2);
  await announceToken(f.page,session(account,99));
  await expect.poll(()=>f.state.editorReads.length).toBe(3);
  release();await expect(noteField(f.page)).toHaveValue(savedInput.note);
  await expect(f.page.getByText('Only your saved changes were restored.')).toBeVisible();
  await f.page.clock.fastForward(5001);
  await expect(f.page.getByLabel('Leave type',{exact:true})).toHaveValue(org);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{release?.();await f.context.close();}
});
test('a temporary fresh return observation offers retry and preserves the same draft',async()=>{
 const f=await fixture();try{
  await reachDraftSignIn(f);f.state.failOrganizationRead=f.state.organizationReads+3;
  await f.callback('retry-organization-observation');
  const retry=f.page.getByRole('button',{name:'Retry draft return',exact:true});
  await expect(retry).toBeVisible();
  assert.equal(f.state.selections.length,1);assert.equal(f.state.editorReads.length,1);
  await retry.click();await expect(noteField(f.page)).toHaveValue(savedInput.note);
  await expect(f.page.getByText('Only your saved changes were restored.')).toBeVisible();
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{await f.context.close();}
});
test('Stay cancels a draft return with one eligible organization and offers fresh workspace navigation',async()=>{
 const f=await fixture();let release;try{
  await reachDraftSignIn(f);f.state.onlySecond=true;
  f.state.holdSelection=new Promise(resolve=>{release=resolve;});
  await f.callback('cancel-single-return');
  await expect.poll(()=>f.state.selections.length).toBe(2);
  await f.page.getByRole('button',{name:'Stay',exact:true}).click();
  const go=f.page.getByRole('button',{name:'Continue to Second organization',exact:true});
  await expect(go).toBeVisible();
  release();await go.click();
  await expect(f.page.getByRole('heading',{name:'Second organization',exact:true})).toBeVisible();
  assert.equal(new URL(f.page.url()).pathname,'/organizations/'+second);
  assert.equal(f.state.editorReads.length,1);assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{release?.();await f.context.close();}
});
test('idle SDK refresh credential rejection preserves the current draft for explicit Microsoft sign-in',async()=>{
 const f=await fixture();try{
  await f.page.clock.install();
  await f.openDraft();f.state.refreshFailure=expiredRefresh;
  await f.page.evaluate(()=>{
   const key='leave-auth-v1',value=JSON.parse(localStorage.getItem(key));
   value.expires_at=Math.floor(Date.now()/1000)-1;localStorage.setItem(key,JSON.stringify(value));
  });
  await f.page.clock.fastForward(61000);
  await expect.poll(()=>f.state.refreshes).toBeGreaterThan(0);
  await expect(f.page.getByText(/Saving is paused.*changes may be lost/)).toBeVisible();
  assert.deepEqual(f.state.saves,[]);
  await f.launch();
  assert.deepEqual(await f.page.evaluate(()=>JSON.parse(sessionStorage.getItem('leave.oauth.v1')).return_intent),
   {account_id:account,scope_id:second,draft_id:draftId});
  await f.callback('idle-expiry');
  await expect(noteField(f.page)).toHaveValue(savedInput.note);
  await expect(f.page.getByText('Only your saved changes were restored.')).toBeVisible();
  assert.deepEqual(f.state.saves,[]);noMutations(f.state);
 }finally{await f.context.close();}
});
test('cross-tab sign-out clears the open draft rather than treating it as local SDK expiry',async()=>{
 const f=await fixture();try{
  await f.openDraft();
  await f.page.evaluate(()=>{
   localStorage.removeItem('leave-auth-v1');
   const channel=new BroadcastChannel('leave-auth-v1');
   channel.postMessage({event:'SIGNED_OUT',session:null});channel.close();
  });
  await interactive(f.page);
  await expect(f.page.getByText(/Saving is paused.*changes may be lost/)).toHaveCount(0);
  assert.equal(new URL(f.page.url()).pathname,'/');
  await f.launch();
  assert.equal(await f.page.evaluate(()=>JSON.parse(sessionStorage.getItem('leave.oauth.v1')).return_intent),undefined);
  assert.deepEqual(f.state.saves,[]);noMutations(f.state);
 }finally{await f.context.close();}
});
test('cross-tab sign-out clears a draft immediately even while its explicit renewal is held',async()=>{
 const f=await fixture();let release;try{
  await f.openDraft();f.state.expireSave='before';f.state.refreshFailure=expiredRefresh;
  f.state.holdRefresh=new Promise(resolve=>{release=resolve;});
  await noteField(f.page).fill('Expired while saving');
  await expect.poll(()=>f.state.refreshes).toBe(1);
  await f.page.evaluate(()=>{
   localStorage.removeItem('leave-auth-v1');
   const channel=new BroadcastChannel('leave-auth-v1');
   channel.postMessage({event:'SIGNED_OUT',session:null});channel.close();
  });
  await expect(signInAction(f.page)).toBeVisible();
  await expect(f.page.getByText(/Saving is paused.*changes may be lost/)).toHaveCount(0);
  assert.equal(new URL(f.page.url()).pathname,'/');
  release();await f.launch();
  assert.equal(await f.page.evaluate(()=>JSON.parse(sessionStorage.getItem('leave.oauth.v1')).return_intent),undefined);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{release?.();await f.context.close();}
});
test('an old matching Save receipt cannot overwrite the newer revision read during SDK renewal',async()=>{
 const f=await fixture();let release;try{
  await f.openDraft();f.state.expireSave='after';
  f.state.holdSave=new Promise(resolve=>{release=resolve;});
  const note=noteField(f.page);
  await note.fill('Original committed input');
  await expect.poll(()=>f.state.saves.length).toBe(1);
  await note.fill('Local newer input');
  f.state.beforeRefresh=()=>{f.state.revision='3';f.state.input={...savedInput,note:'Another tab saved revision 3'};};
  release();
  await expect(f.page.getByText(/Your saved application changed/)).toBeVisible();
  await expect(note).toHaveValue('Local newer input');
  await f.page.clock.fastForward(5001);
  assert.equal(f.state.saves.length,1);
  assert.deepEqual(f.state.lookups,[f.state.saves[0].operation_id,f.state.saves[0].operation_id]);
  assert.equal(f.state.input.note,'Another tab saved revision 3');noMutations(f.state);
 }finally{release?.();await f.context.close();}
});
test('renewed choice resolution uses the surviving live type instead of a different saved type',async()=>{
 const f=await fixture();try{
  f.state.choice={type_id:org,version_id:second,name:'Synthetic annual leave',revision:'1',permitted_modes:['half_day']};
  await f.openDraft();f.state.expireSave='before';
  f.state.beforeRefresh=()=>{f.state.expireSave=false;};
  await f.page.getByLabel('Leave type',{exact:true}).selectOption(org);
  await expect.poll(()=>f.state.choiceReads?.some(read=>read.selected===org&&read.refreshes===1)).toBe(true);
  await expect(f.page.getByLabel('Duration',{exact:true})).toBeEnabled();
  await expect.poll(()=>f.state.revision).toBe('2');
  assert.deepEqual(f.state.saves,[f.state.saves[0],f.state.saves[0]]);noMutations(f.state);
 }finally{await f.context.close();}
});
for(const mode of ['committed','missing-receipt','unresolved'])test(`SDK renewal preserves the exact confirmed discard operation when ${mode}`,async()=>{
 const f=await fixture();try{
  await f.openDraft();f.state.discardMode=mode;
  await f.page.getByRole('button',{name:'Discard draft',exact:true}).click();
  await f.page.getByRole('alertdialog').getByRole('button',{name:'Discard draft',exact:true}).click();
  await expect.poll(()=>f.state.refreshes).toBe(1);
  const [original]=f.state.discards;
  if(mode==='committed'){
   await expect(f.page.getByRole('heading',{name:'My Leave',exact:true})).toBeFocused();
   assert.deepEqual(f.state.discards,[original]);
   assert.deepEqual(f.state.lookups,[original.operation_id,original.operation_id]);
  }else if(mode==='missing-receipt'){
   await expect(f.page.getByText('This application was discarded.',{exact:true})).toBeVisible();
   await expect(f.page.getByText(/discarded elsewhere/)).toHaveCount(0);
   assert.deepEqual(f.state.discards,[original]);
   assert.deepEqual(f.state.lookups,[original.operation_id,original.operation_id]);
  }else{
   await expect(f.page.getByRole('button',{name:'Retry discard',exact:true})).toBeVisible();
   assert.deepEqual(f.state.discards,[original]);assert.deepEqual(f.state.lookups,[]);
   await f.page.getByRole('button',{name:'Retry discard',exact:true}).click();
   await expect(f.page.getByRole('heading',{name:'My Leave',exact:true})).toBeFocused();
   assert.deepEqual(f.state.discards,[original,original]);
   assert.deepEqual(f.state.lookups,[original.operation_id]);
  }
  assert.deepEqual(f.state.saves,[]);noMutations(f.state);
 }finally{await f.context.close();}
});
test('same-editor SDK renewal resolves the original committed save and preserves newer typing',async()=>{
 const f=await fixture();try{
  await f.openDraft();f.state.expireSave='after';
  let release;f.state.holdSave=new Promise(resolve=>{release=resolve;});
  const note=noteField(f.page);
  try{
   await note.fill('Committed before refresh');
   await expect.poll(()=>f.state.saves.length).toBe(1);
   await note.fill('Newer input in the surviving editor');
  }finally{release();}
  await expect.poll(()=>f.state.refreshes).toBe(1);
  await expect(note).toHaveValue('Newer input in the surviving editor');
  await expect.poll(()=>f.state.revision).toBe('3');
  const [original,secondSave]=f.state.saves;
  assert.deepEqual(f.state.lookups,[original.operation_id,original.operation_id]);
  assert.equal(secondSave.input.note,'Newer input in the surviving editor');
  assert.equal(secondSave.expected_revision,'2');
  assert.notEqual(secondSave.operation_id,original.operation_id);
  assert.equal(f.state.launches,1);assert.equal(f.state.selections.length,1);
  await expect(f.page.getByText('Only your saved changes were restored.')).toHaveCount(0);
  noMutations(f.state);
 }finally{await f.context.close();}
});
test('transient SDK refresh failure offers Retry access and keeps the live editor recovery scoped',async()=>{
 const f=await fixture();try{
  await f.openDraft();f.state.expireSave='before';
  await f.page.clock.install();
  f.state.refreshFailure={status:503,json:{msg:'Synthetic provider unavailable'}};
  const note=noteField(f.page);
  await note.fill('Input held through provider outage');
  await expect(f.page.getByText('Your session could not be renewed. Saving is paused.')).toBeVisible({timeout:15000});
  await expect(note).toHaveCount(0);await expect(signInAction(f.page)).toHaveCount(0);
  assert.equal(f.state.launches,1);assert.equal(f.state.saves.length,1);
  const original=f.state.saves[0];
  const requestsBeforeDeadline=f.state.refreshes;
  await f.page.clock.fastForward(10000);
  assert.equal(f.state.refreshes,requestsBeforeDeadline);
  f.state.refreshFailure=null;f.state.expireSave=false;
  // Advance only wall time past the pinned SDK's failed-refresh cache.
  await f.page.clock.setSystemTime(Date.now()+90000);
  await f.page.getByRole('button',{name:'Retry access',exact:true}).click();
  await expect(note).toHaveValue('Input held through provider outage');
  await expect.poll(()=>f.state.revision).toBe('2');
  assert.deepEqual(f.state.saves,[original,original]);
  assert.deepEqual(f.state.lookups,[original.operation_id]);noMutations(f.state);
 }finally{await f.context.close();}
});
test('composed editor opening carries a typed authentication failure into draft return',async()=>{
 const f=await fixture();try{
  f.state.draftEnabled=true;await f.establish();
  f.state.editorError='authentication_required';f.state.refreshFailure=expiredRefresh;
  await f.page.getByRole('button',{name:'Open application',exact:true}).click();
  await interactive(f.page);await f.launch();f.state.editorError=null;
  await f.callback('opening-expiry');
  await expect(noteField(f.page)).toHaveValue(savedInput.note);
  await expect(f.page.getByText('Only your saved changes were restored.')).toBeVisible();
  assert.deepEqual(f.state.saves,[]);noMutations(f.state);
 }finally{await f.context.close();}
});
test('source Save expiry cancels the organization switch and returns to the source draft',async()=>{
 const f=await fixture();try{
  await f.openDraft();f.state.expireSave='before';f.state.refreshFailure=expiredRefresh;
  await noteField(f.page).fill('Unsaved before asking to switch');
  await f.page.locator('[aria-labelledby="task-title"]').getByRole('combobox',{name:'Choose organization'}).selectOption(org);
  await interactive(f.page);await f.launch();f.state.expireSave=false;await f.callback('source-draft');
  await expect(noteField(f.page)).toHaveValue(savedInput.note);
  assert.deepEqual(f.state.selections.map(value=>value.scope),[second,second]);
  assert.equal(new URL(f.page.url()).pathname,previousDraftPath);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{await f.context.close();}
});
for(const reason of ['foreign account','revoked organization','malformed draft','missing return'])test(`draft callback uses safe navigation for ${reason}`,async()=>{
 const f=await fixture();try{
  await reachDraftSignIn(f);
  if(reason==='foreign account')f.state.account=foreign;
  if(reason==='revoked organization')f.state.hideSecond=true;
  if(reason==='malformed draft'||reason==='missing return')await f.page.evaluate(reason=>{
   const key='leave.oauth.v1',flow=JSON.parse(sessionStorage.getItem(key));
   if(reason==='missing return')delete flow.return_intent;
   else flow.return_intent.draft_id='https://untrusted.invalid/saved';
   sessionStorage.setItem(key,JSON.stringify(flow));
  },reason);
  await f.callback(reason.replaceAll(' ','-'));
  await expect(f.page.getByRole('button',{name:'Refresh organization access'})).toBeVisible();
  await expect(noteField(f.page)).toHaveCount(0);
  if(reason==='foreign account'||reason==='revoked organization')await expect(f.page.getByText('Your previous draft could not be reopened. Choose an available organization to continue.')).toBeVisible();
  assert.equal(new URL(f.page.url()).pathname,'/');
  assert.equal(f.state.selections.length,1);assert.equal(f.state.editorReads.length,1);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
  if(reason==='revoked organization'){
   await f.page.getByRole('button',{name:'Continue to First organization'}).click();
   await expect(f.page.getByRole('heading',{name:'First organization',exact:true})).toBeVisible();
   assert.equal(f.state.editorReads.length,1);
  }
 }finally{await f.context.close();}
});
for(const current of ['read-only','closed','unavailable draft','obsolete choice'])test(`same-account draft return presents the current ${current} state without writes`,async()=>{
 const f=await fixture();try{
  await reachDraftSignIn(f);
  if(current==='read-only')f.state.readOnly=true;
  if(current==='closed')f.state.closed=true;
  if(current==='unavailable draft')f.state.editorError='resource_not_found';
  if(current==='obsolete choice')f.state.input={...savedInput,leave_type_id:org,duration_mode:'half_day'};
  await f.callback(current.replaceAll(' ','-'));
  if(current==='closed'){
   await expect(f.page.getByText('This application was discarded.')).toBeVisible();
   await expect(noteField(f.page)).toHaveCount(0);
  }else if(current==='unavailable draft'){
   await expect(f.page.getByText('You do not currently have access to this application.')).toBeVisible();
   await expect(noteField(f.page)).toHaveCount(0);
   assert.equal(new URL(f.page.url()).pathname,'/organizations/'+second);
  }else{
   await expect(noteField(f.page)).toHaveValue(savedInput.note);
   await expect(f.page.getByText('Only your saved changes were restored.')).toBeVisible();
   if(current==='read-only')await expect(noteField(f.page)).toBeDisabled();
   if(current==='obsolete choice'){
    await expect(f.page.getByLabel('Leave type',{exact:true})).toHaveValue(org);
    await expect(f.page.getByLabel('Duration',{exact:true})).toHaveValue('half_day');
    await f.page.clock.fastForward(5001);
    await expect(f.page.getByLabel('Leave type',{exact:true})).toHaveValue(org);
   }
  }
  assert.equal(f.state.selections.length,2);assert.equal(f.state.editorReads.length,2);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{await f.context.close();}
});
test('another tab and a repeated callback cannot reuse the draft return transaction',async()=>{
 const f=await fixture();try{
  await reachDraftSignIn(f);
  const other=await f.context.newPage();
  await other.goto(origin+'/auth/callback?code=another-tab');
  await expect(other.getByText('Current access could not be checked.')).toBeVisible();
  assert.equal(f.state.exchanges,1);assert.equal(f.state.editorReads.length,1);
  await f.callback('original-tab');await expect(noteField(f.page)).toHaveValue(savedInput.note);
  await f.callback('original-tab');await expect(f.page.getByText('Current access could not be checked.')).toBeVisible();
  assert.equal(f.state.exchanges,2);assert.equal(f.state.editorReads.length,2);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{await f.context.close();}
});
test('late return selection cannot reopen the previous draft after a newer organization choice',async()=>{
 const f=await fixture();let release;try{
  await reachDraftSignIn(f);f.state.holdSelection=new Promise(resolve=>{release=resolve;});
  await f.callback('late-selection');
  await expect(f.page.getByText('Confirming organization access…')).toBeVisible();
  await expect.poll(()=>f.state.selections.length).toBe(2);
  await f.page.getByRole('combobox',{name:'Choose organization'}).selectOption(org);
  await expect(f.page.getByRole('heading',{name:'First organization',exact:true})).toBeVisible();
  release();await expect(f.page.getByRole('heading',{name:'My Leave',exact:true})).toBeVisible();
  assert.equal(new URL(f.page.url()).pathname,'/organizations/'+org);
  assert.equal(f.state.editorReads.length,1);
  assert.deepEqual(f.state.selections.map(value=>value.scope),[second,second,org]);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{release?.();await f.context.close();}
});
test('replacement SDK admission reuses the same pending organization selection without losing the draft target',async()=>{
 const f=await fixture();let release;try{
  await reachDraftSignIn(f);f.state.holdSelection=new Promise(resolve=>{release=resolve;});
  await f.callback('replace-admission');
  await expect.poll(()=>f.state.selections.length).toBe(2);
  await f.page.evaluate(value=>{
   localStorage.setItem('leave-auth-v1',JSON.stringify(value));
   const channel=new BroadcastChannel('leave-auth-v1');
   channel.postMessage({event:'TOKEN_REFRESHED',session:value});
   channel.close();
  },session(account,99));
  await expect.poll(()=>f.state.selections.length).toBe(3);
  assert.deepEqual(f.state.selections[1],f.state.selections[2]);
  release();await expect(noteField(f.page)).toHaveValue(savedInput.note);
  assert.equal(f.state.editorReads.length,2);
  assert.equal(f.state.saves.length,1);noMutations(f.state);
 }finally{release?.();await f.context.close();}
});
test('a delayed original save changing the revision after callback conflicts with new edits',async()=>{
 const f=await fixture();try{
  await reachDraftSignIn(f);
  await f.callback('delayed-original-save');const note=noteField(f.page);
  await expect(note).toHaveValue(savedInput.note);
  f.state.revision='2';f.state.input={...savedInput,note:'Delayed committed data'};
  await note.fill('New typing after return');
  await expect(f.page.getByText(/Your saved application changed/)).toBeVisible();
  await expect(note).toHaveValue('New typing after return');
  assert.equal(f.state.saves[1].expected_revision,'1');
  assert.equal(f.state.input.note,'Delayed committed data');noMutations(f.state);
 }finally{await f.context.close();}
});
test('controlled full-page Microsoft return rechecks account/scope and requests a new audited selection',async()=>{
 const f=await fixture();try{await f.establish();await f.requireSignIn();await f.launch();await f.callback('same-user');
  await expect(f.page.getByRole('heading',{name:'Second organization',exact:true})).toBeVisible();assert.equal(f.state.selections.length,2);assert.equal(f.state.selections[1].scope,second);assert.notEqual(f.state.selections[0].operation,f.state.selections[1].operation);assert.equal(new URL(f.page.url()).pathname,'/organizations/'+second);assert.equal(f.state.exchanges,2);assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});
test('same-window sign-out and selected personal account discard the prior organization workspace',async()=>{
 const f=await fixture();try{
  await f.establish();await f.page.getByRole('button',{name:'Sign out',exact:true}).click();
  await expect(f.page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible();
  await expect(f.page.getByText('Welcome to Leave.')).toHaveCount(0);
  f.state.account=foreign;f.state.noOrganizations=true;
  await f.launch(true);await f.callback('personal-after-sign-out');
  await expect(f.page.getByText('You do not have access to a Leave organization.')).toBeVisible();
  await expect(f.page.getByRole('combobox',{name:'Choose organization'})).toHaveCount(0);
  await expect(f.page.getByText('Welcome to Leave.')).toHaveCount(0);
  assert.equal(f.state.launches,2);assert.equal(f.state.exchanges,2);assert.equal(f.state.selections.length,1);assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});

for(const boundary of ['explicit sign-out','access denied'])test(`${boundary} clears a previously established draft URL before another account retries access`,async()=>{
 const f=await fixture();try{
  await f.establish();
  await f.page.evaluate(path=>history.replaceState(null,'',path),previousDraftPath);
  if(boundary==='explicit sign-out')await f.page.getByRole('button',{name:'Sign out',exact:true}).click();
  else{f.state.deny='access';await f.page.getByRole('button',{name:'Refresh organization access'}).click();await expect(f.page.getByText('You do not have access to Leave.',{exact:true})).toBeVisible();}
  const retry=f.page.getByRole('button',{name:'Retry access',exact:true});
  await expect(retry).toBeVisible();
  assert.equal(new URL(f.page.url()).pathname,'/');
  f.state.deny=false;
  f.state.account=foreign;
  await f.page.evaluate(value=>localStorage.setItem('leave-auth-v1',JSON.stringify(value)),session(foreign));
  await retry.click();
  await expect(f.page.getByRole('combobox',{name:'Choose organization'})).toHaveValue('');
  await expect(f.page.getByRole('heading',{name:'Second organization',exact:true})).toHaveCount(0);
  assert.equal(f.state.selections.length,1);
  assert.deepEqual(f.state.editorReads,[]);
  assert.equal(new URL(f.page.url()).pathname,'/');
  assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});

test('anonymous first-load bookmark keeps its route while requesting sign-in',async()=>{
 const f=await fixture();try{
  await f.page.goto(origin+previousDraftPath);
  await expect(f.page.getByRole('button',{name:'Sign in with Microsoft',exact:true})).toBeVisible();
  assert.equal(new URL(f.page.url()).pathname,previousDraftPath);
  assert.deepEqual(f.state.selections,[]);
  assert.deepEqual(f.state.editorReads,[]);
 }finally{await f.context.close();}
});
for(const selectAccount of [false,true])for(const refusal of ['foreign-account','stale-flow'])test(`controlled full-page ${selectAccount?'account-selector':'normal'} return refuses ${refusal} without prior scope or selection`,async()=>{
 const f=await fixture();try{await f.establish();await f.requireSignIn();await f.launch(selectAccount);
  if(refusal==='foreign-account')f.state.account=foreign;
  else {await f.page.evaluate(()=>{const raw=JSON.parse(sessionStorage.getItem('leave.oauth.v1'));raw.created_at=0;sessionStorage.setItem('leave.oauth.v1',JSON.stringify(raw));});}
  await f.callback(refusal);
  if(refusal==='foreign-account')await expect(f.page.getByRole('combobox',{name:'Choose organization'})).toBeVisible();else await expect(f.page.getByText('Current access could not be checked.')).toBeVisible();
  await expect(f.page.getByText('Welcome to Leave.')).toHaveCount(0);assert.equal(f.state.selections.length,1);assert.equal(await f.page.evaluate(()=>sessionStorage.getItem('leave.oauth.v1')),null);assert.equal(f.state.exchanges,refusal==='foreign-account'?2:1);assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});
test('explicit sign-in restarts Back-abandoned and expired flows with concurrent launch deduplication',async()=>{
 const f=await fixture();try{await f.page.goto(origin);await f.launch();await f.page.goBack();await expect(f.page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible();const first=await f.page.evaluate(()=>JSON.parse(sessionStorage.getItem('leave.oauth.v1')).flow_id);
  await f.launch();assert.equal(f.state.launches,2);await f.page.goBack();const secondFlow=await f.page.evaluate(()=>{const raw=JSON.parse(sessionStorage.getItem('leave.oauth.v1'));raw.created_at=0;sessionStorage.setItem('leave.oauth.v1',JSON.stringify(raw));return raw.flow_id;});assert.notEqual(first,secondFlow);
  await f.page.evaluate(()=>{void import('/src/leave-session.ts').then(({leaveSession})=>{void leaveSession.signIn();void leaveSession.signIn();});});await expect(f.page.getByText('Controlled provider document')).toBeVisible();assert.equal(f.state.launches,3);
  await f.callback('restarted');await expect(f.page.getByRole('combobox',{name:'Choose organization'})).toBeVisible();assert.equal(f.state.exchanges,1);
  await f.callback('restarted');await expect(f.page.getByText('Current access could not be checked.')).toBeVisible();assert.equal(f.state.exchanges,1);assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});
test('unused and disposed session adapters ignore persisted page lifecycle events',async()=>{
 const f=await fixture();try{
  await f.page.goto(origin);await expect(f.page.getByRole('button',{name:'Sign in with Microsoft'})).toBeVisible();
  const result=await f.page.evaluate(async()=>{
   const {createLeaveSession}=await import('/src/leave-session.ts');
   const adapter=createLeaveSession({url:location.origin,key:'synthetic-public-key'});
   await adapter.start();const initial=adapter.snapshot().revision;
   dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
   await Promise.resolve();const unchanged=adapter.snapshot().revision===initial;
   adapter.dispose();const disposed=adapter.snapshot().revision;
   await adapter.signIn(true);
   dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
   await Promise.resolve();return{unchanged,staysDisposed:adapter.snapshot().revision===disposed};
  });
  assert.deepEqual(result,{unchanged:true,staysDisposed:true});assert.equal(f.state.launches,0);assert.deepEqual(f.state.errors,[]);
 }finally{await f.context.close();}
});
