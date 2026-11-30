"""E1-CONTEXT AC01–05: preparation observations confer no draft write authority."""
import asyncio,sys
from pathlib import Path
import json
from uuid import uuid4
from datetime import datetime,timedelta,timezone
import httpx,pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import create_app
from access_client import AccessClient,Failure
from transaction_context import Budget

ORG,PERSON,EMPLOYEE,ACCOUNT,ACTOR=[str(uuid4()) for _ in range(5)]
NOW=datetime(2026,11,7,23,30,tzinfo=timezone.utc)
class Access:
    def __init__(self):self.calls=[];self.manage=True;self.error=None
    async def own(self,authorization,org,budget):
        self.calls.append(org)
        if self.error:raise Failure(*self.error)
        from access_client import OwnDecision,OwnContext
        d=OwnDecision(account_id=ACCOUNT,actor_id=ACTOR,person_id=PERSON,permission='leave.request.own.read',authorization_scope={'kind':'organization','org_id':org},resource_scope={'kind':'own','person_id':PERSON},membership_id='19',decision_id=str(uuid4()),checked_at=NOW.isoformat())
        return OwnContext(d,self.manage)
class People:
    def __init__(self):self.calls=[];self.has_periods=True;self.state='current';self.missing=False;self.error=None
    async def read(self,authorization,org,person,budget,employment=None,as_of=None):
        self.calls.append(as_of)
        if self.error:raise Failure(*self.error)
        base=dict(org_id=org,person_id=person,observed_at=NOW.isoformat())
        if self.missing:return dict(status='not_found',**base)
        base.update(employment_id=EMPLOYEE,revision='2')
        if as_of is None:return dict(status='found',has_periods=self.has_periods,**base)
        return dict(status='effective',as_of_date=as_of,employment_state=self.state,period=None if self.state=='setup_required' else dict(period_id=str(uuid4()),start_date='2026-01-01' if self.state!='future' else '2028-01-01',end_date='2026-01-02' if self.state=='ended' else None),**base)
class Config:
    def __init__(self):self.calls=[];self.zone='Africa/Johannesburg';self.notice=None
    async def timezone(self,context,employment,budget,now):
        self.calls.append((context,employment,now))
        from work_timezone import TimezoneObservation
        return TimezoneObservation(self.zone,self.notice,{})
def request(access=None,people=None,config=None):
    async def run():
        app=create_app(repository=object(),access=access or Access(),environment={},people=people or People(),configuration=config or Config(),clock=lambda:NOW)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://leave') as client:return await client.get(f'/v1/organizations/{ORG}/me/draft-context',headers={'Authorization':'Bearer synthetic'})
    return asyncio.run(run())

@pytest.mark.parametrize('state,expected',[('current',{'status':'editable'}),('future',{'status':'editable'}),('ended',{'status':'read_only','reason':'employment_ended'})])
def test_context_current_future_ended_and_server_business_date(state,expected):
    people=People();people.state=state;r=request(people=people)
    assert r.status_code==200 and r.json()==dict(status='ready',org_id=ORG,employment_id=EMPLOYEE,editability=expected,setup_notices=[])
    assert people.calls==[None,'2026-11-08']
    assert r.headers['cache-control']=='private, no-store'
    assert 'active_draft' not in r.json() and 'scope_generation' not in r.json()

@pytest.mark.parametrize('notice',['work_timezone_missing','work_timezone_invalid'])
def test_undated_setup_is_nonblocking_and_never_implies_ended(notice):
    config=Config();config.zone=None;config.notice=notice;people=People();people.state='ended';r=request(people=people,config=config)
    assert r.status_code==200 and r.json()['editability']=={'status':'editable'}
    assert r.json()['setup_notices']==[{'code':notice}] and people.calls==[None]

def test_permission_restriction_precedes_config_and_period_reasons():
    access=Access();access.manage=False;people=People();people.has_periods=False;config=Config();r=request(access,people,config)
    assert r.json()['editability']=={'status':'read_only','reason':'permission_missing'} and not config.calls and people.calls==[None]

def test_no_periods_remains_readable_and_no_employment_is_distinct():
    people=People();people.has_periods=False;config=Config();r=request(people=people,config=config)
    assert r.json()['editability']=={'status':'read_only','reason':'employment_periods_missing'} and not config.calls
    people.missing=True;r=request(people=people)
    assert r.json()==dict(status='setup_required',org_id=ORG,reason='employment_missing')

@pytest.mark.parametrize('name,reason',[('identity.person_link_required','identity_person_link_required'),('identity.actor_setup_required','identity_actor_setup_required')])
def test_identity_setup_discloses_no_employment_or_configuration(name,reason):
    access=Access();access.error=(409,name);people=People();config=Config();r=request(access,people,config)
    assert r.json()==dict(status='setup_required',org_id=ORG,reason=reason) and not people.calls and not config.calls

@pytest.mark.parametrize('status,name',[(403,'access_denied'),(503,'authorization_unavailable')])
def test_read_denial_and_outage_are_errors_without_scope_disclosure(status,name):
    access=Access();access.error=(status,name);people=People();config=Config();r=request(access,people,config)
    assert r.status_code==status and r.json()['error_id']==name and not people.calls and not config.calls

