"""Owner seed: contract tests; real PostgreSQL/Access proof is a separate native gate."""
import asyncio,base64,json,time
from datetime import datetime,timezone,timedelta
from uuid import uuid4
import httpx,pytest
from main import create_app
from access_client import AccessClient,Failure
from contracts import Create,Receipt
from keys import Keyring
from transaction_context import WriteError
from command_fingerprint import FingerprintError

ORG=str(uuid4());ACCOUNT=str(uuid4());ACTOR=str(uuid4());OP=str(uuid4());RID=str(uuid4())
KEY='REFERENCE_SECRET_SENTINEL'
KEYS=json.dumps({'first':base64.b64encode(b'k'*32).decode()})

def decision(org=ORG,permission='reference.record.create'):
    return {'account_id':ACCOUNT,'actor_id':ACTOR,'permission':permission,'authorization_scope':{'kind':'organization','org_id':org},'resource_scope':{'kind':'organization','org_id':org},'membership_id':'1','decision_id':str(uuid4()),'checked_at':datetime.now(timezone.utc).isoformat()}

def receipt():return {'result_version':1,'command_type':'reference.record.create','operation_id':OP,'org_id':ORG,'record_id':RID,'created_by_actor_id':ACTOR,'created_at':datetime.now(timezone.utc).isoformat()}

def test_database_session_offset_serializes_and_compares_as_utc():
    from repository import stamp,verified_receipt,document
    from contracts import Record
    from command_fingerprint import create_fingerprint
    from transaction_context import VerifiedContext
    instant=datetime(2026,10,28,15,30,tzinfo=timezone(timedelta(hours=2)))
    assert stamp(instant)=='2026-10-28T13:30:00+00:00'
    ring=Keyring('first',KEYS)
    context=VerifiedContext(ORG,ACCOUNT,ACTOR,'all_write',time.monotonic())
    fingerprint=create_fingerprint(document(context,'x'),key_id='first',key=ring.keys['first'])
    stored={**receipt(),'created_at':stamp(instant)}
    row={'fingerprint_version':fingerprint.version,'fingerprint_algorithm':fingerprint.algorithm,'fingerprint_key_id':fingerprint.key_id,'fingerprint_digest':fingerprint.digest,'result':stored,'record_id':RID,'created_by_actor_id':ACTOR,'created_at':instant}
    assert verified_receipt(row,context,OP,ring.keys)[0]==stored
    assert Record(id=RID,org_id=ORG,label='x',created_by_actor_id=ACTOR,updated_by_actor_id=ACTOR,created_at=stamp(instant),updated_at=stamp(instant)).created_at==stored['created_at']

def test_openapi_publishes_owned_wire_contract():
    schema=create_app(environment={}).openapi()
    create=schema['paths']['/v1/organizations/{org_id}/records']['post']
    body=create['requestBody']['content']['application/json']['schema']
    assert create['requestBody']['required'] and body['additionalProperties'] is False
    assert set(body['required'])=={'operation_id','label'}
    assert body['properties']['label']['maxLength']==80 and body['properties']['label']['minLength']==1
    assert body['properties']['operation_id']['format']=='uuid'
    assert set(create['responses'])=={'200','201','401','403','409','422','500','503'}
    lookup=schema['paths']['/v1/organizations/{org_id}/operations/{operation_id}']['get']
    assert lookup['responses']['200']['content']['application/json']['schema']=={'$ref':'#/components/schemas/Receipt'}
    assert lookup['responses']['202']['content']['application/json']['schema']=={'$ref':'#/components/schemas/Unresolved'}
    for path,methods in schema['paths'].items():
        if not path.startswith('/v1/'):continue
        for operation in methods.values():
            assert operation['security']==[{'ReferenceBearer':[]}]
            for status in ['401','403','422','500','503']:
                assert operation['responses'][status]['content']['application/json']['schema']=={'$ref':'#/components/schemas/ErrorEnvelope'}
    error=schema['components']['schemas']['ErrorEnvelope']
    assert error['additionalProperties'] is False and set(error['properties'])=={'error','error_id','details'}
    assert error['properties']['details']['maxProperties']==0

class Repository:
    def __init__(self):self.calls=[];self.failure=None
    async def run(self,kind,context,budget,**values):
        self.calls.append((kind,context,values))
        if self.failure:raise self.failure
        return (True,receipt()) if kind=='create' else None

def call(method='POST',path=None,body=None,headers=None,change=None,repository=None,exporter=None,raw=None):
    repo=repository or Repository();outbound=[]
    def transport(request):
        value=json.loads(request.content);outbound.append((dict(request.headers),value))
        assert value['authorization_scope']=={'kind':'organization','org_id':ORG}
        data=decision(permission=value['permission'])
        if change is not None:return change(data)
        return httpx.Response(200,json=data)
    app=create_app(repo,AccessClient('http://127.0.0.1:8190',KEY,transport=httpx.MockTransport(transport)),environment={},exporter=exporter)
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as client:
            response=await client.request(method,path or f'/v1/organizations/{ORG}/records',content=raw if raw is not None else json.dumps(body if body is not None else {'operation_id':OP,'label':'Exact Label'}),headers={'Authorization':'Bearer PROVIDER_TOKEN',**(headers or {})})
            await asyncio.sleep(.01)
            return response
    return asyncio.run(run()),repo,outbound

