import React,{useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {DateEntry} from '../src/components/date-entry';
import {TaskSurface,DraftExitConfirmation} from '../src/components/task-surface';
function Fixture(){
 const [value,setValue]=useState('02/10/2026'),calls=useRef<string[]>([]),mode=new URLSearchParams(location.search).get('mode');
 Object.assign(window,{dateCalls:calls.current});
 if(mode==='task'||mode==='confirmation')return <TaskSurface title="Apply for leave" onClose={()=>{}} footer={<button type="button">Close</button>} confirmation={mode==='confirmation'?<DraftExitConfirmation stay={()=>{}} leave={()=>{}}/>:undefined}><label htmlFor="fixture-note">Note (optional)</label><textarea id="fixture-note"/></TaskSurface>;
 return <><DateEntry id="fixture-date" label="Date" value={value} onChange={next=>{calls.current.push(next);setValue(next);}}/><output aria-label="Controlled date value">{value}</output></>;
}
createRoot(document.getElementById('root')!).render(<Fixture/>);
