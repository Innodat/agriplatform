"""Current bearer/session acceptance. Native permissions/lifecycle are qualified separately."""
import asyncio
import base64
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import time
from uuid import UUID

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from current_session_contract import Credential, SessionFailure
from current_session_http import ACTIVE, PREVIOUS, CurrentSessionPolicy, create_app
from current_session_native import ProviderVerifier, extract_credential

ACCOUNT = '11111111-1111-4111-8111-111111111111'
SESSION = '22222222-2222-4222-8222-222222222222'
KEY = 'synthetic-current-session-service-key-0001'
PATH = '/v2/identity/current-session'
ISSUER = 'https://fixture.supabase.test/auth/v1'


def token(**changes):
    claims = {'sub': ACCOUNT, 'session_id': SESSION, 'iss': ISSUER, 'aud': 'authenticated',
              'exp': int(time.time()) + 600, 'iat': int(time.time()) - 1}
    claims.update(changes)
    encode = lambda value: base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b'=').decode()
    return encode({'alg': 'HS256', 'typ': 'JWT'}) + '.' + encode(claims) + '.c2lnbmF0dXJl'


class Collaborators:
    def __init__(self):
        self.calls = []
        self.live = True
    async def verify(self, bearer, deadline):
        self.calls.append(('provider', bearer, deadline))
        return extract_credential(bearer, ACCOUNT, ISSUER, 'authenticated')
    async def read(self, account, session, deadline):
        self.calls.append(('sql', account, session, deadline))
        return self.live


def post(configuration=None, collaborators=None, *, headers=None, content=b'', path=PATH):
    owner = collaborators or Collaborators()
    async def execute():
        app = create_app({ACTIVE: KEY} if configuration is None else configuration, owner.verify, owner.read)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://owner') as client:
            return await client.post(path, headers=headers if headers is not None else
                                     {'X-Service-Key': KEY, 'Authorization': 'Bearer ' + token()}, content=content)
    return asyncio.run(execute())


def error(response, status, error_id):
    assert response.status_code == status, response.text
    assert response.headers['cache-control'] == 'private, no-store'
    assert response.json() == {'error_id': error_id, 'error': 'Request could not be completed', 'details': {}}


def test_exact_verified_pair_current_and_no_cache_after_revocation():
    owner = Collaborators()
    started = datetime.now(timezone.utc)
    response = post(collaborators=owner)
    finished = datetime.now(timezone.utc)
    assert response.status_code == 200, response.text
    assert set(response.json()) == {'account_id', 'session_id', 'credential_expires_at', 'observed_at'}
    assert response.json()['account_id'] == ACCOUNT and response.json()['session_id'] == SESSION
    payload = owner.calls[0][1].split('.')[1]
    verified_expiry = json.loads(base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4)))['exp']
    assert response.json()['credential_expires_at'] == datetime.fromtimestamp(verified_expiry, timezone.utc).isoformat().replace('+00:00', 'Z')
    observed = datetime.fromisoformat(response.json()['observed_at'].replace('Z', '+00:00'))
    assert observed.tzinfo == timezone.utc and started <= observed <= finished
    assert owner.calls[1][1:3] == (UUID(ACCOUNT), UUID(SESSION))
    assert owner.calls[0][-1] == owner.calls[1][-1]
    owner.live = False
    error(post(collaborators=owner), 401, 'authentication_required')
    assert len(owner.calls) == 4


@pytest.mark.parametrize('headers', [{}, {'X-Service-Key': 'wrong'},
    [('X-Service-Key', KEY), ('X-Service-Key', KEY), ('Authorization', 'Bearer ' + token())],
    [('X-Service-Key', KEY), ('Authorization', 'Bearer ' + token()), ('Authorization', 'Bearer ' + token())]])
def test_service_ambiguity_denied_before_io(headers):
    owner = Collaborators()
    error(post(collaborators=owner, headers=headers), 403, 'service_access_denied')
    assert not owner.calls


