"""Own-read boundary, fresh identity per request and exact safe variants."""
import sys
from pathlib import Path
from datetime import datetime,timezone
from uuid import UUID,uuid4
from fastapi.testclient import TestClient
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import create_app
from access_client import OrganizationContext,Failure
ORG=UUID('33333333-3333-4333-8333-333333333333')
PERSON=UUID('44444444-4444-4444-8444-444444444444')
EMP=UUID('55555555-5555-4555-8555-555555555555')
class Repository:
    def __init__(self):self.calls=[];self.row={'id':EMP,'revision':1,'periods':[]};self.failure=None
    async def read(self,org,person,deadline):
        self.calls.append((org,person))
        if self.failure:raise self.failure
        return self.row
class Access:
    def __init__(self):self.calls=[];self.person=PERSON;self.failure=None
    async def context(self,authorization,org,deadline):
        self.calls.append((authorization,org))
        if self.failure:raise self.failure
        return OrganizationContext(account_id=UUID(int=1),actor_id=UUID(int=2),org_id=org,membership_id='9223372036854775807',person_id=self.person,observation_id=uuid4(),checked_at=datetime.now(timezone.utc))
def fixture():
    repo=Repository();access=Access();app=create_app(repository=repo,access=access,environment={'PEOPLE_LEAVE_SERVICE_KEY':'synthetic-leave','PEOPLE_LEAVE_ORG_IDS':str(ORG)})
    return TestClient(app),repo,access
HEADERS={'X-Service-Key':'synthetic-leave','Authorization':'Bearer synthetic-user'}
PATH='/v1/organizations/'+str(ORG)+'/employment/me'

def test_cutover_access_origin_allows_people_to_start():
    app = create_app(repository=Repository(), environment={
        'PEOPLE_ACCESS_ORIGIN': 'http://access:8000',
        'PEOPLE_ACCESS_SERVICE_KEY': 'synthetic-people-to-access',
        'PEOPLE_LEAVE_SERVICE_KEY': 'synthetic-leave-to-people',
    })
    health = next(route for route in app.routes if route.path == '/health')
    assert health.endpoint().model_dump() == {'status': 'ok'}

def test_hosted_tls_database_configuration_starts_both_people_consumers(monkeypatch):
    from runtime_database import runtime_engine

    url = ('postgresql+psycopg://people_runtime:synthetic@db.fixture.supabase.co:5432/postgres'
           '?sslmode=require&connect_timeout=2')
    monkeypatch.setenv('PEOPLE_DATABASE_URL', url)
    engine = runtime_engine()
    try:
        assert engine.url.query == {'sslmode': 'require', 'connect_timeout': '2'}
    finally:
        engine.dispose()
    app = create_app(environment={'PEOPLE_DATABASE_URL': url})
    assert any(route.path == '/health' for route in app.routes)

@pytest.mark.parametrize('query', [
    'connect_timeout=2', 'sslmode=disable', 'sslmode=require&sslmode=require',
    'sslmode=verify-full&connect_timeout=1&connect_timeout=2',
    'sslmode=require&connect_timeout=0', 'sslmode=require&connect_timeout=11',
    'sslmode=require&host=outside.example.test', 'sslmode=require&options=foreign',
])
def test_hosted_database_options_remain_bounded(query, monkeypatch):
    from runtime_database import runtime_engine

    url = 'postgresql+psycopg://people_runtime:synthetic@db.fixture.supabase.co:5432/postgres?' + query
    monkeypatch.setenv('PEOPLE_DATABASE_URL', url)
    with pytest.raises(RuntimeError, match='^runtime_database_config_invalid$'):
        runtime_engine()
    with pytest.raises(RuntimeError, match='^people_configuration_invalid$'):
        create_app(environment={'PEOPLE_DATABASE_URL': url})

def test_exact_discovery_effective_and_absence():
    client,repo,access=fixture()
    r=client.get(PATH,headers=HEADERS)
    assert r.status_code==200 and r.headers['cache-control']=='private, no-store'
    assert set(r.json())=={'status','org_id','person_id','employment_id','revision','observed_at','has_periods'}
    r=client.get(PATH+'?as_of_date=2026-01-01',headers=HEADERS)
    assert r.status_code==200 and r.json()['employment_state']=='setup_required' and r.json()['period'] is None
    repo.row=None
    r=client.get(PATH,headers=HEADERS)
    assert r.json()['status']=='not_found' and 'employment_id' not in r.json()
def test_caller_precedes_identity_and_input_disclosure():
    client,repo,access=fixture()
    for h in ({},{'Authorization':'Bearer synthetic-user'},{'X-Service-Key':'wrong'}):
        r=client.get(PATH+'?person_id=x',headers=h)
        assert r.status_code==403 and r.json()['error_id']=='access_denied'
    assert not access.calls and not repo.calls
    assert client.get(PATH.replace(str(ORG),str(PERSON)),headers=HEADERS).status_code==403
    assert not access.calls
@pytest.mark.parametrize('query',['person_id=x','as_of_date=2026-02-30','as_of_date=20260101','as_of_date=2026-01-01&as_of_date=2026-01-02','date=2026-01-01'])
def test_closed_query(query):
    client,repo,access=fixture()
    r=client.get(PATH+'?'+query,headers=HEADERS)
    assert r.status_code==422 and r.json()['error_id']=='validation_failed' and not repo.calls

def test_missing_person_and_changed_mapping_recheck():
    client,repo,access=fixture()
    assert client.get(PATH,headers=HEADERS).status_code==200
    access.person=UUID(int=7)
    assert client.get(PATH,headers=HEADERS).status_code==200
    assert repo.calls==[(ORG,PERSON),(ORG,UUID(int=7))]
    access.person=None
    r=client.get(PATH,headers=HEADERS)
    assert r.status_code==409 and r.json()['error_id']=='identity.person_link_required'
    access.failure=Failure(403,'access_denied')
    assert client.get(PATH,headers=HEADERS).status_code==403
    assert len(repo.calls)==2
@pytest.mark.parametrize('failure,status,error',[(Failure(503,'authorization_unavailable'),503,'authorization_unavailable'),(Failure(409,'identity.actor_setup_required'),409,'identity.actor_setup_required')])
def test_access_outage_never_becomes_absence(failure,status,error):
    client,repo,access=fixture();access.failure=failure
    r=client.get(PATH,headers=HEADERS)
    assert r.status_code==status and r.json()['error_id']==error and not repo.calls

def test_storage_outage_and_inconsistency_are_distinct():
    client,repo,access=fixture();repo.failure=OSError('private credential')
    r=client.get(PATH,headers=HEADERS)
    assert r.status_code==503 and r.json()['error_id']=='dependency_unavailable' and 'credential' not in r.text
    repo.failure=None;repo.row={'id':EMP,'revision':1,'periods':[{'id':str(PERSON),'start_date':'infinity','end_date':None}]}
    r=client.get(PATH,headers=HEADERS)
    assert r.status_code==500 and r.json()['error_id']=='internal_error'
def test_nonascii_service_credential_is_denied_safely():
    client,repo,access=fixture()
    r=client.get(PATH,headers=[(b'x-service-key',b'\xff'),(b'authorization',b'Bearer synthetic-user')])
    assert r.status_code==403 and r.json()['error_id']=='access_denied' and not access.calls
def test_incoming_consumer_and_outgoing_access_credentials_are_distinct():
    with pytest.raises(RuntimeError,match='people_configuration_invalid'):
        create_app(repository=Repository(),access=Access(),environment={'PEOPLE_LEAVE_SERVICE_KEY':'shared','PEOPLE_ACCESS_SERVICE_KEY':'shared'})
