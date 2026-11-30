"""Authenticated owner API: no cookies, provider links on reads or user ACL engine."""
import os
import time
from uuid import UUID,uuid4
from fastapi import APIRouter,Depends,Header,HTTPException,Query,Request
from starlette.concurrency import run_in_threadpool
from starlette.responses import Response
from contracts import Owner,CreateContent,OwnerCommand,ContentMetadata,ContentSession,ContentErrorResponse
from repository import Repository
from service_policy import ServicePolicy
from diagnostics import emit


def install(app,db,provider,policy=None):
    repository=Repository(db)
    errors={status:{'model':ContentErrorResponse,'description':'Safe typed Content error; HEAD has no body',
                    'headers':{'X-Content-Error-ID':{'description':'Stable identifier equal to JSON error_id; available for bodyless HEAD errors','schema':{'type':'string'}}}} for status in (400,403,404,405,409,416,429,503)}
    async def declared_service_headers(
        x_service_key:str=Header(default='',description='Restricted server service credential'),
        x_initiator_actor_id:str|None=Header(default=None,description='Asserted initiator UUID; paired with account'),
        x_initiator_account_id:str|None=Header(default=None,description='Verified initiating account UUID; paired with actor'),
        x_operation_id:str|None=Header(default=None,description='Operation UUID; generated if omitted')):
        pass
    router=APIRouter(prefix='/v2/objects',responses=errors,dependencies=[Depends(declared_service_headers)])

    def authority(request,owner,operation):
        selected=policy
        if selected is None:
            try:selected=ServicePolicy.load(os.environ['CONTENT_SERVICE_POLICY_FILE'])
            except (OSError,ValueError,KeyError):raise HTTPException(503,{'code':'content_policy_unavailable'}) from None
        caller=selected.authorize(request.headers.get('x-service-key',''),operation,owner)
        try:
            actor=UUID(request.headers['x-initiator-actor-id']) if 'x-initiator-actor-id' in request.headers else None
            account=UUID(request.headers['x-initiator-account-id']) if 'x-initiator-account-id' in request.headers else None
            operation_id=UUID(request.headers['x-operation-id']) if 'x-operation-id' in request.headers else uuid4()
        except ValueError:raise HTTPException(400,{'code':'initiator_evidence_invalid'}) from None
        if (actor is None)!=(account is None):raise HTTPException(400,{'code':'initiator_evidence_invalid'})
        return caller,actor,account,operation_id

    def metadata(row):
        return {key:row[key] for key in ('id','application_id','scope_kind','org_id','account_id','sha256','size','media_type','state')}

    @router.post('',response_model=ContentSession,response_model_exclude_none=True)
    def create(body:CreateContent,request:Request):
        caller,actor,account,operation=authority(request,body.owner,'create')
        row=repository.create(body,caller,operation,actor,account)
        result=metadata(row)
        if row['state']=='pending':
            try:result.update(url=provider().upload('owned/staging/'+row['id'],row['media_type']),expires_in=900)
            except Exception:raise HTTPException(503,{'code':'upload_unavailable'}) from None
        elif row['state']=='finalizing':raise HTTPException(409,{'code':'finalization_in_progress'})
        return result

    @router.post('/{identity}/finalize',response_model=ContentMetadata)
    def finalize(identity:UUID,body:OwnerCommand,request:Request):
        caller,actor,account,operation=authority(request,body.owner,'finalize')
        row,claim=repository.claim(body.owner,caller,identity,operation,actor,account)
        if claim is not None:
            try:
                locator=provider().seal_candidate('owned/staging/'+str(identity),'owned/sealed/'+str(identity)+'/'+str(claim),row['sha256'],row['size'],row['media_type'])
            except Exception:raise HTTPException(503,{'code':'finalization_requires_recovery'}) from None
            repository.publish(body.owner,caller,identity,claim,locator,operation,actor,account)
            row=repository.get(body.owner,caller,identity)
        return metadata(row)

    def requested_owner(application_id,kind,org_id,account_id):
        try:return Owner(application_id=application_id,kind=kind,org_id=org_id,account_id=account_id)
        except ValueError:raise HTTPException(400,{'code':'owner_scope_invalid'}) from None

    @router.get('/{identity}',response_model=ContentMetadata)
    def get(identity:UUID,request:Request,application_id:str,kind:str,org_id:UUID|None=None,account_id:UUID|None=None):
        owner=requested_owner(application_id,kind,org_id,account_id)
        caller,actor,account,operation=authority(request,owner,'metadata')
        return metadata(repository.get(owner,caller,identity))

    @router.head('/{identity}/bytes',operation_id='head_owned_content',response_class=Response)
    @router.get('/{identity}/bytes',operation_id='read_owned_content',response_class=Response,responses={200:{'description':'Exact private representation','content':{'application/octet-stream':{'schema':{'type':'string','format':'binary'}}}},206:{'description':'Single range of exact private representation','content':{'application/octet-stream':{'schema':{'type':'string','format':'binary'}}}}})
    async def read(identity:UUID,request:Request,application_id:str,kind:str,org_id:UUID|None=None,account_id:UUID|None=None,
                   range:str|None=Header(default=None,description='One bounded, open or suffix byte range'),
                   if_range:str|None=Header(default=None,description='Strong representation ETag; mismatch returns full bytes')):
        owner=requested_owner(application_id,kind,org_id,account_id)
        caller,actor,account,operation=authority(request,owner,'read')
        row=await run_in_threadpool(repository.get,owner,caller,identity,True)
        async def audit(event):
            await run_in_threadpool(repository.observe,owner,caller,identity,event,operation,actor,account)
        from streaming import prepare
        started=time.monotonic()
        try:storage=provider()
        except Exception:
            emit('provider_construction','provider_unavailable','failed',operation,content_id=identity,duration_ms=(time.monotonic()-started)*1000)
            raise HTTPException(503,{'code':'provider_unavailable'}) from None
        return await prepare(request,row,storage,caller_account=account,presentation='attachment',filename=None,audit=audit,operation_id=operation)
    app.include_router(router)