def test_people_outage_never_becomes_missing_setup():
    people=People();people.error=(503,'dependency_unavailable');r=request(people=people)
    assert r.status_code==503 and r.json()['error_id']=='dependency_unavailable'

@pytest.mark.parametrize('field',['org_id','person_id','employment_id','as_of_date','period','revision','extra','status','has_periods'])
def test_people_adapter_rejects_wrong_identity_date_shape_and_state(field):
    from people_client import PeopleClient
    from transaction_context import Budget
    async def execute():
        p=People();value=await p.read('x',ORG,PERSON,None,EMPLOYEE,'2026-11-08')
        if field in ('org_id','person_id','employment_id'):value[field]=str(uuid4())
        elif field=='as_of_date':value[field]='2026-11-07'
        elif field=='period':value['period']['start_date']='2028-01-01'
        elif field=='revision':value[field]='9223372036854775808'
        elif field=='status':value[field]='found'
        else:value[field]=True
        client=PeopleClient('http://localhost:8192','k'*40,transport=httpx.MockTransport(lambda r:httpx.Response(200,json=value)))
        with pytest.raises(Failure) as error:await client.read('Bearer x',ORG,PERSON,Budget(),EMPLOYEE,'2026-11-08')
        assert error.value.error_id=='dependency_unavailable'
    asyncio.run(execute())

@pytest.mark.parametrize('content',[b'{"status":"found","status":"not_found"}',b'[]',b'x'*65537,b'{"status":NaN}'])
def test_people_adapter_rejects_duplicate_malformed_and_oversized_content(content):
    from people_client import PeopleClient
    from transaction_context import Budget
    async def execute():
        client=PeopleClient('http://localhost:8192','k'*40,transport=httpx.MockTransport(lambda r:httpx.Response(200,content=content)))
        with pytest.raises(Failure):await client.read('Bearer x',ORG,PERSON,Budget())
    asyncio.run(execute())

def test_total_context_deadline_cancels_dependency_without_partial_success(monkeypatch):
    from transaction_context import Budget
    import main
    class ShortBudget(Budget):
        def __init__(self):super().__init__();self.deadline=self.started_at+.03
    class SlowPeople(People):
        async def read(self,*args):await asyncio.sleep(1)
    monkeypatch.setattr(main,'Budget',ShortBudget)
    r=request(people=SlowPeople());assert r.status_code==503 and r.json()['error_id']=='dependency_unavailable'

def chain():
    profile=str(uuid4());return dict(settings=dict(org_id=ORG,default_profile_id=profile,revision=1),assignment=None,profile=dict(org_id=ORG,id=profile,archived_at=None),version=dict(org_id=ORG,profile_id=profile,effective_from='2026-01-01T00:00:00+00:00',effective_until=None,work_timezone='Africa/Johannesburg'))
def test_timezone_explicit_default_override_and_retained_utc_boundaries():
    from work_timezone import resolve
    row=chain();assert resolve(row,ORG,EMPLOYEE,NOW).zone=='Africa/Johannesburg'
    explicit=str(uuid4());row['assignment']=dict(org_id=ORG,employment_id=EMPLOYEE,profile_id=explicit,timezone_override='Pacific/Honolulu',effective_from='2026-01-01T00:00:00Z',effective_until=None)
    row['profile']['id']=explicit;row['version']['profile_id']=explicit
    assert resolve(row,ORG,EMPLOYEE,NOW).zone=='Pacific/Honolulu'
    row['assignment']['timezone_override']='broken/no-such-zone';assert resolve(row,ORG,EMPLOYEE,NOW).notice=='work_timezone_invalid'
    row['assignment']['timezone_override']=None;row['version']['effective_until']=NOW.isoformat();assert resolve(row,ORG,EMPLOYEE,NOW).notice=='work_timezone_invalid'

@pytest.mark.parametrize('broken',['cross_org','archived','missing_explicit','invalid_override','missing_default','missing_version'])
def test_broken_configuration_never_silently_falls_back(broken):
    from work_timezone import resolve
    row=chain()
    if broken=='cross_org':row['profile']['org_id']=str(uuid4())
    elif broken=='archived':row['profile']['archived_at']=NOW.isoformat()
    elif broken=='missing_explicit':row['assignment']=dict(org_id=ORG,employment_id=EMPLOYEE,profile_id=str(uuid4()),timezone_override=None)
    elif broken=='invalid_override':row['assignment']=dict(org_id=ORG,employment_id=EMPLOYEE,profile_id=None,timezone_override='broken/no-such-zone',effective_from='2026-01-01T00:00:00Z',effective_until=None)
    elif broken=='missing_default':row['settings']['default_profile_id']=None
    else:row['version']=None
    assert resolve(row,ORG,EMPLOYEE,NOW).notice==('work_timezone_missing' if broken in ('missing_default','missing_version') else 'work_timezone_invalid')

@pytest.mark.parametrize('zone',['localtime','posixrules'])
def test_host_timezone_files_are_not_named_work_timezones(zone):
    from work_timezone import resolve
    row=chain();row['version']['work_timezone']=zone
    assert resolve(row,ORG,EMPLOYEE,NOW).notice=='work_timezone_invalid'

def test_context_openapi_requires_every_variant_discriminator():
    schemas=create_app(environment={}).openapi()['components']['schemas']
    for name in ('Ready','Setup','Editable','ReadOnly'):
        assert 'status' in schemas[name].get('required',[]),name
