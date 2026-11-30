"""Bounded user-Bearer/owner-key POST adapter; no assertion-header authority/cache."""
import asyncio,json,time
from datetime import datetime,timezone
from typing import Annotated
from uuid import UUID
import httpx

# Trust configuration is captured at process start; requests/credentials remain fresh.
_VERIFIED_TLS_CONTEXT = httpx.create_ssl_context(verify=True, trust_env=False)
from pydantic import Field,field_validator
from contracts import Closed,identifier,References
from outbound_http import OwnerDependency
class Failure(Exception):
    def __init__(self,status,error_id):self.status=status;self.error_id=error_id
class OrganizationContext(Closed):
    account_id:UUID
    actor_id:UUID
    org_id:UUID
    person_id:UUID|None
    membership_id:Annotated[str,Field(pattern=r'^[1-9][0-9]{0,18}$')]
    observation_id:UUID
    checked_at:datetime
    @field_validator('account_id','actor_id','org_id','person_id','observation_id')
    @classmethod
    def ids(cls,v):return identifier(v) if v is not None else None
    @field_validator('membership_id')
    @classmethod
    def bigint(cls,v):
        if int(v)>9223372036854775807:raise ValueError('membership')
        return v
    @field_validator('checked_at')
    @classmethod
    def utc(cls,v):
        if v.tzinfo is None or v.utcoffset()!=timezone.utc.utcoffset(v):raise ValueError('timestamp')
        return v
class SetupObservation(References):
    observation_id:UUID
    checked_at:datetime
    @field_validator('observation_id')
    @classmethod
    def valid_id(cls,v):return identifier(v)
    @field_validator('checked_at')
    @classmethod
    def utc(cls,v):
        if v.tzinfo is None or v.utcoffset()!=timezone.utc.utcoffset(v):raise ValueError('timestamp')
        return v

def object_pairs(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('duplicate')
        result[k]=v
    return result

class AccessClient:
    def __init__(self,origin,key,*,transport=None):
        self.config=OwnerDependency(origin,key,3);self.transport=transport
    async def post(self,path,body,deadline,authorization=None,setup=False):
        budget=min(3,deadline-time.monotonic())
        if budget<=0:raise Failure(503,'dependency_unavailable' if setup else 'authorization_unavailable')
        headers={'X-Service-Key':self.config.credential,'Accept-Encoding':'identity'}
        if authorization is not None:headers['Authorization']=authorization
        try:
            async with asyncio.timeout(budget):
                async with httpx.AsyncClient(base_url=self.config.origin,timeout=budget,trust_env=False,follow_redirects=False,transport=self.transport,verify=_VERIFIED_TLS_CONTEXT) as client:
                    async with client.stream('POST',path,json=body,headers=headers) as response:
                        if response.headers.get('content-encoding','identity').lower()!='identity':raise ValueError()
                        raw=bytearray()
                        async for chunk in response.aiter_bytes(chunk_size=65536):
                            raw.extend(chunk)
                            if len(raw)>65536:raise ValueError()
                        value=json.loads(raw,object_pairs_hook=object_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError()))
                        if response.status_code!=200:
                            allowed={(401,'authentication_required'),(403,'access_denied'),(409,'identity.person_link_required'),(409,'identity.actor_setup_required'),(403,'identity.verification_required'),(503,'authorization_unavailable')} if not setup else {(403,'service_access_denied'),(404,'reference_not_found'),(422,'validation_failed'),(503,'dependency_unavailable')}
                            if type(value) is not dict or set(value)!={'error_id','error','details'} or value['details']!={} or (response.status_code,value['error_id']) not in allowed:raise ValueError()
                            raise Failure(response.status_code,value['error_id'])
                        return value
        except Failure:raise
        except Exception:raise Failure(503,'dependency_unavailable' if setup else 'authorization_unavailable') from None
    async def context(self,authorization,org,deadline):
        if not authorization.startswith('Bearer ') or not authorization[7:].strip():raise Failure(401,'authentication_required')
        try:
            result=OrganizationContext.model_validate(await self.post('/v2/identity/organization-context',{'org_id':str(org)},deadline,authorization))
            if result.org_id!=org:raise ValueError()
            return result
        except Failure:raise
        except Exception:raise Failure(503,'authorization_unavailable') from None
    async def references(self,org,person,deadline):
        try:
            result=SetupObservation.model_validate(await self.post('/v2/identity/people-setup-references',{'org_id':str(org),'person_id':str(person)},deadline,setup=True))
            if result.org_id!=org or result.person_id!=person:raise ValueError()
            return result
        except Failure:raise
        except Exception:raise Failure(503,'dependency_unavailable') from None