def test_disabled_policy_and_rotation():
    error(post(configuration={}), 403, 'service_access_denied')
    previous = 'synthetic-current-session-previous-key-0001'
    assert post(configuration={ACTIVE: KEY, PREVIOUS: previous},
                headers={'X-Service-Key': previous, 'Authorization': 'Bearer ' + token()}).status_code == 200
    for configuration in ({PREVIOUS: previous}, {ACTIVE: ''}, {ACTIVE: KEY, PREVIOUS: KEY},
                          {ACTIVE: KEY, 'PTS_SERVICE_KEY': KEY}):
        with pytest.raises(RuntimeError, match='^current_session_configuration_invalid$'):
            CurrentSessionPolicy(configuration)


@pytest.mark.parametrize('content,path', [(b'{}', PATH), (b' ', PATH), (b'', PATH + '?account_id=' + ACCOUNT)])
def test_no_body_or_query_selectors(content, path):
    owner = Collaborators()
    error(post(collaborators=owner, content=content, path=path), 422, 'validation_failed')
    assert not owner.calls


@pytest.mark.parametrize('authorization', ['', 'bearer x', 'Bearer ', 'Bearer x y', 'Bearer x,y'])
def test_invalid_authorization(authorization):
    owner = Collaborators()
    error(post(collaborators=owner, headers={'X-Service-Key': KEY, 'Authorization': authorization}),
          401, 'authentication_required')
    assert not owner.calls


@pytest.mark.parametrize('changes', [{'exp': 1}, {'exp': True}, {'iat': int(time.time()) + 200},
    {'nbf': int(time.time()) + 200}, {'iss': 'https://foreign'}, {'aud': ['authenticated']},
    {'session_id': None}, {'session_id': str(UUID(int=0))}, {'session_id': SESSION.upper()},
    {'sub': '33333333-3333-4333-8333-333333333333'}])
def test_provider_verified_claims_still_must_bind_exact_account_session(changes):
    # SESSION only has digits: use noncanonical braces for its uppercase case.
    if changes == {'session_id': SESSION.upper()}: changes = {'session_id': '{' + SESSION + '}'}
    with pytest.raises(SessionFailure) as failure:
        extract_credential(token(**changes), ACCOUNT, ISSUER, 'authenticated')
    assert failure.value.status == 401


def test_dependency_failures_are_private(caplog):
    owner = Collaborators()
    async def broken(*args):
        raise RuntimeError('private-credential-and-database-password')
    owner.verify = broken
    response = post(collaborators=owner)
    error(response, 503, 'identity.current_session_unavailable')
    assert 'private-credential' not in response.text + caplog.text


def provider_user(**changes):
    result = {'id': ACCOUNT, 'email': 'synthetic@example.invalid',
              'email_confirmed_at': '2026-01-01T00:00:00Z'}
    result.update(changes)
    return result


def provider_result(status=200, body=None):
    observed = []
    async def handler(request):
        observed.append(request)
        class Stream(httpx.AsyncByteStream):
            async def __aiter__(self):
                yield json.dumps(provider_user() if body is None else body).encode()
        return httpx.Response(status, stream=Stream())
    verifier = ProviderVerifier(ISSUER, 'public-fixture-key', ISSUER, 'authenticated',
                                transport=httpx.MockTransport(handler))
    async def execute():
        return await verifier(token(), time.monotonic() + 2)
    return execute, observed


def test_provider_exact_bearer_and_bounded_closed_response():
    execute, requests = provider_result()
    credential = asyncio.run(execute())
    assert isinstance(credential, Credential)
    assert requests[0].url == ISSUER + '/user'
    assert requests[0].headers['authorization'].startswith('Bearer ')
    assert credential.account_id == UUID(ACCOUNT)


@pytest.mark.parametrize('status,body,expected', [(401, {}, 401), (403, {}, 401), (500, {}, 503),
    (302, {}, 503), (200, {'id': ACCOUNT}, 403), (200, provider_user(is_anonymous=True), 403),
    (200, provider_user(deleted_at='2026-01-01T00:00:00Z'), 403),
    (200, provider_user(banned_until='2099-01-01T00:00:00Z'), 403),
    (200, {'id': ACCOUNT, 'private': 'x' * 70000}, 503)])
def test_provider_denial_outage_and_eligibility(status, body, expected):
    execute, _ = provider_result(status, body)
    with pytest.raises(SessionFailure) as failure: asyncio.run(execute())
    assert failure.value.status == expected


