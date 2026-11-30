"""Owner tests: native Access/provider journey is a separate evidence gate."""
import asyncio,base64
from uuid import uuid4
import httpx,pytest
from main import create_app
from access_client import AccessClient
ORG=str(uuid4());KEY='ENTRY_KEY_SENTINEL'
def page():return {'organizations':[{'org_id':ORG,'name':'For-profit Organization','membership_id':'1'}],'next_cursor':None}
def call(query='',response=None,status=200,headers=None):
    outgoing=[]
    def handler(request):
        outgoing.append(request)
        return httpx.Response(status,json=page() if response is None else response)
    access=AccessClient('http://127.0.0.1:8190',KEY,transport=httpx.MockTransport(handler))
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(access=access,environment={})),base_url='http://test') as client:
            return await client.get('/v1/me/organizations'+query,headers=headers if headers is not None else {'Authorization':'Bearer exact-token'})
    return asyncio.run(run()),outgoing

def test_entry_forwards_current_exact_bearer_and_fixed_app():
    response,outgoing=call();assert response.status_code==200 and response.json()==page()
    assert response.headers['cache-control']=='private, no-store'
    request=outgoing[0];assert request.url.path=='/v2/organizations'
    assert dict(request.url.params)=={'application':'reference','page_size':'100'}
    assert request.headers['authorization']=='Bearer exact-token' and request.headers['x-service-key']==KEY

def test_entry_empty_success_and_cursor():
    response,_=call(response={'organizations':[],'next_cursor':None});assert response.json()=={'organizations':[],'next_cursor':None}
    after=base64.urlsafe_b64encode('00000000-0000-0000-0000-000000000001'.encode()).decode()
    response,outgoing=call('?cursor='+after);assert response.status_code==200 and outgoing[0].url.params['cursor']==after

@pytest.mark.parametrize('query',['?application=leave','?page_size=1','?cursor=x','?cursor=x&cursor=x','?unknown=x'])
def test_entry_rejects_unknown_duplicate_or_noncanonical_query(query):
    response,outgoing=call(query);assert response.status_code==422 and not outgoing

@pytest.mark.parametrize('headers',[{},[('Authorization','Bearer a'),('Authorization','Bearer b')],{'Authorization':'Bearer  a'},{'Authorization':'Bearer a b'}])
def test_entry_rejects_missing_duplicate_or_malformed_bearer(headers):
    response,outgoing=call(headers=headers);assert response.status_code==401 and not outgoing

@pytest.mark.parametrize('status,name',[(401,'authentication_required'),(403,'access_denied'),(403,'service_access_denied'),(409,'identity.person_link_required'),(409,'identity.actor_setup_required'),(403,'identity.verification_required'),(503,'authorization_unavailable')])
def test_entry_preserves_typed_access_failure(status,name):
    response,_=call(response={'error_id':name,'error':'safe','details':{}},status=status);assert response.status_code==status and response.json()['error_id']==name

@pytest.mark.parametrize('mutate',[lambda p:p.update(secret='NO'),lambda p:p['organizations'][0].update(extra='NO'),lambda p:p['organizations'][0].update(org_id=ORG.upper()),lambda p:p['organizations'][0].update(membership_id='01'),lambda p:p.update(next_cursor='x'),lambda p:p['organizations'].append(p['organizations'][0])])
def test_entry_rejects_malformed_dependency_without_disclosure(mutate):
    value=page();mutate(value);response,_=call(response=value);assert response.status_code==503 and response.json()['details']=={} and 'NO' not in response.text

def test_entry_total_deadline_bounds_a_slow_stream_and_keeps_httpx_timeouts():
    import json,time
    observations=[]
    class SlowBody(httpx.AsyncByteStream):
        async def __aiter__(self):
            for _ in range(20):
                await asyncio.sleep(.2)
                yield b' '
            yield json.dumps(page()).encode()
        async def aclose(self):observations.append('closed')
    def transport(request):
        assert request.extensions['timeout']=={'connect':3,'read':3,'write':3,'pool':3}
        return httpx.Response(200,stream=SlowBody())
    access=AccessClient('http://127.0.0.1:8190',KEY,transport=httpx.MockTransport(transport))
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(access=access,environment={})),base_url='http://test') as client:
            started=time.monotonic()
            response=await client.get('/v1/me/organizations',headers={'Authorization':'Bearer exact-token'})
            return response,time.monotonic()-started
    response,elapsed=asyncio.run(run())
    assert response.status_code==503 and response.json()=={'error_id':'authorization_unavailable','error':'Request could not be completed','details':{}}
    assert response.headers['cache-control']=='private, no-store'
    assert 2.7<=elapsed<3.8 and observations==['closed']
