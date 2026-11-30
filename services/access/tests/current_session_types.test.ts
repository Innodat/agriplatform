import type {CurrentSessionResponse, IdentityCurrentSessionData, IdentityCurrentSessionErrors} from '../contracts/generated/types.gen.js';
const request:IdentityCurrentSessionData={url:'/v2/identity/current-session'};
const evidence:CurrentSessionResponse={account_id:'11111111-1111-4111-8111-111111111111',session_id:'22222222-2222-4222-8222-222222222222',credential_expires_at:'2026-10-29T10:00:00Z',observed_at:'2026-10-29T09:00:00Z'};
const invalid:IdentityCurrentSessionErrors[401]={error_id:'authentication_required',error:'Request could not be completed',details:{}};
const unavailable:IdentityCurrentSessionErrors[503]={error_id:'identity.current_session_unavailable',error:'Request could not be completed',details:{}};
// @ts-expect-error No caller-selected account/body.
const body:IdentityCurrentSessionData={...request,body:{account_id:evidence.account_id}};
// @ts-expect-error No query selectors.
const query:IdentityCurrentSessionData={...request,query:{session_id:evidence.session_id}};
// @ts-expect-error Evidence does not imply an application grant.
const grants:CurrentSessionResponse={...evidence,capabilities:['private.read']};
// @ts-expect-error Authentication errors cannot be mistaken for dependency outages.
const wrong:IdentityCurrentSessionErrors[401]={error_id:'identity.current_session_unavailable',error:'Request could not be completed',details:{}};
void [request,evidence,invalid,unavailable,body,query,grants,wrong];
