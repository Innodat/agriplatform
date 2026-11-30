/** Optional server consumer. Current app admission/identity checks remain caller-owned. */
export type Period = Readonly<{period_id:string;start_date:string;end_date:string|null}>;
type Observation=Readonly<{org_id:string;person_id:string;observed_at:string}>;
export type EmploymentRead =
 | (Observation & Readonly<{status:'not_found'}>)
 | (Observation & Readonly<{status:'found';employment_id:string;revision:string;has_periods:boolean}>)
 | (Observation & Readonly<{status:'effective';employment_id:string;revision:string;as_of_date:string;employment_state:'current'|'future'|'ended';period:Period}>)
 | (Observation & Readonly<{status:'effective';employment_id:string;revision:string;as_of_date:string;employment_state:'setup_required';period:null}>);
export type Expected = Readonly<{org_id:string;person_id:string;as_of_date?:string;employment_id?:string}>;
export class PeopleContractError extends Error {constructor(){super('people_contract_invalid');}}
const require:(condition:unknown)=>asserts condition=(condition)=>{if(!condition)throw new PeopleContractError();};
function object(value:unknown):Record<string,unknown>{require(value!==null&&typeof value==='object'&&!Array.isArray(value));return value as Record<string,unknown>;}
function fields(value:Record<string,unknown>,keys:string[]){require(Object.keys(value).sort().join(',')===keys.sort().join(','));}
function uuid(value:unknown):asserts value is string {require(typeof value==='string'&&/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(value)&&value!=='00000000-0000-0000-0000-000000000000');}
function day(value:unknown):asserts value is string {
 require(typeof value==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(value));
 const [year,month,date]=(value as string).split('-').map(Number) as [number,number,number];
 const leap=year%4===0&&(year%100!==0||year%400===0),days=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31];
 require(year>=1&&year<=9999&&month>=1&&month<=12&&date>=1&&date<=days[month-1]!);
}
function revision(value:unknown){require(typeof value==='string'&&/^[1-9][0-9]{0,18}$/.test(value)&&(value.length<19||value<='9223372036854775807'));}
export function parseEmploymentRead(input:unknown,expected:Expected):EmploymentRead {
 const value=object(input);uuid(value.org_id);uuid(value.person_id);
 require(value.org_id===expected.org_id&&value.person_id===expected.person_id);
 require(typeof value.observed_at==='string'&&/^\d{4}-\d\d-\d\dT(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:\.\d+)?(?:Z|\+00:00)$/.test(value.observed_at)&&Number.isFinite(Date.parse(value.observed_at)));
 day((value.observed_at as string).slice(0,10));
 const base=['status','org_id','person_id','observed_at'];
 if(value.status==='not_found'){fields(value,base);require(expected.employment_id===undefined);return value as unknown as EmploymentRead;}
 uuid(value.employment_id);revision(value.revision);require(expected.employment_id===undefined||expected.employment_id===value.employment_id);
 if(expected.as_of_date===undefined){
  fields(value,[...base,'employment_id','revision','has_periods']);require(value.status==='found'&&typeof value.has_periods==='boolean');
 }else{
  day(expected.as_of_date);fields(value,[...base,'employment_id','revision','as_of_date','employment_state','period']);
  require(value.status==='effective'&&value.as_of_date===expected.as_of_date);
  require(['current','future','ended','setup_required'].includes(String(value.employment_state)));
  if(value.employment_state==='setup_required')require(value.period===null);
  else{
   const period=object(value.period);fields(period,['period_id','start_date','end_date']);uuid(period.period_id);day(period.start_date);
   if(period.end_date!==null){day(period.end_date);require(period.end_date>=period.start_date);}
   if(value.employment_state==='current')require(period.start_date<=expected.as_of_date&&(period.end_date===null||period.end_date>=expected.as_of_date));
   if(value.employment_state==='future')require(period.start_date>expected.as_of_date);
   if(value.employment_state==='ended')require(period.end_date!==null&&period.end_date<expected.as_of_date);
  }
 }
 return value as unknown as EmploymentRead;
}
