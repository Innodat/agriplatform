"""Regressions for the first independent Content delivery review."""
import asyncio
from contextlib import asynccontextmanager
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest
from fastapi import HTTPException
from starlette.requests import Request
from contracts import Owner
from service_policy import ServicePolicy

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('review_host_policy',ROOT/'platform/deployment/content_policy.py')
host_policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(host_policy)

def document():
    return {'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]}

def test_non_ascii_service_key_returns_canonical_denial():
    with pytest.raises(HTTPException) as failure:
        ServicePolicy(document()).authorize('sëcret','read',Owner(application_id='pts',kind='application'))
    assert failure.value.status_code==403
    assert failure.value.detail=={'code':'content_denied'}


def test_non_ascii_http_service_header_denies_before_metadata(monkeypatch):
    import main,owned_api
    class NeverRepository:
        def __init__(self,db):pass
        def get(self,*args):raise AssertionError('unauthorized metadata accessed')
    monkeypatch.setattr(owned_api,'Repository',NeverRepository)
    app=main.create_app(db=object(),storage=object(),policy=ServicePolicy(document()))
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers=[(b'X-Service-Key',b'\xffsecret')])
            assert response.status_code==403
            assert response.json()=={'error_id':'content.denied','error':'Request could not be completed','details':{}}
            assert 'content-range' not in response.headers
    asyncio.run(run())

@pytest.mark.parametrize('target',['runtime','host'])
@pytest.mark.parametrize('raw',[
    b'{"version":1,"version":1,"services":[]}',
    json.dumps(document()).replace('"key": "secret"','"key": "secret", "key": "other"').encode(),
    b' '*(1024*1024)+json.dumps(document()).encode(),
    b'{"version":1,"services":[],"bad":"\xff"}',
    b'{"version":1,"services":[{"key":"sensitive-sentinel"}]}',
],ids=['duplicate-root','duplicate-entry','oversized','invalid-utf8','invalid-schema'])
def test_both_policy_parsers_reject_closed_bounded_documents(tmp_path,monkeypatch,target,raw):
    path=tmp_path/'content-service-policy.json';path.write_bytes(raw);path.chmod(0o600)
    if target=='host':
        info=path.stat()
        monkeypatch.setattr(host_policy.os,'fstat',lambda fd:SimpleNamespace(st_mode=info.st_mode,st_uid=65532))
        call=lambda:host_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':host_policy.TARGET})
        expected='content_policy_validation_failed'
    else:
        call=lambda:ServicePolicy.load(path)
        expected='service_policy_invalid'
    with pytest.raises(ValueError) as failure:call()
    assert str(failure.value)==expected

@pytest.mark.parametrize('target',['runtime','host'])
def test_policy_special_descriptors_are_opened_nonblocking_then_rejected(tmp_path,monkeypatch,target):
    path=tmp_path/'content-service-policy.json';os.mkfifo(path,0o600)
    real_open=os.open;seen=[]
    def opened(path,flags):
        assert flags & os.O_NONBLOCK, 'policy descriptor may block before validation'
        seen.append(flags)
        return real_open(path,flags)
    monkeypatch.setattr(os,'open',opened)
    with pytest.raises(ValueError):
        if target=='runtime':ServicePolicy.load(path)
        else:host_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':host_policy.TARGET})
    assert len(seen)==1

def test_provider_construction_is_safe_typed_preheader_failure(monkeypatch):
    import main,owned_api
    class Repository:
        def __init__(self,db):pass
        def get(self,*args):return {'id':str(uuid4())}
    monkeypatch.setattr(owned_api,'Repository',Repository)
    async def in_thread(function,*args):return function(*args)
    monkeypatch.setattr(owned_api,'run_in_threadpool',in_thread)
    def failed():raise RuntimeError('SENSITIVE-provider-url?key=secret')
    monkeypatch.setattr(main,'Storage',failed)
    app=main.create_app(db=object(),policy=ServicePolicy(document()))
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret'})
            assert response.status_code==503
            assert response.json()=={'error_id':'content.provider_unavailable','error':'Request could not be completed','details':{}}
    asyncio.run(run())

def test_openapi_declares_existing_service_and_read_headers():
    from main import create_app
    schema=create_app(db=object(),storage=object()).openapi()
    for path,methods in schema['paths'].items():
        if not path.startswith('/v2/'):continue
        for method,operation in methods.items():
            headers={item['name'].lower():item for item in operation['parameters'] if item['in']=='header'}
            assert {'x-service-key','x-initiator-actor-id','x-initiator-account-id','x-operation-id'} <= headers.keys()
            if path.endswith('/bytes'):assert {'range','if-range'} <= headers.keys()

