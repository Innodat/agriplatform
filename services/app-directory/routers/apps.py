"""Current admission is Access-owned; Directory supplies published presentation only."""
from fastapi import APIRouter, Request
from catalog import visible_apps
import discovery
from schemas.app_schemas import MeContext, MeAppsResponse, CurrentAppsResponse, DirectoryErrorPayload

router=APIRouter()
ERRORS={status:{"model":DirectoryErrorPayload} for status in (401,403,422,500,503)}

async def observation(request):
    authorization=discovery.bearer(request)
    if authorization is None:return None,[]
    rows=await discovery.current_applications(authorization)
    return authorization,rows

@router.get('/v2/me/apps',response_model=CurrentAppsResponse,tags=['me'],responses=ERRORS)
async def get_current_apps(request:Request):
    try:
        authorization,rows=await observation(request)
        return CurrentAppsResponse(apps=visible_apps(rows),protected_access_status='complete' if authorization else 'sign_in_required')
    except discovery.DiscoveryFailure as failure:
        if failure.status>=500:return CurrentAppsResponse(apps=[],protected_access_status='unavailable')
        return discovery.error_response(failure.status,failure.error_id)

@router.get('/me/apps',response_model=MeAppsResponse,tags=['me'],responses=ERRORS)
async def get_my_apps(request:Request):
    try:
        authorization,rows=await observation(request)
        return MeAppsResponse(apps=visible_apps(rows),context=discovery.legacy_context(authorization))
    except discovery.DiscoveryFailure as failure:return discovery.error_response(failure.status,failure.error_id)

@router.get('/me/context',response_model=MeContext,tags=['me'],responses=ERRORS)
async def get_my_context(request:Request):
    try:
        authorization,_=await observation(request)
        return discovery.legacy_context(authorization)
    except discovery.DiscoveryFailure as failure:return discovery.error_response(failure.status,failure.error_id)
