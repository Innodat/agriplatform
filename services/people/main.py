"""Shared employment own reads; authorization remains with current owner contracts."""
import asyncio,hmac,os,time
from uuid import UUID
from typing import Literal
from pydantic import BaseModel
from fastapi import FastAPI,Request,Security
from fastapi.security import APIKeyHeader,HTTPBearer
from fastapi.responses import JSONResponse
from contracts import Read,Error,identifier,iso_date
from employment import interpret
from access_client import AccessClient,Failure
from repository import Repository
from safe_errors import install_safe_errors,ErrorEnvelope

class HealthResponse(BaseModel):
    status: Literal["ok"]

def create_app(repository=None,access=None,environment=None):
    environment=dict(os.environ if environment is None else environment)
    app=FastAPI(title='People employment',version='1.0.0',docs_url=None,redoc_url=None,openapi_url=None,servers=[{'url':'/api'}])
    install_safe_errors(app)
    key=environment.get('PEOPLE_LEAVE_SERVICE_KEY','')
    try:
        if key and (any(not 33<=ord(c)<=126 for c in key) or key==environment.get('PEOPLE_ACCESS_SERVICE_KEY')):raise ValueError()
        orgs={identifier(v) for v in environment['PEOPLE_LEAVE_ORG_IDS'].split(',')} if environment.get('PEOPLE_LEAVE_ORG_IDS') else None
        if repository is None and environment.get('PEOPLE_DATABASE_URL'):repository=Repository(environment['PEOPLE_DATABASE_URL'])
        if access is None and environment.get('PEOPLE_ACCESS_ORIGIN') and environment.get('PEOPLE_ACCESS_SERVICE_KEY'):access=AccessClient(environment['PEOPLE_ACCESS_ORIGIN'],environment['PEOPLE_ACCESS_SERVICE_KEY'])
    except Exception:raise RuntimeError('people_configuration_invalid') from None
    def error(status,error_id):return JSONResponse(Error(error_id=error_id).model_dump(mode='json'),status_code=status,headers={'Cache-Control':'private, no-store'})
    class NoStore:
        # Pure ASGI preserves incomplete-stream/background error handling.
        def __init__(self,app):self.app=app
        async def __call__(self,scope,receive,send):
            async def private_send(message):
                if message['type']=='http.response.start' and scope.get('path','').startswith('/v1/'):
                    message={**message,'headers':[(k,v) for k,v in message.get('headers',[]) if k.lower()!=b'cache-control']+[(b'cache-control',b'private, no-store')]}
                await send(message)
            await self.app(scope,receive,private_send)
    app.add_middleware(NoStore)
    @app.get('/health',operation_id='health',response_model=HealthResponse,responses={status:{'model':ErrorEnvelope} for status in (422,500,503)})
    def health():return HealthResponse(status='ok')
    @app.get('/v1/organizations/{org_id}/employment/me',response_model=Read,
        dependencies=[Security(HTTPBearer(scheme_name='PeopleBearer',auto_error=False)),Security(APIKeyHeader(name='X-Service-Key',scheme_name='PeopleConsumerKey',auto_error=False))],
        responses={status:{'model':Error} for status in (401,403,409,422,500,503)},
        openapi_extra={'parameters':[{'name':'org_id','in':'path','required':True,'schema':{'type':'string','format':'uuid'}},{'name':'as_of_date','in':'query','required':False,'schema':{'type':'string','format':'date','pattern':r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$'},'description':'Finite Gregorian date,0001-01-01 through9999-12-31. Absent means discovery; unknown or repeated query parameters are refused.'}]})
    async def me(org_id:str,request:Request):
        # Service admission precedes all input/identity disclosure.
        actual=request.headers.get('x-service-key','')
        if not key or not hmac.compare_digest(actual.encode('utf-8'),key.encode('utf-8')) or len(request.headers.getlist('x-service-key'))!=1:return error(403,'access_denied')
        try:org=identifier(org_id)
        except ValueError:return error(422,'validation_failed')
        if orgs is not None and org not in orgs:return error(403,'access_denied')
        if len(request.headers.getlist('authorization'))>1:return error(401,'authentication_required')
        authorization=request.headers.get('authorization','')
        if not authorization.startswith('Bearer ') or not authorization[7:].strip():return error(401,'authentication_required')
        try:
            pairs=list(request.query_params.multi_items())
            if len(pairs)>1 or any(k!='as_of_date' for k,v in pairs):raise ValueError()
            as_of=iso_date(pairs[0][1]) if pairs else None
        except ValueError:return error(422,'validation_failed')
        deadline=time.monotonic()+3;timeout_error='authorization_unavailable'
        try:
            async with asyncio.timeout(3):
                if access is None:raise Failure(503,'authorization_unavailable')
                context=await access.context(authorization,org,deadline)
                if context.org_id!=org:raise Failure(503,'authorization_unavailable')
                if context.person_id is None:raise Failure(409,'identity.person_link_required')
                timeout_error='dependency_unavailable'
                try:
                    if repository is None:raise OSError()
                    row=await repository.read(org,context.person_id,deadline)
                except Exception:raise Failure(503,'dependency_unavailable') from None
                try:return interpret(row,org,context.person_id,as_of)
                except Exception:raise Failure(500,'internal_error') from None
        except Failure as e:return error(e.status,e.error_id)
        except TimeoutError:return error(503,timeout_error)
        except Exception:return error(500,'internal_error')
    original_openapi=app.openapi
    def openapi():
        schema=original_openapi()
        schema['paths']['/v1/organizations/{org_id}/employment/me']['get']['security']=[{'PeopleBearer':[],'PeopleConsumerKey':[]}]
        return schema
    app.openapi=openapi
    return app
app=create_app()