def test_asgi23_disconnect_during_final_send_is_failed():
    import streaming
    events=[];started=asyncio.Event()
    class Upstream:
        status_code=200;headers={'content-length':'3','etag':'"fixed"'}
        async def aiter_raw(self,chunk_size):yield b'abc'
    class Storage:
        @asynccontextmanager
        async def open_fixed_async(self,*args):
            try:yield Upstream()
            finally:events.append('closed')
    async def audit(name):events.append(name)
    async def run():
        row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abc').hexdigest(),size=3,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version=None,provider_etag='"fixed"')
        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[]}),row,Storage(),audit=audit)
        async def send(message):
            if message['type']=='http.response.body' and message.get('body'):
                started.set();await asyncio.Future()
        async def receive():
            await started.wait();return {'type':'http.disconnect'}
        await response({'type':'http','method':'GET','asgi':{'spec_version':'2.3'}},receive,send)
    asyncio.run(run())
    assert events.count('closed')==1
    assert 'read_failed' in events and 'read_completed' not in events
    assert streaming.CAPACITY.active==0

@pytest.mark.parametrize('range_value,condition,expected,status,content_range',[
    (None,None,b'abcdef',200,None),('bytes=1-3','match',b'bcd',206,'bytes 1-3/6'),
    ('bytes=2-',None,b'cdef',206,'bytes 2-5/6'),('bytes=-2',None,b'ef',206,'bytes 4-5/6'),
    ('bytes=1-3','"different"',b'abcdef',200,None),
    ('bytes=1-3','W/"weak"',b'abcdef',200,None),
])
def test_prepare_exact_representation_ranges_and_if_range(range_value,condition,expected,status,content_range):
    import streaming
    calls=[]
    row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abcdef').hexdigest(),size=6,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version=None,provider_etag='"fixed"')
    class Storage:
        @asynccontextmanager
        async def open_fixed_async(self,locator,start,end):
            calls.append((start,end));body=b'abcdef' if start is None else b'abcdef'[start:end+1]
            class Upstream:
                status_code=200 if start is None else 206
                headers={'content-length':str(len(body)),'etag':'"fixed"',**({'content-range':f'bytes {start}-{end}/6'} if start is not None else {})}
                async def aiter_raw(self,chunk_size):yield body
            yield Upstream()
    async def run():
        headers=[]
        if range_value:headers.append((b'range',range_value.encode()))
        if condition:headers.append((b'if-range',(streaming.representation(row) if condition=='match' else condition).encode()))
        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':headers}),row,Storage())
        sent=[]
        async def send(message):
            if message['type']=='http.response.body':sent.append(message.get('body',b''))
        async def receive():await asyncio.Future()
        await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
        assert response.status_code==status
        assert b''.join(sent)==expected
        assert response.headers['content-length']==str(len(expected))
        assert response.headers.get('content-range')==content_range
        assert response.headers['etag']==streaming.representation(row)
        assert response.headers['cache-control']=='private, no-store'
    asyncio.run(run())

def test_actual_async_s3_signing_pins_version_condition_and_range(monkeypatch):
    import boto3
    from botocore.config import Config
    from urllib.parse import parse_qs
    from provider import Storage
    adapter=object.__new__(Storage);adapter.bucket='private'
    adapter.client=boto3.client('s3',endpoint_url='http://provider.invalid:9000',region_name='local',aws_access_key_id='fixture-key',aws_secret_access_key='fixture-secret',config=Config(signature_version='s3v4',s3={'addressing_style':'path'}))
    captured=[];client_type=httpx.AsyncClient
    def respond(request):
        captured.append(request)
        query=parse_qs(request.url.query.decode())
        assert query['versionId']==['fixed-version']
        assert query['X-Amz-SignedHeaders']==['host;if-match;range']
        assert request.headers['if-match']=='"fixed"'
        assert request.headers['range']=='bytes=1-3'
        assert request.url.path=='/private/owned/sealed/candidate'
        return httpx.Response(206,content=b'bcd',headers={'etag':'"fixed"','content-range':'bytes 1-3/6'})
    def client(**kwargs):return client_type(**kwargs,transport=httpx.MockTransport(respond))
    monkeypatch.setattr(httpx,'AsyncClient',client)
    async def run():
        async with adapter.open_fixed_async({'bucket':'private','key':'owned/sealed/candidate','etag':'"fixed"','version_id':'fixed-version'},1,3) as response:
            assert response.status_code==206 and await response.aread()==b'bcd'
        assert response.is_closed
    asyncio.run(run())
    assert len(captured)==1


