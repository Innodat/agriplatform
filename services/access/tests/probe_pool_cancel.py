"""B4 isolated public nonblocking server-cancellation witness.

No application integration. The B3 fault/observer are imported without alteration.
The operation owner never returns its connection; claimed cleanup survives checkin.
"""
import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from uuid import uuid4

from sqlalchemy.engine import make_url
import probe_pool_cleanup_short_statements as b3


def require_capability(pq=None):
    actual = pq is None
    if pq is None:
        from psycopg import pq
    build, runtime = pq.__build_version__, pq.version()
    evidence = dict(build_version=build, runtime_version=runtime,
                    supported=build >= 170000 and runtime >= 170000)
    if not evidence['supported']: raise ValueError('cancel_capability_unsupported')
    if actual:
        import psycopg
        psycopg.capabilities.has_cancel_safe(check=True)
        if not all(callable(getattr(pq.PGcancelConn,name,None)) for name in ('start','poll','finish')):
            raise ValueError('cancel_public_interface_unavailable')
        evidence['public_interface_verified'] = True
    return evidence


async def dispatch_cancel(pgconn, cutoff, evidence):
    """Own exactly one public handle, including all callback/finish error paths."""
    loop = asyncio.get_running_loop()
    evidence.update(cutoff=cutoff, callbacks_active=0, finish_attempted=False, finished=False)
    if loop.time() >= cutoff: raise TimeoutError('cancel_dispatch_cutoff')
    handle = pgconn.cancel_conn()
    evidence['handle_created_at'] = loop.time()
    primary = None
    try:
        async with asyncio.timeout_at(cutoff):
            handle.start(); evidence['started_at'] = loop.time()
            while True:
                if loop.time() >= cutoff: raise TimeoutError('cancel_dispatch_cutoff')
                status = handle.poll()
                evidence.setdefault('poll_statuses', []).append(int(status))
                if status == 3:
                    evidence['dispatched_at'] = loop.time()
                    if evidence['dispatched_at'] >= cutoff: raise TimeoutError('cancel_dispatch_cutoff')
                    break
                if status not in (1, 2): raise RuntimeError('cancel_poll_failed')
                fd = handle.socket; ready = loop.create_future()
                def wake():
                    if not ready.done(): ready.set_result(None)
                add = loop.add_reader if status == 1 else loop.add_writer
                remove = loop.remove_reader if status == 1 else loop.remove_writer
                try:
                    add(fd, wake); evidence['callbacks_active'] += 1
                    evidence.setdefault('registrations', []).append(dict(fd=fd, mode=int(status), at=loop.time()))
                    await ready
                finally:
                    remove(fd)
                    evidence['callbacks_active'] = 0
                    evidence.setdefault('removals', []).append(dict(fd=fd, mode=int(status), at=loop.time()))
    except BaseException as error:
        primary = error
        evidence['dispatch_failure_type'] = type(error).__name__
    finally:
        evidence['finish_attempted'] = True
        try:
            handle.finish()
            evidence.update(finished=True, finished_at=loop.time())
        except BaseException as error:
            evidence['finish_failure_type'] = type(error).__name__
            primary = primary or error
    if primary is not None: raise primary
    if loop.time() >= cutoff: raise TimeoutError('cancel_finish_cutoff')


@dataclass(eq=False)
class Lease:
    token: str
    driver: object
    owner: object
    deadline: float
    active: bool = True
    claimed: bool = False
    worker: object = None
    events: list = field(default_factory=list)
    cancellation: dict = field(default_factory=dict)
    failure: str | None = None
    disposition: str | None = None

    def event(self, name): self.events.append(dict(event=name, at=time.monotonic()))
    def claim(self):
        if self.claimed or not self.active: return False
        self.claimed = True; self.event('expiry_claimed'); return True
    def retire(self, reason):
        self.active = False; self.disposition = reason; self.event('retired_'+reason)
        if not self.claimed and self.worker is not None and self.worker is not asyncio.current_task():
            self.worker.cancel()


async def expire_lease(lease):
    if not lease.claim(): return
    await finish_claimed_expiry(lease)


async def finish_claimed_expiry(lease):
    try:
        lease.event('cancel_dispatch_started')
        await dispatch_cancel(lease.driver.pgconn, lease.deadline-.15, lease.cancellation)
        lease.event('cancel_dispatched_and_finished')
    except BaseException as error:
        lease.failure = lease.failure or type(error).__name__
    finally:
        # Each action is independent, including failed start/poll/finish/cancellation.
        lease.event('driver_close_started')
        try:
            await lease.driver.close(); lease.event('driver_closed')
        except BaseException as error:
            lease.failure = lease.failure or type(error).__name__
            lease.cancellation['close_failure'] = type(error).__name__
        finally:
            if not lease.owner.done(): lease.owner.cancel(); lease.event('owner_cancelled')


