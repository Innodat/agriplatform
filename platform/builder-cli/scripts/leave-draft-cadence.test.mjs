import test from 'node:test';
import assert from 'node:assert/strict';
import {runCadence} from './leave-draft-cadence.mjs';
class Clock{
 time=0;timers=[];
 now=()=>this.time;
 sleep=ms=>new Promise(resolve=>this.timers.push({at:this.time+ms,resolve}));
 async drive(promise){let result,done=false;promise.then(value=>{result=value;done=true;});for(let n=0;n<30000&&!done;n++){await new Promise(setImmediate);this.timers.sort((a,b)=>a.at-b.at);const next=this.timers.shift();if(next){this.time=next.at;next.resolve();}}assert.ok(done,'bounded virtual scheduler completed');return result;}
}
test('twenty phased editors offer exactly2400 edits over600seconds at absolute5second cadence',async()=>{
 const clock=new Clock(),seen=new Set(),busy=new Set();const result=await clock.drive(runCadence({slots:120,phase:'measurement',clock,perform:async({editor,tick})=>{assert.ok(!busy.has(editor));busy.add(editor);seen.add(`${editor}:${tick}`);await clock.sleep(20);busy.delete(editor);}}));
 assert.equal(seen.size,2400);assert.equal(result.offered_edits,2400);assert.equal(result.elapsed_seconds,600);assert.deepEqual(result.failures,[]);
 for(const event of result.events.filter(value=>value.event==='offer_started')){assert.equal(event.actual_ms,event.editor*250+event.tick*5000);assert.equal(event.late_ms,0);}
});
test('slow editor records missed slot and fails without overlap or catchup burst',async()=>{
 const clock=new Clock(),busy=new Set(),started=[];const result=await clock.drive(runCadence({slots:4,phase:'warmup',clock,perform:async({editor,tick})=>{assert.ok(!busy.has(editor));busy.add(editor);started.push({editor,tick,at:clock.now()});await clock.sleep(editor===3&&tick===0?6000:20);busy.delete(editor);}}));
 assert.equal(result.failures.length,1);assert.equal(result.failures[0].kind,'previous_action_overran_slot');assert.equal(result.failures[0].editor,3);assert.equal(result.failures[0].scheduled_ms,5750);assert.equal(started.filter(value=>value.editor===3).length,1);assert.ok(result.offered_edits<80);
});
test('warmup and measurement keep exact distinct phase IDs and minimum durations',async()=>{
 const clock=new Clock();const warm=await clock.drive(runCadence({slots:24,phase:'warmup',clock,perform:async()=>{}}));const measured=await clock.drive(runCadence({slots:120,phase:'measurement',clock,perform:async()=>{}}));assert.equal(warm.elapsed_seconds,120);assert.equal(measured.elapsed_seconds,600);assert.equal(warm.offered_edits,480);assert.equal(measured.offered_edits,2400);assert.ok(warm.events.every(value=>value.phase==='warmup'));assert.ok(measured.events.every(value=>value.phase==='measurement'));
});
test('early timer wakeups cannot dispatch before a phase or shorten the minimum window',async()=>{
 class EarlyWakeClock extends Clock{sleep=ms=>new Promise(resolve=>this.timers.push({at:this.time+Math.max(0,Math.floor(ms)-.125),resolve}));}
 const clock=new EarlyWakeClock(),seen=[];const result=await clock.drive(runCadence({editors:2,phaseMs:250.5,slots:2,phase:'measurement',clock,perform:async value=>seen.push(value)}));
 assert.ok(result.elapsed_seconds>=10,'minimum ten-second window survives fractional/early timer wakeup');assert.equal(result.offered_edits,4);assert.equal(seen.length,4);assert.deepEqual(result.failures,[]);
 for(const event of result.events.filter(value=>value.event==='offer_started'))assert.ok(event.actual_ms>=event.scheduled_ms,'offer never precedes its absolute phase');
});
test('fractional monotonic start preserves exact configured relative phases in receipts',async()=>{
 const clock=new Clock();clock.time=12345.6789;
 const result=await clock.drive(runCadence({slots:2,phase:'warmup',clock,perform:async({scheduled,actual})=>assert.ok(actual>=scheduled,'actual monotonic wait retains phase deadline')}));
 assert.equal(result.offered_edits,40);assert.deepEqual(result.failures,[]);assert.ok(result.elapsed_seconds>=10);
 for(const event of result.events.filter(value=>value.event==='offer_started')){
  assert.equal(event.scheduled_ms,event.editor*250+event.tick*5000,'receipt records configured offset without subtracting floating absolute times');
  assert.equal(event.actual_ms,event.scheduled_ms+event.late_ms,'relative actual offset uses the unchanged observed absolute lateness');
  assert.ok(event.actual_ms>=event.scheduled_ms,'receipt never records an early offer');
 }
});
test('fractional start does not round a genuinely shortened failed window up to its minimum',async()=>{
 const clock=new Clock();clock.time=12345.6789;
 const result=await clock.drive(runCadence({slots:2,phase:'warmup',clock,perform:async()=>{throw Error('observed failure');}}));
 assert.ok(result.failures.length);assert.ok(result.elapsed_seconds<10);assert.ok(result.offered_edits<40);
});
