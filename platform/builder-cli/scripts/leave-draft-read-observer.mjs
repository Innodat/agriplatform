/** Narrow source-bound lifecycle witness: Open supersedes Close's background read. */
export function findSupersededContextRead(request,events){
 if(request.route!=='draft_context'||request.method!=='GET'||request.transport!=='net::ERR_ABORTED'||request.status!==null&&request.status!==200)return null;
 const own=events.filter(event=>event.editor===request.editor),matching=own.filter(event=>event.route_attempt===request.route_attempt);
 const dispatch=matching.find(event=>event.event==='request_dispatched'),abort=matching.find(event=>event.event==='abort_signal'&&event.body_complete===false&&Number.isInteger(event.active_open_intent_id));
 if(!dispatch||!abort||matching.some(event=>event.event==='body_complete'||event.event==='response_headers'&&event.status>=400))return null;
 const intent=own.find(event=>event.event==='ui_open_intent'&&event.open_intent_id===abort.active_open_intent_id&&event.task_absent===true&&event.context_visible===true&&dispatch.at<=event.at&&event.at<=abort.at);
 if(!intent||!own.some(event=>event.event==='ui_open_intent_completed'&&event.open_intent_id===intent.open_intent_id&&event.at>=abort.at)||own.some(event=>event.event==='ui_open_intent_cancelled'&&event.open_intent_id===intent.open_intent_id))return null;
 const replacement=own.find(event=>event.event==='request_dispatched'&&['draft_read','editor_open'].includes(event.read_route)&&event.open_intent_id===intent.open_intent_id&&event.at>=abort.at);
 if(!replacement)return null;
 const related=own.filter(event=>event.route_attempt===replacement.route_attempt),headers=related.find(event=>event.event==='response_headers'&&event.status===200),eos=related.find(event=>event.event==='body_complete'&&event.body_complete===true&&headers&&event.at>=headers.at),ui=related.find(event=>event.event==='ui_read_completed'&&eos&&event.received_at_ms>=eos.received_at_ms);
 if(!headers||!eos||!ui||related.some(event=>event.event==='abort_signal'&&event.body_complete===false))return null;
 return{classification:'superseded_context_read_on_open',open_intent_id:intent.open_intent_id,aborted_read_attempt:request.route_attempt,replacement_read_attempt:replacement.route_attempt,dispatch_at:dispatch.at,open_intent_at:intent.at,abort_at:abort.at,replacement_dispatch_at:replacement.at,replacement_status:200,replacement_body_complete_at:eos.at,replacement_ui_at_ms:ui.received_at_ms};
}
/** A completed background context needs the exact current controller acceptance. */
export function findCompletedContextRead(request,events){
 if(request.route!=='draft_context'||request.method!=='GET'||request.transport!=='net::ERR_ABORTED'||request.status!==200)return null;
 const matching=events.filter(event=>event.editor===request.editor&&event.route_attempt===request.route_attempt);
 const dispatch=matching.find(event=>event.event==='request_dispatched'&&event.read_route==='draft_context');
 const bound=matching.find(event=>event.event==='controller_context_request_bound'&&event.source_site==='draft-controller.current-context.v1'&&dispatch&&event.at>=dispatch.at);
 const headers=matching.find(event=>event.event==='response_headers'&&event.status===200&&bound&&event.at>=bound.at);
 const eos=matching.find(event=>event.event==='body_complete'&&event.body_complete===true&&headers&&event.at>=headers.at);
 const abort=matching.find(event=>event.event==='abort_signal'&&event.body_complete===true&&eos&&event.at>=eos.at);
 const accepted=matching.find(event=>event.event==='controller_context_accepted'&&event.source_site==='draft-controller.current-context.v1'&&abort&&event.at>=abort.at);
 if(!dispatch||!bound||!headers||!eos||!abort||!accepted||matching.some(event=>event.event==='abort_signal'&&event.body_complete!==true||event.event==='response_headers'&&event.status!==200))return null;
 return{classification:'post_body_current_context_cleanup',read_attempt:request.route_attempt,source_site:accepted.source_site,dispatch_at:dispatch.at,bound_at:bound.at,status:200,body_complete_at:eos.at,abort_at:abort.at,accepted_at:accepted.at};
}
/** Proof-only exact-site transform. It returns the same call Promise and catches all hooks. */
export function instrumentDraftContextSource(source,sourceSha256){
 const read="const r=await options.client.draftContext(lease.session.access_token,signal,org);if(!current())return;";
 const accepted="context=r.value;\n  if(draft)await openWith(lease,signal,current,draft);else set({kind:'context',value:r.value});";
 const guard="const current=()=>!disposed&&mine===epoch&&lease.isCurrent()&&!c.signal.aborted;";
 const rejected="if(!r.ok){set({kind:['authentication_required','access_denied','identity.verification_required'].includes(r.error_id)?'denied':'unavailable'});return;}";
 if(!['73de2bc9b85315917af864075626d0e769649d9c407802dd83b9ccf7beb1d778','fc62ea1f4fe6c531a42a992f5a80765e98a523f7c3f9b3748318ed5f899be328'].includes(sourceSha256)||source.split(read).length!==2||source.split(accepted).length!==2||!source.includes(guard)||!source.includes(rejected)||source.includes('__leaveProofContext'))throw Error('draft_context_observation_source_mismatch');
 return source.replace(read,"const r=await (()=>{try{globalThis.__leaveProofContextReadStarted?.(signal,org);}catch{}try{return options.client.draftContext(lease.session.access_token,signal,org);}finally{try{globalThis.__leaveProofContextReadFinished?.(signal);}catch{}}})();if(!current())return;").replace(accepted,"context=r.value;\n  if(draft)await openWith(lease,signal,current,draft);else {set({kind:'context',value:r.value});try{globalThis.__leaveProofContextAccepted?.(r.value,signal);}catch{}}");
}
/** Bind the synchronous original client dispatch to its unchanged outer execution signal. */
export function installContextReadAcceptanceObserver(report,host=globalThis){
 const records=new WeakMap(),stack=[],keys=['__leaveProofContextReadStarted','__leaveProofContextReadFinished','__leaveProofContextAccepted'],previous=keys.map(key=>host[key]);let disposed=false;
 const emit=event=>{try{report({...event,source_site:'draft-controller.current-context.v1',at:host.performance.now()});}catch{}};
 const hooks=[
  (signal,org)=>{if(disposed||!signal||signal.aborted||typeof org!=='string')return;const record={signal,org,route_attempt:null,accepted:false,invalid:false};records.set(signal,record);stack.push(record);},
  signal=>{if(stack.at(-1)?.signal===signal)stack.pop();else stack.length=0;},
  (value,signal)=>{const record=signal&&records.get(signal);if(disposed||!record||record.invalid||record.accepted||signal.aborted||record.route_attempt===null||value?.org_id!==record.org)return;record.accepted=true;emit({event:'controller_context_accepted',route_attempt:record.route_attempt});},
 ];
 keys.forEach((key,index)=>{host[key]=hooks[index];});
 const dispose=()=>{disposed=true;stack.length=0;keys.forEach((key,index)=>{if(host[key]===hooks[index]){if(previous[index]===undefined)delete host[key];else host[key]=previous[index];}});host.removeEventListener?.('pagehide',dispose);};
 host.addEventListener?.('pagehide',dispose,{once:true});
 return{
  bindRequest(route_attempt,path){const record=stack.at(-1);if(disposed||!record||record.signal.aborted||!Number.isInteger(route_attempt)||path!=='/api/v1/organizations/'+record.org+'/me/draft-context')return;if(record.route_attempt!==null){record.invalid=true;return;}record.route_attempt=route_attempt;emit({event:'controller_context_request_bound',route_attempt});},
  dispose,
 };
}
/** Capture spans React's synchronous delegated handler; only completed clicks qualify. */
export function installOpenIntentObserver(report,host=globalThis){
 let active=null,sequence=0,timer=null,disposed=false;const doc=host.document;
 const cancel=reason=>{if(timer!==null)host.clearTimeout(timer);timer=null;if(active)report({event:'ui_open_intent_cancelled',open_intent_id:active.id,reason,at:host.performance.now()});active=null;};
 const capture=event=>{cancel('superseded');if(disposed)return;const button=event.target?.closest?.('button'),context=doc.querySelector('section[aria-label="My Leave"] h3[data-task-return]');if(button?.textContent?.trim()!=='Open application'||doc.querySelector('.task-surface')||!context?.getClientRects().length)return;active={id:++sequence,event};report({event:'ui_open_intent',open_intent_id:active.id,task_absent:true,context_visible:true,at:host.performance.now()});timer=host.setTimeout(()=>cancel('event_not_completed'),0);};
 const bubble=event=>{if(!active||active.event!==event)return;report({event:'ui_open_intent_completed',open_intent_id:active.id,at:host.performance.now()});if(timer!==null)host.clearTimeout(timer);timer=null;active=null;};
 const dispose=()=>{disposed=true;cancel('disposed');doc.removeEventListener('click',capture,true);doc.removeEventListener('click',bubble);host.removeEventListener('pagehide',dispose);};
 doc.addEventListener('click',capture,true);doc.addEventListener('click',bubble);host.addEventListener('pagehide',dispose,{once:true});return{current:()=>active?.id,dispose};
}

