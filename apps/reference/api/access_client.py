"""Owner seed: current Reference authorization through bounded real Access HTTP."""
import asyncio,time
from datetime import datetime,timezone
from typing import Literal
from pydantic import field_validator
import httpx
from contracts import Closed,identifier,json_object
from transaction_context import VerifiedContext
from outbound_http import OwnerDependency

class Failure(Exception):
    def __init__(self,status,error_id):self.status=status;self.error_id=error_id

class Scope(Closed):
    kind:Literal['organization']
    org_id:str
    @field_validator('org_id')
    @classmethod
    def ids(cls,value):return identifier(value)

class Decision(Closed):
    account_id:str
    actor_id:str
    permission:str
    authorization_scope:Scope
    resource_scope:Scope
    membership_id:str
    decision_id:str
    checked_at:str
    @field_validator('account_id','actor_id','decision_id')
    @classmethod
    def ids(cls,value):return identifier(value)
    @field_validator('membership_id')
    @classmethod
    def membership(cls,value):
        if not value.isascii() or not value.isdigit() or value.startswith('0') or not 0<int(value)<=9223372036854775807:raise ValueError('membership')
        return value
    @field_validator('checked_at')
    @classmethod
    def utc(cls,value):
        date=datetime.fromisoformat(value)
        if date.tzinfo is None or date.utcoffset()!=timezone.utc.utcoffset(date):raise ValueError('timestamp')
        return value

class AccessClient:
    def __init__(self,origin,key,*,transport=None):
        self.config=OwnerDependency(origin,key,3);self.transport=transport
    async def authorize(self,authorization,org,permission,budget,trace_id):
        if not authorization.startswith('Bearer ') or not authorization[7:].strip():raise Failure(401,'authentication_required')
        timeout=min(3,budget.remaining())
        try:
            async with asyncio.timeout(timeout):
                async with httpx.AsyncClient(base_url=self.config.origin,timeout=timeout,trust_env=False,follow_redirects=False,transport=self.transport) as client:
                    async with client.stream('POST','/v2/check',json={'permission':permission,'authorization_scope':{'kind':'organization','org_id':org}},headers={'Authorization':authorization,'X-Service-Key':self.config.credential,'Accept-Encoding':'identity','X-Trace-Id':trace_id}) as response:
                        if response.headers.get('content-encoding','identity').lower()!='identity':raise ValueError()
                        raw=bytearray()
                        async for chunk in response.aiter_bytes(chunk_size=65536):
                            raw.extend(chunk)
                            if len(raw)>65536:raise ValueError()
                        value=json_object(raw)
                        if response.status_code!=200:
                            # Access deliberately preserves its legacy unknown-key
                            # denial before selecting a canonical caller. Accept
                            # only this exact denial; never interpret legacy success.
                            if response.status_code==403 and value=={'detail':{'code':'service_access_denied'}}:
                                raise Failure(403,'service_access_denied')
                            allowed={(401,'authentication_required'),(403,'service_access_denied'),(403,'access_denied'),(409,'identity.person_link_required'),(409,'identity.actor_setup_required'),(403,'identity.verification_required'),(503,'authorization_unavailable')}
                            if type(value) is not dict or set(value)!={'error_id','error','details'} or type(value['error']) is not str or value['details']!={} or (response.status_code,value['error_id']) not in allowed:raise ValueError()
                            raise Failure(response.status_code,value['error_id'])
                        decision=Decision.model_validate(value)
                        if decision.permission!=permission or decision.authorization_scope.org_id!=org or decision.resource_scope.org_id!=org:raise ValueError()
                        mode='all_write' if permission=='reference.record.create' else 'all_read'
                        return VerifiedContext(org,decision.account_id,decision.actor_id,mode,time.monotonic())
        except Failure:raise
        except Exception:raise Failure(503,'authorization_unavailable') from None
