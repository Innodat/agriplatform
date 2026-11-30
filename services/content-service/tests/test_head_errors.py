"""Actual ASGI HEAD completion and bodyless canonical-error regressions."""
import asyncio
from uuid import uuid4
from starlette.requests import Request
import httpx
import pytest
from client import ContentClient,ContentError


@pytest.mark.parametrize('method,path,status',[('GET','/v2/unknown',404),('PUT','/v2/objects/'+str(uuid4()),405)])
def test_router_failures_are_canonical_and_keep_allow(method,path,status):
    from main import create_app
    app=create_app(db=object(),storage=object())
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            response=await client.request(method,path)
        assert response.status_code==status
        assert response.json()['error_id']=='content.request_failed'
        assert response.headers['x-content-error-id']==response.json()['error_id']
        assert response.headers['cache-control']=='private, no-store'
        if status==405:assert 'GET' in response.headers['allow']
    asyncio.run(run())


def test_actual_head_error_retains_identifier_through_server_client(monkeypatch):
    import main,owned_api
    from fastapi import HTTPException
    from service_policy import ServicePolicy
    executor=uuid4()
    class Repository:
        def __init__(self,db):pass
        def get(self,*args):raise HTTPException(409,{'code':'content_not_ready'})
    async def direct(function,*args):return function(*args)
    monkeypatch.setattr(owned_api,'Repository',Repository)
    monkeypatch.setattr(owned_api,'run_in_threadpool',direct)
    policy=ServicePolicy({'version':1,'services':[{'key':'fixture','application_id':'pts','executor_actor_id':str(executor),'operations':['read'],'scope_kinds':['application']}]})
    app=main.create_app(db=object(),storage=object(),policy=policy)
    async def run():
        client=ContentClient('http://content','fixture','pts',transport=httpx.ASGITransport(app=app))
        with pytest.raises(ContentError) as failure:
            async with client.read(uuid4(),{'application_id':'pts','kind':'application'},account_id=uuid4(),actor_id=uuid4(),operation_id=uuid4(),method='HEAD'):pass
        assert (failure.value.status,failure.value.error_id)==(409,'content.not_ready')
    asyncio.run(run())


@pytest.mark.parametrize('failure',[None,OSError,asyncio.CancelledError])
def test_head_completion_waits_for_terminal_send(monkeypatch,failure):
    import streaming
    monkeypatch.setattr(streaming,'CAPACITY',streaming.Capacity())
    events=[];messages=[]
    async def audit(name):events.append(name)
    row={'id':str(uuid4()),'sha256':'a'*64,'size':3,'media_type':'text/plain'}
    class NoProvider:
        def open_fixed_async(self,*args):raise AssertionError('HEAD opened provider bytes')
    async def run():
        response=await streaming.prepare(Request({'type':'http','method':'HEAD','headers':[]}),row,NoProvider(),audit=audit)
        assert events==['read_requested','read_started']
        assert streaming.CAPACITY.active==1
        async def send(message):
            messages.append(message)
            if message['type']=='http.response.body':
                if failure:raise failure()
                assert 'read_completed' not in events
        async def receive():await asyncio.Future()
        if failure:
            with pytest.raises(failure):await response({'type':'http','method':'HEAD','asgi':{'spec_version':'2.4'}},receive,send)
            assert events==['read_requested','read_started','read_failed']
        else:
            await response({'type':'http','method':'HEAD','asgi':{'spec_version':'2.4'}},receive,send)
            assert events==['read_requested','read_started','read_completed']
        assert streaming.CAPACITY.active==0
        assert not any(m.get('body') for m in messages)
    asyncio.run(run())


@pytest.mark.parametrize('identifier',['content.capacity_exceeded','missing',None,'content.bad value','foreign.denied'])
def test_head_client_uses_only_safe_error_identifier_header(identifier):
    async def run():
        def response(request):
            headers={} if identifier is None or identifier=='missing' else {'X-Content-Error-ID':identifier}
            return httpx.Response(429,headers=headers)
        client=ContentClient('http://content','fixture','pts',transport=httpx.MockTransport(response))
        with pytest.raises(ContentError) as failure:
            async with client.read(uuid4(),{'application_id':'pts','kind':'application'},account_id=uuid4(),actor_id=uuid4(),operation_id=uuid4(),method='HEAD'):pass
        assert failure.value.error_id==('content.capacity_exceeded' if identifier=='content.capacity_exceeded' else 'content.invalid_response')
    asyncio.run(run())


def test_generated_contract_describes_error_identifier_header():
    from main import create_app
    schema=create_app(db=object(),storage=object()).openapi()
    for path,methods in schema['paths'].items():
        if not path.startswith('/v2/'):continue
        for operation in methods.values():
            for status in ('400','403','404','405','409','416','429','503'):
                assert operation['responses'][status]['headers']['X-Content-Error-ID']['schema']['type']=='string'
