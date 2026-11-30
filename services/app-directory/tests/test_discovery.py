"""Adapter transport/schema/credential/error boundaries, independent of Access server code."""
import asyncio
import importlib
import sys
from pathlib import Path
import httpx
import pytest

@pytest.fixture
def adapter(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    module=importlib.import_module('discovery')
    monkeypatch.setattr(module.settings,'directory_service_key','fixture-directory-key')
    return module

def envelope(rows=None):return {'applications':rows or [],'checked_at':'2026-10-28T12:00:00Z'}

@pytest.mark.parametrize('change',[
 lambda body:body.update(other=True),
 lambda body:body.update(checked_at='2026-10-28T12:00:00'),
 lambda body:body.update(checked_at='2026-10-28 12:00:00Z'),
 lambda body:body.update(checked_at='2026-10-28T12:00:00+02:00'),
 lambda body:body.update(applications=[{'app_id':'pts','eligible_scope_kinds':[]}]),
 lambda body:body.update(applications=[{'app_id':'pts','eligible_scope_kinds':['organization','account']}]),
 lambda body:body.update(applications=[{'app_id':'pts','eligible_scope_kinds':['account']}]*2),
 lambda body:body.update(applications=[{'app_id':'zz','eligible_scope_kinds':['account']},{'app_id':'aa','eligible_scope_kinds':['account']}]),
 lambda body:body.update(applications=[{'app_id':f'a{i:03d}','eligible_scope_kinds':['account']} for i in range(129)]),
])
def test_invalid_observations_fail_closed(adapter,change):
    body=envelope();change(body)
    with pytest.raises(ValueError):adapter.validate_observation(body)

def test_valid_mixed_scopes_and_empty(adapter):
    assert adapter.validate_observation(envelope())==[]
    row={'app_id':'pts','eligible_scope_kinds':['account','organization']}
    assert adapter.validate_observation(envelope([row]))==[row]

@pytest.mark.parametrize('status,body,expected',[
 (401,{'error_id':'authentication_required'},(401,'authentication_required')),
 (401,{'error_id':'other'},(503,'authorization_unavailable')),
 (403,{'error_id':'access_denied'},(403,'access_denied')),
 (403,{'error_id':'service_access_denied'},(503,'authorization_unavailable')),
 (500,{},(503,'authorization_unavailable')),
 (302,{},(503,'authorization_unavailable')),
 (200,{'applications':[]},(503,'authorization_unavailable')),
])
def test_http_error_classification(adapter,monkeypatch,status,body,expected):
    original=httpx.AsyncClient;calls=[]
    def handler(request):
        calls.append(request)
        return httpx.Response(status,json=body)
    monkeypatch.setattr(adapter.httpx,'AsyncClient',lambda **kw:original(transport=httpx.MockTransport(handler),**kw))
    with pytest.raises(adapter.DiscoveryFailure) as error:asyncio.run(adapter.current_applications('Bearer fixture-current'))
    assert (error.value.status,error.value.error_id)==expected
    assert calls[0].headers['authorization']=='Bearer fixture-current'
    assert calls[0].headers['x-service-key']=='fixture-directory-key'
    assert calls[0].url.path=='/v2/applications'

def test_body_bound_and_duplicate_json_fields(adapter,monkeypatch):
    original=httpx.AsyncClient
    for content in [b'x'*65537,b'{"applications":[],"applications":[],"checked_at":"2026-10-28T00:00:00Z"}']:
        monkeypatch.setattr(adapter.httpx,'AsyncClient',lambda **kw:original(transport=httpx.MockTransport(lambda request:httpx.Response(200,content=content)),**kw))
        with pytest.raises(adapter.DiscoveryFailure):asyncio.run(adapter.current_applications('Bearer current'))

def test_total_transport_budget(adapter,monkeypatch):
    original=httpx.AsyncClient
    async def stall(request):await asyncio.sleep(1);return httpx.Response(200,json=envelope())
    monkeypatch.setattr(adapter,'DEPENDENCY_SECONDS',.02)
    monkeypatch.setattr(adapter.httpx,'AsyncClient',lambda **kw:original(transport=httpx.MockTransport(stall),**kw))
    with pytest.raises(adapter.DiscoveryFailure):asyncio.run(adapter.current_applications('Bearer current'))

def test_safe_legacy_context_and_catalogue_configuration(adapter):
    from catalog import validate_catalogue
    from schemas.app_schemas import AppEntry
    assert adapter.legacy_context('Bearer malformed').model_dump()=={'org_id':None,'member_id':None,'roles':[]}
    for url in ['javascript:alert(1)','http://external.test','https://user:pass@example.test','https://example.test/?token=secret','https://example.test/#secret']:
        with pytest.raises(ValueError):validate_catalogue([AppEntry(id='fixture',name='Fixture',url=url,icon='book',description='')])

def test_catalogue_url_policy_matches_browser_fixture(adapter):
    import json
    from catalog import validate_catalogue
    from schemas.app_schemas import AppEntry
    rows=json.loads((Path(__file__).parent/'fixtures/catalogue-urls.json').read_text())
    for url,valid in rows:
        entry=AppEntry(id='fixture',name='Fixture',url=url,icon='book',description='')
        if valid:assert validate_catalogue([entry])==[entry]
        else:
            with pytest.raises(ValueError):validate_catalogue([entry])

@pytest.mark.parametrize('url',['http://access:abc','http://access:0','http://access:65536','http://access:-1','http://access:1.5','http://access:','https://access:99999'])
def test_access_origin_rejects_invalid_ports(adapter,url):
    from discovery_config import DiscoverySettings
    with pytest.raises(ValueError):DiscoverySettings(access_url=url,_env_file=None)

@pytest.mark.parametrize('url',['http://access','http://access:1','https://access:65535','http://[::1]:8000'])
def test_access_origin_accepts_valid_ports(adapter,url):
    from discovery_config import DiscoverySettings
    assert DiscoverySettings(access_url=url,_env_file=None).access_url==url

@pytest.mark.parametrize('url',['http://u:fixture-password@a','https://u:fixture-password@a:abc','https://u:fixture-password@a／'])
def test_access_origin_errors_hide_credentials(adapter,url):
    from discovery_config import DiscoverySettings
    with pytest.raises(ValueError) as error:DiscoverySettings(access_url=url,_env_file=None)
    assert 'fixture-password' not in str(error.value)
