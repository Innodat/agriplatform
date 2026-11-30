import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {installControllerAcceptanceObserver} from './leave-draft-ack-observer.mjs';
import {createDraftEditorController} from '../../../apps/leave/web/src/draft-editor-controller.ts';
import {emptyInput as fixtureInput} from '../../../apps/leave/web/src/draft-input.ts';
import {createLeaveClient} from '../../../apps/leave/web/src/api/leave.ts';
const ORG='11111111-1111-4111-8111-111111111111',DRAFT='22222222-2222-4222-8222-222222222222';
const source=readFileSync(new URL('../../../apps/leave/web/src/draft-editor-controller.ts',import.meta.url),'utf8');
assert.ok(source.includes('acknowledged=structuredClone(command.input);state.revision=value.result.revision;pending=null;'));
async function scenario({newer=false,malformed=false,dispose=false,wrongOperation=false,wrongTarget=false,staleLease=false}={}){
 const registry=new Map(),events=[],requests=[];let release;const gate=new Promise(resolve=>release=resolve),lease=new AbortController();let controller;
 const restore=installControllerAcceptanceObserver(registry,event=>events.push({...event,status:controller.snapshot().status,note_is_newer:controller.snapshot().input?.note==='newer'}));
 try{
  const client=createLeaveClient(async(_url,options)=>{
   const command=JSON.parse(options.body),entry={operation_id:command.operation_id,attempt:requests.length+1,serializedInput:JSON.stringify(command.input),expectedRevision:command.expected_revision,dispatchedAt:performance.now(),status:200,bodyComplete:false};registry.set(command.input.note,entry);requests.push(command);if(requests.length===1)await gate;
   const body={operation_id:wrongOperation?'33333333-3333-4333-8333-333333333333':command.operation_id,status:'committed',result:{command:'save',draft_id:wrongTarget?'44444444-4444-4444-8444-444444444444':DRAFT,revision:String(BigInt(command.expected_revision)+(malformed?2n:1n)),scope_generation:'0',disposition:'saved'}};
   const response=new Response(JSON.stringify(body));const getReader=response.body.getReader.bind(response.body);response.body.getReader=()=>{const reader=getReader(),read=reader.read.bind(reader);reader.read=async()=>{const value=await read();if(value.done)entry.bodyComplete=true;return value;};return reader;};return response;
  });
  controller=createDraftEditorController({org:ORG,initial:{org_id:ORG,draft_id:DRAFT,revision:'1',state:'active',input:fixtureInput(),editability:{status:'editable'},setup_notices:[],updated_at:'2026-11-08T00:00:00Z'},client,acquire:()=>({session:{access_token:'synthetic'},signal:lease.signal,isCurrent:()=>!lease.signal.aborted&&!staleLease,release(){}}),publish(){}});
  controller.change({...fixtureInput(),note:'first'});const closing=controller.close();await new Promise(setImmediate);
  const ordinary={...fixtureInput(),note:'first'};structuredClone(ordinary);assert.equal(events.length,0,'pre-body clone is not acceptance');
  if(newer)controller.change({...fixtureInput(),note:'newer'});if(dispose){controller.dispose();lease.abort();}release();await closing;structuredClone(ordinary);structuredClone(Object.freeze({note:'unrelated'}));return{events,state:controller.snapshot(),requests};
 }finally{controller?.dispose();restore();}
}
test('actual client/controller accepted snapshot is witnessed when settled',async()=>{const r=await scenario();assert.equal(r.events.length,1);assert.equal(r.events[0].accepted_revision,'2');assert.equal(r.state.revision,'2');});
test('older snapshot acceptance is witnessed while newer input keeps Saving',async()=>{const r=await scenario({newer:true});assert.equal(r.events.length,2);assert.equal(r.events[0].status,'saving');assert.equal(r.events[0].note_is_newer,true);assert.equal(r.state.input.note,'newer');assert.equal(r.state.revision,'3');});
test('controller revision mismatch and disposed scope never witness acceptance',async()=>{assert.equal((await scenario({malformed:true})).events.length,0);assert.equal((await scenario({dispose:true})).events.length,0);});
test('native clone return/transfer/errors/options are preserved',()=>{const events=[],restore=installControllerAcceptanceObserver(new Map(),value=>events.push(value));try{const original={nested:{value:2}},copy=structuredClone(original);assert.deepEqual(copy,original);assert.notEqual(copy.nested,original.nested);const buffer=new ArrayBuffer(8),moved=structuredClone(buffer,{transfer:[buffer]});assert.equal(buffer.byteLength,0);assert.equal(moved.byteLength,8);assert.throws(()=>structuredClone(()=>{}),{name:'DataCloneError'});assert.deepEqual(events,[]);}finally{restore();}});

test('wrong operation, wrong target and stale live lease never witness acceptance',async()=>{for(const option of ['wrongOperation','wrongTarget','staleLease'])assert.equal((await scenario({[option]:true})).events.length,0,option);});
