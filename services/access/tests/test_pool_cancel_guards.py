"""B4 portable cancellation ownership controls; no fixture/network acceptance."""
import asyncio
from pathlib import Path
import socket
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_pool_cancel as p


class Handle:
    def __init__(self, statuses=(3,), fail=None):
        self.statuses = iter(statuses); self.calls = []; self.fail = fail
        self.reader, self.writer = socket.socketpair()
    @property
    def socket(self): return self.reader.fileno()
    def start(self):
        self.calls.append('start')
        if self.fail == 'start': raise RuntimeError('secret')
    def poll(self):
        self.calls.append('poll')
        if self.fail == 'poll': raise RuntimeError('secret')
        return next(self.statuses)
    def finish(self):
        self.calls.append('finish'); self.reader.close(); self.writer.close()
        if self.fail == 'finish': raise RuntimeError('secret')


@pytest.mark.parametrize('failure', [None, 'start', 'poll', 'finish', 'timeout', 'failed', 'invalid', 'cancel'])
def test_dispatch_finishes_handle_and_removes_readiness(failure):
    async def scenario():
        handle = Handle((1,) if failure in ('timeout', 'cancel') else ((0,) if failure == 'failed' else ((4,) if failure == 'invalid' else (3,))), failure)
        evidence = {}; loop = asyncio.get_running_loop()
        task = asyncio.create_task(p.dispatch_cancel(SimpleNamespace(cancel_conn=lambda:handle), loop.time()+.02, evidence))
        if failure == 'cancel':
            await asyncio.sleep(0); await asyncio.sleep(0); task.cancel()
        results = await asyncio.gather(task, return_exceptions=True)
        assert isinstance(results[0], BaseException) == (failure is not None)
        assert handle.calls.count('finish') == 1
        assert evidence['callbacks_active'] == 0 and evidence['finish_attempted']
        assert evidence.get('finished') == (failure != 'finish')
        if failure is None: assert evidence['dispatched_at'] <= evidence['cutoff']
    asyncio.run(scenario())


def test_missed_cutoff_creates_no_handle():
    async def scenario():
        pgconn = SimpleNamespace(cancel_conn=lambda:pytest.fail('late handle'))
        with pytest.raises(TimeoutError): await p.dispatch_cancel(pgconn, 0, {})
    asyncio.run(scenario())


def test_claim_is_once_and_checkin_preserves_claimed_worker():
    async def scenario():
        owner = asyncio.create_task(asyncio.sleep(1)); lease = p.Lease('token', None, owner, 20)
        lease.worker = asyncio.create_task(asyncio.sleep(1))
        assert lease.claim() and not lease.claim()
        lease.retire('checkin'); await asyncio.sleep(0)
        assert not lease.worker.done() and not lease.active
        lease.worker.cancel(); owner.cancel(); await asyncio.gather(lease.worker, owner, return_exceptions=True)
    asyncio.run(scenario())


def test_dormant_worker_is_retired_before_another_lease():
    async def scenario():
        lease = p.Lease('token', None, None, 20); lease.worker = asyncio.create_task(asyncio.sleep(1))
        lease.retire('checkin'); await asyncio.gather(lease.worker, return_exceptions=True)
        assert lease.worker.cancelled() and not lease.claim()
    asyncio.run(scenario())


@pytest.mark.parametrize('failure', [None, 'dispatch', 'close'])
def test_expiry_independently_closes_then_cancels_owner(failure, monkeypatch):
    async def scenario():
        calls=[]
        async def dispatch(pgconn, cutoff, evidence):
            calls.append('finish')
            if failure == 'dispatch': raise TimeoutError()
            evidence.update(dispatched_at=asyncio.get_running_loop().time(), finished=True)
        class Driver:
            pgconn=object(); closed=False
            async def close(self):
                calls.append('close'); self.closed=True
                if failure == 'close': raise RuntimeError('secret')
        monkeypatch.setattr(p, 'dispatch_cancel', dispatch)
        owner=asyncio.create_task(asyncio.sleep(1))
        lease=p.Lease('token', Driver(), owner, asyncio.get_running_loop().time()+.2)
        await p.expire_lease(lease); await asyncio.gather(owner, return_exceptions=True)
        assert calls == ['finish','close'] and owner.cancelled()
        assert lease.failure == (None if failure is None else ('TimeoutError' if failure == 'dispatch' else 'RuntimeError'))
        names=[e['event'] for e in lease.events]
        assert names.index('driver_close_started') < names.index('owner_cancelled')
    asyncio.run(scenario())


