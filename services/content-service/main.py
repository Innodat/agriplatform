"""Private content control plane. Service identities narrowly delegated to PtS."""
import os
import secrets
from contextlib import contextmanager
from uuid import UUID,uuid4
from fastapi import FastAPI,Header,HTTPException,Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from contracts import error_headers
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field
from sqlalchemy import create_engine,text
from sqlalchemy.exc import SQLAlchemyError
from provider import Storage

class Upload(BaseModel):
    sha256:str=Field(pattern='^[a-f0-9]{64}$')
    size:int=Field(gt=0,le=134217728)
    media_type:str=Field(pattern='^(application/pdf|image/jpeg|image/png|text/plain|application/xml|text/html|application/json|application/octet-stream)$')

class Session(BaseModel):
    content_id:UUID
    state:str
    url:str|None=None
    expires_in:int|None=None
    media_type:str|None=None

@contextmanager
def scoped(db,org,actor):
    with db.begin() as c:
        c.execute(text("SELECT set_config('app.org_id',:org,true),set_config('app.actor_id',:actor,true),set_config('statement_timeout','5000',true)"),{'org':str(org),'actor':str(actor)})
        yield c


def create_app(db=None,storage=None,verify=None,policy=None):
    app=FastAPI(title='Private Content Service',version='1.0.0')
    db=db or create_engine(os.environ.get('CONTENT_DATABASE_URL','postgresql+psycopg://content_runtime@localhost/pts'),pool_pre_ping=True,hide_parameters=True,connect_args={'connect_timeout':5})
    def provider(): return storage or Storage()
    def service(key,kind):
        expected=os.environ.get('PTS_IMPORT_SERVICE_KEY' if kind=='import' else 'PTS_SERVICE_KEY','')
        if not key or not expected or not secrets.compare_digest(key,expected): raise HTTPException(403,{'code':'service_denied'})
    def import_scope(key,org):
        service(key,'import')
        if str(org)!=os.environ.get('PTS_IMPORT_ORG_ID'): raise HTTPException(403,{'code':'scope_denied'})
    def audit(org,actor,content_id,operation):
        with scoped(db,org,actor) as c:
            c.execute(text('INSERT INTO content.events(org_id,id,content_id,operation) VALUES(:org,:id,:content,:operation)'),{'org':org,'id':uuid4(),'content':str(content_id),'operation':operation})
    def typed_error(code,status,headers=None):
        identifier='content.'+code.removeprefix('content_')
        safe={key:value for key,value in (headers or {}).items() if key.lower() in {'allow','retry-after','content-range'}}
        return JSONResponse({'error_id':identifier,'error':'Request could not be completed','details':{}},status_code=status,headers={**safe,**error_headers(identifier)})
    @app.exception_handler(StarletteHTTPException)
    async def http_error(request,error):
        if request.url.path.startswith('/v2/'):
            code=error.detail.get('code','request_failed') if isinstance(error.detail,dict) else 'request_failed'
            return typed_error(code,error.status_code,error.headers)
        return JSONResponse({'detail':error.detail},status_code=error.status_code,headers=error.headers)
    @app.exception_handler(RequestValidationError)
    async def invalid(request,error):
        if request.url.path.startswith('/v2/'):return typed_error('request_invalid',400)
        return JSONResponse({'detail':{'code':'request_invalid'}},status_code=422)
    @app.exception_handler(SQLAlchemyError)
    async def unavailable(request,error):
        if request.url.path.startswith('/v2/'):return typed_error('unavailable',503)
        return JSONResponse({'detail':{'code':'content_unavailable'}},status_code=503)
    @app.middleware('http')
    async def private(request,call_next):
        response=await call_next(request);response.headers['Cache-Control']='private, no-store';return response
    @app.post('/v1/objects',response_model=Session)
    def upload(body:Upload,x_org_id:UUID=Header(),x_service_key:str=Header(default='')):
        import_scope(x_service_key,x_org_id)
        with scoped(db,x_org_id,'service:pts-import') as c:
            c.execute(text("INSERT INTO content.objects(org_id,id,sha256,size,media_type) VALUES(:org,:id,:sha,:size,:mime) ON CONFLICT(org_id,sha256) WHERE state<>'failed' DO NOTHING"),{'org':x_org_id,'id':str(uuid4()),'sha':body.sha256,'size':body.size,'mime':body.media_type})
            row=c.execute(text("SELECT * FROM content.objects WHERE sha256=:sha AND state<>'failed'"),{'sha':body.sha256}).mappings().one()
        if row['size']!=body.size or row['media_type']!=body.media_type:raise HTTPException(409,{'code':'content_identity_conflict'})
        if row['state']=='ready':return {'content_id':row['id'],'state':'ready'}
        if row['state']=='finalizing':raise HTTPException(409,{'code':'finalization_in_progress'})
        try:url=provider().upload(f"{x_org_id}/staging/{row['id']}",body.media_type)
        except Exception:raise HTTPException(503,{'code':'upload_unavailable'}) from None
        audit(x_org_id,'service:pts-import',row['id'],'upload_issued')
        return {'content_id':row['id'],'state':'pending','url':url,'expires_in':900,'media_type':body.media_type}
    @app.post('/v1/objects/{content_id}/finalize',response_model=Session)
    def finalize(content_id:UUID,x_org_id:UUID=Header(),x_service_key:str=Header(default='')):
        import_scope(x_service_key,x_org_id)
        # No lease takeover: a crash requires explicit recovery, avoiding concurrent sealing.
        with scoped(db,x_org_id,'service:pts-import') as c:
            row=c.execute(text('SELECT * FROM content.objects WHERE id=:id'),{'id':str(content_id)}).mappings().one_or_none()
            if not row:raise HTTPException(404,{'code':'content_missing'})
            if row['state']=='ready':return {'content_id':content_id,'state':'ready'}
            if row['state']=='failed':raise HTTPException(409,{'code':'failed_identity_retained'})
            claimed=c.execute(text("UPDATE content.objects SET state='finalizing',updated_at=clock_timestamp(),updated_by=current_setting('app.actor_id') WHERE id=:id AND state='pending' RETURNING id"),{'id':str(content_id)}).scalar()
            if not claimed:raise HTTPException(409,{'code':'finalization_in_progress'})
        try:provider().seal(f'{x_org_id}/staging/{content_id}',f'{x_org_id}/sealed/{content_id}',row['sha256'],row['size'])
        except Exception:
            raise HTTPException(503,{'code':'finalization_requires_recovery'}) from None
        with scoped(db,x_org_id,'service:pts-import') as c:
            c.execute(text("UPDATE content.objects SET state='ready',updated_at=clock_timestamp(),updated_by=current_setting('app.actor_id') WHERE id=:id AND state='finalizing'"),{'id':str(content_id)})
            c.execute(text("INSERT INTO content.events(org_id,id,content_id,operation) VALUES(:org,:id,:content,'finalized')"),{'org':x_org_id,'id':uuid4(),'content':str(content_id)})
        return {'content_id':content_id,'state':'ready'}
    @app.post('/v1/objects/{content_id}/read')
    def read(content_id:UUID,x_org_id:UUID=Header(),x_service_key:str=Header(default=''),authorization:str=Header(default='')):
        # Retained route fails closed until the owning PtS consumer is adopted.
        raise HTTPException(410,{'code':'legacy_read_disabled'})
    @app.get('/health')
    def health():return {'status':'running'}
    from owned_api import install
    install(app,db,provider,policy)
    from fastapi.openapi.utils import get_openapi
    def openapi():
        if app.openapi_schema is None:
            schema=get_openapi(title=app.title,version='2.0.0',routes=app.routes)
            for path,methods in schema['paths'].items():
                if path.startswith('/v2/'):
                    for operation in methods.values():
                        if isinstance(operation,dict):operation.get('responses',{}).pop('422',None)
            app.openapi_schema=schema
        return app.openapi_schema
    app.openapi=openapi
    return app

app=create_app()