/** Supplementary browser-clock sample. Never replaces runner acceptance measures. */
export function editorReadinessSample(events,editor,intent){
 const own=events.filter(e=>e.editor===editor),related=own.filter(e=>e.open_intent_id===intent);
 const starts=related.filter(e=>e.event==='ui_open_intent'),ends=related.filter(e=>e.event==='ui_open_intent_completed'),ready=related.filter(e=>e.event==='ui_editor_ready');
 if(starts.length!==1||ends.length!==1||ready.length!==1||related.some(e=>e.event==='ui_open_intent_cancelled'))return null;
 const start=starts[0],end=ends[0],dom=ready[0];
 if(![start.at,end.at,dom.at].every(Number.isFinite)||end.at<start.at||dom.at<end.at||typeof dom.read_only!=='boolean')return null;
 const reads=related.filter(e=>e.event==='request_dispatched'&&['draft_read','choices','editor_open'].includes(e.read_route));
 if(!reads.length||new Set(reads.map(e=>e.route_attempt)).size!==reads.length)return null;
 const routes=reads.map(e=>e.read_route).sort().join();if(!['choices,draft_read','editor_open'].includes(routes))return null;
 for(const read of reads){
  if(read.org_id!==dom.org_id||read.read_route!=='choices'&&read.draft_id!==dom.draft_id||read.at<start.at)return null;
  const attempt=own.filter(e=>e.route_attempt===read.route_attempt),headers=attempt.filter(e=>e.event==='response_headers'),bodies=attempt.filter(e=>e.event==='body_complete'&&e.body_complete===true);
  if(headers.length!==1||headers[0].status!==200||bodies.length!==1||headers[0].at<read.at||bodies[0].at<headers[0].at||bodies[0].at>dom.at||attempt.some(e=>e.event==='abort_signal'&&e.body_complete!==true))return null;
 }
 return{open_intent_id:intent,editor,browser_ms:dom.at-start.at,read_only:dom.read_only,click_at:start.at,dom_ready_at:dom.at,read_attempts:reads.map(e=>e.route_attempt),read_routes:reads.map(e=>e.read_route)};
}
/** Observe only presence/editability, never entered values or response payloads. */
export function installEditorReadinessObserver(report,host=globalThis){
 let pending=null,frame=null,disposed=false;const doc=host.document;
 const emit=e=>{try{report({...e,at:host.performance.now()});}catch{}};
 const check=()=>{frame=null;if(disposed||!pending)return;
  const scope=/^\/organizations\/([0-9a-f-]{36})\/drafts\/([0-9a-f-]{36})$/.exec(host.location.pathname),task=doc.querySelector('.task-surface'),note=task?.querySelector('textarea'),type=task?.querySelector('#leave-type'),duration=task?.querySelector('#duration-mode');
  if(scope&&task?.getClientRects().length&&note?.getClientRects().length&&type?.getClientRects().length&&duration&&![...task.querySelectorAll('[role="status"],[role="alert"]')].some(el=>el.textContent?.includes('Loading leave options')||el.textContent?.includes('Leave options could not'))){
   if(!note.disabled&&type.disabled){frame=host.requestAnimationFrame(check);return;}
   emit({event:'ui_editor_ready',open_intent_id:pending,org_id:scope[1],draft_id:scope[2],read_only:note.disabled});pending=null;return;
  }frame=host.requestAnimationFrame(check);
 };
 return{current:()=>pending,observe(event){if(disposed)return;if(event.event==='ui_open_intent'||event.event==='ui_open_intent_cancelled'){pending=null;if(frame!==null)host.cancelAnimationFrame(frame);frame=null;}if(event.event==='ui_open_intent_completed'){pending=event.open_intent_id;if(frame===null)frame=host.requestAnimationFrame(check);}},dispose(){disposed=true;pending=null;if(frame!==null)host.cancelAnimationFrame(frame);frame=null;}};
}