def test_current_authority_and_projection():
    response,repo,outbound=call()
    assert response.status_code==201
    assert set(response.json())=={'result_version','command_type','operation_id','org_id','record_id','created_by_actor_id','created_at'}
    assert response.headers['cache-control']=='private, no-store'
    assert outbound[0][0]['x-service-key']==KEY
    assert outbound[0][0]['authorization']=='Bearer PROVIDER_TOKEN'
    assert outbound[0][1]['permission']=='reference.record.create'
    assert repo.calls[0][1].actor_id==ACTOR
    assert outbound[0][0]['x-trace-id']!=OP

@pytest.mark.parametrize('body',[
    {'operation_id':OP,'label':'x','actor_id':ACTOR},
    {'operation_id':OP.upper(),'label':'x'},
    {'operation_id':'00000000-0000-0000-0000-000000000000','label':'x'},
    {'operation_id':OP,'label':''},{'operation_id':OP,'label':' x'},
    {'operation_id':OP,'label':'é'},{'operation_id':OP,'label':'a'*81},
    {'operation_id':OP,'label':2},{'operation_id':OP,'label':'x','account_id':ACCOUNT},
    {'operation_id':OP,'label':'x','created_at':'2026-01-01T00:00:00Z'},
])
def test_closed_input_refuses_before_mutation(body):
    response,repo,outbound=call(body=body)
    assert response.status_code==422
    assert response.json()['error_id']=='validation_failed'
    assert not repo.calls and not outbound

@pytest.mark.parametrize('raw',[
    '{"operation_id":"'+OP+'","label":"A","label":"B"}',
    json.dumps({'operation_id':OP,'label':'x'})+' '*4096,
    '{"operation_id":"'+OP+'","label":NaN}',
    '[]',
])
def test_raw_duplicate_oversized_and_invalid_json_refuses_before_authority(raw):
    response,repo,outbound=call(raw=raw)
    assert response.status_code==422 and response.json()['error_id']=='validation_failed'
    assert not repo.calls and not outbound

def test_stalled_receive_is_bounded_before_authority():
    repo=Repository();outbound=[]
    def transport(request):outbound.append(True);raise AssertionError('must not authorize')
    app=create_app(repo,AccessClient('http://127.0.0.1:8190',KEY,transport=httpx.MockTransport(transport)),environment={})
    async def stalled():
        yield b'{"operation_id":'
        await asyncio.sleep(4)
        yield b'null}'
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as client:
            started=time.monotonic()
            response=await client.post(f'/v1/organizations/{ORG}/records',headers={'Authorization':'Bearer PROVIDER_TOKEN'},content=stalled())
            elapsed=time.monotonic()-started
            assert response.status_code==422 and response.json()['error_id']=='validation_failed'
            assert 2.8<=elapsed<3.7
    asyncio.run(run());assert not repo.calls and not outbound

@pytest.mark.parametrize('label',['X','x ','A.b_c-d 0','a'*80])
def test_exact_labels(label):assert Create(operation_id=OP,label=label).label==label

@pytest.mark.parametrize('change',[
    lambda d:{**d,'account_id':str(uuid4()).upper()},
    lambda d:{**d,'actor_id':'00000000-0000-0000-0000-000000000000'},
    lambda d:{**d,'person_id':str(uuid4())},
    lambda d:{**d,'membership_id':'0'},
    lambda d:{**d,'permission':'reference.account.read'},
    lambda d:{**d,'resource_scope':{'kind':'organization','org_id':str(uuid4())}},
    lambda d:{**d,'checked_at':'2026-01-01T00:00:00'},
])
def test_unverified_decisions_never_reach_database(change):
    response,repo,_=call(change=lambda d:httpx.Response(200,json=change(d)))
    assert response.status_code==503 and response.json()['error_id']=='authorization_unavailable'
    assert not repo.calls

@pytest.mark.parametrize('status,name',[(401,'authentication_required'),(403,'access_denied'),(403,'service_access_denied'),(409,'identity.actor_setup_required'),(503,'authorization_unavailable')])
def test_safe_access_errors(status,name):
    response,repo,_=call(change=lambda _:httpx.Response(status,json={'error_id':name,'error':'safe','details':{}}))
    assert response.status_code==status and response.json()=={'error_id':name,'error':'Request could not be completed','details':{}}
    assert not repo.calls

