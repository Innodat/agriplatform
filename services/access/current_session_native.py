"""Private, unpooled Psycopg dependency for the isolated current-session candidate.

The caller supplies the original absolute monotonic deadline. No environment,
global connection, pool, retry, account join, mapping mutation or label cache exists.
"""
import asyncio
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from dataclasses import dataclass
import logging
import os
import time
from uuid import UUID

from psycopg import AsyncConnection
from psycopg.conninfo import conninfo_to_dict


class NativeReadFailure(RuntimeError):
    def __init__(self):
        super().__init__('identity_current_session_read_failed')


class NativeConfigurationFailure(RuntimeError):
    def __init__(self):
        super().__init__('identity_current_session_configuration_invalid')


_PRIVATE_DRIVER_OPERATION=ContextVar('current_session_private_driver_operation',default=False)


class _PrivateDriverDiagnostics(logging.Filter):
    def filter(self,record):
        return not _PRIVATE_DRIVER_OPERATION.get()


# Installed Psycopg emits connect/resolution/cancel diagnostics on this logger.
# A task-local filter removes this operation's raw records before any handler;
# it leaves unrelated concurrent tasks and the logger's level/handlers unchanged.
logging.getLogger('psycopg').addFilter(_PrivateDriverDiagnostics())


def _reject_ambient_routes():
    if any(os.environ.get(name) for name in ('PGHOSTADDR','PGSERVICE','PGSERVICEFILE')):
        raise NativeConfigurationFailure()


class PrivateConnection:
    """Explicit server-held conninfo; never infer configuration from the process."""
    __slots__=('_conninfo',)

    def __init__(self, conninfo: str):
        _reject_ambient_routes()
        try:
            parameters=conninfo_to_dict(conninfo)
            if (any(not parameters.get(name) or not parameters[name].strip()
                    for name in ('host','port','dbname','user','password'))
                or parameters['user']!='identity_current_session_runtime'
                or not parameters['port'].isascii() or not parameters['port'].isdigit()
                or not 1<=int(parameters['port'])<=65535
                or ',' in parameters['host']
                or parameters['dbname'].startswith(('postgresql://','postgres://'))
                or '=' in parameters['dbname']
                or any(name in parameters for name in ('service','servicefile'))):
                raise ValueError()
        except Exception:
            raise NativeConfigurationFailure() from None
        self._conninfo=conninfo

    def __repr__(self):
        return '<CurrentSessionConnection private>'

    async def __call__(self):
        _reject_ambient_routes()
        token=_PRIVATE_DRIVER_OPERATION.set(True)
        try:
            return await AsyncConnection.connect(self._conninfo, autocommit=True,
                                                 prepare_threshold=None)
        finally:
            _PRIVATE_DRIVER_OPERATION.reset(token)


@dataclass(frozen=True, repr=False)
class _Outcome:
    rows: object=None
    failed: bool=False


class NativeCurrentSessionReader:
    """Own acquisition and every query until the dedicated connection is closed.

    Injected acquisition must return a fresh unpooled Psycopg AsyncConnection and
    cooperate with cancellation, as PrivateConnection does. On interruption finish
    the libpq transport before cancelling the operation: Psycopg's normal query
    cancellation otherwise starts independent five-second cancel/drain budgets and
    can log raw cancellation diagnostics. Closing this read-only transport rolls
    back on the server and releases its locks; it cannot publish a late result.
    """
    __slots__=('_acquire',)

    def __init__(self, acquire: Callable[[], Awaitable[AsyncConnection]]):
        self._acquire=acquire

    def __repr__(self):
        return '<NativeCurrentSessionReader private>'

    async def __call__(self, account: UUID, session: UUID, deadline: float):
        if (not isinstance(account,UUID) or not account.int or not isinstance(session,UUID)
            or not session.int or time.monotonic()>=deadline):
            raise NativeReadFailure()
        connection=None
        cleanup_failed=False

        def finish():
            nonlocal cleanup_failed
            if connection is not None:
                # PGconn.finish is local, synchronous and idempotent. There is no
                # pool return or network rollback wait outside the original timer.
                try:
                    connection.pgconn.finish()
                except Exception:
                    cleanup_failed=True

        async def operation():
            nonlocal connection
            token=_PRIVATE_DRIVER_OPERATION.set(True)
            try:
                connection=await self._acquire()
                if not isinstance(connection,AsyncConnection) or getattr(connection,'_pool',None) is not None:
                    raise NativeReadFailure()
                await connection.execute('BEGIN READ ONLY')
                remaining=int((deadline-time.monotonic()-.02)*1000)
                if remaining<1:
                    raise NativeReadFailure()
                await connection.execute("SELECT set_config('statement_timeout',%s,true),set_config('lock_timeout',%s,true)",
                                         (str(remaining)+'ms',str(remaining)+'ms'))
                cursor=await connection.execute('SELECT identity.current_session(%s::uuid,%s::uuid)',
                                                (account,session))
                rows=await cursor.fetchmany(2)
                if len(rows)!=1 or type(rows[0]) is not tuple or len(rows[0])!=1 or type(rows[0][0]) is not bool:
                    raise NativeReadFailure()
                result=rows[0][0]
                await connection.execute('ROLLBACK')
                if time.monotonic()>=deadline:
                    raise NativeReadFailure()
                return _Outcome(rows=result)
            except Exception:
                # A shielded task must never finish with private driver diagnostics
                # as its exception (Python3.15 may log these on cancellation).
                return _Outcome(failed=True)
            finally:
                try:
                    finish()
                finally:
                    _PRIVATE_DRIVER_OPERATION.reset(token)

        task=asyncio.create_task(operation())
        try:
            async with asyncio.timeout_at(deadline-.01):
                outcome=await asyncio.shield(task)
        except BaseException:
            finish()
            task.cancel()
            while not task.done():
                try:
                    await asyncio.shield(task)
                except asyncio.CancelledError:
                    # Retain ownership across repeated caller cancellations.
                    finish();task.cancel()
            if not task.cancelled():
                task.result()
            raise
        if outcome.failed or cleanup_failed:
            raise NativeReadFailure()
        return outcome.rows

