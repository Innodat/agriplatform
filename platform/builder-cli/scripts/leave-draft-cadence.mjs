/** Absolute per-editor cadence. Slow actions fail explicitly; no catch-up bursts. */
export async function runCadence({editors=20,periodMs=5000,phaseMs=250,slots,phase,perform,onEvent=()=>{},shouldStop=()=>false,clock={now:()=>performance.now(),sleep:ms=>new Promise(resolve=>setTimeout(resolve,ms))}}){
 const start=clock.now(),events=[],failures=[];
 const waitUntil=async deadline=>{while(clock.now()<deadline)await clock.sleep(Math.max(1,Math.ceil(deadline-clock.now())));};
 const record=event=>{const value={phase,...event};events.push(value);onEvent(value);};
 const fail=value=>{failures.push(value);record({event:'cadence_failure',...value});};
 await Promise.all(Array.from({length:editors},async(_,editor)=>{
  for(let tick=0;tick<slots;tick++){
   const scheduled=editor*phaseMs+tick*periodMs,due=start+scheduled;
   await waitUntil(due);
   if(failures.length||shouldStop())return;
   const actual=clock.now(),late=actual-due;
   if(late>=periodMs){fail({editor,tick,kind:'missed_start',scheduled_ms:scheduled,actual_ms:scheduled+late,missed_slots:Math.floor(late/periodMs)});return;}
   record({event:'offer_started',editor,tick,scheduled_ms:scheduled,actual_ms:scheduled+late,late_ms:late});
   try{await perform({phase,editor,tick,scheduled:due,actual});}
   catch(error){fail({editor,tick,kind:'action_failed',failure_type:error?.name??'Error'});return;}
   const finished=clock.now();record({event:'action_finished',editor,tick,actual_ms:finished-start,duration_ms:finished-actual});
   if(tick+1<slots&&finished>due+periodMs){fail({editor,tick:tick+1,kind:'previous_action_overran_slot',scheduled_ms:scheduled+periodMs,previous_finished_ms:finished-start,missed_slots:Math.ceil((finished-due-periodMs)/periodMs)});return;}
  }
 }));
 if(!failures.length&&!shouldStop())await waitUntil(start+slots*periodMs);
 const ended=clock.now(),minimumMs=slots*periodMs,windowDeadline=start+minimumMs;
 // Record configured offsets plus observed overrun without floating cancellation.
 // The absolute monotonic wait and every failure/deadline check above are unchanged.
 const elapsedMs=ended>=windowDeadline?minimumMs+(ended-windowDeadline):ended-start;
 return {phase,configured_editors:editors,period_ms:periodMs,start_phase_ms:phaseMs,slots_per_editor:slots,minimum_seconds:minimumMs/1000,elapsed_seconds:elapsedMs/1000,events,failures,offered_edits:events.filter(value=>value.event==='offer_started').length};
}
