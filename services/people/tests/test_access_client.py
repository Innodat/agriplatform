"""Bounded POST credentials and closed current-context observations."""
import asyncio,json,sys,time
from pathlib import Path
from datetime import datetime,timezone
from uuid import UUID,uuid4
import httpx,pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from access_client import AccessClient,Failure
from outbound_http import DependencyError
ORG=UUID(int=1);PERSON=UUID(int=2)
def context():return dict(account_id=str(UUID(int=3)),actor_id=str(UUID(int=4)),org_id=str(ORG),person_id=str(PERSON),membership_id='9223372036854775807',observation_id=str(uuid4()),checked_at=datetime.now(timezone.utc).isoformat())
@pytest.mark.parametrize('origin', ['http://127.0.0.1:9999', 'https://access.example.test', 'http://access:8000'])
def test_post_forwards_exact_credentials_and_org_without_identity_assertions(origin):
    calls=[]
    async def respond(request):
        calls.append(request)
        assert request.method=='POST' and request.url.path=='/v2/identity/organization-context'
        assert str(request.url) == origin + '/v2/identity/organization-context'
        assert request.headers['authorization']=='Bearer user' and request.headers['x-service-key']=='owner-key'
        assert not any(k.startswith('x-verified') for k in request.headers)
        assert json.loads(request.content)=={'org_id':str(ORG)}
        return httpx.Response(200,json=context())
    client=AccessClient(origin,'owner-key',transport=httpx.MockTransport(respond))
    for _ in range(2):assert asyncio.run(client.context('Bearer user',ORG,time.monotonic()+1)).person_id==PERSON
    assert len(calls)==2

@pytest.mark.parametrize('origin', [
    'http://access', 'http://access:8001', 'http://people:8000',
    'http://access.example.test:8000', 'http://access:8000@other.example.test',
    'http://access:8000/path', 'http://access:8000?target=other',
    'http://access:8000#target', 'http://access:8000?', 'http://access:8000/?',
    'http://access:8000#', 'http://access:8000/',
])
def test_other_plaintext_destinations_are_refused(origin):
    with pytest.raises(DependencyError, match='^dependency_config_invalid$'):
        AccessClient(origin, 'owner-key')

@pytest.mark.parametrize('field,value',[('org_id',str(PERSON)),('account_id',str(UUID(int=0))),('membership_id','9223372036854775808'),('checked_at','2026-01-01T00:00:00')])
def test_bad_foreign_observation_cannot_authorize(field,value):
    response=context();response[field]=value
    client=AccessClient('http://127.0.0.1:9999','owner-key',transport=httpx.MockTransport(lambda _:httpx.Response(200,json=response)))
    with pytest.raises(Failure) as e:asyncio.run(client.context('Bearer user',ORG,time.monotonic()+1))
    assert e.value.error_id=='authorization_unavailable'
def test_service_denial_and_redirect_are_integration_failures():
    for response in (httpx.Response(403,json={'error_id':'service_access_denied','error':'safe','details':{}}),httpx.Response(302,headers={'location':'http://other.invalid'})):
        client=AccessClient('http://127.0.0.1:9999','owner-key',transport=httpx.MockTransport(lambda _:response))
        with pytest.raises(Failure) as e:asyncio.run(client.context('Bearer user',ORG,time.monotonic()+1))
        assert e.value.status==503 and e.value.error_id=='authorization_unavailable'
def test_total_deadline_includes_remote_wait():
    async def slow(_):await asyncio.sleep(2);return httpx.Response(200,json=context())
    client=AccessClient('http://127.0.0.1:9999','owner-key',transport=httpx.MockTransport(slow));start=time.monotonic()
    with pytest.raises(Failure):asyncio.run(client.context('Bearer user',ORG,time.monotonic()+.03))
    assert time.monotonic()-start<.3
def test_verification_setup_outcome_keeps_owning_status_and_identifier():
    response=httpx.Response(403,json={'error_id':'identity.verification_required','error':'safe','details':{}})
    client=AccessClient('http://127.0.0.1:9999','owner-key',transport=httpx.MockTransport(lambda _:response))
    with pytest.raises(Failure) as e:asyncio.run(client.context('Bearer user',ORG,time.monotonic()+1))
    assert (e.value.status,e.value.error_id)==(403,'identity.verification_required')
