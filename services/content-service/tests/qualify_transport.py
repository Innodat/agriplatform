"""Actual HTTP/race/large/frozen-container proof on the guarded Leave fixture only.

Inputs are private JSON files. No service starts or arbitrary URLs. The operator owns
fixture/API/container setup; every proof reserves durable evidence before mutations.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from uuid import UUID,uuid4
from urllib.parse import urlsplit,urlunsplit
import httpx
import psycopg
from sqlalchemy import create_engine
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'services/content-service'),str(ROOT/'services/access/tests')]
from identity_native_guard import guard,RUN
from qualify_owned import read_private,validate_case,validate_fixture,url_for
from native_evidence import Evidence


def binding(args):
    guard()
    if args.api not in ('http://127.0.0.1:55686','http://127.0.0.1:55687'):
        raise ValueError('transport_api_binding_invalid')
    fixture=read_private(args.fixture);validate_fixture(fixture)
    case=fixture['cases']['native'];validate_case(case)
    auth=read_private(args.auth)
    for field in ('actor','account'):UUID(auth[field])
    if not isinstance(auth['key'],str) or not auth['key'].isascii() or not auth['key']:raise ValueError('transport_auth_invalid')
    storage=read_private(args.storage)
    env=storage['env']
    # Endpoint never comes from the private document or caller's environment.
    os.environ.update(CONTENT_BUCKET='content-read-private',CONTENT_S3_ENDPOINT='http://127.0.0.1:55685/s3',CONTENT_S3_REGION='local',
                      CONTENT_S3_ACCESS_KEY=env['S3_PROTOCOL_ACCESS_KEY_ID'],CONTENT_S3_SECRET_KEY=env['S3_PROTOCOL_ACCESS_KEY_SECRET'])
    headers={'X-Service-Key':auth['key'],'X-Initiator-Actor-Id':str(uuid4()),'X-Initiator-Account-Id':auth['account'],'X-Operation-Id':str(uuid4())}
    return case,auth,headers


def frozen_container(name,image):
    if not re.fullmatch(r'content-read-api-88a737ddad7b(?:-[a-z0-9-]{1,32})?',name or '') or not re.fullmatch(r'sha256:[0-9a-f]{64}',image or ''):
        raise ValueError('transport_container_binding_invalid')
    info=json.loads(subprocess.check_output(['docker','inspect',name],stderr=subprocess.DEVNULL))[0]
    host=info['HostConfig']
    if (info['Image']!=image or info['State']['Running'] is not True or info['Config']['User']!='65532:65532'
        or info['Config']['Labels'].get('agri.leave.run')!=RUN or host['ReadonlyRootfs'] is not True
        or 'ALL' not in host['CapDrop'] or 'no-new-privileges:true' not in host['SecurityOpt']
        or info['NetworkSettings']['Ports'].get('8000/tcp')!=[{'HostIp':'127.0.0.1','HostPort':'55687'}]):
        raise ValueError('transport_container_binding_invalid')
    mount=[m for m in info['Mounts'] if m['Destination']=='/run/secrets/content-service-policy.json']
    if len(mount)!=1 or mount[0]['RW']:raise ValueError('transport_policy_mount_invalid')
    result=subprocess.run(['docker','exec',name,'python','-c',
      "import os;from pathlib import Path;from service_policy import ServicePolicy;assert os.geteuid()==65532;ServicePolicy.load('/run/secrets/content-service-policy.json');assert not Path('/srv/adoption.py').exists()"],capture_output=True,timeout=10)
    if result.returncode:raise ValueError('transport_frozen_runtime_invalid')
    return info


def upload_target(value):
    parts=urlsplit(value)
    if parts.scheme!='http' or parts.username or parts.password or parts.fragment:
        raise ValueError('transport_upload_binding_invalid')
    if parts.hostname=='127.0.0.1' and parts.port==55685:return value,{}
    if parts.hostname=='content-storage-88a737ddad7b' and parts.port==5000:
        # The same guarded provider, reached through its loopback publication. Preserve
        # the signed authority exactly; production URLs are never rewritten this way.
        return urlunsplit(parts._replace(netloc='127.0.0.1:55685')),{'Host':'content-storage-88a737ddad7b:5000'}
    raise ValueError('transport_upload_binding_invalid')


def create(client,base,headers,owner,data,evidence):
    digest=hashlib.sha256(data).hexdigest()
    evidence.record({'event':'object_planned','sha256':digest,'size':len(data),'operation_id':headers['X-Operation-Id']})
    r=client.post(base+'/v2/objects',headers=headers,json={'owner':owner,'sha256':digest,'size':len(data),'media_type':'application/pdf'})
    assert r.status_code==200,('create',r.status_code)
    item=r.json();UUID(item['id'])
    evidence.record({'event':'object_resolved','id':item['id'],'state':item['state']})
    if item['state']=='pending':
        # Upload URL is received from the approved local API; still bind its byte target.
        target,host=upload_target(item['url'])
        assert client.put(target,content=data,headers={'Content-Type':'application/pdf',**host}).status_code==200
    return item,base+'/v2/objects/'+item['id']


def assert_read_attribution(rows,identity,operation,executor,actor,account):
    assert actor!=executor, 'initiator must be distinct from service executor'
    assert sorted(row['event_type'] for row in rows)==['read_completed','read_requested','read_started']
    for row in rows:
        assert row['content_id']==identity
        assert (row['operation_id'],row['executor_actor_id'],row['initiator_actor_id'],row['initiator_account_id'])==(operation,executor,actor,account)


def read_attribution(args,headers,identity):
    from psycopg.rows import dict_row
    case=read_private(args.fixture)['cases']['native'];validate_case(case)
    admin=read_private(args.admin_file)['admin_url'].replace('postgresql+psycopg:','postgresql:')
    url_for(admin,'postgres','content_migrator','binding-check')
    admin=urlunsplit(urlsplit(admin)._replace(path='/'+case['database']))
    operation=UUID(headers['X-Operation-Id']);executor=UUID(read_private(args.auth)['actor'])
    actor=UUID(headers['X-Initiator-Actor-Id']);account=UUID(headers['X-Initiator-Account-Id'])
    deadline=time.monotonic()+5
    with psycopg.connect(admin,row_factory=dict_row,autocommit=True,connect_timeout=5) as connection:
        while True:
            rows=connection.execute("""SELECT content_id,event_type,executor_actor_id,initiator_actor_id,initiator_account_id,operation_id
              FROM content.owned_events WHERE content_id=%s AND operation_id=%s AND event_type IN ('read_requested','read_started','read_completed','read_failed')""",(identity,operation)).fetchall()
            if len(rows)>=3:break
            assert time.monotonic()<deadline, 'read observations did not persist'
            time.sleep(.05)
    assert_read_attribution(rows,identity,operation,executor,actor,account)


def http_proof(client,args,headers,ev):
    owner={'application_id':'pts','kind':'application'};data=b'%PDF-1.7\n'+str(uuid4()).encode()
    item,path=create(client,args.api,headers,owner,data,ev)
    assert client.get(path+'/bytes',params=owner,headers=headers).status_code==409
    pending=client.head(path+'/bytes',params=owner,headers=headers)
    assert pending.status_code==409 and not pending.content and pending.headers['x-content-error-id']=='content.not_ready'
    from client import ContentClient,ContentError
    import asyncio
    async def typed_head():
        reader=ContentClient(args.api,headers['X-Service-Key'],'pts')
        try:
            async with reader.read(item['id'],owner,account_id=headers['X-Initiator-Account-Id'],actor_id=headers['X-Initiator-Actor-Id'],operation_id=uuid4(),method='HEAD'):pass
        except ContentError as failure:assert (failure.status,failure.error_id)==(409,'content.not_ready')
        else:raise AssertionError('typed pending HEAD unexpectedly succeeded')
    asyncio.run(typed_head())
    unknown=client.get(args.api+'/v2/unknown')
    assert unknown.status_code==404 and unknown.json()['error_id']==unknown.headers['x-content-error-id']=='content.request_failed'
    wrong_method=client.put(path)
    assert wrong_method.status_code==405 and wrong_method.json()['error_id']=='content.request_failed' and 'GET' in wrong_method.headers['allow']
    assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==200
    read_headers=dict(headers,**{'X-Operation-Id':str(uuid4())})
    r=client.get(path+'/bytes',params=owner,headers=read_headers)
    read_attribution(args,read_headers,item['id'])
    assert r.status_code==200 and r.content==data and r.headers['cache-control']=='private, no-store'
    assert 'location' not in r.headers
    cases=[('bytes=0-4',None,206,data[:5],'bytes 0-4/'+str(len(data))),('bytes=5-',None,206,data[5:],'bytes 5-'+str(len(data)-1)+'/'+str(len(data))),
      ('bytes=-3',None,206,data[-3:],'bytes '+str(len(data)-3)+'-'+str(len(data)-1)+'/'+str(len(data))),
      ('bytes=999-',None,416,None,'bytes */'+str(len(data))),('bytes=0-1,3-4',None,400,None,None),
      ('bytes=0-4','"wrong"',200,data,None),('bytes=0-4',r.headers['etag'],206,data[:5],'bytes 0-4/'+str(len(data)))]
    for value,condition,status,expected,content_range in cases:
        selected=dict(headers,Range=value)
        if condition:selected['If-Range']=condition
        response=client.get(path+'/bytes',params=owner,headers=selected);assert response.status_code==status
        assert response.headers.get('content-range')==content_range
        if expected is not None:assert response.content==expected and int(response.headers['content-length'])==len(expected)
    head_headers=dict(headers,Range='bytes=0-4',**{'X-Operation-Id':str(uuid4())})
    head=client.head(path+'/bytes',params=owner,headers=head_headers)
    read_attribution(args,head_headers,item['id'])
    assert head.status_code==200 and not head.content and int(head.headers['content-length'])==len(data)
    for selected,status in [({},403),({**{k.encode():v.encode() for k,v in headers.items()},b'X-Service-Key':b'\xe9'},403)]:
        assert client.get(path+'/bytes',params=owner,headers=selected).status_code==status
    assert client.get(path+'/bytes',params=dict(owner,application_id='leave'),headers=headers).status_code==403
    assert client.get(path+'/bytes',params={'application_id':'pts','kind':'account','account_id':str(uuid4())},headers=headers).status_code==404
    assert client.post(args.api+'/v1/objects/'+item['id']+'/read',headers={'X-Org-Id':str(uuid4())}).status_code==410
    target,host=upload_target(item['url'])
    assert client.put(target,content=b'changed',headers={'Content-Type':'application/pdf',**host}).status_code==200
    assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==200
    assert client.get(path+'/bytes',params=owner,headers=headers).content==data
    return {'typed_bodyless_head_error':True,'canonical_router_errors':True,'persisted_get_head_attribution':True,'distinct_executor_initiator':True,'http_ranges':len(cases),'head':True,'owner_denials':True,'staging_replay_fixed':True,'content_id':item['id']}


def recovery_proof(client,args,case,auth,headers,ev):
    from contracts import Owner
    from adoption import reconcile_finalization
    from provider import Storage
    owner={'application_id':'pts','kind':'application'}
    admin=read_private(args.admin_file)['admin_url'].replace('postgresql+psycopg:','postgresql:')
    url_for(admin,'postgres','content_migrator','binding-check')
    admin=urlunsplit(urlsplit(admin)._replace(path='/'+case['database']))
    data=b'%PDF-1.7\n'+str(uuid4()).encode();item,path=create(client,args.api,headers,owner,data,ev)
    barrier=threading.Barrier(8)
    def finalize(_):
        barrier.wait();return httpx.post(path+'/finalize',headers=dict(headers,**{'X-Operation-Id':str(uuid4())}),json={'owner':owner},timeout=30,trust_env=False).status_code
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:statuses=list(pool.map(finalize,range(8)))
    assert 200 in statuses and set(statuses)<={200,409}
    with psycopg.connect(admin) as db:assert db.execute("SELECT count(*) FROM content.owned_events WHERE content_id=%s AND event_type='finalized'",(item['id'],)).fetchone()[0]==1
    other=b'%PDF-1.7\n'+str(uuid4()).encode();item,path=create(client,args.api,headers,owner,other,ev)
    ev.record({'event':'failure_trigger_planned','database':case['database'],'trigger':'fixture_publication_failure'})
    with psycopg.connect(admin) as db:
        db.execute("CREATE FUNCTION content.fixture_publication_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.event_type='finalized' THEN RAISE EXCEPTION 'fixture_publication_failure'; END IF;RETURN NEW;END $$")
        db.execute('CREATE TRIGGER fixture_publication_failure BEFORE INSERT ON content.owned_events FOR EACH ROW EXECUTE FUNCTION content.fixture_publication_failure()')
    try:assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==503
    finally:
        with psycopg.connect(admin) as db:db.execute('DROP TRIGGER fixture_publication_failure ON content.owned_events');db.execute('DROP FUNCTION content.fixture_publication_failure()')
        ev.record({'event':'failure_trigger_removed'})
    with psycopg.connect(admin) as db:
        row=db.execute('SELECT state,claim_id,provider_key FROM content.owned_objects WHERE id=%s',(item['id'],)).fetchone();assert row[0]=='finalizing' and row[2] is None
        assert db.execute("SELECT count(*) FROM content.owned_events WHERE content_id=%s AND event_type='finalized'",(item['id'],)).fetchone()[0]==0
    # HTTP finalizer returned; this isolated API is the sole executor and cannot retake a claim.
    storage=Storage()
    def never_copy(*a,**k):raise AssertionError('recovery_recopied_candidate')
    storage.client.copy_object=never_copy
    db=create_engine(case['urls']['content_migrator'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
    recovery_operation=uuid4();recovery_evidence=hashlib.sha256(json.dumps({'id':item['id'],'claim':str(row[1]),'candidate':'retained'},sort_keys=True).encode()).hexdigest()
    ev.record({'event':'publication_recovery_planned','id':item['id'],'claim':str(row[1]),'operation_id':str(recovery_operation),'evidence_sha256':recovery_evidence})
    ready=reconcile_finalization(db,storage,Owner(**owner),item['id'],row[1],auth['actor'],recovery_operation,recovery_evidence,executor_stopped=True)
    assert ready['state']=='ready' and client.get(path+'/bytes',headers=headers,params=owner).content==other
    ev.record({'event':'selected_candidate_delete_planned','content_id':item['id'],'claim_id':str(row[1])})
    storage.client.delete_object(Bucket=storage.bucket,Key=ready['provider_key'])
    denied=client.get(path+'/bytes',headers=headers,params=owner)
    assert denied.status_code==503 and denied.json()['error_id']=='content.provider_unavailable'
    terminal=terminal_proof(client,args,case,auth,headers,ev,admin,db)
    db.dispose()
    return {'terminal_recovery':terminal,'race_statuses':statuses,'one_finalized_event':True,'publication_rollback':True,'same_candidate_no_copy':True,'missing_provider_503':True}


def terminal_proof(client,args,case,auth,headers,ev,admin,migration_db):
    from contracts import Owner,CreateContent
    from repository import Repository
    from service_policy import Caller
    from adoption import fail_finalization,reconcile_finalization
    from provider import Storage
    owner=Owner(application_id='pts',kind='application');caller=Caller('pts',UUID(auth['actor']),frozenset(),frozenset())
    runtime_db=create_engine(case['urls']['content_runtime'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
    repo=Repository(runtime_db);data=b'%PDF-1.7\n'+str(uuid4()).encode()
    body=CreateContent(owner=owner,sha256=hashlib.sha256(data).hexdigest(),size=len(data),media_type='application/pdf')
    row=repo.create(body,caller,uuid4());identity=row['id'];_,claim=repo.claim(owner,caller,identity,uuid4());operation=uuid4()
    digest=hashlib.sha256(json.dumps({'id':identity,'claim':str(claim),'observation':'no candidate; sole claim call returned'},sort_keys=True).encode()).hexdigest()
    ev.record({'event':'terminal_recovery_planned','id':identity,'claim':str(claim),'operation_id':str(operation),'evidence_sha256':digest})
    values=(owner,identity,claim,auth['actor'],operation,digest)
    try:fail_finalization(migration_db,*values)
    except ValueError:pass
    else:raise AssertionError('stopped_confirmation_not_required')
    try:fail_finalization(runtime_db,*values,executor_stopped=True)
    except ValueError:pass
    else:raise AssertionError('runtime_terminal_recovery_permitted')
    try:reconcile_finalization(migration_db,Storage(),*values,executor_stopped=True)
    except Exception:pass
    else:raise AssertionError('missing_candidate_published')
    assert repo.get(owner,caller,identity)['state']=='finalizing'
    ev.record({'event':'terminal_event_failure_trigger_planned','trigger':'fixture_recovery_failure'})
    with psycopg.connect(admin) as db:
        db.execute("CREATE FUNCTION content.fixture_recovery_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.event_type LIKE 'finalization_recovery_failed:%' THEN RAISE EXCEPTION 'fixture_recovery_failure'; END IF;RETURN NEW;END $$")
        db.execute('CREATE TRIGGER fixture_recovery_failure BEFORE INSERT ON content.owned_events FOR EACH ROW EXECUTE FUNCTION content.fixture_recovery_failure()')
    try:
        try:fail_finalization(migration_db,*values,executor_stopped=True)
        except Exception:pass
        else:raise AssertionError('event_failure_ignored')
        assert repo.get(owner,caller,identity)['state']=='finalizing'
        with psycopg.connect(admin) as db:assert db.execute('SELECT count(*) FROM content.owned_events WHERE operation_id=%s',(operation,)).fetchone()[0]==0
    finally:
        with psycopg.connect(admin) as db:db.execute('DROP TRIGGER fixture_recovery_failure ON content.owned_events');db.execute('DROP FUNCTION content.fixture_recovery_failure()')
        ev.record({'event':'terminal_event_failure_trigger_removed'})
    assert fail_finalization(migration_db,*values,executor_stopped=True)['state']=='failed'
    assert fail_finalization(migration_db,*values,executor_stopped=True)['state']=='failed'
    try:fail_finalization(migration_db,owner,identity,claim,auth['actor'],operation,'f'*64,executor_stopped=True)
    except ValueError:pass
    else:raise AssertionError('changed_evidence_accepted')
    with psycopg.connect(admin) as db:
        result=db.execute('SELECT claim_id,state FROM content.owned_objects WHERE id=%s',(identity,)).fetchone();assert result==(claim,'failed')
        result=db.execute('SELECT event_type,executor_actor_id FROM content.owned_events WHERE operation_id=%s',(operation,)).fetchall();assert result==[('finalization_recovery_failed:sha256:'+digest,UUID(auth['actor']))]
    replacement=repo.create(body,caller,uuid4());assert replacement['id']!=identity
    try:repo.publish(owner,caller,identity,claim,{'bucket':'fixture','key':'unused','etag':'"unused"'},uuid4())
    except Exception:pass
    else:raise AssertionError('failed_identity_published')
    assert repo.get(owner,caller,identity)['state']=='failed'
    runtime_db.dispose()
    return {'runtime_denied':True,'missing_candidate_not_published':True,'event_failure_rollback':True,'exact_retry_resolved':True,'evidence_conflict_denied':True,'dedup_replacement':True,'old_identity_retained':True}


def legacy_proof(args,fixture,ev):
    import importlib.util
    import pytest
    case=fixture['cases']['previous'];validate_case(case)
    admin=read_private(args.admin_file)['admin_url'].replace('postgresql+psycopg:','postgresql:')
    url_for(admin,'postgres','content_migrator','binding-check')
    admin=urlunsplit(urlsplit(admin)._replace(path='/'+case['database']))
    ev.record({'event':'legacy_characterization_planned','database':case['database']})
    sys.path.insert(0,str(ROOT))
    spec=importlib.util.spec_from_file_location('retained_legacy_content_tests',ROOT/'apps/pts/tests/test_services.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    def engine(url):
        role=urlsplit(url).username
        selected=admin if role=='postgres' else case['urls'][role].replace('postgresql:','postgresql+psycopg:')
        return create_engine(selected,hide_parameters=True)
    module.engine=engine
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv('PTS_TEST_DATABASE_URL','postgresql+psycopg://postgres:pts-disposable@127.0.0.1:55582/'+case['database'])
        module.test_s3_sealed_identity_ignores_replayed_staging()
        module.test_finalized_audit_is_atomic_and_failed_identity_can_be_replaced(patch)
    return {'passed':2,'legacy_sealing_and_atomic_finalization':True}


def rss(pid):
    for line in Path('/proc/'+str(pid)+'/status').read_text().splitlines():
        if line.startswith('VmRSS:'):return int(line.split()[1])*1024
    raise ValueError('transport_rss_unavailable')


def prove_capacity_recovery(client,path,headers,owner,ev):
    accounts=[headers['X-Initiator-Account-Id'],*[str(uuid4()) for _ in range(7)]]
    pair=[dict(headers,**{'X-Initiator-Account-Id':accounts[0]}) for _ in range(2)]
    all_slots=[dict(headers,**{'X-Initiator-Account-Id':account}) for account in accounts for _ in range(2)]
    ev.record({'event':'capacity_disconnect_plan','affected_accounts':accounts,'initial_streams':18,'reacquire_streams':18})
    def batch(selected,phase,retry=False):
        # Each serial upstream preflight may use its declared30s budget. The
        # first held response remains within its900s whole-response ceiling.
        deadline=time.monotonic()+len(selected)*30+10
        while True:
            contexts=[];admitted=True
            try:
                for values in selected:
                    if time.monotonic()>=deadline:
                        ev.record({'event':'capacity_batch_deadline','phase':phase,'admitted':len(contexts)})
                        raise AssertionError('full capacity did not recover')
                    request_started=time.monotonic()
                    context=client.stream('GET',path,headers=values,params=owner,timeout=30)
                    response=context.__enter__();contexts.append(context)
                    ev.record({'event':'capacity_admission','phase':phase,'index':len(contexts),'status':response.status_code,'duration_ms':round((time.monotonic()-request_started)*1000)})
                    if response.status_code!=200:
                        assert retry and response.status_code==429, 'unexpected capacity response'
                        admitted=False;break
                if admitted:
                    # Pair probe has14free global slots, so this denial establishes
                    # its account limit independently; full batch establishes global.
                    assert client.get(path,headers=selected[0],params=owner,timeout=5).status_code==429
                    if len(selected)==16:
                        assert client.get(path,headers=dict(headers,**{'X-Initiator-Account-Id':str(uuid4())}),params=owner,timeout=5).status_code==429
                    ev.record({'event':'capacity_batch_held','phase':phase,'streams':len(selected)})
                    return
            finally:
                for context in contexts:context.__exit__(None,None,None)
            assert time.monotonic()<deadline, 'full capacity did not recover'
            time.sleep(.1)
    batch(pair,'initial_account')
    batch(pair,'same_account_reacquired',retry=True)
    batch(all_slots,'initial_global',retry=True)
    batch(all_slots,'same_accounts_full_global_reacquired',retry=True)
    return {'cancelled_streams':36,'initial_disconnected_streams':18,'reacquired_account_slots':2,
            'reacquired_global_slots':16,'affected_accounts':8,'capacity_recovered':True}


def large_proof(client,args,headers,pid,ev):
    owner={'application_id':'pts','kind':'application'};size=128*1024*1024
    # Unique content per execution; retained failed runs never poison a later proof.
    prefix=b'%PDF-1.7\n'+str(uuid4()).encode();chunk=prefix+b'x'*(1024*1024-len(prefix));digest=hashlib.sha256()
    for _ in range(128):digest.update(chunk)
    ev.record({'event':'large_object_planned','sha256':digest.hexdigest(),'size':size})
    r=client.post(args.api+'/v2/objects',headers=headers,json={'owner':owner,'sha256':digest.hexdigest(),'size':size,'media_type':'application/pdf'});assert r.status_code==200
    item=r.json();UUID(item['id']);ev.record({'event':'object_resolved','id':item['id']})
    target,host=upload_target(item['url'])
    assert client.put(target,content=(chunk for _ in range(128)),headers={'Content-Type':'application/pdf','Content-Length':str(size),**host}).status_code==200
    path=args.api+'/v2/objects/'+item['id'];assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==200
    before=rss(pid);peak=before;total=0;actual=hashlib.sha256();start=time.monotonic()
    with client.stream('GET',path+'/bytes',headers=headers,params=owner) as stream:
        assert stream.status_code==200
        for block in stream.iter_bytes(1024*1024):
            total+=len(block);actual.update(block);peak=max(peak,rss(pid));time.sleep(1)
    elapsed=time.monotonic()-start
    assert total==size and actual.hexdigest()==digest.hexdigest() and elapsed>=120
    assert peak-before<64*1024*1024
    ev.record({'event':'large_transfer_measured','bytes':total,'seconds':round(elapsed,3),'rss_growth':peak-before,'sha256_verified':True})
    capacity=prove_capacity_recovery(client,path+'/bytes',headers,owner,ev)
    return {'bytes':total,'seconds':round(elapsed,3),'rss_before':before,'rss_peak':peak,'rss_growth':peak-before,'sha256_verified':True,**capacity,'content_id':item['id']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('proof',choices=['http','recovery','large','container','legacy'])
    for name in ('api','fixture','auth','storage','evidence'):p.add_argument('--'+name,required=True)
    p.add_argument('--admin-file');p.add_argument('--container');p.add_argument('--image-id');args=p.parse_args()
    try:
        case,auth,headers=binding(args);info=None
        if args.api.endswith(':55687') or args.proof=='container':
            if not args.api.endswith(':55687'):raise ValueError('transport_container_api_invalid')
            info=frozen_container(args.container,args.image_id)
        if args.proof in ('http','container','recovery','legacy') and not args.admin_file:raise ValueError('transport_admin_required')
        if args.admin_file:url_for(read_private(args.admin_file)['admin_url'],'postgres','content_migrator','binding-check')
        pid=info['State']['Pid'] if info else auth['pid']
        if args.proof=='large' and not info:
            # Match the selected host process before measuring memory.
            command=Path('/proc/'+str(pid)+'/cmdline').read_bytes()
            if b'uvicorn' not in command or b'55686' not in command:raise ValueError('transport_pid_binding_invalid')
        ev=Evidence(args.evidence,{'run':RUN,'database':case['database'],'api':args.api,'image_id':info['Image'] if info else None})
        try:
            with httpx.Client(timeout=180,trust_env=False) as client:
                if args.proof in ('http','container'):result=http_proof(client,args,headers,ev)
                elif args.proof=='recovery':result=recovery_proof(client,args,case,auth,headers,ev)
                elif args.proof=='legacy':result=legacy_proof(args,read_private(args.fixture),ev)
                else:result=large_proof(client,args,headers,pid,ev)
            ev.finish({'proof':args.proof,'results':result,'image_id':info['Image'] if info else None})
        finally:ev.close()
    except Exception as failure:
        import traceback
        local=[frame.lineno for frame in traceback.extract_tb(failure.__traceback__) if frame.filename==__file__]
        print(json.dumps({'code':'content_transport_failed','line':local[-1] if local else None}))
        raise SystemExit('content_transport_failed_requires_reconciliation') from None
    print('content_transport_qualified')


if __name__=='__main__':main()
