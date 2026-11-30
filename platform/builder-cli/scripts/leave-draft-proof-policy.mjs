/** Explicit proof tiers. A development screen never supplies full qualification. */
export function parseProofOptions(argv){
 const allowed=new Set(['--short-regression','--short-slow-baseline','--workload-probe','--correctness-only','--scale-seed-smoke','--setup-characterization','--probe-reuse-ssl-context','--probe-provider-cpus=2','--probe-provider-pool=20']);
 const seen=new Set();let reusePrepared=null;
 for(const arg of argv){
  const key=arg.startsWith('--reuse-prepared=')?'--reuse-prepared':arg;
  if(seen.has(key))throw Error('duplicate_proof_option: '+key);seen.add(key);
  if(key==='--reuse-prepared'){reusePrepared=arg.slice(key.length+1);if(!/^proof-[A-Za-z0-9]+$/.test(reusePrepared))throw Error('invalid_prepared_proof');}
  else if(!allowed.has(arg))throw Error('unknown_proof_option: '+arg);
 }
 const modes=['--short-regression','--workload-probe','--correctness-only','--scale-seed-smoke'].filter(arg=>seen.has(arg));
 if(modes.length>1)throw Error('incompatible_proof_modes');
 const mode=modes[0]==='--short-regression'?'short':modes[0]==='--workload-probe'?'probe':modes[0]==='--correctness-only'?'correctness':modes[0]==='--scale-seed-smoke'?'seed':'full';
 const slowBaseline=seen.has('--short-slow-baseline'),setup=seen.has('--setup-characterization');
 if(slowBaseline&&mode!=='short')throw Error('slow_baseline_requires_short_regression');
 if(mode==='short'&&!reusePrepared)throw Error('short_regression_requires_prepared_fixture');
 if(reusePrepared&&!['short','probe'].includes(mode))throw Error('prepared_reuse_requires_explicit_mode');
 if(setup&&!(mode==='probe'&&reusePrepared))throw Error('setup_characterization_requires_prepared_probe');
 if([...seen].some(arg=>arg.startsWith('--probe-'))&&(mode!=='probe'||reusePrepared))throw Error('profiling_options_require_new_diagnostic_probe');
 if(mode==='short'&&setup)throw Error('short_regression_is_unprofiled');
 return{mode,reusePrepared,slowBaseline,setup};
}
export function workloadPlan({mode='full'}={}){
 if(!['short','probe','full'].includes(mode))throw Error('mode_has_no_workload');
 const short=mode==='short',probe=mode==='probe';
 return{mode,scales:short||probe?[500]:[500,1000],editors:20,periodMs:5000,phaseMs:250,warmupTicks:short?6:24,measurementTicks:short?12:probe?6:120,expectedMeasuredOffers:short?240:probe?120:2400,minimumJourneys:short?12:probe?0:100,performanceQualified:!short&&!probe,limitations:short?'Twelve Open/Close journeys are a coarse screen, not reliable p95/p99 or stability qualification.':probe?'Bounded diagnostic probe only.':'Full agreed synthetic workload; device/provider/human gates remain separate.'};
}
/** Reconcile actual offers, immutable operations and accepted acknowledgements exactly. */
export function validatePhaseReceipt(r){
 const errors=[],expected=r.slots*20,offers=r.events.filter(event=>event.event==='offer_started');
 const membership=value=>value.phase===r.phase&&Number.isInteger(value.editor)&&value.editor>=0&&value.editor<20&&Number.isInteger(value.tick)&&value.tick>=0&&value.tick<r.slots?`${value.editor}:${value.tick}`:null;
 const complete=(name,values)=>{const keys=values.map(membership);if(values.length!==expected||keys.includes(null)||new Set(keys).size!==expected)errors.push(name+'_membership');};
 if(r.configured_editors!==20||r.period_ms!==5000||r.start_phase_ms!==250)errors.push('cadence_configuration');
 if(r.elapsed_seconds<r.slots*5)errors.push('shortened_window');
 if(r.offered_edits!==expected)errors.push('offered_count');
 complete('offer',offers);complete('operation',r.operations);complete('acknowledgement',r.acknowledgements);
 if(offers.some(event=>event.scheduled_ms!==event.editor*250+event.tick*5000||event.actual_ms<event.scheduled_ms||event.actual_ms-event.scheduled_ms>=5000))errors.push('cadence_timing');
 if(r.failures.length)errors.push('cadence_failures');
 if(r.pending!==0)errors.push('pending_requests');
 const byOperation=new Map(r.operations.map(value=>[value.operation_id,value]));
 if(byOperation.size!==expected||r.operations.some(value=>typeof value.operation_id!=='string'||!value.operation_id))errors.push('operation_identity');
 if(new Set(r.acknowledgements.map(value=>value.operation_id)).size!==expected||r.acknowledgements.some(value=>membership(byOperation.get(value.operation_id)??{})!==membership(value)))errors.push('acknowledgement_identity');
 return errors;
}
export function validateWorkloadResult(plan,result){
 const errors=[];
 if(result.failures.length)errors.push({metric:'unexpected_failures',actual:result.failures.length});
 for(const metric of ['open','close','save']){
  const samples=metric==='save'?plan.expectedMeasuredOffers:plan.minimumJourneys,maximum=metric==='save'?2000:3000,value=result[metric];
  if(metric==='save'?value.samples!==samples:value.samples<samples)errors.push({metric:metric+'_samples',actual:value.samples,minimum:samples});
  if(value.p95_ms===null||!Number.isFinite(value.p95_ms)||value.p95_ms>maximum)errors.push({metric:metric+'_p95_ms',actual:value.p95_ms,maximum});
 }
 return errors;
}
