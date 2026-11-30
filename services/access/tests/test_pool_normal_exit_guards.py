"""B5 controls exercise the owner -> explicit close -> public reset -> checkin path."""
import asyncio
from pathlib import Path
import sys
from types import SimpleNamespace
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe_pool_normal_exit as p

class Driver:
    def __init__(self): self.closed=False; self.rollbacks=0; self.pgconn=SimpleNamespace(finish=self.finish)
    def finish(self): self.closed=True
    async def rollback(self): self.rollbacks+=1
    async def close(self): self.closed=True

class Engine:
    def __init__(self,monkeypatch):
        import sqlalchemy
        from sqlalchemy.util import await_only,greenlet_spawn
        self.hooks={}; self.sync_engine=object(); self.driver=Driver(); self.record=SimpleNamespace(); self.out=0
        self.pool=SimpleNamespace(checkedout=lambda:self.out)
        monkeypatch.setattr(sqlalchemy.event,'listen',lambda engine,name,handler:self.hooks.__setitem__(name,handler))
        self.adapted=SimpleNamespace(driver_connection=self.driver,run_async=lambda fn:await_only(fn(self.driver)))
        engine=self
        class Connection:
            async def get_raw_connection(self): return SimpleNamespace(driver_connection=engine.driver)
            async def invalidate(self):
                await engine.driver.close(); engine.hooks['checkin'](None,engine.record);engine.out=0
            async def close(self):
                if engine.out:
                    try: await greenlet_spawn(engine.hooks['reset'],engine.adapted,engine.record,SimpleNamespace(terminate_only=False))
                    except BaseException:
                        await engine.driver.close();engine.hooks['checkin'](None,engine.record);engine.out=0;raise
                    engine.hooks['checkin'](engine.adapted,engine.record);engine.out=0
        self.connection=Connection()
    async def connect(self): self.out+=1;self.hooks['checkout'](self.adapted,self.record,None);return self.connection
    async def dispose(self): pass

async def dispatch(pgconn,cutoff,evidence):
    evidence.update(dispatched_at=asyncio.get_running_loop().time(),finished=True,callbacks_active=0)


def test_clean_return_retires_only_after_reset_and_has_no_late_alarm(monkeypatch):
    async def scenario():
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);seen=[];evidence={}
        async def operation(c,lease): seen.append(lease)
        lease=await coordinator.execute(operation,evidence)
        names=[e['event'] for e in lease.events]
        assert names.index('operation_ended')<names.index('rollback_completed')<names.index('checkin')<names.index('retired_checkin')
        assert engine.driver.rollbacks==1 and not lease.claimed and not lease.active and lease.worker.done()
        await asyncio.sleep(0)
        assert 'alarm' not in [e['event'] for e in lease.events] and engine.out==0
    asyncio.run(scenario())


def test_return_barrier_is_owned_until_driver_closed_and_owner_joined(monkeypatch):
    async def scenario():
        monkeypatch.setattr(p,'dispatch_cancel',dispatch)
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);evidence={}
        async def operation(c,lease): coordinator.barriers[lease.token]=asyncio.Event()
        async def timer(lease):
            while not any(e['event']=='barrier_entered' for e in lease.events): await asyncio.sleep(0)
            coordinator.claim(lease,'alarm')
            await asyncio.shield(lease.worker)
        coordinator.timer=timer
        lease=await coordinator.execute(operation,evidence)
        names=[e['event'] for e in lease.events]
        assert names.index('rollback_completed')<names.index('barrier_entered')<names.index('expiry_claimed')
        assert names.index('driver_closed')<names.index('owner_cancelled')
        assert lease.claimed and engine.driver.closed and evidence['owner_done'] and evidence['timer_done'] and engine.out==0
    asyncio.run(scenario())


def test_cutoff_claim_is_synchronous_and_cannot_be_retired_by_checkin(monkeypatch):
    async def scenario():
        monkeypatch.setattr(p,'dispatch_cancel',dispatch)
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);evidence={}
        async def operation(c,lease): lease.deadline=asyncio.get_running_loop().time()+.19
        lease=await coordinator.execute(operation,evidence)
        assert lease.claimed and lease.driver.closed and lease.worker.done()
        assert any(e['event']=='cutoff_claim' for e in lease.events)
    asyncio.run(scenario())


