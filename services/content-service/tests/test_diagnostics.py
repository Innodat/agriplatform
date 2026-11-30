"""Inspect actual selected log records under critical-only application hosting."""
import asyncio
from contextlib import asynccontextmanager
import hashlib
import json
import logging
from uuid import uuid4

import pytest
from starlette.requests import Request

SENTINEL='SENSITIVE https://private.invalid/object?credential=secret account-and-payload'


@pytest.mark.parametrize('fault',['preflight','transfer','cancel','teardown','audit'])
def test_selected_diagnostics_survive_critical_hosting_and_redact_sensitive_failures(fault):
    import diagnostics,streaming
    records=[]
    class Captured(logging.Handler):
        def emit(self,record):records.append(record)
    handler=Captured();diagnostics.LOGGER.addHandler(handler)
    root=logging.getLogger();previous=root.level;root.setLevel(logging.CRITICAL)
    operation=uuid4();identity=uuid4()
    class Upstream:
        status_code=200;headers={'content-length':'6','etag':'"fixed"'}
        async def aiter_raw(self,chunk_size):
            yield b'ab'
            if fault=='transfer':raise RuntimeError(SENTINEL)
            yield b'cdef'
    class Storage:
        @asynccontextmanager
        async def open_fixed_async(self,*args):
            if fault=='preflight':raise RuntimeError(SENTINEL)
            try:yield Upstream()
            finally:
                if fault=='teardown':raise RuntimeError(SENTINEL)
    async def audit(event):
        if fault=='audit':
            from sqlalchemy.exc import OperationalError
            raise OperationalError(SENTINEL,{'sensitive':SENTINEL},RuntimeError(SENTINEL))
    async def run():
        row=dict(id=str(identity),sha256=hashlib.sha256(b'abcdef').hexdigest(),size=6,media_type='text/plain',provider_bucket=SENTINEL,provider_key=SENTINEL,provider_version=None,provider_etag='"fixed"')
        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[]}),row,Storage(),audit=audit,operation_id=operation)
        async def receive():await asyncio.Future()
        async def send(message):
            if fault=='cancel' and message['type']=='http.response.body':raise asyncio.CancelledError()
        try:await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
        except (streaming.TransferFailure,asyncio.CancelledError):pass
    try:asyncio.run(run())
    finally:
        root.setLevel(previous);diagnostics.LOGGER.removeHandler(handler)
    assert records
    values=[json.loads(record.getMessage()) for record in records]
    required={'service','action','error_category','outcome','duration_ms','operation_id','content_id'}
    for record,value in zip(records,values):
        assert set(value)==required
        assert value['service']=='content' and value['operation_id']==str(operation) and value['content_id']==str(identity)
        assert value['duration_ms']>=0
        assert record.exc_info is None and record.stack_info is None
        assert SENTINEL not in record.getMessage()
        assert 'private.invalid' not in record.getMessage()
    action={'preflight':'provider_preflight','transfer':'transfer','cancel':'transfer','teardown':'teardown','audit':'audit'}[fault]
    assert any(value['action']==action and value['outcome'] in ('failed','cancelled') for value in values)
    if fault=='cancel':assert any(value['error_category']=='cancelled' for value in values)
    assert streaming.CAPACITY.active==0


def test_provider_construction_logs_selected_authorized_reference(monkeypatch):
    import main,owned_api,diagnostics
    import httpx
    from service_policy import ServicePolicy
    identity=uuid4();operation=uuid4();records=[]
    class Captured(logging.Handler):
        def emit(self,record):records.append(json.loads(record.getMessage()))
    class Repository:
        def __init__(self,db):pass
        def get(self,*args):return {'id':str(identity)}
    async def inline(function,*args):return function(*args)
    def fail():raise RuntimeError(SENTINEL)
    monkeypatch.setattr(owned_api,'Repository',Repository)
    monkeypatch.setattr(owned_api,'run_in_threadpool',inline)
    monkeypatch.setattr(main,'Storage',fail)
    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]})
    app=main.create_app(db=object(),policy=policy)
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            response=await client.get(f'/v2/objects/{identity}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret','X-Operation-Id':str(operation)})
            assert response.status_code==503 and SENTINEL not in response.text
    handler=Captured();diagnostics.LOGGER.addHandler(handler)
    try:asyncio.run(run())
    finally:diagnostics.LOGGER.removeHandler(handler)
    assert len(records)==1
    assert records[0]['action']=='provider_construction'
    assert records[0]['operation_id']==str(operation) and records[0]['content_id']==str(identity)
    assert SENTINEL not in json.dumps(records)


def test_diagnostics_are_frozen_runtime_inputs():
    from pathlib import Path
    import importlib.util
    owner=Path(__file__).resolve().parents[1]
    spec=importlib.util.spec_from_file_location('diagnostic_package_verifier',owner/'deployment/verify_runtime.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    assert 'diagnostics.py' in module.SOURCES
    assert '!services/content-service/diagnostics.py' in (owner/'deployment/Dockerfile.dockerignore').read_text()
