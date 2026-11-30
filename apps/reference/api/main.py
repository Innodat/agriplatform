"""Owner seed: isolated create/read sample; no Leave business behavior or UI."""
import asyncio,os
from uuid import uuid4
from typing import Literal
from pydantic import BaseModel
from fastapi import FastAPI,Request,Security
from fastapi.security import HTTPBearer
from fastapi.responses import JSONResponse
from contracts import Create,Receipt,Record,Unresolved,identifier,json_object
from access_client import AccessClient,Failure
from repository import Repository
from keys import Keyring
from transaction_context import Budget,WriteError
from command_fingerprint import FingerprintError
from safe_errors import install_safe_errors,ErrorEnvelope

class HealthResponse(BaseModel):
    status: Literal["ok"]

class Private:
    def __init__(self,app):self.app=app
    async def __call__(self,scope,receive,send):
        async def private_send(message):
            if message['type']=='http.response.start' and scope.get('path','').startswith('/v1/'):
                message={**message,'headers':[(k,v) for k,v in message.get('headers',[]) if k.lower()!=b'cache-control']+[(b'cache-control',b'private, no-store')]}
            await send(message)
        await self.app(scope,receive,private_send)

def create_app(repository=None,access=None,environment=None,exporter=None):
    environment=dict(os.environ if environment is None else environment)
    app=FastAPI(title='Reference owned create/read',version='1.0.0',docs_url=None,redoc_url=None,openapi_url=None,servers=[{'url':'/api'}])
    install_safe_errors(app);app.add_middleware(Private)
    try:
        if access is None and environment.get('REFERENCE_ACCESS_ORIGIN') and environment.get('REFERENCE_SERVICE_KEY'):
            access=AccessClient(environment['REFERENCE_ACCESS_ORIGIN'],environment['REFERENCE_SERVICE_KEY'])
        if repository is None and environment.get('REFERENCE_DATABASE_URL'):
            repository=Repository(environment['REFERENCE_DATABASE_URL'],Keyring(environment.get('REFERENCE_FINGERPRINT_ACTIVE_KEY_ID'),environment.get('REFERENCE_FINGERPRINT_KEYS')))
    except Exception:raise RuntimeError('reference_configuration_invalid') from None
    from reference_entry import entry_router
    app.include_router(entry_router(access))
    tasks=set()
    async def diagnostic(fields):
        if exporter is None:return
        try:
            async with asyncio.timeout(.2):await exporter(fields)
        except Exception:pass
    def emit(fields):
        task=asyncio.create_task(diagnostic(fields));tasks.add(task);task.add_done_callback(tasks.discard)
    def error(status,identifier):return JSONResponse({'error_id':identifier,'error':'Request could not be completed','details':{}},status_code=status)
    @app.get('/health',operation_id='health',response_model=HealthResponse,responses={status:{'model':ErrorEnvelope} for status in (422,500,503)})
    async def health():return HealthResponse(status='ok')
    async def perform(request,org_id,kind,operation_id=None,record_id=None):
        budget=Budget();trace_id=str(uuid4());operation=None
        try:
            org=identifier(org_id)
            if request.query_params:raise ValueError()
            if operation_id is not None:operation=identifier(operation_id)
            record=identifier(record_id) if record_id is not None else None
            command=None
            if kind=='create':
                raw=bytearray()
                async with asyncio.timeout(min(3,budget.remaining())):
                    async for chunk in request.stream():
                        if len(raw)+len(chunk)>4096:raise ValueError()
                        raw.extend(chunk)
                command=Create.model_validate(json_object(raw));operation=command.operation_id
        except Exception:return error(422,'validation_failed')
        authorization=request.headers.get('authorization','')
        if len(request.headers.getlist('authorization'))!=1 or not authorization.startswith('Bearer ') or not authorization[7:].strip():return error(401,'authentication_required')
        try:
            if access is None:raise Failure(503,'authorization_unavailable')
            permission='reference.record.read' if kind=='read' else 'reference.record.create'
            context=await access.authorize(authorization,org,permission,budget,trace_id)
            if repository is None:raise WriteError('operation_verification_unavailable')
            result=await repository.run(kind,context,budget,operation=operation,label=command.label if command else None,record=record)
            emit({'event':'reference.request.completed','trace_id':trace_id,'operation_id':operation})
            if kind=='create':
                fresh,receipt=result
                return JSONResponse(Receipt.model_validate(receipt).model_dump(),status_code=201 if fresh else 200)
            if kind=='read':
                if result is None:return error(404,'record_not_found')
                return Record.model_validate(result)
            if result is None:return JSONResponse(Unresolved(operation_id=operation).model_dump(),status_code=202)
            return Receipt.model_validate(result)
        except Failure as failure:return error(failure.status,failure.error_id)
        except (WriteError,FingerprintError) as failure:
            name=str(failure)
            if name=='authorization_observation_expired':name='authorization_unavailable'
            status=409 if name in ('operation_payload_mismatch','operation_busy') else 503 if name in ('authorization_unavailable','operation_verification_unavailable','execution_timeout','outcome_unresolved') else 500
            if status==500:name='internal_error'
            emit({'event':'reference.request.failed','trace_id':trace_id,'operation_id':operation,'error_id':name})
            return error(status,name)
        except Exception:
            emit({'event':'reference.request.failed','trace_id':trace_id,'operation_id':operation,'error_id':'internal_error'})
            return error(500,'internal_error')
    errors={status:{'model':ErrorEnvelope} for status in (401,403,409,422,500,503)}
    bearer=[Security(HTTPBearer(scheme_name='ReferenceBearer',auto_error=False))]
    @app.post('/v1/organizations/{org_id}/records',response_model=Receipt,status_code=201,dependencies=bearer,responses={200:{'model':Receipt},**errors},openapi_extra={'requestBody':{'required':True,'description':'Closed, duplicate-key rejecting JSON; at most4096bytes received within3seconds.','content':{'application/json':{'schema':Create.model_json_schema()}}}})
    async def create(org_id:str,request:Request):return await perform(request,org_id,'create')
    @app.get('/v1/organizations/{org_id}/records/{record_id}',response_model=Record,dependencies=bearer,responses={404:{'model':ErrorEnvelope},**errors})
    async def read(org_id:str,record_id:str,request:Request):return await perform(request,org_id,'read',record_id=record_id)
    @app.get('/v1/organizations/{org_id}/operations/{operation_id}',response_model=Receipt,dependencies=bearer,responses={202:{'model':Unresolved},**errors})
    async def lookup(org_id:str,operation_id:str,request:Request):return await perform(request,org_id,'lookup',operation_id=operation_id)
    return app
app=create_app()
