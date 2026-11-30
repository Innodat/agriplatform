"""Bounded HTTP-only consumer of Access's current discovery observation."""
import asyncio
import base64
import json
import logging
import re
from datetime import datetime, timedelta
import httpx
from fastapi import Request
from fastapi.responses import JSONResponse
from discovery_config import settings
from schemas.app_schemas import MeContext, DirectoryErrorPayload

LOGGER=logging.getLogger('directory.discovery')
DEPENDENCY_SECONDS=3.0
REQUEST_SECONDS=5.0
MAX_BYTES=65536
MAX_APPLICATIONS=128
APP_PATTERN=re.compile(r'^[a-z][a-z0-9_]{1,63}$')

class DiscoveryFailure(Exception):
    def __init__(self,status=503,error_id='authorization_unavailable'):
        self.status=status
        self.error_id=error_id
        super().__init__(error_id)

def error_response(status,error_id):
    return JSONResponse(DirectoryErrorPayload(error_id=error_id).model_dump(), status_code=status, headers={'Cache-Control':'private, no-store'})

def bearer(request:Request):
    values=request.headers.getlist('authorization')
    if not values:return None
    if len(values)!=1 or not re.fullmatch(r'Bearer [A-Za-z0-9._~+/-]+=*',values[0]):
        raise DiscoveryFailure(401,'authentication_required')
    return values[0]

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('duplicate field')
        result[key]=value
    return result

def validate_observation(value):
    if not isinstance(value,dict) or set(value)!={'applications','checked_at'}:raise ValueError('envelope')
    stamp=value['checked_at']
    if not isinstance(stamp,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)',stamp):raise ValueError('observation')
    observed=datetime.fromisoformat(stamp.replace('Z','+00:00'))
    if observed.tzinfo is None or observed.utcoffset()!=timedelta(0):raise ValueError('UTC observation')
    rows=value['applications']
    if type(rows) is not list or len(rows)>MAX_APPLICATIONS:raise ValueError('catalogue bound')
    previous=''
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'app_id','eligible_scope_kinds'}:raise ValueError('row')
        app=row['app_id'];scopes=row['eligible_scope_kinds']
        if not isinstance(app,str) or not APP_PATTERN.fullmatch(app) or app<=previous:raise ValueError('app ordering')
        if scopes not in (['account'],['organization'],['account','organization']):raise ValueError('scope ordering')
        previous=app
    return rows

async def current_applications(authorization):
    if not settings.directory_service_key:raise DiscoveryFailure()
    try:
        async with asyncio.timeout(DEPENDENCY_SECONDS):
            async with httpx.AsyncClient(timeout=DEPENDENCY_SECONDS, follow_redirects=False, trust_env=False) as client:
                async with client.stream('GET',settings.access_url+'/v2/applications',headers={
                    'Authorization':authorization,'X-Service-Key':settings.directory_service_key,'Accept':'application/json'}) as response:
                    if response.status_code in (401,403):
                        # Only the matching stable identifier can describe an end-user denial.
                        raw=bytearray()
                        async for chunk in response.aiter_bytes():
                            raw.extend(chunk)
                            if len(raw)>MAX_BYTES:raise DiscoveryFailure()
                        body=json.loads(raw,object_pairs_hook=unique_object)
                        identifier=body.get('error_id') if isinstance(body,dict) else None
                        if response.status_code==401 and identifier=='authentication_required':raise DiscoveryFailure(401,identifier)
                        if response.status_code==403 and identifier=='access_denied':raise DiscoveryFailure(403,identifier)
                        raise DiscoveryFailure()
                    if response.status_code!=200:raise DiscoveryFailure()
                    raw=bytearray()
                    async for chunk in response.aiter_bytes():
                        raw.extend(chunk)
                        if len(raw)>MAX_BYTES:raise DiscoveryFailure()
                    return validate_observation(json.loads(raw,object_pairs_hook=unique_object))
    except DiscoveryFailure:raise
    except (httpx.HTTPError,TimeoutError,ValueError,TypeError,UnicodeError,OverflowError):
        LOGGER.warning('discovery_unavailable',extra={'origin':'access','error_id':'authorization_unavailable'})
        raise DiscoveryFailure() from None

def legacy_context(authorization):
    """Informational claims only, after Access verified the exact token. Never admission."""
    if authorization is None:return MeContext()
    try:
        encoded=authorization[7:].split('.')[1]
        claims=json.loads(base64.urlsafe_b64decode(encoded+'='*(-len(encoded)%4)))
        org=claims.get('org_id');member=claims.get('member_id');roles=claims.get('user_roles')
        if org is not None and not isinstance(org,str):org=None
        if member is not None and (type(member) is not int):member=None
        if not isinstance(roles,list) or any(not isinstance(role,str) for role in roles):roles=[]
        return MeContext(org_id=org,member_id=member,roles=roles)
    except (ValueError,TypeError,IndexError,AttributeError,UnicodeError):return MeContext()
