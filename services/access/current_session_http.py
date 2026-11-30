"""Dedicated optional PtS identity boundary with one provider/SQL/cleanup deadline."""
import asyncio
import hmac
import re
import time
from hashlib import sha256
from collections.abc import Mapping
from dataclasses import dataclass

from fastapi import APIRouter, FastAPI, Request, Security
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader, HTTPBearer

from current_session_contract import (Credential, CurrentSessionResponse, FileCleanupProof, SessionAuthenticationRequired,
    SessionDenied, SessionFailure, SessionInvalid, SessionUnavailable, utc)

ACTIVE = 'PTS_CURRENT_SESSION_SERVICE_KEY'
PREVIOUS = 'PTS_CURRENT_SESSION_PREVIOUS_SERVICE_KEY'
LEAVE_ACTIVE = 'LEAVE_CURRENT_SESSION_SERVICE_KEY'
LEAVE_PREVIOUS = 'LEAVE_CURRENT_SESSION_PREVIOUS_SERVICE_KEY'
OPERATION_SECONDS = 2.0
UNWIND_RESERVE_SECONDS = .1
NO_STORE = {'Cache-Control': 'private, no-store'}


class CurrentSessionPolicy:
    __slots__ = ('_keys',)
    def __repr__(self): return '<CurrentSessionPolicy private>'
    def __init__(self, configuration: Mapping[str, str]):
        self._keys = {}
        fields = (ACTIVE, PREVIOUS, LEAVE_ACTIVE, LEAVE_PREVIOUS)
        try:
            seen = set()
            for caller, active, previous in (('pts', ACTIVE, PREVIOUS), ('leave', LEAVE_ACTIVE, LEAVE_PREVIOUS)):
                if not any(name in configuration for name in (active, previous)): continue
                keys = [configuration[active]] + ([configuration[previous]] if previous in configuration else [])
                for key in keys:
                    if not isinstance(key, str) or not 32 <= len(key) <= 256 or any(not 33 <= ord(char) <= 126 for char in key) or key in seen: raise ValueError()
                    seen.add(key)
                    for name, value in configuration.items():
                        if name not in fields and name.endswith('_SERVICE_KEY') and isinstance(value, str) and hmac.compare_digest(key.encode(), value.encode()): raise ValueError()
                self._keys[caller] = tuple(key.encode() for key in keys)
        except Exception:
            raise RuntimeError('current_session_configuration_invalid') from None

    def permits(self, headers, caller=None):
        keys = headers.getlist('x-service-key')
        if not self._keys or len(keys) != 1 or len(headers.getlist('authorization')) > 1: return False
        supplied = keys[0].encode()
        if not 32 <= len(supplied) <= 256: return False
        candidates = self._keys.get(caller, ()) if caller else tuple(key for group in self._keys.values() for key in group)
        return any(hmac.compare_digest(supplied, key) for key in candidates)


def error_response(status, error_id=None):
    model = {401: SessionAuthenticationRequired, 403: SessionDenied, 422: SessionInvalid, 503: SessionUnavailable}[status]
    values = {'error_id': error_id} if error_id else {}
    return JSONResponse(model(**values).model_dump(), status_code=status, headers=NO_STORE)


@dataclass(frozen=True, repr=False)
class _Outcome:
    value: object = None
    error: Exception | None = None


async def owned(operation, deadline):
    """Consume exceptions privately and retain ownership through repeated cancellation."""
    async def execute():
        try: return _Outcome(value=await operation())
        except Exception as error: return _Outcome(error=error)
    task = asyncio.create_task(execute())
    try:
        outcome = await asyncio.shield(task)
    except asyncio.CancelledError:
        task.cancel()
        while not task.done():
            try: await asyncio.shield(task)
            except asyncio.CancelledError:
                if time.monotonic() >= deadline: task.cancel()
        if not task.cancelled(): task.result()
        raise
    if outcome.error is not None: raise outcome.error from None
    return outcome.value