@pytest.mark.parametrize('identity',['missing','record','driver'])
def test_reset_missing_or_mismatched_identity_fails_closed(monkeypatch,identity):
    async def scenario():
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);evidence={}
        async def operation(c,lease):
            if identity=='missing': coordinator.by_record.clear()
            elif identity=='record': lease.record=object()
            else: lease.driver=Driver()
        with pytest.raises(p.ResetOwnershipError): await coordinator.execute(operation,evidence)
        assert engine.driver.closed and engine.out==0
        assert all(t.done() for t in coordinator.tasks|coordinator.workers)
    asyncio.run(scenario())


@pytest.mark.parametrize('failure',['operation','rollback','dispatch','caller'])
def test_interruption_preserves_failure_and_disposes_owned_resources(monkeypatch,failure):
    async def scenario():
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);evidence={};ready=asyncio.Event()
        monkeypatch.setattr(p,'dispatch_cancel',dispatch)
        if failure=='rollback':
            async def rollback(): raise LookupError('rollback')
            engine.driver.rollback=rollback
        if failure=='dispatch':
            async def broken(*args): raise LookupError('dispatch')
            monkeypatch.setattr(p,'dispatch_cancel',broken)
        async def operation(c,lease):
            if failure=='operation': raise LookupError('operation')
            if failure in ('caller','dispatch'): ready.set();await asyncio.Event().wait()
        task=asyncio.create_task(coordinator.execute(operation,evidence))
        if failure in ('caller','dispatch'):
            await ready.wait();task.cancel('original')
            with pytest.raises(asyncio.CancelledError,match='original'): await task
        else:
            with pytest.raises(LookupError,match=failure): await task
        assert engine.out==0 and all(t.done() for t in coordinator.tasks|coordinator.workers)
        if failure!='operation': assert engine.driver.closed
    asyncio.run(scenario())


def test_failed_persistence_runs_after_all_owned_cleanup():
    async def scenario():
        calls=[];receipt={}
        async def cleanup(): calls.append('cleanup')
        def save(): calls.append('save');raise OSError('private')
        await p.finalize_owned(receipt,[cleanup],save)
        assert calls==['cleanup','save'] and receipt['status']=='failed'
    asyncio.run(scenario())


def test_implicit_closed_driver_checkin_keeps_independent_worker_alive(monkeypatch):
    async def scenario():
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);started=asyncio.Event();release=asyncio.Event();held=[]
        async def slow(pgconn,cutoff,evidence):
            started.set();await release.wait();await dispatch(pgconn,cutoff,evidence)
        monkeypatch.setattr(p,'dispatch_cancel',slow)
        async def operation(c,lease):
            held.append(lease);coordinator.claim(lease,'test');await started.wait()
            engine.driver.closed=True;coordinator.checkin(None,engine.record)
            engine.out=0 # Implicit invalidation already returned the real pool proxy.
            assert not lease.worker.done();release.set();await asyncio.Event().wait()
        evidence={};lease=await coordinator.execute(operation,evidence)
        assert lease.worker.done() and lease.cancellation['finished'] and engine.driver.closed
    asyncio.run(scenario())


def test_reset_failure_persistence_is_deferred_until_every_owned_resource_reaped(monkeypatch,tmp_path):
    async def scenario():
        calls=[];receipt=dict(stages=[])
        async def bad(stage): calls.append('owner-running');raise LookupError('safe')
        async def reap(): calls.append('reap')
        def save(): calls.append('save')
        with pytest.raises(LookupError): await p.run_stages([('failure',bad)],receipt,save,lambda:None,[reap])
        assert calls.index('reap')<len(calls)-1 and calls[-1]=='save'
        assert calls==['save','owner-running','reap','save']
    asyncio.run(scenario())


