// Owner seed: ordinary provider SDK, managed neutral lifecycle and owner entry policy.
import {createClient,type SupabaseClient} from '@supabase/supabase-js';
import {createSessionLifecycle,type EntryState,type Session} from './auth/lifecycle';
import {fetchProviderResponse} from './auth-provider-transport';
import {createReferenceClient,type Organizations} from './api/reference';
export const referenceClient=createReferenceClient();
export type Snapshot=Readonly<{revision:number;state:EntryState<Organizations>;signInFailed:boolean}>;
export function createReferenceSession(environment:Readonly<{url?:string;key?:string}>,storage?:Storage){
 let sdk:SupabaseClient|null=null,signInFailed=false;
 const AUTH_TIMEOUT_MS=10000;
 let credentials:Readonly<{email:string;password:string;deadline:number}>|null=null,providerAttempt:AbortController|null=null;
 const providerFetch:typeof fetch=(input,init)=>{
  const url=new URL(input instanceof Request?input.url:input.toString());
  if(url.pathname.endsWith('/auth/v1/token')&&url.searchParams.get('grant_type')==='password'){
   const attempt=providerAttempt;if(!attempt)return Promise.reject(new Error('provider_request_unavailable'));
   return fetchProviderResponse(fetch,input,init,attempt.signal);
  }
  return fetch(input,init);
 };
 try{
  const url=new URL(environment.url??'');
  if(!environment.url||!environment.key||environment.key.trim()!==environment.key||environment.key.length>8192||url.username||url.password||url.search||url.hash||url.pathname!=='/'||!(url.protocol==='https:'||url.protocol==='http:'&&['localhost','127.0.0.1','[::1]'].includes(url.hostname)))throw Error();
  const resolvedStorage=storage??globalThis.localStorage;
  sdk=createClient(url.origin,environment.key,{global:{fetch:providerFetch},auth:{storageKey:'reference.auth.v1',storage:resolvedStorage,persistSession:true,autoRefreshToken:true,detectSessionInUrl:false}});
 }catch{/* Visible configuration failure; no default provider. */}
 let snapshot:Snapshot=Object.freeze({revision:0,state:{kind:sdk?'checking' as const:'invalid_response' as const},signInFailed:false}),boundaryController:AbortController|null=null;
 const subscribers=new Set<()=>void>();
 const publish=(state:EntryState<Organizations>)=>{if(state.kind==='authorized')signInFailed=false;if(signInFailed&&state.kind==='authorization_unavailable')state={kind:'authentication_required'};snapshot=Object.freeze({revision:snapshot.revision+1,state,signInFailed});for(const notify of subscribers)notify();};
 const lifecycle=sdk?createSessionLifecycle<Organizations>({auth:sdk.auth,timeoutMs:AUTH_TIMEOUT_MS,beginSignIn:async()=>{
  const values=credentials;if(!values||!sdk)return;const remaining=values.deadline-performance.now();if(remaining<=0)throw new Error('provider_sign_in_unavailable');
  const controller=new AbortController();providerAttempt=controller;let rejectAttempt!:(error:Error)=>void;
  const cancelled=new Promise<never>((_resolve,reject)=>{rejectAttempt=reject;});const abort=()=>rejectAttempt(new Error('provider_sign_in_unavailable'));controller.signal.addEventListener('abort',abort,{once:true});
  const timer=setTimeout(()=>controller.abort(),remaining);
  try{const result=await Promise.race([sdk.auth.signInWithPassword({email:values.email,password:values.password}),cancelled]);if(result.error){signInFailed=result.error.code==='invalid_credentials'||result.error.code===undefined&&[400,401].includes(result.error.status??0);throw new Error('provider_sign_in_failed');}}
  finally{clearTimeout(timer);controller.signal.removeEventListener('abort',abort);if(providerAttempt===controller)providerAttempt=null;controller.abort();}
 },publish,createBoundary:()=>({
  clear(){boundaryController?.abort();boundaryController=null;providerAttempt?.abort();providerAttempt=null;},dispose(){boundaryController?.abort();boundaryController=null;providerAttempt?.abort();providerAttempt=null;},
  async check(session:Session|null){
   if(!session)return{kind:'signed_out'};
   const controller=new AbortController();boundaryController=controller;
   const result=await referenceClient.organizations(session.access_token,controller.signal);
   if(result.ok)return{kind:'authorized',context:result.value};
   const kind=result.error_id==='authentication_required'?'authentication_required':result.error_id==='access_denied'||result.error_id==='service_access_denied'||result.error_id==='identity.verification_required'?'access_denied':result.error_id==='identity.person_link_required'||result.error_id==='identity.actor_setup_required'?'actor_setup_required':result.error_id==='cancelled'?'cancelled':result.error_id==='invalid_response'?'invalid_response':'authorization_unavailable';
   return{kind};
  },
 })}):null;
 return{
  configured:!!sdk,subscribe:(listener:()=>void)=>{subscribers.add(listener);return()=>{subscribers.delete(listener);};},snapshot:()=>snapshot,
  start:()=>lifecycle?.start(),retry:()=>{signInFailed=false;return lifecycle?.retry();},signOut:()=>{signInFailed=false;return lifecycle?.signOut();},acquire:()=>lifecycle?.acquireExecution()??null,
  async signIn(email:string,password:string){
   if(!sdk||!lifecycle)return false;
   signInFailed=false;
   // One total existing Auth budget covers local cleanup and provider sign-in.
   const deadline=performance.now()+AUTH_TIMEOUT_MS;
   // Invalidate any prior visible context before crossing the provider boundary.
   await lifecycle.signOut();
   if(lifecycle.state().kind!=='signed_out')return false;
   credentials=Object.freeze({email,password,deadline});
   try{await lifecycle.signIn();const kind=lifecycle.state().kind;return kind==='authorized'||kind==='checking';}
   finally{credentials=null;}
  },
  dispose(){lifecycle?.dispose();subscribers.clear();},
 };
}
export const referenceSession=createReferenceSession({url:import.meta.env.VITE_REFERENCE_AUTH_URL,key:import.meta.env.VITE_REFERENCE_AUTH_ANON_KEY});
