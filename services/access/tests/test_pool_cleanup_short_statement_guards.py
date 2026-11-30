"""Portable controls for B2; no native fixture or network access."""
import asyncio
from pathlib import Path
import sys
from types import SimpleNamespace
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe_pool_cleanup_short_statements as p

@pytest.mark.parametrize('key,value', [('statement_ms',0),('statement_ms',10000),('count',9),('count',None),('sleep_seconds',2),('sql_seconds',3),('reserve',0)])
def test_ineligible_fault_refused(key,value):
    settings=dict(p.FAULT);settings[key]=value
    with pytest.raises(ValueError,match='short_fault_conditions'):p.validate_fault(settings)

def test_declared_finite_fault_is_eligible():p.validate_fault(p.FAULT)

@pytest.mark.parametrize('defect',['late','uncertain','pid','lock','transaction','wait','cap','missing','finished'])
def test_alarm_witness_requires_one_correlated_near_snapshot(defect):
    state=dict(pid=12,transaction_open=True,wait_event='PgSleep',locked=True,value=0)
    observation=dict(start=9.97,end=9.98,state=state)
    statement=dict(index=4,start=9.7,end=None,cap_ms=1500,pid=12)
    if defect=='late':observation['end']=10.01
    if defect=='uncertain':observation['start']=9.94
    if defect=='pid':state['pid']=13
    if defect=='lock':state['locked']=False
    if defect=='transaction':state['transaction_open']=False
    if defect=='wait':state['wait_event']='ClientRead'
    if defect=='cap':statement['cap_ms']=0
    if defect=='missing':observation=None
    if defect=='finished':statement['end']=9.99
    with pytest.raises(AssertionError,match='short_alarm_witness'):p.validate_alarm_witness(observation,statement,10)

def test_correlated_witness_passes():
    p.validate_alarm_witness(dict(start=9.97,end=9.98,state=dict(pid=12,transaction_open=True,wait_event='PgSleep',locked=True,value=0)),dict(index=4,start=9.7,end=None,cap_ms=1500,pid=12),10)

@pytest.mark.parametrize('defect',['deadline','late_start','late_end','backend','value','lock','survivor'])
def test_recovery_rejects_late_or_incomplete_evidence(defect):
    caller=dict(deadline=10,elapsed_seconds=1.9,owner_done=True,timer_done=True,driver_closed=True)
    snapshot=dict(start=9.92,end=9.93,state=dict(pid=None,transaction_open=False,locked=False,value=0))
    lock=dict(start=9.94,end=9.95,value=0)
    if defect=='deadline':caller['deadline']=11
    if defect=='late_start':snapshot['start']=10.01
    if defect=='late_end':lock['end']=10.01
    if defect=='backend':snapshot['state']['pid']=12
    if defect=='value':snapshot['state']['value']=1
    if defect=='lock':lock['value']=1
    if defect=='survivor':caller['owner_done']=False
    with pytest.raises(AssertionError,match='short_recovery'):p.validate_recovery(caller,snapshot,lock,10)

def test_late_sql_refuses_before_execution():
    async def scenario():
        c=SimpleNamespace(execute=lambda *a:pytest.fail('late SQL emitted'))
        with pytest.raises(TimeoutError,match='short_no_sql_budget'):
            await p.execute_sql(c,'SELECT pg_sleep(0.4),current_setting(\'statement_timeout\'),pg_backend_pid()',None,[],0)
    asyncio.run(scenario())

def test_first_nonpass_saved_before_cleanup_and_later_stage_unexecuted():
    async def scenario():
        receipt=dict(status='incomplete',stages=[]);saves=[];calls=[]
        async def first(stage):calls.append('first');raise AssertionError('early_server_timeout')
        async def later(stage):calls.append('later')
        def save():saves.append(receipt['status'])
        with pytest.raises(AssertionError,match='early_server_timeout'):
            await p.run_stages([('first',first),('later',later)],receipt,save,lambda:None)
        assert calls==['first'] and saves[-1]=='failed'
        assert receipt['stages'][0]['failure_id']=='early_server_timeout'
    asyncio.run(scenario())

def test_observer_timeout_is_tracked_and_not_threaded():
    async def scenario():
        class Connection:
            async def execute(self,*a):await asyncio.sleep(1)
        observer=p.Observer(Connection())
        with pytest.raises(TimeoutError):await observer.snapshot(12,asyncio.get_running_loop().time()+.01)
        assert observer.inflight is None
    asyncio.run(scenario())

def test_checkpoint_deadline_and_source_drift_refuse_before_native(tmp_path):
    from datetime import datetime,timezone,timedelta
    from hashlib import sha256
    with pytest.raises(ValueError,match='cleanup_checkpoint_deadline'):
        p.b1.check_deadline(dict(deadline=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()))
    source=tmp_path/'source.py';source.write_text('original')
    inventory={'source.py':sha256(source.read_bytes()).hexdigest()}
    p.b1.check_sources(tmp_path,inventory);source.write_text('altered timeout')
    with pytest.raises(ValueError,match='cleanup_source_mismatch'):p.b1.check_sources(tmp_path,inventory)

def test_undeclared_timeout_sql_refuses_before_driver():
    async def scenario():
        c=SimpleNamespace(execute=lambda *a:pytest.fail('unapproved SQL reached driver'))
        for sql in ("SET statement_timeout=0","SET LOCAL statement_timeout='10s'","SELECT pg_sleep(10)"):
            with pytest.raises(ValueError,match='short_undeclared_sql'):
                await p.execute_sql(c,sql,None,[],1e20)
    asyncio.run(scenario())

def test_observer_uses_single_correlated_statement_and_waits_by_deadline():
    async def scenario():
        calls=[]
        class Cursor:
            description=('fields',)
            async def fetchone(self):return (12,True,'PgSleep',True,0)
        class Connection:
            async def execute(self,sql,params):calls.append((sql,params));return Cursor()
        observer=p.Observer(Connection());cutoff=asyncio.get_running_loop().time()+.05
        result=await observer.snapshot(12,cutoff)
        assert len(calls)==1 and 'pg_stat_activity' in calls[0][0] and 'pg_locks' in calls[0][0]
        assert calls[0][1]==(12,) and result['end']<=cutoff
        assert result['state']['locked'] and observer.inflight is None
    asyncio.run(scenario())

def test_primary_error_identifier_is_safe_when_driver_error_contains_secret():
    async def scenario():
        receipt=dict(status='incomplete',stages=[])
        async def fail(stage):raise RuntimeError('postgresql://sensitive')
        with pytest.raises(RuntimeError):await p.run_stages([('first',fail)],receipt,lambda:None,lambda:None)
        assert receipt['stages'][0]['failure_id']=='short_operation_failed'
    asyncio.run(scenario())