@pytest.mark.parametrize('missing',[False,True])
def test_unproven_checkin_closes_original_driver_and_records_failure(monkeypatch,missing):
    async def scenario():
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine)
        if missing:
            coordinator.checkin(engine.adapted,engine.record)
            assert engine.driver.closed and coordinator.failures==['checkin_identity_missing']
        else:
            async def operation(c,lease):
                coordinator.checkin(None,engine.record)
            evidence={}
            with pytest.raises(RuntimeError):await coordinator.execute(operation,evidence)
            assert engine.driver.closed and evidence['failure_type']=='unproven_driver_checked_in_open'
    asyncio.run(scenario())


def test_real_sqlalchemy_pool_reset_rollback_error_cannot_report_success():
    async def scenario():
        from sqlalchemy.pool import AsyncAdaptedQueuePool
        from sqlalchemy.engine.default import DefaultDialect
        from sqlalchemy.util import await_only,greenlet_spawn
        driver=Driver();failure=LookupError('synthetic rollback failure')
        async def rollback():raise failure
        driver.rollback=rollback
        adapted=SimpleNamespace(driver_connection=driver,run_async=lambda fn:await_only(fn(driver)),close=driver.finish)
        class Dialect(DefaultDialect):
            is_async=True
            def get_driver_connection(self,dbapi):return dbapi.driver_connection
        pool=AsyncAdaptedQueuePool(lambda:adapted,pool_size=5,max_overflow=0,reset_on_return=None,dialect=Dialect())
        class Connection:
            def __init__(self,raw):self.raw=raw
            async def get_raw_connection(self):return self.raw
            async def close(self):await greenlet_spawn(self.raw.close)
        class RealPoolEngine:
            sync_engine=pool
            async def connect(self):return Connection(await greenlet_spawn(pool.connect))
            async def dispose(self):await greenlet_spawn(pool.dispose)
        engine=RealPoolEngine();engine.pool=pool;coordinator=p.Coordinator(engine);evidence={}
        async def operation(c,lease):pass
        with pytest.raises(LookupError) as caught:await coordinator.execute(operation,evidence)
        assert caught.value is failure and evidence['failure_type']=='LookupError'
        assert driver.closed and pool.checkedout()==0
        assert all(t.done() for t in coordinator.tasks|coordinator.workers)
        await coordinator.cleanup()
    asyncio.run(scenario())


def test_repeated_caller_cancellation_waits_for_worker_and_disposition(monkeypatch):
    async def scenario():
        engine=Engine(monkeypatch);coordinator=p.Coordinator(engine);ready=asyncio.Event();dispatching=asyncio.Event()
        release=asyncio.Event();disposing=asyncio.Event();finish_disposition=asyncio.Event();evidence={}
        original_invalidate=engine.connection.invalidate
        async def invalidate():disposing.set();await finish_disposition.wait();await original_invalidate()
        engine.connection.invalidate=invalidate
        async def slow_dispatch(pgconn,cutoff,cancellation):
            dispatching.set();await release.wait();await dispatch(pgconn,cutoff,cancellation)
        monkeypatch.setattr(p,'dispatch_cancel',slow_dispatch)
        async def operation(c,lease):ready.set();await asyncio.Event().wait()
        caller=asyncio.create_task(coordinator.execute(operation,evidence))
        try:
            await ready.wait();caller.cancel('first cancellation');await dispatching.wait()
            caller.cancel('second cancellation');await asyncio.sleep(0)
            assert not caller.done(),'caller escaped before worker join'
            release.set();await disposing.wait();caller.cancel('third cancellation');await asyncio.sleep(0)
            assert not caller.done(),'caller escaped during disposition'
            finish_disposition.set()
            with pytest.raises(asyncio.CancelledError,match='first cancellation'):await caller
            assert engine.out==0 and engine.driver.closed
            assert evidence['owner_done'] and evidence['timer_done']
            assert all(t.done() for t in coordinator.tasks|coordinator.workers)
        finally:
            release.set();finish_disposition.set()
            await asyncio.gather(caller,*coordinator.tasks,*coordinator.workers,return_exceptions=True)
    asyncio.run(scenario())
