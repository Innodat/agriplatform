import {useLayoutEffect,useRef,useState} from 'react';
import {leaveClient,leaveSession} from './leave-session';
import {createDraftController,type DraftState} from './draft-controller';
import {draftId} from './api/leave';
import {MyLeave} from './MyLeave';
export function DraftContext({org}:{org:string}){
 const [state,setState]=useState<DraftState>({kind:'loading'}),controller=useRef<ReturnType<typeof createDraftController>|null>(null);
 const requestedDraft=()=>{const prefix='/organizations/'+org+'/drafts/',candidate=location.pathname.startsWith(prefix)?location.pathname.slice(prefix.length):null;return candidate&&draftId(candidate)&&!location.search&&!location.hash?candidate:undefined;};
 useLayoutEffect(()=>{
  const current=createDraftController({client:leaveClient,acquire:leaveSession.acquire,publish:setState,navigate:draft=>history.replaceState(null,'','/organizations/'+org+(draft?'/drafts/'+draft:''))});controller.current=current;
  void current.load(org,requestedDraft());
  return()=>{controller.current=null;current.dispose();};
 },[org]);
 return <section aria-label="My Leave">
 {state.kind==='context'&&<MyLeave context={state.value} apply={()=>void controller.current?.apply()} open={draft=>void controller.current?.open(draft)}/>}
 {(state.kind==='loading'||state.kind==='working')&&<p role="status">{state.kind==='loading'?'Loading your application…':'Opening your application…'}</p>}
 {state.kind==='opened'&&state.value.state==='active'&&<><h3>Apply for leave</h3><p>This application is unfinished.</p>{state.value.editability.status==='read_only'&&<p role="status">Your saved application is read only.</p>}<dl><dt>Leave type</dt><dd>{state.value.input.leave_type_id?'Selected leave type':'Not selected'}</dd><dt>Duration mode</dt><dd>{state.value.input.duration_mode?{full_days:'Full days',half_day:'Half day',hours:'Hours'}[state.value.input.duration_mode]:'Not selected'}</dd><dt>Start date</dt><dd>{state.value.input.full_days.start.text||'Not entered'}</dd><dt>End date</dt><dd>{state.value.input.full_days.end.text||'Not entered'}</dd><dt>Half-day date</dt><dd>{state.value.input.half_day.date.text||'Not entered'}</dd><dt>Hours date</dt><dd>{state.value.input.hours.date.text||'Not entered'}</dd><dt>Hours</dt><dd>{state.value.input.hours.duration.text||'Not entered'}</dd><dt>Note</dt><dd style={{whiteSpace:'pre-wrap'}}>{state.value.input.note||'No note'}</dd></dl><button onClick={()=>void controller.current?.close()}>Close</button></>}
 {state.kind==='unresolved'&&<><p role="alert">Opening your application is not yet confirmed.</p><button onClick={()=>void controller.current?.retry()}>Retry</button></>}
 {state.kind==='unavailable'&&<><p role="alert">Your application could not be loaded.</p><button onClick={()=>void controller.current?.load(org,requestedDraft())}>Retry</button></>}
 {state.kind==='read_only'&&<p role="status">Your employment has ended. Your saved application is read only.</p>}
 {state.kind==='setup_required'&&<p role="status">Employment setup is needed before you can apply for leave. Your saved application is retained.</p>}
 {(state.kind==='read_only'||state.kind==='setup_required')&&<button onClick={()=>void controller.current?.close()}>Back to My Leave</button>}
 {state.kind==='denied'&&<p role="alert">You do not currently have access to this application.</p>}
 {(state.kind==='closed'||state.kind==='outdated')&&<><p role="status">{state.kind==='closed'?'This application was discarded.':'Your application context changed. Return to My Leave before applying again.'}</p><button onClick={()=>void controller.current?.close()}>Back to My Leave</button></>}
 </section>;
}