@pytest.mark.parametrize('method',['GET','HEAD'])
def test_absolute_deadline_bounds_stalled_terminal_send(monkeypatch,method):
    import streaming
    monkeypatch.setattr(streaming,'TOTAL_SECONDS',.02)
    events=[]
    class Upstream:
        status_code=200;headers={'content-length':'3','etag':'"fixed"'}
        async def aiter_raw(self,chunk_size):yield b'abc'
    class Storage:
        @asynccontextmanager
        async def open_fixed_async(self,*args):
            try:yield Upstream()
            finally:events.append('closed')
    async def audit(event):events.append(event)
    async def run():
        row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abc').hexdigest(),size=3,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version=None,provider_etag='"fixed"')
        response=await streaming.prepare(Request({'type':'http','method':method,'headers':[]}),row,Storage(),audit=audit)
        terminal=asyncio.Event()
        async def receive():await asyncio.Future()
        async def send(message):
            if message['type']=='http.response.body' and not message.get('more_body',False):
                terminal.set();await asyncio.Future()
        task=asyncio.create_task(response({'type':'http','method':method,'asgi':{'spec_version':'2.4'}},receive,send))
        try:
            await asyncio.wait_for(terminal.wait(),.5)
            done,_=await asyncio.wait({task},timeout=.12)
            expired=bool(done)
        finally:
            if not task.done():task.cancel()
            try:await task
            except (TimeoutError,asyncio.CancelledError):pass
        assert expired,'terminal send retained its permit beyond the total deadline'
        assert streaming.CAPACITY.active==0
        assert 'read_failed' in events and 'read_completed' not in events
        assert events.count('closed')==(1 if method=='GET' else 0)
    asyncio.run(run())


def test_actual_app_head_send_failure_persists_failed_audit_through_threadpool(monkeypatch):
    import main,owned_api,streaming
    import threading
    events=[];threads=[];main_thread=threading.get_ident()
    row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abc').hexdigest(),size=3,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version=None,provider_etag='"fixed"')
    class Repository:
        def __init__(self,db):pass
        def get(self,*args):
            threads.append(threading.get_ident());return row
        def observe(self,owner,caller,identity,event,*args):
            threads.append(threading.get_ident());events.append(event)
    monkeypatch.setattr(owned_api,'Repository',Repository)
    app=main.create_app(db=object(),storage=object(),policy=ServicePolicy(document()))
    async def run():
        scope={'type':'http','method':'HEAD','path':f'/v2/objects/{row["id"]}/bytes','raw_path':f'/v2/objects/{row["id"]}/bytes'.encode(),
               'query_string':b'application_id=pts&kind=application','headers':[(b'x-service-key',b'secret')],
               'scheme':'http','server':('content',80),'client':('fixture',1),'root_path':'','http_version':'1.1','asgi':{'version':'3.0','spec_version':'2.4'}}
        async def receive():await asyncio.Future()
        async def send(message):
            if message['type']=='http.response.body':raise OSError('downstream disconnected')
        with pytest.raises(OSError):await asyncio.wait_for(app(scope,receive,send),1)
    asyncio.run(run())
    assert threads and all(identity!=main_thread for identity in threads)
    assert streaming.CAPACITY.active==0
    assert events==['read_requested','read_started','read_failed']


@pytest.mark.parametrize('fault',['etag','version-wrong','version-missing','content-range'])
def test_prepare_rejects_wrong_fixed_provider_binding_before_binary_output(fault):
    import streaming
    events=[];account=uuid4();body=b'bcd'
    headers={'content-length':'3','etag':'"fixed"','x-amz-version-id':'fixed-version','content-range':'bytes 1-3/6'}
    if fault=='etag':headers['etag']='"foreign"'
    elif fault=='version-wrong':headers['x-amz-version-id']='foreign-version'
    elif fault=='version-missing':del headers['x-amz-version-id']
    else:headers['content-range']='bytes 2-4/6'
    class Upstream:
        status_code=206
        async def aiter_raw(self,chunk_size):
            events.append('binary_read');yield body
    upstream=Upstream();upstream.headers=headers
    class Storage:
        @asynccontextmanager
        async def open_fixed_async(self,*args):
            try:yield upstream
            finally:events.append('closed')
    async def run():
        row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abcdef').hexdigest(),size=6,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version='fixed-version',provider_etag='"fixed"')
        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[(b'range',b'bytes=1-3')]}),row,Storage(),caller_account=account)
        sent=[]
        async def receive():await asyncio.Future()
        async def send(message):sent.append(message)
        await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
        start=sent[0]
        assert start['type']=='http.response.start' and start['status']==503
        payload=b''.join(message.get('body',b'') for message in sent[1:])
        assert json.loads(payload)=={'error_id':'content.provider_unavailable','error':'Request could not be completed','details':{}}
        assert 'binary_read' not in events and events.count('closed')==1
        assert streaming.CAPACITY.active==0
        release=streaming.CAPACITY.acquire(account)
        assert release is not None
        release()
    asyncio.run(run())