def test_capability_refuses_unsupported_build_or_runtime():
    for build, runtime in [(160000, 180000), (180000, 160000)]:
        with pytest.raises(ValueError, match='cancel_capability_unsupported'):
            p.require_capability(SimpleNamespace(__build_version__=build, version=lambda:runtime))
    assert p.require_capability(SimpleNamespace(__build_version__=180000, version=lambda:180001))['supported']


def test_failed_receipt_cannot_skip_owned_cleanup():
    async def scenario():
        calls=[]; receipt={}
        async def first(): calls.append('first'); raise RuntimeError('secret')
        async def second(): calls.append('second')
        def save(): raise OSError('secret')
        await p.finalize_owned(receipt, [first,second], save)
        assert calls == ['first','second'] and receipt['status']=='failed'
        assert receipt['cleanup_failures']==['RuntimeError']
        assert 'secret' not in repr(receipt)
    asyncio.run(scenario())


@pytest.mark.parametrize('unrelated_failure', [False, True])
def test_coordinator_early_checkin_does_not_cancel_claimed_dispatch(monkeypatch, unrelated_failure):
    asyncio.run(exercise_coordinator_checkin(monkeypatch,ValueError('unrelated') if unrelated_failure else None))


async def exercise_coordinator_checkin(monkeypatch, operation_error=None, expected=False):
    async def scenario():
        import sqlalchemy
        hooks={}; calls=[]; dispatching=asyncio.Event(); release=asyncio.Event()
        monkeypatch.setattr(sqlalchemy.event,'listen',lambda engine,name,handler:hooks.__setitem__(name,handler))
        record=SimpleNamespace()
        class Driver:
            pgconn=object(); closed=False
            async def close(self): self.closed=True; calls.append('driver-close')
        driver=Driver()
        class Connection:
            async def get_raw_connection(self): return SimpleNamespace(driver_connection=driver)
            async def invalidate(self): calls.append('invalidate'); hooks['checkin'](None,record)
            async def close(self): calls.append('return')
        class Engine:
            sync_engine=object()
            async def connect(self): hooks['checkout'](object(),record,None); return Connection()
        async def dispatch(pgconn,cutoff,evidence):
            dispatching.set(); await release.wait(); calls.append('finish')
            evidence.update(dispatched_at=asyncio.get_running_loop().time(), finished=True)
        monkeypatch.setattr(p,'dispatch_cancel',dispatch)
        coordinator=p.Coordinator(Engine()); evidence={}; held=[]
        async def immediate_timer(lease): await p.expire_lease(lease)
        coordinator.timer=immediate_timer
        async def operation(connection,lease):
            held.append(lease); await dispatching.wait()
            # Implicit disconnect/checkin may arrive while handle dispatch is active.
            driver.closed=True; hooks['checkin'](None,record)
            assert not lease.worker.cancelled() and lease.claimed
            release.set()
            if operation_error is not None: raise operation_error
        if operation_error is not None and not expected:
            with pytest.raises(type(operation_error)) as caught: await coordinator.execute(operation,evidence)
            assert caught.value is operation_error
        else: await coordinator.execute(operation,evidence)
        assert calls==['finish','driver-close','invalidate','return']
        assert held[0].worker.done() and evidence['owner_done']
    await scenario()


@pytest.mark.parametrize('driver_error,invalidated,expected',[
    ('QueryCanceled',False,True),('OperationalError',True,True),
    ('OperationalError',False,False),('DataError',True,False),
    ('IntegrityError',True,False),('ProgrammingError',True,False),
])
def test_coordinator_classifies_actual_dbapi_error_wrappers(monkeypatch,driver_error,invalidated,expected):
    import psycopg
    from sqlalchemy.exc import DBAPIError
    origin=getattr(psycopg.errors,driver_error, None) or getattr(psycopg,driver_error)
    error=DBAPIError('SELECT',{},origin('safe synthetic failure'),connection_invalidated=invalidated)
    asyncio.run(exercise_coordinator_checkin(monkeypatch,error,expected))


