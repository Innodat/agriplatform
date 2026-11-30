import type {ExecutionLease} from './auth/lifecycle.ts';
import type {DraftRead,LeaveClient,SaveDraft,DraftOutcome,Result} from './api/leave.ts';
import {isDraftInput,type DraftInput} from './draft-input.ts';
export type InputProblem={path:string;message:string};
export function inputProblems(input:DraftInput):InputProblem[]{
 const result:InputProblem[]=[];
 for(const [path,value,max] of [['full_days.start',input.full_days.start.text,64],['full_days.end',input.full_days.end.text,64],['half_day.date',input.half_day.date.text,64],['hours.date',input.hours.date.text,64],['hours.duration',input.hours.duration.text,32],['note',input.note,4000]] as const){
  if(Array.from(value).length>max)result.push({path,message:`Use at most ${max.toLocaleString('en')} characters. Your input has not been shortened.`});
  else if(/[\u0000\uD800-\uDFFF]/u.test(value))result.push({path,message:'Remove unsupported characters before this input can be saved.'});
 }
 if(!result.length&&!isDraftInput(input))result.push({path:'input',message:'This input cannot be saved in the supported format.'});
 return result;
}
type ActiveDraft=Extract<DraftRead,{state:'active'}>;
export type EditorStatus='saved'|'dirty'|'saving'|'failed'|'conflict'|'closed'|'read_only'|'setup_required'|'auth_required'|'denied';
export type EditorState={input:DraftInput|null;revision:string;generation:number;status:EditorStatus;exit:'none'|'waiting'|'confirm'|'closed';problems:InputProblem[];reviewing:boolean;reviewFailed:boolean;reason?:string};
type Timer=ReturnType<typeof setTimeout>;
type Clock={now:()=>number;setTimeout:(f:()=>void,ms:number)=>Timer;clearTimeout:(id:Timer)=>void};
const same=(a:DraftInput,b:DraftInput)=>JSON.stringify(a)===JSON.stringify(b);
function frozen<T>(value:T):T{if(value&&typeof value==='object'){for(const child of Object.values(value))frozen(child);Object.freeze(value);}return value;}
/** One mounted scoped editor owns this sequence; nothing here is browser-persistent. */
export function createDraftEditorController(options:{org:string;initial:ActiveDraft;client:Pick<LeaveClient,'saveDraft'|'draftOutcome'|'readDraft'>;acquire:()=>ExecutionLease<unknown>|null;publish:(state:EditorState)=>void;newId?:()=>string;clock?:Clock}){
 const clock=options.clock??{now:()=>performance.now(),setTimeout:(f,ms)=>setTimeout(f,ms),clearTimeout:id=>clearTimeout(id)};
 let state:EditorState={input:structuredClone(options.initial.input),revision:options.initial.revision,generation:0,status:options.initial.editability.status==='editable'?'saved':'read_only',exit:'none',problems:[],reviewing:false,reviewFailed:false,reason:options.initial.editability.status==='read_only'?options.initial.editability.reason:undefined};
 let acknowledged=structuredClone(options.initial.input),pending:SaveDraft|null=null,disposed=false,epoch=0,active:AbortController|null=null,timer:Timer|undefined,firstDirty:number|null=null,lastEdit=0,running:Promise<void>|null=null;
 const publish=()=>{if(!disposed)options.publish({...state});};
 const writable=()=>['saved','dirty','saving','failed'].includes(state.status)&&state.input!==null;
 const clearTimer=()=>{if(timer!==undefined)clock.clearTimeout(timer);timer=undefined;};
 const updateStatus=()=>{if(!state.input)return;state.status=pending?'saving':same(state.input,acknowledged)?'saved':'dirty';};
 const failExit=()=>{if(state.exit==='waiting')state.exit='confirm';};
 function schedule(){
  clearTimer();if(disposed||running||pending||!writable()||state.status==='failed'||!state.input||same(state.input,acknowledged))return;
  const due=state.exit==='waiting'?0:Math.max(0,Math.min(lastEdit+1000,(firstDirty??lastEdit)+5000)-clock.now());
  timer=clock.setTimeout(()=>{timer=undefined;void flush();},due);
 }
 function terminal(error:string):boolean{return ['authentication_required','access_denied','identity.verification_required','resource_not_found','leave.draft_revision_conflict','leave.draft_discarded','leave.draft_submitted','leave.draft_read_only','leave.setup_required','operation_mismatch','validation_failed','request_too_large'].includes(error);}
 function stop(error:string){
  pending=null;clearTimer();state.status=error==='authentication_required'?'auth_required':error==='access_denied'||error==='identity.verification_required'||error==='resource_not_found'?'denied':error==='leave.draft_discarded'||error==='leave.draft_submitted'?'closed':error==='leave.draft_read_only'?'read_only':error==='leave.setup_required'?'setup_required':error==='validation_failed'||error==='request_too_large'?'failed':'conflict';
  if(state.status==='denied'){state.input=null;acknowledged=options.initial.input;}failExit();
 }
 async function scoped(work:(token:string,signal:AbortSignal,current:()=>boolean)=>Promise<void>){
  const mine=++epoch,lease=options.acquire();if(!lease){stop('authentication_required');publish();return;}
  const controller=new AbortController();active=controller;const abort=()=>controller.abort();lease.signal.addEventListener('abort',abort,{once:true});if(lease.signal.aborted)abort();
  const current=()=>!disposed&&mine===epoch&&!controller.signal.aborted&&lease.isCurrent();
  try{await work(lease.session.access_token,controller.signal,current);}finally{lease.signal.removeEventListener('abort',abort);controller.abort();lease.release();if(active===controller)active=null;}
 }
 async function bounded<T>(work:(signal:AbortSignal)=>Promise<T>,signal:AbortSignal,ms:number):Promise<T>{
  if(ms<=0||signal.aborted)throw Error('deadline');
  const controller=new AbortController();const abort=()=>controller.abort();signal.addEventListener('abort',abort,{once:true});
  let cancel:()=>void=()=>{};const timeout=clock.setTimeout(abort,ms);
  try{return await Promise.race([work(controller.signal),new Promise<never>((_,reject)=>{cancel=()=>reject(Error('deadline'));controller.signal.addEventListener('abort',cancel,{once:true});})]);}
  finally{clock.clearTimeout(timeout);signal.removeEventListener('abort',abort);controller.signal.removeEventListener('abort',cancel);controller.abort();}
 }
 async function sequence(recover:boolean){
  const command=pending!;state.status='saving';publish();
  await scoped(async(token,signal,current)=>{
   let response:Result<DraftOutcome>={ok:false,error_id:'outcome_unresolved'};
   const save=(limit:number)=>bounded(s=>options.client.saveDraft(token,s,options.org,options.initial.draft_id,command),signal,limit);
   if(!recover){try{response=await save(12000);}catch{response={ok:false,error_id:'outcome_unresolved'};}}
   if(!current())return;
   if(!response.ok&&!terminal(response.error_id)||response.ok&&response.value.status==='unresolved'){
    const deadline=clock.now()+15000;let retried=false;
    for(let lookups=0;lookups<3&&clock.now()<deadline&&current();lookups++){
     try{response=await bounded(s=>options.client.draftOutcome(token,s,options.org,command.operation_id),signal,Math.min(10000,deadline-clock.now()));}catch{response={ok:false,error_id:'outcome_unresolved'};}
     if(!current()||response.ok&&response.value.status==='committed'||!response.ok&&terminal(response.error_id))break;
     if(response.ok&&response.value.status==='unresolved'&&!retried&&clock.now()<deadline){
      retried=true;try{response=await save(Math.min(12000,deadline-clock.now()));}catch{response={ok:false,error_id:'outcome_unresolved'};}
      if(response.ok&&response.value.status==='committed'||!response.ok&&terminal(response.error_id))break;
     }
    }
   }
   if(!current())return;
   if(response.ok&&response.value.status==='committed'){
    const value=response.value;
    if(value.operation_id!==command.operation_id||value.result.command!=='save'||value.result.draft_id!==options.initial.draft_id||value.result.disposition!=='saved'||!/^[1-9][0-9]*$/.test(value.result.revision)||BigInt(value.result.revision)!==BigInt(command.expected_revision)+1n){stop('operation_mismatch');}
    else{acknowledged=structuredClone(command.input);state.revision=value.result.revision;pending=null;updateStatus();if(state.status==='saved')firstDirty=null;}
   }else if(!response.ok&&terminal(response.error_id))stop(response.error_id);
   else{state.status='failed';failExit();}
   if(state.exit==='waiting'&&state.status==='saved')state.exit='closed';publish();
  });
 }
 function run(recover:boolean):Promise<void>{
  if(running)return running;
  running=sequence(recover).catch(()=>{if(!disposed&&state.status==='saving'){state.status='failed';failExit();publish();}}).finally(()=>{running=null;if(!disposed&&state.status==='dirty'&&(state.exit==='waiting'||clock.now()>=Math.min(lastEdit+1000,(firstDirty??lastEdit)+5000)))void flush();else schedule();});
  return running;
 }
 function flush():Promise<void>{
  clearTimer();if(running)return running;
  if(!pending&&(!state.input||same(state.input,acknowledged))){if(state.exit==='waiting')state.exit='closed';publish();return Promise.resolve();}
  if(!writable()||state.status==='failed'){failExit();publish();return Promise.resolve();}
  if(!state.input||same(state.input,acknowledged)){state.status='saved';if(state.exit==='waiting')state.exit='closed';publish();return Promise.resolve();}
  state.problems=inputProblems(state.input);
  const command:SaveDraft={operation_id:(options.newId??(()=>crypto.randomUUID()))(),expected_revision:state.revision,input:structuredClone(state.input)};
  if(!state.problems.length&&new TextEncoder().encode(JSON.stringify(command)).length>32768)state.problems=[{path:'input',message:'This application is too large to save. Shorten your input.'}];
  if(state.problems.length){state.status='failed';failExit();publish();return Promise.resolve();}
  pending=frozen(command);return run(false);
 }
 publish();
 return{
  snapshot:()=>({...state}),
  protectedFailure(error:string){if(disposed)return;epoch++;active?.abort();stop(error);publish();},
  change(input:DraftInput){if(disposed||!writable())return;state.input=structuredClone(input);state.generation++;lastEdit=clock.now();firstDirty??=lastEdit;state.problems=[];if(state.status!=='failed'||!pending)updateStatus();if(!pending&&same(state.input,acknowledged))firstDirty=null;publish();schedule();},
  async retry(){if(disposed||state.status!=='failed'||running)return;if(pending)await run(true);else{updateStatus();await flush();}},
  async close(){if(disposed||state.exit==='closed')return;state.exit='waiting';publish();await flush();while(running&&state.exit==='waiting')await running;if(state.exit==='waiting')await flush();},
  stay(){if(state.exit==='confirm'){state.exit='none';publish();}},
  closeAnyway(){state.exit='closed';publish();},
  async review(){
   if(disposed||running||state.reviewing||!['conflict','read_only','setup_required','auth_required'].includes(state.status))return;
   state.reviewing=true;state.reviewFailed=false;publish();
   try{await scoped(async(token,signal,current)=>{try{const response=await bounded(s=>options.client.readDraft(token,s,options.org,options.initial.draft_id),signal,10000);if(!current())return;
    if(!response.ok){if(['authentication_required','access_denied','identity.verification_required','resource_not_found'].includes(response.error_id))stop(response.error_id);else state.reviewFailed=true;}
    else if(response.value.org_id!==options.org||response.value.draft_id!==options.initial.draft_id)state.reviewFailed=true;
    else if(response.value.state==='discarded')stop('leave.draft_discarded');
    else{const value=response.value;pending=null;state.input=structuredClone(value.input);acknowledged=structuredClone(value.input);state.revision=value.revision;state.generation++;state.status=value.editability.status==='editable'?'saved':'read_only';state.reason=value.editability.status==='read_only'?value.editability.reason:undefined;firstDirty=null;state.problems=[];}
   }catch{if(current())state.reviewFailed=true;}});}finally{state.reviewing=false;publish();}
  },
  dispose(){disposed=true;epoch++;clearTimer();active?.abort();pending=null;},
 };
}
