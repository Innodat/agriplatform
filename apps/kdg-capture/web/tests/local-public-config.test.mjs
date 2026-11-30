import {test} from 'node:test';
import assert from 'node:assert/strict';
const {parseKdgLocalPublicConfig}=await import('../../../../compiled/web/src/local-public-config.js').catch(()=>({}));
const ORG='33333333-3333-4333-8333-333333333333';
const config=()=>({schema_version:1,environment_kind:'local_disposable',org_id:ORG,auth_url:'http://localhost:55481',auth_public_key:'sb_publishable_synthetic_public_123456'});
const PRODUCTION_ORIGIN='https://kdg.machon.io';
const PRODUCTION_AUTH='https://gjbsnxmbhxsvcblzgfts.supabase.co';
const production=()=>({...config(),environment_kind:'production',app_origin:PRODUCTION_ORIGIN,auth_url:PRODUCTION_AUTH});
const segment=value=>Buffer.from(JSON.stringify(value)).toString('base64url');
const legacyHeader=segment({alg:'HS256',typ:'JWT'});
const legacyPayload=segment({iss:'supabase',role:'anon'});
const legacySignature=Buffer.alloc(32,47).toString('base64url');
test('production public configuration binds the exact KDG app and Auth origins',()=>{
 const input=production();
 const parsed=parseKdgLocalPublicConfig(input,PRODUCTION_ORIGIN);
 assert.deepEqual(parsed,{org:ORG,url:PRODUCTION_AUTH,publicKey:input.auth_public_key,
  codeLength:8,emailRedirectTo:'https://kdg.machon.io/'});
 assert.ok(Object.isFrozen(parsed));
});
test('production accepts an explicit legacy anon key',()=>{
 const input=production();
 input.auth_public_key=[legacyHeader,legacyPayload,legacySignature].join('.');
 assert.equal(parseKdgLocalPublicConfig(input,PRODUCTION_ORIGIN)?.publicKey,input.auth_public_key);
});
test('production refuses malformed legacy JWT segments and secret-shaped material',()=>{
 const secret='sb_secret_synthetic_canary_value';
 for(const parts of [
  ['',legacyPayload,legacySignature],
  ['e30',legacyPayload,legacySignature],
  [segment({alg:'none'}),legacyPayload,legacySignature],
  [legacyHeader+'=',legacyPayload,legacySignature],
  [legacyHeader,legacyPayload,''],
  [legacyHeader,legacyPayload,'synthetic'],
  [legacyHeader,legacyPayload,legacySignature.slice(0,-1)+'?'],
  [legacyHeader,legacyPayload,legacySignature.slice(0,-1)+'9'],
  [legacyHeader,segment({role:'anon',note:secret}),legacySignature],
  [legacyHeader,legacyPayload,Buffer.from(secret.padEnd(32,'x')).toString('base64url')],
  [legacyHeader,legacyPayload,secret.padEnd(43,'A')],
 ]){
  assert.equal(parseKdgLocalPublicConfig({...production(),auth_public_key:parts.join('.')},PRODUCTION_ORIGIN),null);
 }
 assert.equal(parseKdgLocalPublicConfig({...production(),auth_public_key:'sb_publishable_synthetic_'+secret},PRODUCTION_ORIGIN),null);
});
for(const [name,change] of Object.entries({
 missing_app_origin:v=>delete v.app_origin,
 device_app_origin:v=>v.app_origin='https://192.168.12.82:8443',
 other_app_origin:v=>v.app_origin='https://kdg-other.machon.io',
 app_origin_port:v=>v.app_origin+=':443',
 wrong_auth_project:v=>v.auth_url='https://other.supabase.co',
 local_auth:v=>v.auth_url='http://localhost:55481',
 auth_url_path:v=>v.auth_url+='/auth/v1',
 auth_url_question:v=>v.auth_url+='?',
 nil_org:v=>v.org_id='00000000-0000-0000-0000-000000000000',
 extra_api_origin:v=>v.api_origin='http://127.0.0.1:5177',
 extra_email_redirect:v=>v.emailRedirectTo='https://foreign.example.invalid/',
 extra_code_length:v=>v.codeLength=6,
 extra_private_field:v=>v.service_key='PRIVATE',
 secret_key:v=>v.auth_public_key='sb_secret_synthetic_private',
 service_role_key:v=>v.auth_public_key='e30.'+Buffer.from(JSON.stringify({role:'service_role'})).toString('base64url')+'.synthetic',
 unknown_environment:v=>v.environment_kind='release',
}))test('production public config refuses '+name,()=>{
 const input=production();change(input);
 assert.equal(parseKdgLocalPublicConfig(input,PRODUCTION_ORIGIN),null);
});
test('production refuses each foreign or noncanonical page origin',()=>{
 const input=production();
 for(const origin of ['http://kdg.machon.io','https://kdg.machon.io:443','https://kdg.machon.io:8443',
   'https://kdg.machon.io/','https://kdg.machon.io.foreign.test','https://other.machon.io',
   'https://192.168.12.82:8443','http://localhost:5188']){
  assert.equal(parseKdgLocalPublicConfig(input,origin),null);
 }
});
test('local public configuration accepts explicit loopback public inputs and returns an immutable owner snapshot',()=>{
 assert.equal(typeof parseKdgLocalPublicConfig,'function','local public parser missing');const input=config(),parsed=parseKdgLocalPublicConfig(input,'http://localhost:5188');assert.deepEqual(parsed,{org:ORG,url:input.auth_url,publicKey:input.auth_public_key});assert.ok(Object.isFrozen(parsed));input.org_id='PRIVATE';assert.equal(parsed.org,ORG);
});
for(const [name,change] of Object.entries({version:v=>v.schema_version=2,environment:v=>v.environment_kind='production',array_environment:v=>v.environment_kind=['local_disposable'],newline_org:v=>v.org_id+='\n',org:v=>v.org_id='PRIVATE',nil:v=>v.org_id='00000000-0000-0000-0000-000000000000',extra:v=>v.service_key='PRIVATE',remote:v=>v.auth_url='https://real-auth.example.com',query:v=>v.auth_url='http://localhost:55481?key=PRIVATE',credentials:v=>v.auth_url='http://u:PRIVATE@localhost:55481',private_key:v=>v.auth_public_key='sb_secret_PRIVATE'}))test('local public config refuses '+name+' without raw errors',()=>{
 const input=config();change(input);assert.equal(parseKdgLocalPublicConfig(input,'http://127.0.0.1:5188'),null);
});
test('local public config refuses missing/nonobject values and non-loopback page origins',()=>{
 for(const value of [null,undefined,[],1,'PRIVATE',{}])assert.equal(parseKdgLocalPublicConfig(value,'http://localhost:5188'),null);
 for(const origin of ['https://app.example.com','http://localhost.evil.invalid','file:///tmp/app','null','http://u:PRIVATE@localhost:5188','http://localhost:5188/path'])assert.equal(parseKdgLocalPublicConfig(config(),origin),null);
});
test('local public config supports explicit CI, loopback IPv6 and public legacy anon keys',()=>{
 const input=config();input.environment_kind='ci_disposable';input.auth_url='http://[::1]:55481';input.auth_public_key='e30.'+Buffer.from(JSON.stringify({role:'anon'})).toString('base64url')+'.synthetic';
 assert.deepEqual(parseKdgLocalPublicConfig(input,'http://[::1]:5188'),{org:ORG,url:input.auth_url,publicKey:input.auth_public_key});
});

test('device public config binds both the page and Auth to the exact private HTTPS origin',()=>{
 const origin='https://192.168.12.82:8443';
 const input={...config(),environment_kind:'device_disposable',auth_url:origin};
 assert.deepEqual(parseKdgLocalPublicConfig(input,origin),{org:ORG,url:origin,publicKey:input.auth_public_key});
 assert.equal(parseKdgLocalPublicConfig(input,'https://192.168.12.81:8443'),null);
 for(const wrong of ['http://192.168.12.82:8443','https://192.168.12.82:4443',
   'https://127.0.0.1:8443','https://device.example.com:8443','https://192.168.12.82:8443/path']){
  assert.equal(parseKdgLocalPublicConfig(input,wrong),null);
  assert.equal(parseKdgLocalPublicConfig({...input,auth_url:wrong},wrong),null);
 }
 assert.equal(parseKdgLocalPublicConfig({...input,auth_url:'https://192.168.12.81:8443'},origin),null);
 assert.equal(parseKdgLocalPublicConfig({...input,environment_kind:'local_disposable'},origin),null);
});
