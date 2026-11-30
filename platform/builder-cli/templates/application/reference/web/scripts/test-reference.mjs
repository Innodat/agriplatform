// GENERATED Reference assertions. Native provider/Access proof is a separate gate.
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {createReferenceClient,validLabel} from '../src/api/reference.ts';
import {createRecordController} from '../src/reference-controller.ts';
const org='11111111-1111-4111-8111-111111111111',operation='22222222-2222-4222-8222-222222222222',record='33333333-3333-4333-8333-333333333333',actor='44444444-4444-4444-8444-444444444444';
const receipt={result_version:1,command_type:'reference.record.create',operation_id:operation,org_id:org,record_id:record,created_by_actor_id:actor,created_at:'2026-10-28T12:00:00+00:00'};
const stored={id:record,org_id:org,label:'Exact  Label ',created_by_actor_id:actor,created_at:receipt.created_at,updated_by_actor_id:actor,updated_at:receipt.created_at};
const signal=()=>new AbortController().signal;
const respond=(value,status=200)=>new Response(JSON.stringify(value),{status});
function harness(client){let current=true,state;const controller=new AbortController();const app=createRecordController({client,org,newId:()=>operation,publish:value=>state=value,acquire:()=>({session:{account_id:actor,access_token:'TOKEN'},context:{},signal:controller.signal,isCurrent:()=>current,release(){}})});return{app,state:()=>state,invalidate(){current=false;controller.abort();app.dispose();}};}
test('exact label validation does not trim, normalize or accept identity fields',()=>{for(const label of ['', ' leading','é','a\n','a\r','a\u2028','a'.repeat(81)])assert.equal(validLabel(label),false);for(const label of ['A','Exact  Label ','0_- .'])assert.equal(validLabel(label),true);});
test('bounded client sends owner routes, exact input and bearer; validates scope and attribution',async()=>{
 const requests=[];const client=createReferenceClient(async(path,options)=>{requests.push({path,options});return respond(receipt,201);});
 const result=await client.create('TOKEN',signal(),org,operation,'Exact  Label ');assert.equal(result.ok,true);assert.equal(requests[0].path,`/api/v1/organizations/${org}/records`);assert.deepEqual(JSON.parse(requests[0].options.body),{operation_id:operation,label:'Exact  Label '});assert.equal(requests[0].options.headers.Authorization,'Bearer TOKEN');assert.equal(requests[0].options.redirect,'error');
 const foreign=createReferenceClient(async()=>respond({...receipt,org_id:actor}));assert.equal((await foreign.create('T',signal(),org,operation,'A')).error_id,'invalid_response');
 const spoof=createReferenceClient(async()=>respond({...receipt,secret:'NO'}));assert.equal((await spoof.create('T',signal(),org,operation,'A')).error_id,'invalid_response');
});
test('organization pagination and empty success are closed and canonical',async()=>{
 const client=createReferenceClient(async()=>respond({organizations:[],next_cursor:null}));assert.deepEqual((await client.organizations('T',signal())).value,{organizations:[],next_cursor:null});
 for(const body of [{organizations:[],next_cursor:'x'},{organizations:[{org_id:org,name:'Org',membership_id:'01'}],next_cursor:null},{organizations:[],next_cursor:null,extra:true}]){const malformed=createReferenceClient(async()=>respond(body));assert.equal((await malformed.organizations('T',signal())).ok,false);}
});
test('typed denial, expiry and outage never produce success-shaped results',async()=>{
 for(const [status,error_id] of [[401,'authentication_required'],[403,'access_denied'],[503,'authorization_unavailable']]){const client=createReferenceClient(async()=>respond({error_id,error:'safe',details:{}},status));assert.deepEqual(await client.read('T',signal(),org,record),{ok:false,error_id,status});}
 const bad=createReferenceClient(async()=>respond({error_id:'unknown',error:'sensitive',details:{secret:'NO'}},503));assert.equal((await bad.read('T',signal(),org,record)).error_id,'invalid_response');
});
test('oversized or malformed response, cancellation and transport error fail safely',async()=>{
 for(const request of [async()=>new Response('x'.repeat(65537)),async()=>new Response('{'),async()=>{throw Error('SENSITIVE');}]){const result=await createReferenceClient(request).read('T',signal(),org,record);assert.equal(result.ok,false);assert.equal(JSON.stringify(result).includes('SENSITIVE'),false);}
 const stopped=new AbortController();stopped.abort();let calls=0;const result=await createReferenceClient(async()=>{calls++;return respond(stored);}).read('T',stopped.signal,org,record);assert.equal(result.error_id,'cancelled');assert.equal(calls,0);
});
test('lost response retains one immutable operation/label; lookup202 and retry never replace it',async()=>{
 const creates=[];let attempt=0;const client={create:async(...args)=>{creates.push(args);return ++attempt===1?{ok:false,error_id:'api_unavailable',status:0}:{ok:true,value:receipt,status:200};},lookup:async()=>({ok:true,value:{status:'unresolved',operation_id:operation},status:202}),read:async()=>({ok:true,value:stored,status:200})};
 const h=harness(client);await h.app.create('Exact  Label ');assert.equal(h.state().kind,'unresolved');await h.app.create('Changed');assert.equal(creates.length,1);await h.app.check();assert.equal(h.state().kind,'unresolved');await h.app.retry();assert.equal(h.state().kind,'committed');assert.equal(creates.length,2);for(const args of creates){assert.equal(args[3],operation);assert.equal(args[4],'Exact  Label ');}assert.equal(h.state().record,undefined);await h.app.read();assert.deepEqual(h.state().record,stored);
});
test('late create/read response is rejected after session or organization transition',async()=>{
 let finish;const h=harness({create:()=>new Promise(resolve=>finish=resolve)});const work=h.app.create('A');h.invalidate();finish({ok:true,value:receipt,status:201});await work;assert.equal(h.app.state().kind,'idle');assert.equal(h.state().receipt,undefined);
});
test('create-only authority never synthesizes read data and payload mismatch retains recovery identity',async()=>{
 const h=harness({create:async()=>({ok:true,value:receipt,status:201}),read:async()=>({ok:false,error_id:'access_denied',status:403})});await h.app.create('A');assert.equal(h.state().record,undefined);await h.app.read();assert.equal(h.state().record,undefined);assert.equal(h.state().error_id,'access_denied');
 const mismatch=harness({create:async()=>({ok:false,error_id:'operation_payload_mismatch',status:409})});await mismatch.app.create('A');assert.equal(mismatch.state().operation_id,operation);assert.equal(mismatch.state().label,'A');assert.equal(mismatch.state().kind,'unresolved');
});
test('cancellation settles even if transport or response body ignores abort',async()=>{
 for(const transport of [()=>new Promise(()=>{}),async()=>new Response(new ReadableStream({pull(){return new Promise(()=>{});},cancel(){return new Promise(()=>{});}}))]){
  const stop=new AbortController();const pending=createReferenceClient(transport).organizations('T',stop.signal);await new Promise(resolve=>setTimeout(resolve,5));stop.abort();
  const result=await Promise.race([pending,new Promise(resolve=>setTimeout(()=>resolve('stalled'),50))]);assert.notEqual(result,'stalled');assert.equal(result.error_id,'cancelled');
 }
});
test('a new current read masks prior data while executing and after denial',async()=>{
 let attempt=0,finish;const h=harness({create:async()=>({ok:true,value:receipt,status:201}),read:async()=>++attempt===1?{ok:true,value:stored,status:200}:new Promise(resolve=>finish=resolve)});await h.app.create('A');await h.app.read();assert.ok(h.state().record);const reading=h.app.read();assert.equal(h.state().record,undefined);finish({ok:false,error_id:'access_denied',status:403});await reading;assert.equal(h.state().record,undefined);
});
test('Auth transport rejects an ignored-abort request and its late successful response',async()=>{
 const {fetchProviderResponse}=await import('../src/auth-provider-transport.ts');const stop=new AbortController();let finish,calls=0;
 const pending=fetchProviderResponse(()=>{calls++;return new Promise(resolve=>finish=resolve);},'https://provider.invalid/auth/v1/token',{},stop.signal).then(()=>({ok:true}),()=>({ok:false}));stop.abort();
 const result=await Promise.race([pending,new Promise(resolve=>setTimeout(()=>resolve('stalled'),50))]);assert.deepEqual(result,{ok:false});finish(respond({access_token:'LATE_PRIVATE_TOKEN'}));assert.deepEqual(await pending,{ok:false});assert.equal(calls,1);
});
test('Auth transport cancels a stalled body without awaiting stalled cleanup',async()=>{
 const {fetchProviderResponse}=await import('../src/auth-provider-transport.ts');const stop=new AbortController();
 const pending=fetchProviderResponse(async()=>new Response(new ReadableStream({pull(){return new Promise(()=>{});},cancel(){return new Promise(()=>{});}})),'https://provider.invalid/auth/v1/token',{},stop.signal).then(async response=>{await response.text();return{ok:true};},()=>({ok:false}));await new Promise(resolve=>setTimeout(resolve,5));stop.abort();
 const result=await Promise.race([pending,new Promise(resolve=>setTimeout(()=>resolve('stalled'),50))]);assert.deepEqual(result,{ok:false});
});
for(const stalled of ['request','body'])test(`API total deadline resolves a stalled ${stalled} and retains the exact pending command`,async t=>{
 t.mock.timers.enable({apis:['setTimeout']});const requests=[];
 const client=createReferenceClient((path,options)=>{requests.push({path,options});return stalled==='request'?new Promise(()=>{}):Promise.resolve(new Response(new ReadableStream({pull(){return new Promise(()=>{});},cancel(){return new Promise(()=>{});}})));});
 const h=harness(client);let settled=false;const work=h.app.create('Deadline exact  label ').then(()=>{settled=true;});await new Promise(resolve=>setImmediate(resolve));
 t.mock.timers.tick(9999);await new Promise(resolve=>setImmediate(resolve));assert.equal(settled,false);assert.equal(h.state().kind,'working');
 t.mock.timers.tick(1);await new Promise(resolve=>setImmediate(resolve));assert.equal(settled,true,'the total deadline must settle without caller cancellation');await work;
 assert.equal(h.state().kind,'unresolved');assert.equal(h.state().error_id,'api_unavailable');assert.equal(h.state().operation_id,operation);assert.equal(h.state().label,'Deadline exact  label ');assert.equal(requests[0].options.signal.aborted,true);await h.app.create('Replacement');assert.equal(requests.length,1);
});
