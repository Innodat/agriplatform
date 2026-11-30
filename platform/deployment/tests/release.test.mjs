import {test} from 'node:test';
import assert from 'node:assert/strict';
import {validateInputs,redirectsFor,hasSecretToken} from '../build-release.mjs';
const good={PUBLIC_PTS_FILE_ORIGIN:'https://files.pts.scribeswell.com',DEPLOY_ENV:'production',PUBLIC_SITE_ORIGIN:'https://scribeswell.com',PUBLIC_API_ORIGIN:'https://api.scribeswell.com',VITE_SUPABASE_URL:'https://gjbsnxmbhxsvcblzgfts.supabase.co',VITE_SUPABASE_ANON_KEY:'sb_publishable_fixture'};
test('release inputs fail closed, permit public keys only',()=>{
 assert.throws(()=>validateInputs({}));
 assert.throws(()=>validateInputs({...good,DEPLOY_ENV:'staging'}));
 for(const key of ['sb_secret_no','service_role','broken',`x.${Buffer.from(JSON.stringify({role:'service_role'})).toString('base64url')}.x`]) assert.throws(()=>validateInputs({...good,VITE_SUPABASE_ANON_KEY:key}));
 assert.equal(validateInputs(good).VITE_PLATFORM_ORIGIN,'https://scribeswell.com');
 assert.throws(()=>validateInputs({...good,VITE_SUPABASE_URL:'http://localhost:54321'}));
});

test('manifest frontends generate nested SPA rules before root fallback',()=>{
 assert.equal(redirectsFor([{frontend:{base:'/'}},{frontend:{base:'/scribeswell/'}}]),'/scribeswell /scribeswell/ 301\n/scribeswell/* /scribeswell/index.html 200\n/* /index.html 200\n');
});

test('bundle audit distinguishes library prefix checks from token values',()=>{
 assert.equal(hasSecretToken('key.startsWith("sb_secret_")'),false);
 assert.equal(hasSecretToken('sb_secret_abcdefghijklmnopqrstuv'),true);
 assert.equal(hasSecretToken('eyJhbGciOiJIUzI1NiJ9.'+Buffer.from(JSON.stringify({role:'service_role'})).toString('base64url')+'.signature'),true);
});

test('private file origin is required, dedicated and same-site',()=>{
 for(const origin of ['', 'http://files.pts.scribeswell.com','https://foreign.test','https://api.scribeswell.com'])assert.throws(()=>validateInputs({...good,PUBLIC_PTS_FILE_ORIGIN:origin}));
 assert.equal(validateInputs(good).VITE_PTS_FILE_ORIGIN,good.PUBLIC_PTS_FILE_ORIGIN);
});

test('Leave publication binds dedicated root site, Auth and Directory public inputs',()=>{
 const leave={...good,RELEASE_PROFILE:'leave-pilot',PUBLICATION:'leave',PUBLIC_SITE_ORIGIN:'https://leave.machon.io',VITE_LEAVE_AUTH_URL:good.VITE_SUPABASE_URL,VITE_LEAVE_AUTH_ANON_KEY:good.VITE_SUPABASE_ANON_KEY,VITE_LEAVE_DIRECTORY_ORIGIN:good.PUBLIC_API_ORIGIN+'/directory'};
 assert.equal(validateInputs(leave).VITE_LEAVE_AUTH_URL,good.VITE_SUPABASE_URL);
 for(const change of [{RELEASE_PROFILE:'default'},{PUBLIC_SITE_ORIGIN:'https://foreign.test'},{VITE_LEAVE_AUTH_URL:'https://foreign.supabase.co'},{VITE_LEAVE_AUTH_ANON_KEY:'sb_secret_private'},{VITE_LEAVE_DIRECTORY_ORIGIN:'http://localhost:8199'},{VITE_LEAVE_DIRECTORY_ORIGIN:'https://foreign.test/directory'}])assert.throws(()=>validateInputs({...leave,...change}));
 assert.equal(redirectsFor([{frontend:{base:'/'}}],leave).split('\n')[0],'/api/* https://api.scribeswell.com/leave/api/:splat 200!');
});
