"""Synthetic proof-control faults only; no SQL, package process or network runs."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_pool_bounds as probe



def test_original_failure_saved_before_optional_observation_and_final_disposal():
    original = AssertionError('original_sql_bound_failed')
    active = dict(name='fault',status='running')
    receipt = dict(status='incomplete',stages=[active]); saved=[]; events=[]
    def save(): saved.append(deepcopy(receipt)); events.append('save')
    def observe():
        assert saved[-1]['status']=='failed'
        assert saved[-1]['stages'][0]['failure_id']=='original_sql_bound_failed'
        events.append('observe');raise OSError('sensitive details must not enter receipt')
    async def fail(_): raise original
    async def dispose(): events.append('dispose');raise RuntimeError('disposal details')
    async def run():
        try:
            await probe.execute_stage(active,fail,receipt,save,observe)
        finally:
            await probe.finalize_probe(receipt,SimpleNamespace(dispose=dispose),observe,save)
    with pytest.raises(AssertionError) as error: asyncio.run(run())
    assert error.value is original
    assert events.count('dispose')==1 and events[-1]=='save'
    assert saved[-1]['finished_at']
    assert active['failure_id']=='original_sql_bound_failed'
    assert active['observation_failures']==[dict(observation='server_at_failure',failure_type='OSError')]
    assert len(receipt['observation_failures'])==2
    assert receipt['disposal_failure']==dict(failure_type='RuntimeError')
    assert 'sensitive' not in json.dumps(receipt) and 'disposal details' not in json.dumps(receipt)


def test_disposal_failure_without_original_nonpass_is_failed_and_persisted():
    receipt=dict(status='passed');saved=[]
    async def dispose(): raise OSError('safe type only')
    with pytest.raises(OSError):
        asyncio.run(probe.finalize_probe(receipt,SimpleNamespace(dispose=dispose),lambda: {},lambda:saved.append(deepcopy(receipt))))
    assert saved[-1]['status']=='failed' and saved[-1]['first_nonpass_stage']=='final-dispose'


@pytest.mark.parametrize('observed,reacquired',[(1,0),(0,1),(1,1)])
def test_committed_cleanup_outcome_is_refused(observed,reacquired):
    with pytest.raises(AssertionError):
        probe.assert_rollback_values(dict(after_cleanup=dict(value=observed),lock_reacquired_value=reacquired))


def test_rolled_back_cleanup_values_pass():
    probe.assert_rollback_values(dict(after_cleanup=dict(value=0),lock_reacquired_value=0))


@pytest.mark.parametrize('fault',['observation','missing-witness'])
def test_query_task_is_cancelled_and_joined_when_witness_fails(monkeypatch,fault):
    tasks=[];finished=[]
    class Connection:
        async def execute(self, statement):
            text=str(statement)
            if 'WITH changed' in text:
                tasks.append(asyncio.current_task())
                try: await asyncio.Future()
                finally: finished.append('query-ended')
            return SimpleNamespace(scalar_one=lambda:123)
    class Transaction:
        async def __aenter__(self): return Connection()
        async def __aexit__(self,*args): finished.append('transaction-exited')
    def observe():
        if fault=='observation': raise OSError('witness unavailable')
        return dict(locks=[])
    # Avoid real polling waits, while still yielding to the owned query task.
    original_sleep=asyncio.sleep
    async def yield_only(_): await original_sleep(0)
    monkeypatch.setattr(asyncio,'sleep',yield_only)
    expected=OSError if fault=='observation' else AssertionError
    with pytest.raises(expected):
        asyncio.run(probe.query_cancel_probe({},SimpleNamespace(begin=Transaction),observe,
                                            lambda:pytest.fail('missing witness reached rollback'),
                                            lambda:pytest.fail('missing witness reached next borrower')))
    assert len(tasks)==1 and tasks[0].done() and tasks[0].cancelled()
    assert finished==['query-ended','transaction-exited']