# Provider verifies the unchanged bearer before any claim becomes trusted evidence.
import base64
from datetime import datetime, timezone
import json
import re

import httpx

# Trust configuration is captured at process start; requests/credentials remain fresh.
_VERIFIED_TLS_CONTEXT = httpx.create_ssl_context(verify=True, trust_env=False)
from actor_display_contract import canonical_uuid, closed_object, reject_constant
from current_session_contract import Credential, SessionFailure

PROVIDER_RESPONSE_BYTES = 64 * 1024


def _decode_segment(segment):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', segment): raise ValueError()
    raw = base64.b64decode(segment + '=' * (-len(segment) % 4), altchars=b'-_', validate=True)
    if base64.urlsafe_b64encode(raw).rstrip(b'=').decode() != segment: raise ValueError()
    return json.loads(raw, object_pairs_hook=closed_object, parse_constant=reject_constant)


def extract_credential(bearer, verified_account, issuer, audience):
    """Only call after remote verification of this exact string; never JWT-only auth."""
    try:
        if not isinstance(bearer, str) or len(bearer) > 16384: raise ValueError()
        header, payload, signature = bearer.split('.')
        headers = _decode_segment(header)
        if type(headers) is not dict or headers.get('alg') not in ('HS256', 'ES256', 'RS256'):
            raise ValueError()
        if not re.fullmatch(r'[A-Za-z0-9_-]+', signature): raise ValueError()
        claims = _decode_segment(payload)
        account = UUID(canonical_uuid(claims['sub']))
        session = UUID(canonical_uuid(claims['session_id']))
        if canonical_uuid(verified_account) != str(account): raise ValueError()
        if claims['iss'] != issuer or claims['aud'] != audience: raise ValueError()
        now = time.time()
        if type(claims['exp']) is not int or not now < claims['exp'] <= 253402300799: raise ValueError()
        for name in ('iat', 'nbf'):
            if name in claims and (type(claims[name]) is not int or not 0 <= claims[name] <= now): raise ValueError()
        return Credential(account, session, claims['exp'])
    except Exception:
        raise SessionFailure(401) from None


class ProviderVerifier:
    """Bounded /user read, redirect-free and without environment proxy configuration."""
    __slots__ = ('_url', '_key', '_issuer', '_audience', '_transport')
    def __repr__(self): return '<CurrentSessionProvider private>'
    def __init__(self, auth_url, public_key, issuer, audience, *, transport=None):
        self._url, self._key = auth_url.rstrip('/') + '/user', public_key
        self._issuer, self._audience, self._transport = issuer, audience, transport

    async def __call__(self, bearer, deadline):
        try:
            remaining = deadline - time.monotonic()
            if remaining <= .02: raise TimeoutError()
            async with httpx.AsyncClient(timeout=remaining, follow_redirects=False, trust_env=False,
                                         transport=self._transport, verify=_VERIFIED_TLS_CONTEXT) as client:
                async with client.stream('GET', self._url, headers={
                        'Authorization': 'Bearer ' + bearer, 'apikey': self._key,
                        'Accept-Encoding': 'identity'}) as response:
                    if response.status_code in (401, 403): raise SessionFailure(401)
                    if response.status_code not in (200, 400): raise SessionFailure(503)
                    if response.headers.get('content-encoding', 'identity') != 'identity': raise ValueError()
                    raw = bytearray()
                    async for chunk in response.aiter_raw():
                        if time.monotonic() >= deadline or len(raw) + len(chunk) > PROVIDER_RESPONSE_BYTES:
                            raise ValueError()
                        raw.extend(chunk)
                    value = json.loads(raw, object_pairs_hook=closed_object, parse_constant=reject_constant)
                    if type(value) is not dict: raise ValueError()
                    if response.status_code == 400:
                        if value.get('error_code') in ('bad_jwt', 'validation_failed'): raise SessionFailure(401)
                        raise SessionFailure(503)
                    account = canonical_uuid(value['id'])
                    credential = extract_credential(bearer, account, self._issuer, self._audience)
                    now = datetime.now(timezone.utc)
                    if value.get('deleted_at') is not None or value.get('is_anonymous') is True:
                        raise SessionFailure(403)
                    banned = value.get('banned_until')
                    if banned:
                        banned_at = datetime.fromisoformat(banned.replace('Z', '+00:00'))
                        if banned_at.tzinfo is None: raise ValueError()
                        if banned_at > now: raise SessionFailure(403)
                    verified = value.get('email_confirmed_at')
                    if not verified or not isinstance(value.get('email'), str) or not value['email'].strip():
                        raise SessionFailure(403, 'identity.verification_required')
                    verified_at = datetime.fromisoformat(verified.replace('Z', '+00:00'))
                    if verified_at.tzinfo is None or verified_at > now: raise ValueError()
            if time.monotonic() >= deadline: raise TimeoutError()
            return credential
        except SessionFailure: raise
        except Exception: raise SessionFailure(503) from None
