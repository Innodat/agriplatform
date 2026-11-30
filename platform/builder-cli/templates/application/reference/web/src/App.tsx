// Create-once Reference owner presentation. Explicit create; no drafts or submission.
import {useEffect,useLayoutEffect,useRef,useState,useSyncExternalStore,type FormEvent} from 'react';
import {referenceSession,referenceClient} from './reference-session';
import {createRecordController,type OperationState} from './reference-controller';
import {validLabel,type Organizations} from './api/reference';
// {{LAUNCHER_IMPORT}}
const messages:Record<string,string>={authentication_required:'Sign in to continue.',access_denied:'You do not have access to this action.',service_access_denied:'You do not have access to this action.',actor_setup_required:'Your account setup is incomplete.',validation_failed:'Use 1–80 ASCII letters, numbers, spaces, dots, underscores or hyphens. Start with a letter or number.',operation_payload_mismatch:'This operation is bound to different input. Check its result.',operation_busy:'The operation is still being processed. Check its result.',record_not_found:'The example is unavailable.',invalid_response:'The service returned an unavailable response.',authorization_unavailable:'Access is temporarily unavailable.',api_unavailable:'The service is temporarily unavailable.'};
const message=(id:string)=>messages[id]??'The action could not be confirmed. Retry when the service is available.';
function SignIn({failed}:{failed:boolean}){
 const [email,setEmail]=useState(''),[password,setPassword]=useState(''),[busy,setBusy]=useState(false);
 async function submit(event:FormEvent){event.preventDefault();if(busy)return;setBusy(true);const secret=password;setPassword('');try{await referenceSession.signIn(email,secret);}finally{setBusy(false);}}
 return <section aria-labelledby="sign-in-title"><h2 id="sign-in-title">Sign in</h2><form onSubmit={submit}><label>Email<input autoComplete="username" type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Password<input autoComplete="current-password" type="password" required value={password} onChange={e=>setPassword(e.target.value)}/></label><button disabled={busy}>{busy?'Signing in…':'Sign in'}</button>{failed&&<p role="alert">Sign-in failed. Check your details and try again.</p>}</form></section>;
}
function Records({org}:{org:string}){
 const [state,setState]=useState<OperationState>({kind:'idle'}),[label,setLabel]=useState('');
 const controller=useRef<ReturnType<typeof createRecordController>|null>(null);
 useLayoutEffect(()=>{const current=createRecordController({client:referenceClient,org,acquire:referenceSession.acquire,publish:setState});controller.current=current;setState(current.state());return()=>{controller.current=null;current.dispose();};},[org]);
 useEffect(()=>{if(state.error_id==='authentication_required')void referenceSession.retry();},[state.error_id]);
 function create(event:FormEvent){event.preventDefault();void controller.current?.create(label);}
 return <section aria-labelledby="example-title"><h2 id="example-title">Example records</h2>
 <form onSubmit={create}><label>Label<input autoComplete="off" maxLength={80} value={state.label??label} readOnly={state.kind!=='idle'} onChange={event=>setLabel(event.target.value)} aria-describedby="label-help"/></label><p id="label-help">1–80 ASCII characters; start with a letter or number. Spaces and case are preserved.</p><button disabled={state.kind!=='idle'||!validLabel(label)}>Create example</button></form>
 {state.error_id&&<p role="alert">{message(state.error_id)}</p>}
 <div role="status" aria-live="polite">{state.kind==='working'?'Checking…':state.kind==='unresolved'?'The outcome is not confirmed. The same operation and exact label are retained.':state.kind==='committed'?'Example created. Read it with your current access.':''}</div>
 {state.operation_id&&<p className="reference">Operation: <code>{state.operation_id}</code></p>}
 {state.kind==='unresolved'&&<div className="actions"><button onClick={()=>void controller.current?.check()}>Check result</button><button onClick={()=>void controller.current?.retry()}>Retry exact create</button></div>}
 {state.kind==='committed'&&<div className="actions"><button onClick={()=>void controller.current?.read()}>Read example</button><button onClick={()=>{controller.current?.newExample();setLabel('');}}>Create another example</button></div>}
 {state.record&&<article aria-labelledby="record-title"><h3 id="record-title">Saved example</h3><dl><dt>Label</dt><dd data-testid="record-label">{state.record.label}</dd><dt>Created by actor</dt><dd>{state.record.created_by_actor_id}</dd><dt>Created at (UTC)</dt><dd>{state.record.created_at}</dd><dt>Updated by actor</dt><dd>{state.record.updated_by_actor_id}</dd><dt>Updated at (UTC)</dt><dd>{state.record.updated_at}</dd></dl></article>}
 </section>;
}
function OrganizationsView({initial}:{initial:Organizations}){
 const [organizations,setOrganizations]=useState(initial.organizations),[next,setNext]=useState(initial.next_cursor),[org,setOrg]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 async function more(){
  if(!next||busy)return;const lease=referenceSession.acquire();if(!lease)return;setBusy(true);setError('');
  try{const result=await referenceClient.organizations(lease.session.access_token,lease.signal,next);if(!lease.isCurrent())return;
   if(!result.ok){setError(result.error_id);return;}
   const ids=new Set(organizations.map(value=>value.org_id));if(result.value.organizations.some(value=>ids.has(value.org_id)||value.org_id<=(organizations.at(-1)?.org_id??''))){setError('invalid_response');return;}
   setOrganizations([...organizations,...result.value.organizations]);setNext(result.value.next_cursor);
  }finally{if(lease.isCurrent())setBusy(false);lease.release();}
 }
 return <><section aria-labelledby="organization-title"><h2 id="organization-title">Choose organization</h2>{organizations.length===0?<p>No authorized organizations are available.</p>:<label>Organization<select value={org} onChange={event=>{setOrg(event.target.value);setError('');}}><option value="">Choose an organization</option>{organizations.map(value=><option key={value.org_id} value={value.org_id}>{value.name}</option>)}</select></label>}
 {next&&<button disabled={busy} onClick={()=>void more()}>{busy?'Loading…':'Load more organizations'}</button>}{error&&<p role="alert">{message(error)}</p>}<button onClick={()=>void referenceSession.retry()}>Retry organization access</button></section>
 {org&&organizations.some(value=>value.org_id===org)&&<Records key={org} org={org}/>}</>;
}
export function App(){
 const snapshot=useSyncExternalStore(referenceSession.subscribe,referenceSession.snapshot);
 useEffect(()=>{void referenceSession.start();},[]);
 const state=snapshot.state;
 return <><header><span className="brand">Reference</span>{/* {{LAUNCHER_COMPONENT}} */}{state.kind==='authorized'&&<button onClick={()=>void referenceSession.signOut()}>Sign out</button>}</header><main><h1>Authenticated reference application</h1>
 {!referenceSession.configured?<p role="alert">Authentication configuration is unavailable. Configure the explicit Reference provider settings.</p>:state.kind==='authorized'?<OrganizationsView key={snapshot.revision} initial={state.context}/>:state.kind==='checking'?<p role="status">Checking current access…</p>:<>{state.kind!=='signed_out'&&state.kind!=='authentication_required'&&<p role="alert">{message(state.kind)}</p>}<SignIn failed={snapshot.signInFailed}/>{state.kind!=='signed_out'&&<button onClick={()=>void referenceSession.retry()}>Retry access</button>}</>}
 </main></>;
}