def create_router(configuration, verifier, reader, cleanup=None):
    policy = CurrentSessionPolicy(configuration)
    router = APIRouter()
    @router.post('/v2/identity/current-session', response_model=CurrentSessionResponse,
        operation_id='identity_current_session',
        dependencies=[Security(APIKeyHeader(name='X-Service-Key', scheme_name='PtsCurrentSessionKey', auto_error=False)),
                      Security(HTTPBearer(scheme_name='CurrentSessionBearer', auto_error=False))],
        responses={401: {'model': SessionAuthenticationRequired}, 403: {'model': SessionDenied},
                   422: {'model': SessionInvalid}, 503: {'model': SessionUnavailable}})
    async def current_session(request: Request):
        deadline = time.monotonic() + OPERATION_SECONDS
        if not policy.permits(request.headers): return error_response(403, 'service_access_denied')
        authorization = request.headers.get('authorization', '')
        if not re.fullmatch(r'Bearer [A-Za-z0-9_.-]{1,16384}', authorization): return error_response(401)
        bearer = authorization[7:]
        async def operation():
            if request.query_params: raise SessionFailure(422, 'validation_failed')
            async for chunk in request.stream():
                if chunk: raise SessionFailure(422, 'validation_failed')
            credential = await verifier(bearer, deadline)
            if not isinstance(credential, Credential): raise ValueError()
            current = await reader(credential.account_id, credential.session_id, deadline)
            if type(current) is not bool: raise ValueError()
            if not current or time.time() >= credential.expires_at: raise SessionFailure(401)
            result = CurrentSessionResponse(account_id=str(credential.account_id), session_id=str(credential.session_id),
                credential_expires_at=utc(credential.expires_at), observed_at=utc())
            response = JSONResponse(result.model_dump(), headers=NO_STORE)
            if time.time() >= credential.expires_at: raise SessionFailure(401)
            if time.monotonic() >= deadline: raise TimeoutError()
            return response
        try:
            async with asyncio.timeout_at(deadline):
                async with asyncio.timeout_at(deadline - UNWIND_RESERVE_SECONDS):
                    return await owned(operation, deadline)
        except SessionFailure as failure: return error_response(failure.status, failure.error_id)
        except Exception: return error_response(503)
    def install_cleanup(path, preparing):
        @router.post(path, response_model=CurrentSessionResponse if preparing else FileCleanupProof,
            operation_id='identity_file_cleanup_prepare' if preparing else 'identity_file_cleanup_check',
            dependencies=[Security(APIKeyHeader(name='X-Service-Key', scheme_name='PtsCurrentSessionKey', auto_error=False)),
                          Security(HTTPBearer(scheme_name='CurrentSessionBearer', auto_error=False))],
            responses={401: {'model': SessionAuthenticationRequired}, 403: {'model': SessionDenied},
                       422: {'model': SessionInvalid}, 503: {'model': SessionUnavailable}})
        async def file_cleanup(request: Request):
            deadline = time.monotonic() + OPERATION_SECONDS
            if not policy.permits(request.headers, 'pts'): return error_response(403, 'service_access_denied')
            authorization = request.headers.get('authorization', '')
            if not re.fullmatch(r'Bearer [A-Za-z0-9_.-]{1,16384}', authorization): return error_response(401)
            bearer = authorization[7:]
            async def operation():
                if request.query_params: raise SessionFailure(422, 'validation_failed')
                async for chunk in request.stream():
                    if chunk: raise SessionFailure(422, 'validation_failed')
                if cleanup is None: raise SessionFailure(503)
                digest = sha256(bearer.encode()).hexdigest()
                if preparing:
                    credential = await verifier(bearer, deadline)
                    if not isinstance(credential, Credential): raise ValueError()
                    if not await cleanup.prepare(credential, digest, deadline): raise SessionFailure(401)
                    if time.time() >= credential.expires_at: raise SessionFailure(401)
                    result = CurrentSessionResponse(account_id=str(credential.account_id), session_id=str(credential.session_id),
                        credential_expires_at=utc(credential.expires_at), observed_at=utc())
                else:
                    proof = await cleanup.check(digest, deadline)
                    if proof is None: raise SessionFailure(401)
                    if type(proof) is not tuple or len(proof) != 3 or type(proof[2]) is not bool: raise ValueError()
                    result = FileCleanupProof(account_id=str(proof[0]), session_id=str(proof[1]),
                        provider_session='present' if proof[2] else 'absent', observed_at=utc())
                if time.monotonic() >= deadline: raise TimeoutError()
                return JSONResponse(result.model_dump(), headers=NO_STORE)
            try:
                async with asyncio.timeout_at(deadline):
                    async with asyncio.timeout_at(deadline - UNWIND_RESERVE_SECONDS):
                        return await owned(operation, deadline)
            except SessionFailure as failure: return error_response(failure.status, failure.error_id)
            except Exception: return error_response(503)
    install_cleanup('/v2/identity/file-cleanup/prepare', True)
    install_cleanup('/v2/identity/file-cleanup/check', False)
    return router


def create_app(configuration, verifier, reader, cleanup=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.include_router(create_router(configuration, verifier, reader, cleanup))
    original = app.openapi
    def openapi():
        schema = original()
        for path in ('/v2/identity/current-session', '/v2/identity/file-cleanup/prepare', '/v2/identity/file-cleanup/check'):
            schema['paths'][path]['post']['security'] = [{'PtsCurrentSessionKey': [], 'CurrentSessionBearer': []}]
        return schema
    app.openapi = openapi
    return app
