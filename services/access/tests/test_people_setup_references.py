"""Narrow accountless references; callers authenticate before any disclosure."""
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from uuid import UUID
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import create_app
ORG='33333333-3333-4333-8333-333333333333'
PERSON='44444444-4444-4444-8444-444444444444'
class DB:
    def __init__(self):self.calls=[];self.row={'org_id':UUID(ORG),'person_id':UUID(PERSON)}
    @asynccontextmanager
    async def begin(self):yield self
    async def execute(self,statement,parameters=None):self.calls.append((str(statement),parameters));return self
    def mappings(self):return self
    def one_or_none(self):return self.row

def fixture(monkeypatch):
    monkeypatch.setenv('PEOPLE_SETUP_SERVICE_KEY','synthetic-setup')
    monkeypatch.setenv('PEOPLE_SETUP_ORG_IDS',ORG)
    db=DB();return TestClient(create_app(DB(),people_setup_db=db)),db

def test_accountless_references_only(monkeypatch):
    client,db=fixture(monkeypatch)
    r=client.post('/v2/identity/people-setup-references',json={'org_id':ORG,'person_id':PERSON},headers={'X-Service-Key':'synthetic-setup'})
    assert r.status_code==200,r.text
    assert set(r.json())=={'org_id','person_id','observation_id','checked_at'}
    assert r.headers['cache-control']=='private, no-store'
    assert any('people_setup_references' in sql for sql,_ in db.calls)

def test_service_auth_before_validation(monkeypatch):
    client,db=fixture(monkeypatch)
    r=client.post('/v2/identity/people-setup-references',content='bad')
    assert r.status_code==403 and r.json()['error_id']=='service_access_denied' and not db.calls

def test_unknown_fields_org_and_missing_reference(monkeypatch):
    client,db=fixture(monkeypatch);h={'X-Service-Key':'synthetic-setup'}
    for body in ({'org_id':ORG,'person_id':PERSON,'account_id':PERSON},{'org_id':ORG,'person_id':'x'}):
        assert client.post('/v2/identity/people-setup-references',json=body,headers=h).status_code==422
    assert not db.calls
    assert client.post('/v2/identity/people-setup-references',json={'org_id':PERSON,'person_id':PERSON},headers=h).status_code==403
    db.row=None
    assert client.post('/v2/identity/people-setup-references',json={'org_id':ORG,'person_id':PERSON},headers=h).json()['error_id']=='reference_not_found'

def test_setup_rejects_runtime_bearer_and_duplicate_keys(monkeypatch):
    client,db=fixture(monkeypatch)
    h={'X-Service-Key':'synthetic-setup','Authorization':'Bearer runtime'}
    assert client.post('/v2/identity/people-setup-references',json={'org_id':ORG,'person_id':PERSON},headers=h).status_code==403
    h={'X-Service-Key':'synthetic-setup'}
    for raw in ('{"org_id":"'+ORG+'","org_id":"'+ORG+'","person_id":"'+PERSON+'"}', ' '*65537):
        r=client.post('/v2/identity/people-setup-references',content=raw,headers=h)
        assert r.status_code==422 and r.json()['error_id']=='validation_failed'
    assert not db.calls

def test_setup_dependency_failure_is_never_absence(monkeypatch):
    client,db=fixture(monkeypatch)
    async def unavailable(*args,**kwargs):raise OSError('private connection credential')
    db.execute=unavailable
    r=client.post('/v2/identity/people-setup-references',json={'org_id':ORG,'person_id':PERSON},headers={'X-Service-Key':'synthetic-setup'})
    assert r.status_code==503 and r.json()['error_id']=='dependency_unavailable' and 'credential' not in r.text

def test_nonascii_setup_credential_is_denied_safely(monkeypatch):
    client,db=fixture(monkeypatch)
    client=TestClient(client.app,raise_server_exceptions=False)
    r=client.post('/v2/identity/people-setup-references',json={'org_id':ORG,'person_id':PERSON},headers=[(b'x-service-key',b'\xff')])
    assert r.status_code==403 and r.json()['error_id']=='service_access_denied' and not db.calls

def test_setup_key_must_be_distinct_from_runtime_keys():
    import pytest
    from people_setup import PeopleSetup
    with pytest.raises(RuntimeError,match='people_setup_configuration_invalid'):
        PeopleSetup(DB(),{'PEOPLE_SETUP_SERVICE_KEY':'shared','PEOPLE_SETUP_ORG_IDS':ORG,'PEOPLE_SERVICE_KEY':'shared'})
