"""Restricted reference observation for accountless People provisioning."""
import asyncio
from datetime import datetime,timezone
import hmac
import time
from uuid import UUID,uuid4
from typing import Literal
from fastapi import APIRouter,Request,Header,Security
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import Field,field_validator
from sqlalchemy import text
from capability_contract import Closed,decode
from caller_policy import ALL_KEYS
from database import AsyncDatabase
from studies_contract import inline_schema

class ReferencesInput(Closed):
    org_id:UUID
    person_id:UUID
    @field_validator('org_id','person_id')
    @classmethod
    def nonzero(cls,v):
        if not v.int:raise ValueError('reference')
        return v
class ReferencesObservation(ReferencesInput):
    observation_id:UUID
    checked_at:datetime
class ReferenceError(Closed):
    error_id:Literal['service_access_denied','reference_not_found','validation_failed','dependency_unavailable']
    error:str='Request could not be completed'
    details:Closed=Field(default_factory=Closed)

class PeopleSetup:
    def __init__(self,db,environment):
        self.db=db;self.key=environment.get('PEOPLE_SETUP_SERVICE_KEY','')
        raw=environment.get('PEOPLE_SETUP_ORG_IDS','')
        try:
            self.orgs={UUID(item) for item in raw.split(',')} if raw else set()
            if any(not v.int for v in self.orgs):raise ValueError()
        except ValueError:raise RuntimeError('people_setup_configuration_invalid') from None
        if bool(self.key)!=bool(self.orgs) or self.key and (any(not 33<=ord(c)<=126 for c in self.key) or self.key in {environment.get(name) for name in ALL_KEYS}):raise RuntimeError('people_setup_configuration_invalid')
    def error(self,status,error):return JSONResponse(ReferenceError(error_id=error).model_dump(),status_code=status,headers={'Cache-Control':'private, no-store'})
    def router(self):
        routes=APIRouter()
        @routes.post('/v2/identity/people-setup-references',response_model=ReferencesObservation,
            dependencies=[Security(APIKeyHeader(name='X-Service-Key',scheme_name='PeopleSetupKey',auto_error=False))],
            responses={s:{'model':ReferenceError} for s in (403,404,422,503)})
        async def observe(request:Request,x_service_key:str=Header(default='')):
            if not self.key or not hmac.compare_digest(self.key.encode('utf-8'),x_service_key.encode('utf-8')) or len(request.headers.getlist('x-service-key'))!=1 or request.headers.get('authorization'):
                return self.error(403,'service_access_denied')
            try:body=await decode(request,ReferencesInput)
            except Exception:return self.error(422,'validation_failed')
            if body.org_id not in self.orgs:return self.error(403,'service_access_denied')
            try:
                if self.db is None:raise ValueError()
                deadline=time.monotonic()+3
                async with asyncio.timeout(3):
                    async with (self.db.begin(deadline) if isinstance(self.db,AsyncDatabase) else self.db.begin()) as conn:
                        await conn.execute(text('SET TRANSACTION READ ONLY'))
                        await conn.execute(text("SELECT set_config('app.people_setup_org_id',:org,true),set_config('app.people_setup_person_id',:person,true),set_config('statement_timeout','2000',true),set_config('lock_timeout','1000',true)"),{'org':str(body.org_id),'person':str(body.person_id)})
                        row=(await conn.execute(text('SELECT * FROM identity.people_setup_references()'))).mappings().one_or_none()
                    if row is None:return self.error(404,'reference_not_found')
                    if set(row)!= {'org_id','person_id'} or row['org_id']!=body.org_id or row['person_id']!=body.person_id:raise ValueError()
                    return ReferencesObservation(**body.model_dump(),observation_id=uuid4(),checked_at=datetime.now(timezone.utc))
            except Exception:return self.error(503,'dependency_unavailable')
        routes.routes[0].openapi_extra={'requestBody':{'required':True,'content':{'application/json':{'schema':inline_schema(ReferencesInput)}}}}
        return routes
