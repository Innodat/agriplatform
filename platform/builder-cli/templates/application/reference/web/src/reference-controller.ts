// Owner seed. One immutable operation/input pair survives uncertain responses in memory.
import {validLabel,type ReferenceClient,type Receipt,type ReferenceRecord,type Unresolved,type Result} from './api/reference.ts';
import type {ExecutionLease} from './auth/lifecycle.ts';
export type OperationState=Readonly<{kind:'idle'|'working'|'unresolved'|'committed';operation_id?:string;label?:string;receipt?:Receipt;record?:ReferenceRecord;error_id?:string}>;
export function createRecordController(options:{client:ReferenceClient;org:string;acquire:()=>ExecutionLease<unknown>|null;publish:(state:OperationState)=>void;newId?:()=>string}){
 let state:OperationState=Object.freeze({kind:'idle'}),epoch=0,disposed=false,active:AbortController|null=null;
 const set=(next:OperationState)=>{if(!disposed){state=Object.freeze(next);options.publish(state);}};
 async function execute(kind:'create'|'lookup'|'read'){
  if(disposed||state.kind==='working'||!state.operation_id||!state.label)return;
  const lease=options.acquire();if(!lease){set({...state,error_id:'authentication_required'});return;}
  const execution=++epoch,snapshot={...state,record:undefined},controller=new AbortController();active=controller;
  const abort=()=>controller.abort();lease.signal.addEventListener('abort',abort,{once:true});
  const current=()=>!disposed&&epoch===execution&&lease.isCurrent()&&!controller.signal.aborted;
  set({...snapshot,kind:'working',error_id:undefined});
  try{
   let result:Result<Receipt|ReferenceRecord|Unresolved>;
   if(kind==='read')result=await options.client.read(lease.session.access_token,controller.signal,options.org,snapshot.receipt!.record_id);
   else if(kind==='lookup')result=await options.client.lookup(lease.session.access_token,controller.signal,options.org,snapshot.operation_id!);
   else result=await options.client.create(lease.session.access_token,controller.signal,options.org,snapshot.operation_id!,snapshot.label!);
   if(!current())return;
   if(!result.ok){set({...snapshot,kind:snapshot.receipt?'committed':'unresolved',error_id:result.error_id});return;}
   if('status' in result.value){set({...snapshot,kind:'unresolved',error_id:undefined});return;}
   if(kind==='read'){set({...snapshot,kind:'committed',record:result.value as ReferenceRecord,error_id:undefined});return;}
   set({...snapshot,kind:'committed',receipt:result.value as Receipt,error_id:undefined});
  }catch{if(current())set({...snapshot,kind:snapshot.receipt?'committed':'unresolved',error_id:'api_unavailable'});}
  finally{lease.signal.removeEventListener('abort',abort);lease.release();if(active===controller)active=null;controller.abort();}
 }
 return{
  state:()=>state,
  create(label:string){if(disposed||state.kind!=='idle')return Promise.resolve();if(!validLabel(label)){set({kind:'idle',error_id:'validation_failed'});return Promise.resolve();}set({kind:'unresolved',operation_id:(options.newId??(()=>crypto.randomUUID()))(),label});return execute('create');},
  retry:()=>execute('create'),check:()=>execute('lookup'),read:()=>state.receipt?execute('read'):Promise.resolve(),
  newExample(){if(!disposed&&state.kind==='committed'){epoch++;set({kind:'idle'});}},
  dispose(){disposed=true;epoch++;active?.abort();active=null;state=Object.freeze({kind:'idle'});},
 };
}
