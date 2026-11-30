import assert from 'node:assert/strict';import {test} from 'node:test';
import {finishBrowserProof} from '../scripts/reference-proof-outcome.mjs';
const clean=()=>({termination_requested:false,browser:{exit_code:0,signal:null,forced:false},vite:{exit_code:143,signal:null,forced:false},proxy_closed:true});
test('browser success is published only after confirmed unforced cleanup',()=>{
 const observed=[];assert.equal(finishBrowserProof({status:'passed'},clean(),result=>observed.push(result)),true);assert.equal(observed[0].status,'passed');
 for(const change of [s=>s.browser.forced=true,s=>s.browser.exit_code=null,s=>s.vite.forced=true,s=>s.vite.exit_code=null,s=>s.vite.signal='SIGKILL',s=>s.proxy_closed=false,s=>s.termination_requested=true]){
  const shutdown=clean();change(shutdown);const published=[];assert.equal(finishBrowserProof({status:'passed'},shutdown,result=>published.push(result)),false);assert.deepEqual(published.map(result=>result.status),['failed']);
 }
});