def test_coordinator_regression_rejects_broad_dbapi_classifier_mutant(monkeypatch):
    import psycopg
    from sqlalchemy.exc import DBAPIError
    monkeypatch.setattr(p,'expected_expiry_error',lambda error,lease:isinstance(error,DBAPIError))
    error=DBAPIError('SELECT',{},psycopg.OperationalError('safe synthetic failure'),connection_invalidated=False)
    with pytest.raises(pytest.fail.Exception,match='DID NOT RAISE'):
        asyncio.run(exercise_coordinator_checkin(monkeypatch,error))


def test_coordinator_caller_cancellation_claims_cleanup_and_reraises(monkeypatch):
    async def scenario():
        import sqlalchemy
        hooks={}; calls=[]; ready=asyncio.Event(); dispatching=asyncio.Event(); release=asyncio.Event()
        monkeypatch.setattr(sqlalchemy.event,'listen',lambda engine,name,handler:hooks.__setitem__(name,handler))
        record=SimpleNamespace()
        class Driver:
            pgconn=object(); closed=False
            async def close(self): self.closed=True; calls.append('driver-close')
        driver=Driver()
        class Connection:
            async def get_raw_connection(self): return SimpleNamespace(driver_connection=driver)
            async def invalidate(self): calls.append('invalidate'); hooks['checkin'](None,record)
            async def close(self): calls.append('return')
        class Engine:
            sync_engine=object()
            async def connect(self): hooks['checkout'](object(),record,None); return Connection()
        async def dispatch(pgconn,cutoff,evidence):
            dispatching.set(); await release.wait(); calls.append('finish')
            evidence.update(dispatched_at=asyncio.get_running_loop().time(),finished=True)
        monkeypatch.setattr(p,'dispatch_cancel',dispatch)
        coordinator=p.Coordinator(Engine()); evidence={}; held=[]
        async def operation(connection,lease):
            held.append(lease); ready.set(); await asyncio.Event().wait()
        caller=asyncio.create_task(coordinator.execute(operation,evidence))
        try:
            await ready.wait(); caller.cancel('original caller cancellation')
            async with asyncio.timeout(.1): await dispatching.wait()
            lease=held[0]; assert lease.claimed and not lease.worker.done()
            lease.retire('synthetic-retirement'); await asyncio.sleep(0)
            assert not lease.worker.done()
            release.set()
            done,_=await asyncio.wait({caller},timeout=.1)
            assert caller in done,'caller cleanup did not complete'
            with pytest.raises(asyncio.CancelledError,match='original caller cancellation'): await caller
            assert calls==['finish','driver-close','invalidate','return']
            assert driver.closed and all(task.done() for task in coordinator.tasks|coordinator.workers)
            assert evidence['owner_done'] and evidence['timer_done']
        finally:
            release.set()
            for task in coordinator.tasks|coordinator.workers|{caller}:
                if not task.done(): task.cancel()
            await asyncio.gather(*coordinator.tasks,*coordinator.workers,caller,return_exceptions=True)
    asyncio.run(scenario())


def test_primary_dispatch_error_survives_finish_error():
    async def scenario():
        handle=Handle(fail='finish')
        def start(): raise ValueError('primary')
        handle.start=start; evidence={}
        with pytest.raises(ValueError,match='primary'):
            await p.dispatch_cancel(SimpleNamespace(cancel_conn=lambda:handle),asyncio.get_running_loop().time()+.02,evidence)
        assert evidence['dispatch_failure_type']=='ValueError' and evidence['finish_failure_type']=='RuntimeError'
    asyncio.run(scenario())


@pytest.mark.parametrize('status',[1,2])
def test_readiness_dispatch_removes_callback_before_finish(status):
    async def scenario():
        handle=Handle((status,3)); evidence={}
        if status==1: handle.writer.send(b'x')
        await p.dispatch_cancel(SimpleNamespace(cancel_conn=lambda:handle),asyncio.get_running_loop().time()+.05,evidence)
        assert len(evidence['registrations'])==len(evidence['removals'])==1
        assert evidence['removals'][0]['at']<=evidence['finished_at']
        assert evidence['callbacks_active']==0 and handle.calls==['start','poll','poll','finish']
    asyncio.run(scenario())
