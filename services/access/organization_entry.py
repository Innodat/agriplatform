"""Fixed Leave shell entry. Employment/person setup remains an employee-action rule."""
import asyncio
import re
import time
from datetime import datetime, timezone
from uuid import uuid4
from typing import Literal
from fastapi import APIRouter, Request, Header, Security
from fastapi.security import APIKeyHeader, HTTPBearer
from capability_contract import ContextInput, CapabilityOrganizationDecision, CapabilityError, decode
from capability_check import CapabilityAccess
from identity_context import current, bind
from studies_contract import inline_schema
from access_errors import AccessFailure
from account_identity import live_account,account_uuid

PERMISSION='leave.request.own.read'

class OrganizationEntryDecision(CapabilityOrganizationDecision):
    permission:Literal['leave.request.own.read']

class OrganizationEntry(CapabilityAccess):
    async def handle_entry(self,request,authorization,key):
        trace=str(uuid4())
        try:
            caller=self.policy.caller(key)
            if caller is None or caller.name!='leave' or len(request.headers.getlist('x-service-key'))!=1 or len(request.headers.getlist('authorization'))!=1:
                raise AccessFailure(403,'service_access_denied')
            if request.query_params:raise AccessFailure(422,'validation_failed')
            try:body=await decode(request,ContextInput)
            except (ValueError,TypeError,UnicodeError,RecursionError,TimeoutError):raise AccessFailure(422,'validation_failed') from None
            if not re.fullmatch(r'Bearer [^\s\x00-\x1f\x7f]+',authorization):raise AccessFailure(401,'authentication_required')
            deadline=time.monotonic()+5
            async with asyncio.timeout_at(deadline):
                async with asyncio.timeout(2):
                    account=await live_account(authorization,deadline,self.environment) if self.provider is None else account_uuid(await self.provider(authorization,deadline))
                row=await current(self.db,account,body.org_id,deadline,'access.check_organization_capability',PERMISSION)
                actor,member,_person=bind(row,account,body.org_id)
                if actor is None:raise AccessFailure(409,'identity.actor_setup_required')
                scope={'kind':'organization','org_id':body.org_id}
                return OrganizationEntryDecision(account_id=account,actor_id=actor,permission=PERMISSION,
                    authorization_scope=scope,resource_scope=scope,membership_id=member,decision_id=uuid4(),checked_at=datetime.now(timezone.utc))
        except AccessFailure as failure:return self.error(failure.status,failure.error_id,trace)
        except Exception:return self.error(503,'authorization_unavailable',trace)

    def router(self):
        router=APIRouter()
        @router.post('/v2/organizations/entry',response_model=OrganizationEntryDecision,
            dependencies=[Security(HTTPBearer(scheme_name='KdgBearer',auto_error=False)),Security(APIKeyHeader(name='X-Service-Key',scheme_name='KdgServiceKey',auto_error=False))],
            responses={status:{'model':CapabilityError} for status in (401,403,409,422,503)},
            openapi_extra={'requestBody':{'required':True,'content':{'application/json':{'schema':inline_schema(ContextInput)}}}})
        async def entry(request:Request,authorization:str=Header(default=''),x_service_key:str=Header(default='')):
            return await self.handle_entry(request,authorization,x_service_key)
        return router
