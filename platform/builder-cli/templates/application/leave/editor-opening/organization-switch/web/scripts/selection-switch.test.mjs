
test('selection service rejection is retryable and retains the target operation',async()=>{
 const attempts=[];
 const f=fixture({
  select:async(_token,_signal,scope,id)=>{
   attempts.push({scope,id});
   return {ok:false,error_id:'service_access_denied'};
  },
  lookup:async(_token,_signal,scope,id)=>{
   attempts.push({scope,id});
   return {ok:true,value:receipt};
  },
 });
 await f.controller.select(org);
 assert.equal(f.states.at(-1).kind,'unresolved');
 await f.controller.retry();
 assert.equal(f.states.at(-1).kind,'committed');
 assert.deepEqual(attempts,[{scope:org,id:operation},{scope:org,id:operation}]);
});

test('Stay ends selection even when the transport ignores cancellation',async()=>{
 const response=Promise.withResolvers();
 const signal=new AbortController().signal;
 let released=0,requestSignal;
 const c=createSelectionController({
  acquire:()=>({session:{access_token:'synthetic'},signal,isCurrent:()=>true,release(){released++;}}),
  client:{select:async(_token,signal)=>{requestSignal=signal;return response.promise;}},
  publish:()=>{},newId:()=>operation,
 });
 const working=c.select(org);
 c.stay();
 await working;
 assert.equal(released,1);
 assert.equal(requestSignal.aborted,true);
 response.resolve({ok:true,value:receipt});
 await Promise.resolve();
 assert.deepEqual(c.state(),{kind:'idle'});
});

test('a different account does not reuse the previous account’s active draft URL',async()=>{
 const {createEntryNavigation}=await import('../src/leave-controller.ts');
 const n=createEntryNavigation();
 const account='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',replacement='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
 n.establish(account,org);
 const organizations=[{org_id:org,name:'Still available',membership_id:'2'}];
 const route={pathname:'/organizations/'+org+'/drafts/'+event,search:'',hash:''};
 assert.deepEqual(await n.target(replacement,organizations,route,async()=>null),{kind:'none'});
 assert.equal(n.returnIntent(),null);
});