def test_one_deadline_cancels_and_joins_owned_io(monkeypatch):
    import current_session_http
    monkeypatch.setattr(current_session_http, 'OPERATION_SECONDS', .15)
    monkeypatch.setattr(current_session_http, 'UNWIND_RESERVE_SECONDS', .03)
    owner = Collaborators()
    finished = []
    async def slow(*args):
        try: await asyncio.sleep(1)
        finally:
            await asyncio.sleep(.005)
            finished.append(True)
    owner.read = slow
    start = time.monotonic()
    error(post(collaborators=owner), 503, 'identity.current_session_unavailable')
    assert finished == [True] and time.monotonic() - start < .2


def test_expiry_during_native_check_denies_before_publishing(monkeypatch):
    import current_session_http
    owner = Collaborators()
    expiry = int(time.time()) + 10
    async def verify(*args): return Credential(UUID(ACCOUNT), UUID(SESSION), expiry)
    async def read(*args):
        monkeypatch.setattr(current_session_http.time, 'time', lambda: expiry)
        return True
    owner.verify, owner.read = verify, read
    error(post(collaborators=owner), 401, 'authentication_required')


@pytest.mark.parametrize('rows', [[], [(None,)], [(1,)], [(True,), (False,)], [(True, False)]])
def test_native_projection_shape_and_cleanup(rows):
    from types import SimpleNamespace
    from psycopg import AsyncConnection
    from current_session_native import NativeCurrentSessionReader, NativeReadFailure
    class Connection(AsyncConnection):
        def __init__(self):
            self.finished = False
            self.pgconn = SimpleNamespace(finish=self.finish, status=1)
            self._pool = None
        def finish(self): self.finished = True
        async def execute(self, *args): return self
        async def fetchmany(self, bound): return rows[:bound]
    async def scenario():
        connection = Connection()
        async def acquire(): return connection
        with pytest.raises(NativeReadFailure):
            await NativeCurrentSessionReader(acquire)(UUID(ACCOUNT), UUID(SESSION), time.monotonic() + 1)
        assert connection.finished
    asyncio.run(scenario())


def test_runtime_disabled_partial_and_dedicated_role_configuration():
    from current_session_runtime import create_router, DATABASE, AUTH_URL, ISSUER as ISS, AUDIENCE, POLICY
    assert create_router({}).routes
    for configuration in ({ACTIVE: KEY}, {DATABASE: 'private'}, {POLICY: 'unsupported'},
                          {ACTIVE: KEY, DATABASE: 'postgresql://wrong:private@localhost:5432/db',
                           AUTH_URL: ISSUER, ISS: ISSUER, AUDIENCE: 'authenticated',
                           POLICY: 'supabase-auth-2.197.0-default', 'SUPABASE_ANON_KEY': 'public'}):
        with pytest.raises(RuntimeError, match='^current_session_configuration_invalid$'):
            create_router(configuration)


def test_security_and_response_schema_are_closed():
    owner = Collaborators()
    schema = create_app({ACTIVE: KEY}, owner.verify, owner.read).openapi()
    operation = schema['paths'][PATH]['post']
    assert operation['security'] == [{'PtsCurrentSessionKey': [], 'CurrentSessionBearer': []}]
    assert set(operation['responses']) == {'200', '401', '403', '422', '503'}
    assert 'requestBody' not in operation
    assert all(value.get('additionalProperties') is False for value in schema['components']['schemas'].values())


@pytest.mark.parametrize('body,expected', [({'error_code':'bad_jwt'},401),({'error_code':'validation_failed'},401),({'error_code':'foreign_failure','msg':'private'},503)])
def test_provider_400_uses_typed_authentication_code_only(body, expected):
    execute,_=provider_result(400,body)
    with pytest.raises(SessionFailure) as failure:asyncio.run(execute())
    assert failure.value.status==expected


@pytest.mark.parametrize('raw', [b'{', b'{"id":"x","id":"y"}', b'[]', b'{"id":NaN}'])
def test_malformed_provider_body_fails_closed_without_claim_fallback(raw):
    class Stream(httpx.AsyncByteStream):
        async def __aiter__(self): yield raw
    async def handler(request): return httpx.Response(200, stream=Stream())
    verifier=ProviderVerifier(ISSUER,'public',ISSUER,'authenticated',transport=httpx.MockTransport(handler))
    async def execute():
        with pytest.raises(SessionFailure) as failure:await verifier(token(),time.monotonic()+1)
        assert failure.value.status==503
    asyncio.run(execute())


