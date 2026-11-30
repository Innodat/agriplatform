import {strict as assert} from 'node:assert';
import {test} from 'node:test';
import {parseEmploymentRead} from '../contracts/adapter.ts';
const org='33333333-3333-4333-8333-333333333333',person='44444444-4444-4444-8444-444444444444',employment='55555555-5555-4555-8555-555555555555';
const common={org_id:org,person_id:person,observed_at:'2026-10-27T00:00:00Z'};
const found={...common,status:'found',employment_id:employment,revision:'9223372036854775807',has_periods:false};
test('discovery keeps exact bigint and no invented date',()=>{assert.equal(parseEmploymentRead(found,{org_id:org,person_id:person}).status,'found');});
test('closed discovery forbids current state and alternate identity',()=>{
 for(const value of [{...found,as_of_date:'2026-01-01'},{...found,revision:'9223372036854775808'},{...found,revision:1},{...found,person_id:employment}])assert.throws(()=>parseEmploymentRead(value,{org_id:org,person_id:person}));
});
test('effective validates finite boundaries and period meaning',()=>{
 for(const day of ['0001-01-01','9999-12-31']){
  const value={...common,status:'effective',employment_id:employment,revision:'1',as_of_date:day,employment_state:'current',period:{period_id:person,start_date:day,end_date:day}};
  assert.equal(parseEmploymentRead(value,{org_id:org,person_id:person,as_of_date:day}).status,'effective');
  assert.throws(()=>parseEmploymentRead({...value,period:{...value.period,start_date:'2026-02-30'}},{org_id:org,person_id:person,as_of_date:day}));
 }
});
test('absence cannot replace an already established relationship',()=>{
 assert.throws(()=>parseEmploymentRead({...common,status:'not_found'},{org_id:org,person_id:person,employment_id:employment}));
});
test('observation timestamp is a real UTC instant',()=>{
 for(const observed_at of ['2026-02-30T00:00:00Z','2026-01-01T24:00:00Z','2026-01-01T00:00:60Z'])assert.throws(()=>parseEmploymentRead({...found,observed_at},{org_id:org,person_id:person}));
});
