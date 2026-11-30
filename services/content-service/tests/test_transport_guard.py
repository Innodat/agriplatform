from pathlib import Path
from types import SimpleNamespace
import json
import pytest
import qualify_transport as driver
from native_evidence import Evidence


def test_foreign_api_rejected_before_private_inputs(monkeypatch):
    monkeypatch.setattr(driver,'guard',lambda:None)
    monkeypatch.setattr(driver,'read_private',lambda p:pytest.fail('private input touched'))
    with pytest.raises(ValueError,match='transport_api_binding_invalid'):
        driver.binding(SimpleNamespace(api='http://127.0.0.1:55482',fixture='unread'))


def test_evidence_retains_partial_inventory_and_refuses_overwrite(tmp_path):
    path=tmp_path/'proof.json';proof=Evidence(path,{'database':'scratch'})
    proof.record({'event':'object_resolved','id':'selected-id'});proof.close()
    assert json.loads(path.read_text())['complete'] is False
    assert 'selected-id' in Path(str(path)+'.journal').read_text()
    with pytest.raises(FileExistsError):Evidence(path)
    assert 'selected-id' in Path(str(path)+'.journal').read_text()


def test_container_binding_rejects_unrelated_name_before_docker(monkeypatch):
    monkeypatch.setattr(driver.subprocess,'check_output',lambda *a,**k:pytest.fail('unrelated Docker inspection'))
    with pytest.raises(ValueError):driver.frozen_container('kdg','sha256:'+'a'*64)


def test_evidence_missing_parent_fails_before_mutation(tmp_path):
    with pytest.raises(FileNotFoundError):Evidence(tmp_path/'missing'/'proof.json')


def test_signed_upload_mapping_preserves_signature_host_and_rejects_foreign_target():
    target,headers=driver.upload_target('http://content-storage-88a737ddad7b:5000/s3/bucket/key?signature=sentinel')
    assert target=='http://127.0.0.1:55685/s3/bucket/key?signature=sentinel'
    assert headers=={'Host':'content-storage-88a737ddad7b:5000'}
    for value in ('http://foreign:5000/s3/key','https://example.com/key','http://user:secret@127.0.0.1:55685/key'):
        with pytest.raises(ValueError):driver.upload_target(value)


def test_attribution_oracle_rejects_dropped_or_confused_identities():
    from uuid import uuid4
    identity=str(uuid4());operation,executor,actor,account=[uuid4() for _ in range(4)]
    rows=[{'content_id':identity,'event_type':name,'executor_actor_id':executor,'initiator_actor_id':actor,'initiator_account_id':account,'operation_id':operation} for name in ('read_requested','read_started','read_completed')]
    driver.assert_read_attribution(rows,identity,operation,executor,actor,account)
    for field in ('initiator_actor_id','initiator_account_id','executor_actor_id','operation_id'):
        corrupted=[dict(row) for row in rows];corrupted[1][field]=None
        with pytest.raises(AssertionError):driver.assert_read_attribution(corrupted,identity,operation,executor,actor,account)


@pytest.mark.parametrize('leak',[False,True])
def test_full_capacity_oracle_detects_one_leaked_global_permit(monkeypatch,leak):
    from uuid import uuid4
    active={};clock=[0.0];leaked=[False];global_batches=[0]
    def now():clock[0]+=.1;return clock[0]
    monkeypatch.setattr(driver.time,'monotonic',now);monkeypatch.setattr(driver.time,'sleep',lambda seconds:None)
    class Context:
        def __init__(self,account):self.account=account;self.acquired=False
        def __enter__(self):
            okay=sum(active.values())<16 and active.get(self.account,0)<2
            if okay:
                active[self.account]=active.get(self.account,0)+1;self.acquired=True
                if sum(active.values())==16:global_batches[0]+=1
            return SimpleNamespace(status_code=200 if okay else 429)
        def __exit__(self,*args):
            if self.acquired:
                if leak and global_batches[0] and not leaked[0]:leaked[0]=True
                else:active[self.account]-=1
    class Client:
        def stream(self,method,path,headers,**kwargs):return Context(headers['X-Initiator-Account-Id'])
        def get(self,path,headers,**kwargs):
            okay=sum(active.values())<16 and active.get(headers['X-Initiator-Account-Id'],0)<2
            return SimpleNamespace(status_code=200 if okay else 429)
    class Journal:
        def record(self,value):pass
    headers={'X-Initiator-Account-Id':str(uuid4())}
    if leak:
        with pytest.raises(AssertionError):driver.prove_capacity_recovery(Client(),'http://bound/bytes',headers,{},Journal())
    else:
        result=driver.prove_capacity_recovery(Client(),'http://bound/bytes',headers,{},Journal())
        assert result['reacquired_global_slots']==16 and result['reacquired_account_slots']==2
        assert result['affected_accounts']==8 and sum(active.values())==0


def test_large_qualification_reacquires_byte_streams(monkeypatch):
    from contextlib import contextmanager
    from uuid import uuid4
    identity=str(uuid4());clock=[0.0];captured=[]
    monkeypatch.setattr(driver,'rss',lambda pid:0)
    monkeypatch.setattr(driver.time,'monotonic',lambda:clock[0])
    monkeypatch.setattr(driver.time,'sleep',lambda seconds:clock.__setitem__(0,clock[0]+seconds))
    def capacity(client,path,*args):
        assert path.endswith('/'+identity+'/bytes'), 'capacity probe must hold actual byte responses'
        captured.append(path)
        return {'reacquired_global_slots':16,'capacity_recovered':True}
    monkeypatch.setattr(driver,'prove_capacity_recovery',capacity)
    class Client:
        def post(self,path,**kwargs):
            return SimpleNamespace(status_code=200,json=lambda:{'id':identity,'url':'http://127.0.0.1:55685/s3/bucket/key'})
        def put(self,path,content,**kwargs):
            self.chunk=next(content)
            return SimpleNamespace(status_code=200)
        @contextmanager
        def stream(self,*args,**kwargs):
            yield SimpleNamespace(status_code=200,iter_bytes=lambda size:iter([self.chunk]*128))
    class Journal:
        def record(self,value):pass
    result=driver.large_proof(Client(),SimpleNamespace(api='http://127.0.0.1:55686'),{},123,Journal())
    assert captured and result['capacity_recovered'] is True