def expected_expiry_error(error, lease):
    import psycopg
    from sqlalchemy.exc import DBAPIError
    return isinstance(error, DBAPIError) and (
        isinstance(error.orig, psycopg.errors.QueryCanceled)
        or (error.connection_invalidated and isinstance(error.orig, psycopg.OperationalError)
            and lease.driver.closed))


class Coordinator:
    def __init__(self, engine):
        from sqlalchemy import event
        self.engine=engine; self.pending={}; self.by_record={}; self.leases=set()
        self.tasks=set(); self.workers=set(); self.alarm_checks={}
        def checkout(dbapi, record, proxy):
            old=self.by_record.get(id(record))
            if old is not None and old.claimed:
                raise ValueError('cancel_claimed_record_reused')
            self.pending[asyncio.current_task()] = record
        def checkin(dbapi, record):
            lease=self.by_record.get(id(record))
            if lease is not None:
                lease.event('checkin')
                if lease.claimed and not lease.driver.closed:
                    lease.failure=lease.failure or 'claimed_driver_checked_in_open'
                lease.retire('checkin')
        self.checkout=checkout; self.checkin=checkin
        event.listen(engine.sync_engine,'checkout',checkout)
        event.listen(engine.sync_engine,'checkin',checkin)

    async def timer(self, lease):
        await asyncio.sleep(max(0,lease.deadline-.2-time.monotonic()))
        lease.event('alarm')
        try:
            check=self.alarm_checks.get(lease.token)
            if check: check(lease.events[-1]['at'])
        except BaseException as error: lease.failure=type(error).__name__
        # Bad witness still requires owned cancellation/close, but cannot pass.
        await expire_lease(lease)

    async def execute(self, operation, evidence):
        started=time.monotonic(); deadline=started+2; connection=None; lease=None
        async def owned():
            nonlocal connection, lease
            task=asyncio.current_task()
            async with asyncio.timeout_at(min(started+.25,deadline-.2)):
                connection=await self.engine.connect()
            raw=await connection.get_raw_connection(); record=self.pending.pop(task)
            lease=Lease(uuid4().hex,raw.driver_connection,task,deadline)
            self.leases.add(lease); self.by_record[id(record)]=lease
            lease.worker=asyncio.create_task(self.timer(lease)); self.workers.add(lease.worker)
            await operation(connection,lease)
        owner=asyncio.create_task(owned()); self.tasks.add(owner); primary=None; caller_cancel=None
        try:
            await asyncio.shield(owner)
        except asyncio.CancelledError as error:
            evidence['cancelled']=True
            if asyncio.current_task().cancelling(): caller_cancel=error
            if not owner.done():
                if lease is not None and not lease.claimed:
                    dormant=lease.worker; dormant.cancel()
                    # Claim synchronously before scheduling replacement cleanup, so
                    # ordinary retirement cannot cancel it before its first turn.
                    if lease.claim():
                        lease.worker=asyncio.create_task(finish_claimed_expiry(lease)); self.workers.add(lease.worker)
                    await asyncio.gather(dormant,return_exceptions=True)
                elif lease is None: owner.cancel()
        except BaseException as error:
            primary=error; evidence['operation_failure_type']=type(error).__name__
        finally:
            if lease is not None:
                if not lease.claimed:
                    lease.retire('operation-ended')
                await asyncio.shield(asyncio.gather(lease.worker,return_exceptions=True))
            await asyncio.shield(asyncio.gather(owner,return_exceptions=True))
            # Both tasks are quiescent before explicit SQLAlchemy disposition.
            if connection is not None:
                try:
                    if lease is not None and lease.claimed:
                        lease.event('explicit_invalidate_started'); await connection.invalidate()
                    await connection.close()
                    if lease: lease.retire('disposed')
                except BaseException as error:
                    evidence['disposition_failure_type']=type(error).__name__; primary=primary or error
            self.pending.pop(owner,None)
            if lease is not None:
                evidence.update(deadline=deadline, elapsed_seconds=time.monotonic()-started,
                    owner_done=owner.done(),timer_done=lease.worker.done(),driver_closed=lease.driver.closed,
                    events=lease.events,cancellation=lease.cancellation,expiry_claimed=lease.claimed,
                    failure_type=lease.failure,token=lease.token,driver_identity=id(lease.driver))
                if lease.claimed:
                    # QueryCanceled is the expected operation outcome after dispatch.
                    if lease.failure and caller_cancel is None: raise RuntimeError('cancel_expiry_failed')
                    if caller_cancel is None:
                        assert lease.cancellation.get('dispatched_at',deadline)<deadline-.15,'cancel_dispatch_late'
                    if primary is not None and expected_expiry_error(primary,lease) and 'disposition_failure_type' not in evidence:
                        evidence['expected_expiry_error_type']=type(primary.orig).__name__; primary=None
        if caller_cancel is not None: raise caller_cancel
        if primary is not None: raise primary
        assert time.monotonic()<deadline,'cancel_sql_wall_bound'
        return lease

    async def cleanup(self):
        async with asyncio.timeout(20):
            for lease in self.leases:
                if not lease.claimed:
                    lease.retire('cleanup')
                    if not lease.driver.closed: await lease.driver.close()
                    if not lease.owner.done(): lease.owner.cancel()
            await asyncio.gather(*self.workers,*self.tasks,return_exceptions=True)
            assert self.engine.pool.checkedout()==0,'cancel_checkout_survived'
            await self.engine.dispose()


