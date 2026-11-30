import type {FileCleanupProof,IdentityFileCleanupPrepareData,IdentityFileCleanupCheckData,IdentityFileCleanupCheckErrors} from '../contracts/generated/types.gen.js';
const prepare:IdentityFileCleanupPrepareData={url:'/v2/identity/file-cleanup/prepare'};
const check:IdentityFileCleanupCheckData={url:'/v2/identity/file-cleanup/check'};
const evidence:FileCleanupProof={account_id:'11111111-1111-4111-8111-111111111111',session_id:'22222222-2222-4222-8222-222222222222',provider_session:'absent',observed_at:'2026-10-31T09:00:00Z'};
const unavailable:IdentityFileCleanupCheckErrors[503]={error_id:'identity.current_session_unavailable',error:'Request could not be completed',details:{}};
// @ts-expect-error Cleanup cannot select another account in a body.
const selected:IdentityFileCleanupCheckData={...check,body:{account_id:evidence.account_id}};
// @ts-expect-error Preparation cannot select a session or refresh independently.
const query:IdentityFileCleanupPrepareData={...prepare,query:{session_id:evidence.session_id}};
// @ts-expect-error Cleanup proof does not contain read/current-authority evidence.
const current:FileCleanupProof={...evidence,credential_expires_at:'2026-10-31T10:00:00Z'};
// @ts-expect-error Generic authentication denial does not prove provider absence.
const falseAbsence:FileCleanupProof={...evidence,provider_session:'authentication_required'};
void [prepare,check,evidence,unavailable,selected,query,current,falseAbsence];
