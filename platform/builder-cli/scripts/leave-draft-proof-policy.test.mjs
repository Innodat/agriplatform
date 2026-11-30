import test from 'node:test';
import assert from 'node:assert/strict';
import {parseProofOptions,workloadPlan,validatePhaseReceipt,validateWorkloadResult} from './leave-draft-proof-policy.mjs';

test('default qualification retains both scales, full windows, membership and sample floors',()=>{
 const options=parseProofOptions([]),plan=workloadPlan(options);
 assert.equal(options.mode,'full');assert.deepEqual(plan.scales,[500,1000]);
 assert.equal(plan.warmupTicks,24);assert.equal(plan.measurementTicks,120);assert.equal(plan.expectedMeasuredOffers,2400);
 assert.equal(plan.minimumJourneys,100);assert.equal(plan.performanceQualified,true);
});
test('short regression is separate, bounded and can never qualify performance',()=>{
 const options=parseProofOptions(['--short-regression','--reuse-prepared=proof-ABC123']),plan=workloadPlan(options);
 assert.equal(options.mode,'short');assert.equal(options.reusePrepared,'proof-ABC123');
 assert.deepEqual(plan.scales,[500]);assert.equal(plan.warmupTicks,6);assert.equal(plan.measurementTicks,12);
 assert.equal(plan.expectedMeasuredOffers,240);assert.equal(plan.minimumJourneys,12);assert.equal(plan.performanceQualified,false);
 assert.match(plan.limitations,/coarse screen/);
 assert.equal(parseProofOptions(['--short-regression','--short-slow-baseline','--reuse-prepared=proof-ABC123']).slowBaseline,true);
});
test('ambiguous modes and baseline/profiling combinations refuse before workload',()=>{
 for(const args of [
  ['--short-regression'],['--short-slow-baseline'],['--reuse-prepared=proof-ABC123'],
  ['--short-regression','--reuse-prepared=proof-ABC123','--workload-probe'],
  ['--short-regression','--reuse-prepared=proof-ABC123','--correctness-only'],
  ['--short-regression','--reuse-prepared=proof-ABC123','--probe-reuse-ssl-context'],
  ['--short-regression','--reuse-prepared=proof-ABC123','--probe-provider-pool=20'],
  ['--short-regression','--reuse-prepared=proof-ABC123','--setup-characterization'],
  ['--correctness-only','--workload-probe'],['--scale-seed-smoke','--correctness-only'],
  ['--unknown'],['--short-regression','--short-regression'],['--workload-probe','--reuse-prepared=../unsafe'],
 ])assert.throws(()=>parseProofOptions(args),undefined,JSON.stringify(args));
});
function receipt(ticks,phase='measurement'){
 const operations=[],acknowledgements=[],events=[];
 for(let editor=0;editor<20;editor++)for(let tick=0;tick<ticks;tick++){
  const operation_id=`${phase}-${editor}-${tick}`;
  operations.push({operation_id,phase,editor,tick});acknowledgements.push({operation_id,phase,editor,tick});
  events.push({event:'offer_started',phase,editor,tick,scheduled_ms:editor*250+tick*5000,actual_ms:editor*250+tick*5000});
 }
 return {phase,slots:ticks,configured_editors:20,period_ms:5000,start_phase_ms:250,elapsed_seconds:ticks*5,offered_edits:ticks*20,events,failures:[],operations,acknowledgements,pending:0};
}
test('short warmup and measurement require exact unique complete offered/operation/ack memberships',()=>{
 assert.deepEqual(validatePhaseReceipt(receipt(6,'warmup')),[]);assert.deepEqual(validatePhaseReceipt(receipt(12)),[]);
 const changes=[
  r=>r.operations.pop(),r=>r.operations.push(r.operations[0]),r=>r.acknowledgements.pop(),
  r=>r.acknowledgements.push(r.acknowledgements[0]),r=>r.operations[0].tick=99,
  r=>r.acknowledgements[0].operation_id='wrong-operation',r=>r.acknowledgements[0].editor=1,
  r=>r.events[0].actual_ms=-1,r=>r.events.pop(),r=>r.failures.push({kind:'missed_start'}),
  r=>r.pending=1,r=>r.elapsed_seconds=59.999,r=>r.offered_edits=239,
 ];
 for(const mutate of changes){const value=receipt(12);mutate(value);assert.ok(validatePhaseReceipt(value).length,mutate.toString());}
});
test('short result enforces unchanged latency ceilings and twelve journeys',()=>{
 const plan=workloadPlan(parseProofOptions(['--short-regression','--reuse-prepared=proof-ABC123']));
 const result={employees:500,open:{samples:12,p95_ms:3000},close:{samples:12,p95_ms:3000},save:{samples:240,p95_ms:2000},failures:[]};
 assert.deepEqual(validateWorkloadResult(plan,result),[]);
 for(const [key,value]of [['open',{samples:11,p95_ms:2000}],['close',{samples:12,p95_ms:3001}],['save',{samples:240,p95_ms:2001}],['failures',[{status:503}]]])assert.ok(validateWorkloadResult(plan,{...result,[key]:value}).length,key);
});
