// Owner seed. All business data uses the Reference API; types derive from owned OpenAPI.
import type {Organizations,Receipt,Record as ReferenceRecord,Unresolved} from './generated/types.gen';
export type {Organizations,Receipt,ReferenceRecord,Unresolved};
export type Failure={ok:false;error_id:string;status:number};
export type Result<T>={ok:true;value:T;status:number}|Failure;
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
export const identifier=(v:unknown):v is string=>typeof v==='string'&&v.length===36&&uuid.test(v)&&v!=='00000000-0000-0000-0000-000000000000';
export const validLabel=(v:unknown):v is string=>typeof v==='string'&&v.length>=1&&v.length<=80&&/^[A-Za-z0-9]/.test(v)&&!/[^A-Za-z0-9 ._-]/.test(v);
const object=(v:unknown):v is {[key:string]:unknown}=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const closed=(v:unknown,keys:string[]):v is {[key:string]:unknown}=>object(v)&&Object.keys(v).sort().join(',')===keys.sort().join(',');
const utc=(v:unknown):v is string=>typeof v==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$/.test(v)&&Number.isFinite(Date.parse(v));
const cursor=(v:unknown):v is string=>typeof v==='string'&&/^[A-Za-z0-9_-]{48}$/.test(v)&&identifier(atob(v.replaceAll('-','+').replaceAll('_','/')))&&btoa(atob(v.replaceAll('-','+').replaceAll('_','/'))).replaceAll('+','-').replaceAll('/','_').replaceAll('=','')===v;
function organizations(v:unknown):v is Organizations {
 if(!closed(v,['organizations','next_cursor'])||!Array.isArray(v.organizations)||v.organizations.length>100||!(v.next_cursor===null||cursor(v.next_cursor)))return false;
 let previous='';for(const org of v.organizations){if(!closed(org,['org_id','name','membership_id'])||!identifier(org.org_id)||org.org_id<=previous||typeof org.name!=='string'||org.name.length>4096||typeof org.membership_id!=='string'||org.membership_id.length>19||!/^[1-9]/.test(org.membership_id)||/[^0-9]/.test(org.membership_id)||BigInt(org.membership_id)>9223372036854775807n)return false;previous=org.org_id;}
 return v.next_cursor===null||v.organizations.length>0&&atob(v.next_cursor.replaceAll('-','+').replaceAll('_','/'))===previous;
}
function receipt(v:unknown,org:string,operation:string):v is Receipt{return closed(v,['result_version','command_type','operation_id','org_id','record_id','created_by_actor_id','created_at'])&&v.result_version===1&&v.command_type==='reference.record.create'&&v.operation_id===operation&&identifier(v.operation_id)&&v.org_id===org&&identifier(v.record_id)&&identifier(v.created_by_actor_id)&&utc(v.created_at);}
function record(v:unknown,org:string,id:string):v is ReferenceRecord{return closed(v,['id','org_id','label','created_by_actor_id','created_at','updated_by_actor_id','updated_at'])&&v.id===id&&v.org_id===org&&validLabel(v.label)&&identifier(v.created_by_actor_id)&&identifier(v.updated_by_actor_id)&&utc(v.created_at)&&utc(v.updated_at);}
const errors=new Set(['authentication_required','access_denied','service_access_denied','identity.person_link_required','identity.actor_setup_required','identity.verification_required','operation_payload_mismatch','operation_busy','authorization_unavailable','operation_verification_unavailable','execution_timeout','outcome_unresolved','validation_failed','record_not_found','internal_error']);
export function createReferenceClient(request:typeof fetch=fetch){
 async function send<T>(path:string,token:string,signal:AbortSignal,validate:(v:unknown,status:number)=>v is T,body?:unknown):Promise<Result<T>>{
  if(signal.aborted)return{ok:false,error_id:'cancelled',status:0};
  const controller=new AbortController();let finish!:(value:Failure)=>void;
  const stopped=new Promise<Failure>(resolve=>{finish=resolve;});
  const abort=()=>{controller.abort();finish({ok:false,error_id:signal.aborted?'cancelled':'api_unavailable',status:0});};
  signal.addEventListener('abort',abort,{once:true});const timer=setTimeout(abort,10000);
  const execution=(async():Promise<Result<T>>=>{try{
   const response=await request('/api'+path,{method:body===undefined?'GET':'POST',headers:{Authorization:'Bearer '+token,...(body===undefined?{}:{'Content-Type':'application/json'})},body:body===undefined?undefined:JSON.stringify(body),credentials:'same-origin',redirect:'error',cache:'no-store',signal:controller.signal});
   if(response.headers.get('content-length')&&Number(response.headers.get('content-length'))>65536)throw Error();
   const reader=response.body?.getReader();if(!reader)throw Error();let size=0,text='';const decoder=new TextDecoder('utf-8',{fatal:true});
   try{while(true){const chunk=await reader.read();if(chunk.done)break;size+=chunk.value.byteLength;if(size>65536)throw Error();text+=decoder.decode(chunk.value,{stream:true});}text+=decoder.decode();}finally{void reader.cancel().catch(()=>{});}
   const value:unknown=JSON.parse(text);if(controller.signal.aborted)return{ok:false,error_id:signal.aborted?'cancelled':'api_unavailable',status:0};
   if(response.ok){if(!validate(value,response.status))return{ok:false,error_id:'invalid_response',status:response.status};return{ok:true,value,status:response.status};}
   if(!closed(value,['error_id','error','details'])||typeof value.error_id!=='string'||!errors.has(value.error_id)||typeof value.error!=='string'||!closed(value.details,[]))return{ok:false,error_id:'invalid_response',status:response.status};
   return{ok:false,error_id:value.error_id,status:response.status};
  }catch{return{ok:false,error_id:signal.aborted?'cancelled':'api_unavailable',status:0};}
  } )();
  try{return await Promise.race([execution,stopped]);}
  finally{clearTimeout(timer);signal.removeEventListener('abort',abort);controller.abort();}
 }
 const scope=(org:string)=>'/v1/organizations/'+org;
 return{
  organizations:(token:string,signal:AbortSignal,after?:string)=>send('/v1/me/organizations'+(after?'?cursor='+encodeURIComponent(after):''),token,signal,(v,status):v is Organizations=>status===200&&organizations(v)),
  create:(token:string,signal:AbortSignal,org:string,operation_id:string,label:string)=>send(scope(org)+'/records',token,signal,(v,status):v is Receipt=>(status===200||status===201)&&receipt(v,org,operation_id),{operation_id,label}),
  lookup:(token:string,signal:AbortSignal,org:string,operation:string)=>send(scope(org)+'/operations/'+operation,token,signal,(v,status):v is Receipt|Unresolved=>status===200&&receipt(v,org,operation)||status===202&&closed(v,['status','operation_id'])&&v.status==='unresolved'&&v.operation_id===operation),
  read:(token:string,signal:AbortSignal,org:string,id:string)=>send(scope(org)+'/records/'+id,token,signal,(v,status):v is ReferenceRecord=>status===200&&record(v,org,id)),
 };
}
export type ReferenceClient=ReturnType<typeof createReferenceClient>;