@pytest.mark.parametrize('phase', ['body','cleanup'])
def test_stalled_provider_read_or_cleanup_shares_original_deadline(phase,monkeypatch,caplog):
    import current_session_http
    monkeypatch.setattr(current_session_http,'OPERATION_SECONDS',.2)
    monkeypatch.setattr(current_session_http,'UNWIND_RESERVE_SECONDS',.05)
    finished=[]; tasks=[]
    class Stream(httpx.AsyncByteStream):
        async def __aiter__(self):
            tasks.append(asyncio.current_task())
            if phase=='body':await asyncio.sleep(10)
            yield json.dumps(provider_user()).encode()
        async def aclose(self):
            try:
                if phase=='cleanup':await asyncio.sleep(10)
            finally:finished.append(True)
    async def handler(request):return httpx.Response(200,stream=Stream())
    owner=Collaborators()
    owner.verify=ProviderVerifier(ISSUER,'public',ISSUER,'authenticated',transport=httpx.MockTransport(handler))
    start=time.monotonic()
    error(post(collaborators=owner),503,'identity.current_session_unavailable')
    assert finished and all(task.done() for task in tasks)
    assert time.monotonic()-start<.3
    assert not owner.calls and 'synthetic@example.invalid' not in caplog.text


def test_leave_current_session_rotation_never_grants_pts_cleanup():
    from current_session_http import LEAVE_ACTIVE, LEAVE_PREVIOUS
    leave='synthetic-leave-current-session-active-key'
    previous='synthetic-leave-current-session-previous-key'
    configuration={ACTIVE:KEY,LEAVE_ACTIVE:leave,LEAVE_PREVIOUS:previous}
    for key in (leave,previous):
        headers={'X-Service-Key':key,'Authorization':'Bearer '+token()}
        assert post(configuration,headers=headers).status_code==200
        for path in ('/v2/identity/file-cleanup/prepare','/v2/identity/file-cleanup/check'):
            error(post(configuration,headers=headers,path=path),403,'service_access_denied')
    assert post(configuration).status_code==200
    for invalid in ({ACTIVE:KEY,LEAVE_ACTIVE:KEY},{LEAVE_PREVIOUS:previous},
                    {LEAVE_ACTIVE:leave,LEAVE_PREVIOUS:leave},{LEAVE_ACTIVE:leave,'LEAVE_SERVICE_KEY':leave}):
        with pytest.raises(RuntimeError,match='current_session_configuration_invalid'):CurrentSessionPolicy(invalid)


def test_runtime_accepts_explicit_localhost_provider_and_issuer(monkeypatch):
    import current_session_native,file_cleanup_native
    from current_session_runtime import create_router,DATABASE,AUTH_URL,ISSUER as ISS,AUDIENCE,POLICY
    from current_session_http import LEAVE_ACTIVE
    monkeypatch.setattr(current_session_native,'PrivateConnection',lambda url:object())
    monkeypatch.setattr(current_session_native,'NativeCurrentSessionReader',lambda connection:object())
    monkeypatch.setattr(current_session_native,'ProviderVerifier',lambda *args:object())
    monkeypatch.setattr(file_cleanup_native,'NativeFileCleanup',lambda connection:object())
    configuration={LEAVE_ACTIVE:'synthetic-leave-current-session-service-key',DATABASE:'postgresql://identity_current_session_runtime@localhost/synthetic',AUTH_URL:'http://localhost:55481/auth/v1',ISS:'http://localhost:55481/auth/v1',AUDIENCE:'authenticated',POLICY:'supabase-auth-2.197.0-default','SUPABASE_ANON_KEY':'public'}
    assert create_router(configuration).routes
    for url in ('http://outside.example/auth/v1','http://user:secret@localhost/auth/v1','http://localhost/auth/v1?secret=value'):
        with pytest.raises(RuntimeError,match='current_session_configuration_invalid'):create_router(configuration|{AUTH_URL:url})
