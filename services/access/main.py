"""Current access owner. Auth tokens establish identity only; never trust role claims."""
import os
from uuid import UUID
import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from organization_check import router as organization_router
from pydantic import BaseModel
from sqlalchemy import create_engine
from database import AsyncDatabase
from studies_access import StudiesAccess
from sqlalchemy.exc import SQLAlchemyError

class Check(BaseModel):
    org_id: UUID
    permission: str

class Decision(BaseModel):
    org_id: UUID
    actor_id: UUID


def create_app(db=None, authenticate=None, *, studies_provider=None, studies_identity_db=None, studies_setup_db=None, studies_db=None, preferences_db=None, capability_db=None, capability_provider=None, people_setup_db=None, actor_display_configuration=None, current_session_configuration=None):
    app=FastAPI(title='Shared current access',version='1.0.0')
    from actor_display_runtime import create_router as actor_display_router, SETTINGS as DISPLAY_SETTINGS
    from current_session_runtime import create_router as current_session_router, SETTINGS as SESSION_SETTINGS
    # Each injected owner controls only its own activation inputs. Other routes
    # continue to use their real host credentials; disabled owners remove only
    # their own ambient settings before both policies check the effective map.
    owner_configuration = dict(os.environ)
    for supplied, names in ((actor_display_configuration, DISPLAY_SETTINGS),
                            (current_session_configuration, SESSION_SETTINGS)):
        if supplied is not None:
            for name in names:
                owner_configuration.pop(name, None)
            owner_configuration.update({name: supplied[name] for name in names if name in supplied})
    app.include_router(actor_display_router(owner_configuration))
    app.include_router(current_session_router(owner_configuration))
    db=db or create_engine(os.environ.get('ACCESS_DATABASE_URL','postgresql+psycopg://access_runtime@localhost/pts'),pool_pre_ping=True,pool_timeout=5,hide_parameters=True,connect_args={'connect_timeout':5})

    def optional_pool(name,role):
        url=os.environ.get(name)
        if not url:return None
        from sqlalchemy.engine import make_url
        try:
            parsed=make_url(url)
            if parsed.username!=role or parsed.drivername not in ('postgresql','postgresql+psycopg'):raise ValueError('role')
        except (ValueError,TypeError,SQLAlchemyError):raise RuntimeError('studies_configuration_invalid') from None
        return AsyncDatabase(url)
    studies=StudiesAccess(studies_db if studies_db is not None else optional_pool('STUDIES_ACCESS_DATABASE_URL','access_studies_runtime'),
        studies_identity_db if studies_identity_db is not None else optional_pool('STUDIES_IDENTITY_DATABASE_URL','identity_studies_reader_runtime'),
        studies_setup_db if studies_setup_db is not None else optional_pool('STUDIES_IDENTITY_SETUP_DATABASE_URL','identity_studies_setup_runtime'),
        os.environ,studies_provider)
    if any(name in os.environ for name in ('SCRIBESWELL_SERVICE_KEY','STUDIES_ACCESS_DATABASE_URL','STUDIES_IDENTITY_DATABASE_URL','STUDIES_IDENTITY_SETUP_DATABASE_URL','STUDIES_READINESS_JSON')):
        if not studies.key:raise RuntimeError('studies_configuration_invalid')
        if any(value is None for value in (studies.db,studies.identity_db,studies.setup_db)):
            raise RuntimeError('studies_configuration_invalid')
        if studies_db is None or studies_identity_db is None or studies_setup_db is None:
            from studies_readiness import validate_artifact
            try:validate_artifact(os.environ.get('STUDIES_READINESS_JSON',''))
            except ValueError:raise RuntimeError('studies_configuration_invalid') from None

    def auth(token):
        if not token.startswith('Bearer '): raise HTTPException(401,{'code':'authentication_required'})
        try:
            r=httpx.get(os.environ['SUPABASE_URL'].rstrip('/')+'/auth/v1/user',headers={'Authorization':token,'apikey':os.environ['SUPABASE_ANON_KEY']},timeout=5)
            if r.status_code in (401,403): raise HTTPException(401,{'code':'authentication_required'})
            r.raise_for_status()
            account_id = r.json()['id']
            if not isinstance(account_id, str):
                raise ValueError('account_id')
            return UUID(account_id)
        except (httpx.HTTPError,ValueError,KeyError,TypeError): raise HTTPException(503,{'code':'authorization_unavailable'}) from None

    @app.middleware('http')
    async def no_store(request, call_next):
        response = await call_next(request)
        if request.url.path in ('/v2/organizations','/v2/organizations/entry','/v2/applications','/v2/identity/people-setup-references',LEAVE_OWN_CONTEXT_PATH):
            response.headers['Cache-Control']='private, no-store'
        if request.url.path == '/v2/enrollments/scribeswell-studies' or (request.url.path == '/v2/check' and studies.matches(request.headers.get('x-service-key',''))):
            response.headers['Cache-Control'] = 'private, no-store'
        elif request.url.path == '/v2/check' or request.url.path == '/v2/identity/organization-context':
            response.headers.setdefault('Cache-Control', 'private, no-store' if capabilities.matches(request.headers.get('x-service-key','')) or request.url.path.endswith('organization-context') else 'no-store')
        return response

    from capability_check import CapabilityAccess, LEAVE_OWN_CONTEXT_PATH
    capabilities=CapabilityAccess(capability_db if capability_db is not None else optional_pool('CAPABILITY_ACCESS_DATABASE_URL','access_runtime'),os.environ,capability_provider)
    if capabilities.policy.callers and capabilities.db is None:
        raise RuntimeError('capability_configuration_invalid')
    app.include_router(organization_router(db, authenticate or auth, os.environ, studies, capabilities))
    app.include_router(capabilities.router())
    from organization_entry import OrganizationEntry
    app.include_router(OrganizationEntry(capabilities.db,os.environ,capability_provider).router())
    from people_setup import PeopleSetup
    app.include_router(PeopleSetup(people_setup_db if people_setup_db is not None else optional_pool('PEOPLE_SETUP_DATABASE_URL','identity_people_setup_runtime'),os.environ).router())
    from discovery import Discovery
    app.include_router(Discovery(capabilities.db,os.environ,capability_provider).router())

    app.include_router(studies.router())

    from identity_preferences import router as preferences_router,configured_database
    app.include_router(preferences_router(preferences_db if preferences_db is not None else configured_database(os.environ),authenticate or auth,os.environ))

    # FastAPI gathers separate security dependencies as alternatives; this operation
    # requires their conjunction. Keep its ordinary security scheme definitions.
    original_openapi = app.openapi
    def openapi():
        schema = original_openapi()
        for path in ('/v2/check','/v2/enrollments/scribeswell-studies','/v2/identity/organization-context','/v2/organizations/entry',LEAVE_OWN_CONTEXT_PATH):
            schema['paths'][path]['post']['security'] = [{'KdgBearer': [], 'KdgServiceKey': []}]
        for path in ('/v2/identity/current-session','/v2/identity/file-cleanup/prepare','/v2/identity/file-cleanup/check'):
            schema['paths'][path]['post']['security']=[{'PtsCurrentSessionKey': [], 'CurrentSessionBearer': []}]
        from identity_preferences import SECURITY as preference_security
        for method in ('get','put'):
            schema['paths']['/v2/me/preferences/language'][method]['security']=preference_security
        for path in ('/v2/organizations','/v2/applications'):
            schema['paths'][path]['get']['security']=[{'KdgBearer': [], 'KdgServiceKey': []}]
        return schema
    app.openapi = openapi

    @app.exception_handler(SQLAlchemyError)
    async def unavailable(request,error): return JSONResponse({'detail':{'code':'access_unavailable'}},status_code=503)

    @app.post('/v1/check',response_model=Decision)
    def check(body: Check,authorization: str=Header(default=''),x_service_key: str=Header(default='')):
        # Legacy PtS organization checks cannot authorize under the new model.
        # Coordinated typed account adoption is a separate, gated delivery.
        raise HTTPException(503,{'code':'authorization_unavailable'})

    @app.get('/health')
    def health(): return {'status':'running'}
    return app

app=create_app()