async def finalize_owned(receipt, cleanups, save):
    # Ownership cleanup always precedes potentially slow/failing persistence.
    for cleanup in cleanups:
        try: await cleanup()
        except BaseException as error:
            receipt.setdefault('cleanup_failures',[]).append(type(error).__name__); receipt['status']='failed'
    try: save()
    except BaseException as error:
        receipt.setdefault('persistence_failures',[]).append(type(error).__name__); receipt['status']='failed'


async def run_matrix(fixture,nonce,output,plan,guard):
    import psycopg
    from sqlalchemy import event
    from sqlalchemy.ext.asyncio import create_async_engine
    require_capability(); b3.validate_fault(b3.FAULT); b3.validate_fixture(fixture,nonce); guard()
    output=Path(output)
    if output.exists() or output.is_symlink(): raise ValueError('cancel_receipt_exists')
    receipt=dict(status='incomplete',started_at=datetime.now(timezone.utc).isoformat(),stages=[],
      database=fixture['database'],nonce=nonce,fixed_bounds=b3.FAULT,qualification=False,
      scope='one active-query cancellation witness only',fd_before=len(list(Path('/proc/self/fd').iterdir())))
    def save(): output.write_text(json.dumps(receipt,indent=2)+'\n')
    engine=create_async_engine(make_url(fixture['runtime_url']),pool_size=5,max_overflow=0,pool_timeout=.25,
                              connect_args={'connect_timeout':2},echo=False)
    coordinator=Coordinator(engine); observer=None; pollers=set(); emitted=[]
    def emitted_sql(c,cursor,statement,parameters,context,executemany):
        source=str(context.compiled.statement) if context.compiled is not None else statement
        if source not in b3.ALLOWED_SQL: raise ValueError('cancel_undeclared_driver_sql')
        emitted.append(dict(sql=source,at=time.monotonic(),executemany=executemany))
    event.listen(engine.sync_engine,'before_cursor_execute',emitted_sql)
    async def short(stage):
        stage.update(statements=[],caller={}); pid=[]; latest=[]; active=[]; poll_errors=[]
        async def poll(lease):
            try:
                while time.monotonic()<lease.deadline-.2:
                    snapshot=await observer.snapshot(pid[0],min(lease.deadline-.2,time.monotonic()+.05))
                    latest[:]=[snapshot]; await asyncio.sleep(.01)
            except BaseException as error:
                if not isinstance(error,asyncio.CancelledError): poll_errors.append(type(error).__name__)
        async def operation(c,lease):
            cutoff=lease.deadline-.2; a,o=str(uuid4()),str(uuid4())
            await b3.execute_sql(c,'SET TRANSACTION READ WRITE',None,stage['statements'],cutoff)
            await b3.execute_sql(c,b3.CONTEXT_SQL,dict(a=a,o=o),stage['statements'],cutoff)
            row=(await b3.execute_sql(c,b3.IDENTITY_SQL,None,stage['statements'],cutoff)).one()
            assert row[1:]==('access_runtime',a,o,'off','1500ms'),'cancel_actual_context_invalid'
            pid.append(row[0]); stage.update(backend=row[0],sql_start=lease.deadline-2,
                original_deadline=lease.deadline,alarm_due=cutoff,cancel_cutoff=lease.deadline-.15)
            await b3.execute_sql(c,b3.UPDATE_SQL,None,stage['statements'],cutoff)
            def alarm_check(alarm):
                stage.update(alarm_at=alarm,near_alarm=latest[-1] if latest else None,
                    active_at_alarm=dict(active[-1]) if active else None)
                b3.validate_alarm_witness(stage['near_alarm'],stage['active_at_alarm'],alarm)
                assert not poll_errors,'cancel_observer_uncertainty'
                gaps=[b['start']-a['start'] for a,b in zip(observer.history,observer.history[1:])]
                stage['observer_start_intervals']=gaps
                assert all(0<=gap<=.05 for gap in gaps),'cancel_observer_interval_exceeded'
            coordinator.alarm_checks[lease.token]=alarm_check
            pollers.add(asyncio.create_task(poll(lease)))
            for index in range(8):
                current=dict(index=index,start=time.monotonic(),end=None,cap_ms=1500,pid=pid[0]); active[:]=[current]
                try:
                    row=(await b3.execute_sql(c,b3.SLEEP_SQL,None,stage['statements'],cutoff)).one()
                    assert row[1:]==('1500ms',pid[0]),'cancel_statement_cap_invalid'
                finally: current['end']=time.monotonic()
            raise AssertionError('cancel_sequence_finished_before_alarm')
        try:
            lease=await coordinator.execute(operation,stage['caller'])
            assert lease.claimed,'cancel_expiry_unestablished'
            deadline=stage['original_deadline']
            for task in pollers:
                if not task.done(): task.cancel()
            await asyncio.gather(*pollers,return_exceptions=True)
            while True:
                stage['server_recovery']=await observer.snapshot(pid[0],deadline)
                if stage['server_recovery']['state']['pid'] is None: break
                await asyncio.sleep(min(.005,max(0,deadline-time.monotonic())))
            stage['lock_reacquisition']=await observer.lock_value(deadline)
            b3.validate_recovery(stage['caller'],stage['server_recovery'],stage['lock_reacquisition'],deadline)
            events=stage['caller']['events']; names=[e['event'] for e in events]
            assert names.index('cancel_dispatched_and_finished')<names.index('driver_close_started'),'cancel_finish_close_order'
            assert names.index('driver_closed')<names.index('explicit_invalidate_started'),'cancel_disposition_order'
            assert lease.cancellation['callbacks_active']==0 and lease.cancellation['finished'],'cancel_handle_survived'
        finally:
            for task in pollers:
                if not task.done(): task.cancel()
            await asyncio.gather(*pollers,return_exceptions=True)
            stage['pollers_done']=all(t.done() for t in pollers); stage['observer_failures']=poll_errors
    try:
        async with asyncio.timeout(2):
            connection=await psycopg.AsyncConnection.connect(fixture['admin_url'],autocommit=True,connect_timeout=2)
        observer=b3.Observer(connection)
        async with asyncio.timeout(2):
            cursor=await connection.execute("SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()")
            assert await cursor.fetchone()==('access-b4:'+nonce,),'cancel_clone_comment_invalid'
            receipt['runtime_role_flags']=await b3.verify_restricted_role(connection)
            await connection.execute("SET statement_timeout='50ms'"); await connection.execute("SET lock_timeout='50ms'")
        async with asyncio.timeout(2):
            c=await engine.connect(); await c.close()
        await b3.run_stages([('active-query-cancel',short)],receipt,save,guard)
        receipt['status']='passed'
    except BaseException as error:
        receipt.setdefault('first_nonpass_stage','setup-or-guard'); receipt['status']='failed'
        receipt.setdefault('failure_type',type(error).__name__)
    finally:
        async def close_observer():
            if observer is not None and not observer.closed:
                async with asyncio.timeout(2): await observer.close()
        await finalize_owned(receipt,[coordinator.cleanup,close_observer],save)
        receipt.update(owned_tasks_done=all(t.done() for t in coordinator.tasks|coordinator.workers|pollers),
            observer_closed=observer is None or observer.closed,checkedout=engine.pool.checkedout(),
            fd_after=len(list(Path('/proc/self/fd').iterdir())),emitted_sql=emitted,
            finished_at=datetime.now(timezone.utc).isoformat())
        if not receipt['owned_tasks_done'] or not receipt['observer_closed'] or receipt['checkedout']:
            receipt['status']='failed'; receipt.setdefault('first_nonpass_stage','owned-cleanup')
        try: save()
        except BaseException: raise RuntimeError('cancel_receipt_persistence_failed') from None
    if receipt['status']!='passed': raise RuntimeError('cancel_matrix_failed')