def test_exact_legacy_unknown_caller_denial_is_mapped_without_authority():
    response,repo,_=call(change=lambda _:httpx.Response(403,json={'detail':{'code':'service_access_denied'}}))
    assert response.status_code==403 and response.json()=={'error_id':'service_access_denied','error':'Request could not be completed','details':{}}
    assert not repo.calls

@pytest.mark.parametrize('status,body',[(200,{'detail':{'code':'service_access_denied'}}),(403,{'detail':{'code':'access_denied'}}),(403,{'detail':{'code':'service_access_denied','extra':True}})])
def test_other_legacy_shapes_cannot_establish_or_classify_authority(status,body):
    response,repo,_=call(change=lambda _:httpx.Response(status,json=body))
    assert response.status_code==503 and response.json()['error_id']=='authorization_unavailable'
    assert not repo.calls

@pytest.mark.parametrize('kind,name,status',[('create','operation_payload_mismatch',409),('create','operation_busy',409),('create','outcome_unresolved',503),('create','operation_verification_unavailable',503),('create','execution_timeout',503),('create','authorization_observation_expired',503),('create','SECRET_SQL_SENTINEL',500)])
def test_safe_owner_errors(kind,name,status):
    repo=Repository();repo.failure=WriteError(name)
    response,_,_=call(repository=repo)
    assert response.status_code==status
    assert 'SECRET' not in response.text and KEY not in response.text


def test_lookup_absent_is_unresolved_and_read_uses_current_read():
    response,_,outbound=call('GET',f'/v1/organizations/{ORG}/operations/{OP}')
    assert response.status_code==202 and response.json()=={'status':'unresolved','operation_id':OP}
    assert outbound[0][1]['permission']=='reference.record.create'
    response,_,outbound=call('GET',f'/v1/organizations/{ORG}/records/{RID}')
    assert response.status_code==404 and response.json()['error_id']=='record_not_found'
    assert outbound[0][1]['permission']=='reference.record.read'


def test_diagnostic_failure_does_not_change_success():
    events=[]
    async def exporter(fields):events.append(fields);raise RuntimeError('SECRET_EXPORTER')
    response,_,_=call(exporter=exporter)
    assert response.status_code==201 and events
    assert set(events[0])=={'event','trace_id','operation_id'}

def test_stalled_diagnostics_cancel_within_bound_after_success():
    async def run():
        stopped=asyncio.Event()
        async def exporter(fields):
            try:await asyncio.sleep(2)
            finally:stopped.set()
        app=create_app(Repository(),AccessClient('http://127.0.0.1:8190',KEY,transport=httpx.MockTransport(lambda request:httpx.Response(200,json=decision()))),environment={},exporter=exporter)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as client:
            started=time.monotonic()
            response=await client.post(f'/v1/organizations/{ORG}/records',headers={'Authorization':'Bearer PROVIDER_TOKEN'},json={'operation_id':OP,'label':'x'})
            assert response.status_code==201 and time.monotonic()-started<.15
            await asyncio.wait_for(stopped.wait(),.4)
            assert .18<=time.monotonic()-started<.5
    asyncio.run(run())

@pytest.mark.parametrize('raw',[
    '{}','[]','{"first":"bad"}',
    '{"first":"'+base64.b64encode(b'x'*31).decode()+'"}',
    '{"first":"'+base64.b64encode(b'x'*32).decode()+'","first":"'+base64.b64encode(b'x'*32).decode()+'"}',
])
def test_bad_keyrings_fail_closed(raw):
    with pytest.raises(FingerprintError,match='operation_verification_unavailable'):Keyring('first',raw)

def test_keyring_explicit_active_and_redaction():
    ring=Keyring('first',KEYS)
    assert ring.active=='first' and len(ring.keys['first'])==32
    assert 'redacted' in repr(ring)
    with pytest.raises(FingerprintError):Keyring('missing',KEYS)

def test_cancelled_transport_closes_before_stalled_cleanup(monkeypatch):
    from repository import Repository as OwnerRepository
    from transaction_context import Budget,VerifiedContext
    finished=[]
    class Driver:
        class Raw:
            def finish(self):finished.append(True)
        pgconn=Raw()
        async def close(self):await asyncio.sleep(2)
    async def connect(*args,**kwargs):return Driver()
    monkeypatch.setattr('repository.psycopg.AsyncConnection.connect',connect)
    repo=OwnerRepository('postgresql+psycopg://reference_runtime:SECRET@127.0.0.1:55582/fixture',Keyring('first',KEYS))
    async def slow(*args):await asyncio.sleep(2)
    repo.local=slow
    async def run():
        budget=__import__('transaction_context').Budget();budget.deadline=time.monotonic()+.02
        context=__import__('transaction_context').VerifiedContext(ORG,ACCOUNT,ACTOR,'all_write',time.monotonic())
        start=time.monotonic()
        with pytest.raises(WriteError,match='outcome_unresolved'):await repo.run('create',context,budget,OP,'x')
        assert time.monotonic()-start<.3
    asyncio.run(run());assert finished
