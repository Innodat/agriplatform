"""E1 launcher acceptance: current Access admission, never catalogue authority."""
import importlib
import sys
from pathlib import Path
import httpx
import pytest

DIRECTORY = Path(__file__).resolve().parents[1]

@pytest.fixture
def owner(monkeypatch, request):
    if getattr(request, 'param', None) == 'reference-published':
        monkeypatch.setenv('APP_PUBLISH_REFERENCE', 'true')
        monkeypatch.setenv('APP_URL_REFERENCE', 'http://127.0.0.1:5198')
    monkeypatch.syspath_prepend(str(DIRECTORY))
    for name in ('main', 'config', 'catalog', 'discovery', 'discovery_config', 'routers.apps', 'routers', 'schemas.app_schemas', 'schemas'):
        monkeypatch.delitem(sys.modules, name, raising=False)
    return importlib.import_module('main')

def request(app, path='/api/v2/me/apps', headers=None):
    import asyncio
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://directory') as client:
            return await client.get(path, headers=headers)
    return asyncio.run(run())

def test_anonymous_is_explicit_and_private(owner):
    response=request(owner.app)
    assert response.status_code == 200
    assert response.json() == {'apps': [], 'protected_access_status': 'sign_in_required'}
    assert response.headers['cache-control'] == 'private, no-store'

def test_full_catalogue_is_not_http_exposed(owner):
    assert request(owner.app, '/api/apps').status_code == 404

@pytest.mark.parametrize('authorization', ['bad', 'Bearer', 'Bearer ', 'Basic abc'])
def test_supplied_malformed_authentication_is_not_anonymous(owner, authorization):
    response=request(owner.app, headers={'Authorization':authorization})
    assert response.status_code == 401
    assert response.json()['error_id'] == 'authentication_required'

@pytest.mark.parametrize('rows,expected', [([], []),
    ([{'app_id':'pts','eligible_scope_kinds':['account']}], ['pts','scribeswell']),
    ([{'app_id':'pts','eligible_scope_kinds':['organization']}], ['pts']),
    ([{'app_id':'unknown','eligible_scope_kinds':['account']}], [])])
def test_current_admission_filters_published_catalogue(owner, monkeypatch, rows, expected):
    import discovery
    async def current(bearer): return rows
    monkeypatch.setattr(discovery, 'current_applications', current)
    response=request(owner.app, headers={'Authorization':'Bearer verified'})
    assert response.status_code == 200
    assert response.json()['protected_access_status'] == 'complete'
    assert [entry['id'] for entry in response.json()['apps']] == expected

@pytest.mark.parametrize('status,error', [(401,'authentication_required'), (403,'access_denied'), (503,'authorization_unavailable')])
def test_failure_distinctions_and_legacy_retryable_error(owner, monkeypatch,status,error):
    import discovery
    async def fail(bearer): raise discovery.DiscoveryFailure(status,error)
    monkeypatch.setattr(discovery,'current_applications',fail)
    headers={'Authorization':'Bearer verified'}
    response=request(owner.app, headers=headers)
    if status==503:
        assert response.status_code==200
        assert response.json()=={'apps':[],'protected_access_status':'unavailable'}
        legacy=request(owner.app,'/api/me/apps',headers)
        assert legacy.status_code==503
    else:
        assert response.status_code==status
        assert response.json()['error_id']==error
    assert response.headers['cache-control']=='private, no-store'

def test_duplicate_authorization_rejected(owner):
    response=request(owner.app, headers=[('Authorization','Bearer a'),('Authorization','Bearer b')])
    assert response.status_code==401

def test_published_openapi_preserves_dtos_and_exposes_closed_v2_states(owner):
    schema=owner.app.openapi()
    assert '/api/apps' not in schema['paths']
    models=schema['components']['schemas']
    assert set(models['AppEntry']['properties'])=={'id','name','url','icon','description','enabled'}
    assert set(models['MeAppsResponse']['properties'])=={'apps','context'}
    assert models['CurrentAppsResponse']['properties']['protected_access_status']['enum']==['complete','sign_in_required','unavailable']


def test_reference_defaults_hidden_even_with_current_admission(owner, monkeypatch):
    import catalog
    import discovery
    from discovery_config import DiscoverySettings
    settings = DiscoverySettings(_env_file=None)
    assert settings.app_publish_reference is False
    entry = next(app for app in catalog.APP_CATALOG if app.id == 'reference')
    assert entry.enabled is False
    async def current(bearer):
        return [{'app_id': 'reference', 'eligible_scope_kinds': ['organization']}]
    monkeypatch.setattr(discovery, 'current_applications', current)
    response = request(owner.app, headers={'Authorization': 'Bearer verified'})
    assert response.json() == {'apps': [], 'protected_access_status': 'complete'}


@pytest.mark.parametrize('owner', ['reference-published'], indirect=True)
@pytest.mark.parametrize('rows, expected', [
    ([{'app_id': 'reference', 'eligible_scope_kinds': ['organization']}], ['reference']),
    ([], []),
    ([{'app_id': 'pts', 'eligible_scope_kinds': ['account']}], ['pts', 'scribeswell']),
])
def test_published_reference_still_requires_current_access(owner, monkeypatch, rows, expected):
    import discovery
    async def current(bearer):
        return rows
    monkeypatch.setattr(discovery, 'current_applications', current)
    response = request(owner.app, headers={'Authorization': 'Bearer verified'})
    assert response.status_code == 200
    assert response.headers['cache-control'] == 'private, no-store'
    assert [app['id'] for app in response.json()['apps']] == expected
    if expected == ['reference']:
        assert response.json()['apps'][0]['url'] == 'http://127.0.0.1:5198'
    anonymous = request(owner.app)
    assert anonymous.json() == {'apps': [], 'protected_access_status': 'sign_in_required'}
