import {useEffect,useLayoutEffect,useRef,useState} from 'react';
import type {EntryAuth} from './auth-entry';
import {createOwnWorkspace,type OwnForm,type WorkspaceState} from './own-workspace';
import type {OwnRecord} from './history-store';
import {validateAnswers} from './read-validation';
import {prepareOwnShell,shellState,subscribeShellUpdate,applyShellUpdate} from './own-shell';
import './entry-screen.css';
import './own-workspace.css';
type Props=Readonly<{org:string;auth?:EntryAuth;request?:typeof fetch;online?:boolean;beginSignIn?:()=>Promise<void>}>;
type Answer={value:number|boolean|string;details?:string};
type Editor={form:OwnForm;answers:Record<string,Answer>;details:Record<string,string>;date:string;dirty:boolean;attempt?:{ids:{capture_id:string;operation_id:string};input:unknown};error?:string};
const initial:WorkspaceState={kind:'checking',records:[],children:[],next_key:null,online:false,syncing:false,canAdmin:false,notice:''};
const today=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;};
const statuses:Record<OwnRecord['status'],string>={
 Pending:'Op hierdie foon gestoor. Wag om te sinkroniseer.',
 Synced:'Gesinkroniseer',
 'Needs attention':'Verg aandag',
};
const dateFormat=new Intl.DateTimeFormat('af-ZA',{dateStyle:'long',timeZone:'UTC'});
function ObservationDate({date}:{date:string}){
 return <time dateTime={date}>{dateFormat.format(new Date(date))}</time>;
}
function ExitDialog({message,action,accept,cancel}:{message:string;action:string;accept():void;cancel():void}){
 const ref=useRef<HTMLDialogElement>(null);useEffect(()=>{ref.current?.showModal();return()=>ref.current?.close();},[]);
 return <dialog ref={ref} aria-labelledby="own-exit-title" onCancel={event=>{event.preventDefault();cancel();}}><h2 id="own-exit-title">{message}</h2><div className="own-actions"><button type="button" autoFocus onClick={cancel}>Bly</button><button type="button" onClick={accept}>{action}</button></div></dialog>;
}
/** Ordinary own route. Before-Save input exists only in this component's memory. */
export function OwnWorkspace(props:Props){
 const [state,setState]=useState<WorkspaceState>(initial),[editor,setEditor]=useState<Editor|null>(null),[detail,setDetail]=useState<string|null>(null),[child,setChild]=useState(''),[saving,setSaving]=useState(false),[opening,setOpening]=useState(false),[shell,setShell]=useState(shellState),[feedback,setFeedback]=useState(''),[exit,setExit]=useState<{message:string;action:string;run():void}|null>(null);
 const controller=useRef<ReturnType<typeof createOwnWorkspace>|null>(null),detailRef=useRef(detail),editorRef=useRef(editor),savingRef=useRef(saving),stateRef=useRef(state),alertRef=useRef<HTMLParagraphElement>(null),headingRef=useRef<HTMLHeadingElement>(null),returnFocus=useRef<string|null>(null);
 detailRef.current=detail;editorRef.current=editor;savingRef.current=saving;stateRef.current=state;
 useLayoutEffect(()=>{
  const current=createOwnWorkspace({org:props.org,auth:props.auth,request:props.request,online:props.online??navigator.onLine,beginSignIn:props.beginSignIn??(async()=>{}),publish:next=>{setState(next);if(next.kind==='locked'||next.kind==='signed_out'){setEditor(null);setDetail(null);}else if(next.kind==='storage_error')setDetail(null);},shellReady:prepareOwnShell,updatePending:()=>shellState().updateAvailable,selectedCapture:()=>detailRef.current});controller.current=current;current.start();
  const onStorage=(event:StorageEvent)=>{if(event.key==='kdg-own-partition-v1'||event.key==='kdg-own-explicit-signout-v1')current.partitionChanged();};
  const resume=()=>{if(document.visibilityState==='visible')current.sync();};
  const pageshow=()=>current.sync();window.addEventListener('storage',onStorage);document.addEventListener('visibilitychange',resume);window.addEventListener('pageshow',pageshow);
  return()=>{controller.current=null;current.dispose();window.removeEventListener('storage',onStorage);document.removeEventListener('visibilitychange',resume);window.removeEventListener('pageshow',pageshow);};
 },[props.org,props.request,props.beginSignIn]);
 useLayoutEffect(()=>{controller.current?.setAuth(props.auth);},[props.auth]);
 useLayoutEffect(()=>{controller.current?.setOnline(props.online??navigator.onLine);},[props.online]);
 useEffect(()=>subscribeShellUpdate(()=>setShell(shellState())),[]);
 useEffect(()=>{const before=(event:BeforeUnloadEvent)=>{if(editorRef.current?.dirty||savingRef.current){event.preventDefault();event.returnValue='';}};window.addEventListener('beforeunload',before);return()=>window.removeEventListener('beforeunload',before);},[]);
 useEffect(()=>{if(editor?.error)alertRef.current?.focus();},[editor?.error]);
 useEffect(()=>{if(!detail&&returnFocus.current){document.getElementById('own-record-'+returnFocus.current)?.focus();returnFocus.current=null;}},[detail]);
 const currentEditor=editor&&editor.form.reviewed.account_id===state.account_id?editor:null;
 useEffect(()=>{if(state.kind==='ready'&&(editor||detail))headingRef.current?.focus();},[Boolean(editor),detail,state.kind]);
 const record=state.records.find(r=>r.capture.capture_id===detail);
 const questionSource=currentEditor?.form.kind==='create'?currentEditor.form.reviewed.questionnaire:currentEditor?.form.reviewed.capture;
 const draft=(form:OwnForm):Editor=>{const capture=form.kind==='edit'?form.reviewed.capture:null,definition=form.kind==='create'?form.reviewed.questionnaire.definition:form.reviewed.capture.definition,answers:Record<string,Answer>=capture?structuredClone(capture.answers) as Record<string,Answer>:{};for(const q of definition.questions)if(q.type==='boolean'&&!answers[q.id])answers[q.id]={value:false};return {form,answers,details:Object.fromEntries(Object.entries(answers).filter(([,a])=>a.details!==undefined).map(([id,a])=>[id,a.details!])),date:capture?.observation_date??today(),dirty:false};};
 const navigate=(run:()=>void)=>{if(editorRef.current?.dirty||savingRef.current)setExit({message:'Gooi ongestoorde veranderinge weg?',action:'Gooi veranderinge weg',run});else run();};
 async function openNew(){setOpening(true);const selected=state.children.find(item=>item.child_id===child)?.child_id??state.children[0]?.child_id;if(!selected){setFeedback('Geen beskikbare kinders is afgelaai nie. Koppel aan die internet en probeer die opstelling weer.');setOpening(false);return;}const form=await controller.current?.openCreate(selected);if(form){setEditor(draft(form));setDetail(null);setFeedback('');}else setFeedback('Hierdie vraelys kon nie oopgemaak word nie. Koppel aan die internet en probeer die opstelling weer.');setOpening(false);}
 async function openEdit(){if(!record)return;setOpening(true);const form=await controller.current?.openEdit(record.capture.capture_id);if(form){setEditor(draft(form));setFeedback('');}else setFeedback('Wysiging is nie beskikbaar nie. Koppel aan die internet en probeer die opstelling weer. Gestoorde waarnemings bly behoue.');setOpening(false);}
 function change(update:Partial<Editor>){if(!editor||saving||editor.attempt)return;setEditor({...editor,...update,dirty:true,error:undefined});}
 async function save(){
  if(!editor||saving)return;let attempt=editor.attempt;
  if(!attempt){
   const answers:Record<string,Answer>={};
   for(const q of questionSource!.definition.questions){const a=editor.answers[q.id];if(!a)continue;if(q.type==='text'&&typeof a.value==='string'&&!a.value.trim()&&!q.required)continue;answers[q.id]={value:a.value};if(q.type==='boolean'&&a.value===true&&q.details_enabled&&editor.details[q.id])answers[q.id].details=editor.details[q.id];}
   try{validateAnswers(questionSource!.definition,answers);if(!/^\d{4}-\d{2}-\d{2}$/.test(editor.date))throw Error('date');}catch{setEditor({...editor,error:'Voltooi die verpligte antwoorde en kies ’n geldige waarnemingsdatum.'});return;}
   attempt={ids:{capture_id:editor.form.kind==='create'?crypto.randomUUID():editor.form.reviewed.capture_id,operation_id:crypto.randomUUID()},input:{observation_date:editor.date,answers,...(editor.form.kind==='create'?{captured_at:new Date().toISOString()}:{})}};
  }
  const frozen=structuredClone(attempt);setEditor({...editor,attempt:frozen,error:undefined});setSaving(true);
  const result=await controller.current?.save(editor.form,frozen.ids,frozen.input);setSaving(false);
  if(result?.kind==='saved_locally'||result?.kind==='needs_attention'){setEditor(null);setDetail(frozen.ids.capture_id);setFeedback(result.kind==='needs_attention'?'Kyk asseblief na die gestoorde veranderinge. Hulle bly beskikbaar vir hersiening.':'Op hierdie foon gestoor. Wag om te sinkroniseer.');}
  else if(result?.kind==='invalid')setEditor(previous=>previous?{...previous,attempt:undefined,error:'Gaan die waarnemingsdatum en jou antwoorde na en probeer weer stoor. Jou invoer bly in die vorm.'}:null);
  else setEditor(previous=>previous?{...previous,attempt:frozen,error:'Die jongste veranderinge is nie gestoor nie. Hou die vorm oop. Gaan toestelberging na of koppel weer aan die internet en probeer weer stoor. Die oorspronklike stoorpoging word eers nagegaan.'}:null);
 }
 const ready=state.kind==='ready'||state.kind==='storage_error'&&Boolean(currentEditor);
 return <div className="kdg-own" lang="af"><a className="kdg-entry-skip" href="#kdg-entry-content">Spring na inhoud</a><main id="kdg-entry-content" tabIndex={-1}>
  <header><h1>KDG Capture</h1><p lang="af">Daaglikse waarnemings</p></header>
  <p role="status" aria-live="polite" aria-atomic="true">{state.syncing?'Besig om te sinkroniseer…':state.notice}{feedback&&' '+feedback}</p>
  {shell.updateAvailable&&<aside aria-label="Toepassingbywerking"><p>’n Bywerking is beskikbaar. Stoor of kanselleer die oop vorm voordat jy bywerk. Gestoorde waarnemings bly behoue.</p><button disabled={Boolean(currentEditor?.dirty)||saving||state.syncing} onClick={()=>{void applyShellUpdate(()=>({hasUnsavedInput:Boolean(editorRef.current?.dirty),activeWork:savingRef.current||stateRef.current.syncing}));}}>Werk by en herlaai</button></aside>}
  {ready?<><nav aria-label="Waarnemingsnavigasie"><button type="button" className="kdg-primary" disabled={opening||saving||state.kind!=='ready'} onClick={()=>navigate(()=>{void openNew();})}>Nuwe waarneming</button><button type="button" disabled={state.kind!=='ready'} onClick={()=>navigate(()=>{setEditor(null);setDetail(null);setFeedback('');})}>My waarnemings</button><button type="button" disabled={!state.online||state.syncing} onClick={()=>controller.current?.sync()}>Sinkroniseer nou</button><button type="button" disabled={!state.online||state.syncing} onClick={()=>controller.current?.sync()}>Probeer die opstelling weer</button></nav>
   {!currentEditor&&state.children.length>1&&<><label htmlFor="own-child">Kind</label><select id="own-child" value={state.children.some(item=>item.child_id===child)?child:state.children[0].child_id} onChange={e=>setChild(e.target.value)}>{state.children.map(c=><option value={c.child_id} key={c.child_id}>{c.child_label}</option>)}</select></>}
   {currentEditor&&questionSource?<section aria-labelledby="own-form-heading"><h2 id="own-form-heading" tabIndex={-1} ref={headingRef}>{currentEditor.form.kind==='create'?'Nuwe waarneming':'Wysig waarneming'}</h2><p>{currentEditor.form.kind==='create'?currentEditor.form.reviewed.child.child_label:currentEditor.form.reviewed.capture.child_label}</p><form onSubmit={event=>{event.preventDefault();void save();}}>
    {currentEditor.error&&<p role="alert" tabIndex={-1} ref={alertRef}>{currentEditor.error}</p>}
    <label htmlFor="own-date">Waarnemingsdatum</label><input id="own-date" type="date" required value={currentEditor.date} disabled={saving||Boolean(currentEditor.attempt)} onChange={e=>change({date:e.target.value})}/>
    <div lang="af">{questionSource.definition.questions.map(q=><fieldset key={q.id} disabled={saving||Boolean(currentEditor.attempt)}><legend>{q.label}{q.required&&<span> (verpligtend)</span>}</legend>
     {q.type==='rating'?<><div className="own-choices own-choices-rating">{[1,2,3,4,5].map(value=><label key={value}><input type="radio" name={q.id} value={value} checked={currentEditor.answers[q.id]?.value===value} onChange={()=>change({answers:{...currentEditor.answers,[q.id]:{value}}})}/><span>{value}</span></label>)}</div><p className="own-rating-scale">{q.minimum}: {q.minimum_label} · {q.maximum}: {q.maximum_label}</p></>:q.type==='boolean'?<><div className="own-choices">{[{value:true,label:'Ja'},{value:false,label:'Nee'}].map(item=><label key={item.label}><input type="radio" name={q.id} checked={currentEditor.answers[q.id]?.value===item.value} onChange={()=>change({answers:{...currentEditor.answers,[q.id]:{value:item.value}}})}/><span>{item.label}</span></label>)}</div>{q.details_enabled&&currentEditor.answers[q.id]?.value===true&&<><label htmlFor={'details-'+q.id}>{q.details_label}</label><textarea id={'details-'+q.id} rows={3} maxLength={10000} value={currentEditor.details[q.id]??''} onChange={e=>change({details:{...currentEditor.details,[q.id]:e.target.value}})}/></>}</>:<><label className="sr-only" htmlFor={'text-'+q.id}>{q.label}</label><textarea id={'text-'+q.id} rows={3} maxLength={10000} value={String(currentEditor.answers[q.id]?.value??'')} onChange={e=>change({answers:{...currentEditor.answers,[q.id]:{value:e.target.value}}})}/></>}
    </fieldset>)}</div><div className="own-actions"><button type="submit" disabled={saving}>{saving?'Besig om te stoor…':currentEditor.attempt?'Probeer weer stoor':currentEditor.form.kind==='create'?'Stoor waarneming':'Stoor'}</button><button type="button" disabled={saving||Boolean(currentEditor.attempt)} onClick={()=>{setEditor(null);setFeedback('');}}>Kanselleer</button></div>
   </form></section>:record?<section><h2 tabIndex={-1} ref={headingRef}>Waarnemingsbesonderhede</h2><p>{record.capture.child_label}</p><p>Waarnemingsdatum: <ObservationDate date={record.capture.observation_date}/></p><p>{statuses[record.status]}</p><dl lang="af">{record.capture.definition.questions.map(q=>{const a=record.capture.answers[q.id];return <div key={q.id}><dt>{q.label}</dt><dd>{a?(q.type==='boolean'?(a.value?'Ja':'Nee'):String(a.value)):'—'}{a&&'details' in a&&a.value===true&&a.details&&<p className="own-answer">{a.details}</p>}</dd></div>;})}</dl>{record.reason&&<p>Gaan gestoorde veranderinge na voordat jy weer probeer.</p>}<button type="button" disabled={opening} onClick={()=>{void openEdit();}}>Wysig waarneming</button><button type="button" onClick={()=>{returnFocus.current=record.capture.capture_id;setDetail(null);}}>Terug na My waarnemings</button></section>:<section aria-labelledby="own-history-heading"><h2 id="own-history-heading">My waarnemings</h2>{state.records.length?<ul>{state.records.map(r=><li key={r.capture.capture_id}><button type="button" id={'own-record-'+r.capture.capture_id} onClick={()=>setDetail(r.capture.capture_id)}>{r.capture.child_label} — <ObservationDate date={r.capture.observation_date}/> — {statuses[r.status]}</button></li>)}</ul>:<p>Daar is geen gestoorde waarnemings op hierdie toestel beskikbaar nie.</p>}{state.next_key&&<button type="button" disabled={state.loadingMore} aria-busy={state.loadingMore||undefined} onClick={()=>{void controller.current?.more();}}>Wys meer waarnemings</button>}</section>}
   {state.canAdmin&&<a href="/admin" onClick={event=>{if(currentEditor?.dirty){event.preventDefault();navigate(()=>{location.href='/admin';});}}}>Gaan na administrasie</a>}
  </>:<section><h2>{state.kind==='checking'?'Besig om toegang na te gaan':state.kind==='locked'?'Gestoorde werk is gesluit':state.kind==='storage_error'?'Toestelberging verg aandag':state.kind==='unavailable'?'Toegang kon nie bevestig word nie':state.kind==='setup_required'&&state.online?'Opstelling is onvolledig':state.online?'Meld aan om voort te gaan':'Koppel aan die internet om opstelling te voltooi'}</h2>{state.kind!=='checking'&&<button type="button" onClick={()=>{void controller.current?.retry();}}>Probeer weer</button>}</section>}
  <div className="own-actions">
  {!state.syncing&&state.online&&<button type="button" onClick={()=>navigate(()=>{void controller.current?.signIn();})}>Meld weer aan om te sinkroniseer</button>}
  {(ready||state.kind==='locked'||state.kind==='unavailable')&&<button type="button" onClick={()=>{const run=()=>{setEditor(null);setDetail(null);void controller.current?.signOut();};setExit({message:currentEditor?.dirty?'Gooi ongestoorde veranderinge weg en meld af?':state.records.some(r=>r.status!=='Synced')?'Meld af en sluit gestoorde waarnemings op hierdie toestel?':'Meld af by KDG Capture?',action:'Meld af',run});}}>Meld af</button>}
  {state.kind==='signed_out'&&state.online&&<button type="button" className="kdg-primary" onClick={()=>{void controller.current?.signIn();}} lang="en">Sign in</button>}
  </div>
 </main>{exit&&<ExitDialog message={exit.message} action={exit.action} cancel={()=>setExit(null)} accept={()=>{const run=exit.run;setExit(null);run();}}/>}</div>;
}
