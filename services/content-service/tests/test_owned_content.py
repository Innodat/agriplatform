from uuid import uuid4
import pytest
from contracts import Owner
from service_policy import ServicePolicy


def test_closed_owner_variants():
    assert Owner(application_id='pts',kind='application').org_id is None
    with pytest.raises(ValueError): Owner(application_id='pts',kind='account')
    with pytest.raises(ValueError): Owner(application_id='pts',kind='application',org_id=uuid4())


def test_policy_exact_scope_and_operation():
    policy=ServicePolicy({'version':1,'services':[{'key':'distinct-secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['metadata'],'scope_kinds':['application']}]})
    assert policy.authorize('distinct-secret','metadata',Owner(application_id='pts',kind='application'))
    from fastapi import HTTPException
    with pytest.raises(HTTPException): policy.authorize('distinct-secret','read',Owner(application_id='pts',kind='application'))
    with pytest.raises(HTTPException): policy.authorize('distinct-secret','metadata',Owner(application_id='pts-other',kind='application'))


def test_policy_configuration_rejects_duplicate_credentials_and_wildcards():
    record={'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}
    with pytest.raises(ValueError):ServicePolicy({'version':1,'services':[record,record]})
    with pytest.raises(ValueError):ServicePolicy({'version':1,'services':[record|{'operations':['*']}]})


def test_policy_file_requires_exact_permissions(tmp_path):
    import json
    path=tmp_path/'policy.json'
    path.write_text(json.dumps({'version':1,'services':[]}))
    path.chmod(0o644)
    with pytest.raises(ValueError):ServicePolicy.load(path)
    path.chmod(0o600)
    assert ServicePolicy.load(path).entries==[]
    link=tmp_path/'symlink';link.symlink_to(path)
    with pytest.raises(OSError):ServicePolicy.load(link)


def test_http_denies_wrong_app_before_repository_or_provider(monkeypatch):
    import asyncio
    import httpx
    import owned_api
    from main import create_app
    actor=str(uuid4())
    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':actor,'operations':['read'],'scope_kinds':['application']}]})
    class NeverRepository:
        def __init__(self,db):pass
        def get(self,*args,**kwargs):raise AssertionError('metadata accessed before policy')
    monkeypatch.setattr(owned_api,'Repository',NeverRepository)
    app=create_app(db=object(),storage=object(),policy=policy)
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            for method in ['GET','HEAD']:
                response=await client.request(method,f'/v2/objects/{uuid4()}/bytes?application_id=leave&kind=application',headers={'X-Service-Key':'secret','Range':'bytes=999999-'})
                assert response.status_code==403
                assert response.headers['cache-control']=='private, no-store'
                assert 'content-range' not in response.headers
                if method=='GET':assert response.json()=={'error_id':'content.denied','error':'Request could not be completed','details':{}}
            response=await client.post(f'/v1/objects/{uuid4()}/read',headers={'X-Org-Id':str(uuid4())})
            assert response.status_code==410
            assert 'url' not in response.text
    asyncio.run(run())


def test_http_rejects_unpaired_asserted_initiator(monkeypatch):
    import asyncio
    import httpx
    from main import create_app
    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]})
    app=create_app(db=object(),storage=object(),policy=policy)
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret','X-Initiator-Account-Id':str(uuid4())})
            assert response.status_code==400
            assert response.json()['error_id']=='content.initiator_evidence_invalid'
    asyncio.run(run())


def test_invalid_policy_types_are_safe_configuration_errors():
    record={'key':42,'application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}
    with pytest.raises(ValueError):ServicePolicy({'version':1,'services':[record]})


def test_openapi_declares_typed_metadata_binary_and_error_contracts():
    from main import create_app
    schema=create_app(db=object(),storage=object()).openapi()
    metadata=schema['paths']['/v2/objects/{identity}']['get']['responses']
    assert metadata['200']['content']['application/json']['schema']['$ref'].endswith('/ContentMetadata')
    binary=schema['paths']['/v2/objects/{identity}/bytes']['get']['responses']
    assert binary['206']['content']['application/octet-stream']['schema']['format']=='binary'
    for status in ('400','403','404','409','416','429','503'):
        assert binary[status]['content']['application/json']['schema']['$ref'].endswith('/ContentErrorResponse')
    assert '422' not in binary
    assert schema['components']['schemas']['ContentErrorResponse']['additionalProperties'] is False


def test_authorized_unready_read_is_safe_conflict_without_metadata(monkeypatch):
    import asyncio
    import httpx
    import owned_api
    from fastapi import HTTPException
    from main import create_app
    class PendingRepository:
        def __init__(self,db):pass
        def get(self,*args,**kwargs):raise HTTPException(409,{'code':'content_not_ready'})
    monkeypatch.setattr(owned_api,'Repository',PendingRepository)
    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]})
    app=create_app(db=object(),storage=object(),policy=policy)
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret'})
            assert response.status_code==409
            assert response.json()=={'error_id':'content.not_ready','error':'Request could not be completed','details':{}}
    asyncio.run(run())
