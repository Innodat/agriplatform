import {DraftInputHost} from './DraftChoices';
import {useLayoutEffect,useRef,useState} from 'react';
import {leaveClient,leaveSession} from './leave-session';
import {createContextController,type ContextState} from './context-controller';
export function DraftContext({org}:{org:string}){
 const [state,setState]=useState<ContextState>({kind:'loading'});
 const controller=useRef<ReturnType<typeof createContextController>|null>(null);
 useLayoutEffect(()=>{const current=createContextController({client:leaveClient,acquire:leaveSession.acquire,publish:setState});controller.current=current;void current.load(org);return()=>{controller.current=null;current.dispose();};},[org]);
 const value=state.kind==='resolved'?state.value:null;
 const reason=value?.status==='ready'&&value.editability.status==='read_only'?value.editability.reason:null;
 return <section aria-labelledby="preparation-heading"><h3 id="preparation-heading">Leave preparation</h3>
 {state.kind==='loading'&&<p role="status">Checking whether you can prepare leave input…</p>}
 {state.kind==='denied'&&<p role="alert">You do not currently have access to this Leave context.</p>}
 {state.kind==='unavailable'&&<p role="alert">Leave preparation could not be checked.</p>}
 {(state.kind==='unavailable'||state.kind==='denied')&&<button onClick={()=>void controller.current?.load(org)}>Retry preparation check</button>}
 {value?.status==='setup_required'&&<p role="status">{value.reason==='employment_missing'?'Employment setup is needed before you can prepare leave input.':value.reason==='identity_person_link_required'?'Your account needs a verified person link before you can prepare leave input.':'Your account attribution setup is incomplete.'}</p>}
 {value?.status==='ready'&&<>
 <p role="status">{reason==='permission_missing'?'Your current permission allows reading only.':reason==='employment_ended'?'Your employment has ended. Leave preparation is read only.':reason==='employment_periods_missing'?'Employment periods need to be set up before you can prepare leave input.':'You can prepare leave input.'}</p>
 {value.setup_notices.map(notice=><p key={notice.code}>{notice.code==='work_timezone_missing'?'Your work timezone is not set up.':'Your work timezone setup is invalid.'} This does not prevent preserving leave input. Calculations and submission need valid setup.</p>)}
 <DraftInputHost key={org} org={org} editable={value.editability.status==='editable'}/>
 </>}
 </section>;
}
