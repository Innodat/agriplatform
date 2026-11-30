"""B5 isolated normal-return ownership witness using public custom pool reset.

No production imports, acquisition acceptance, reborrow or shutdown fault rows.
"""
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from uuid import uuid4
from sqlalchemy import event
from sqlalchemy.engine import make_url
import probe_pool_cleanup_short_statements as b3
from probe_pool_cancel import dispatch_cancel, require_capability, finalize_owned

class ResetOwnershipError(RuntimeError): pass
class ClaimedResetError(RuntimeError): pass

@dataclass(eq=False)
class Lease:
    token: str
    driver: object
    owner: object
    deadline: float
    record: object
    active: bool=True
    claimed: bool=False
    worker: object=None
    timer: object=None
    failure: str|None=None
    def __post_init__(self): self.events=[];self.cancellation={}
    def event(self,name): self.events.append(dict(event=name,at=time.monotonic()))
    def retire(self,reason):
        self.active=False;self.event('retired_'+reason)
        if not self.claimed and self.timer is not None and self.timer is not asyncio.current_task(): self.timer.cancel()

async def finish_claimed_expiry(lease):
    try:
        lease.event('cancel_dispatch_started')
        await dispatch_cancel(lease.driver.pgconn,lease.deadline-.15,lease.cancellation)
        lease.event('cancel_dispatched_and_finished')
    except BaseException as error: lease.failure=lease.failure or type(error).__name__
    finally:
        lease.event('driver_close_started')
        try:
            await lease.driver.close();lease.event('driver_closed')
        except BaseException as error: lease.failure=lease.failure or type(error).__name__
        finally:
            if not lease.owner.done(): lease.owner.cancel();lease.event('owner_cancelled')

class Coordinator:
    def __init__(self,engine):
        self.engine=engine;self.pending={};self.by_record={};self.leases=set()
        self.tasks=set();self.workers=set();self.barriers={};self.alarm_checks={};self.failures=[];self.reset_errors=[]
        def checkout(dbapi,record,proxy):
            old=self.by_record.get(id(record))
            if old is not None and old.active: raise ResetOwnershipError('active_record_reused')
            self.pending[asyncio.current_task()]=(record,dbapi.driver_connection)
        def reset(dbapi,record,state):
            lease=self.by_record.get(id(record))
            try:
                driver=dbapi.driver_connection
                if lease is None or lease.record is not record or lease.driver is not driver or not lease.active:
                    # Disabling default reset can never create an unclean bypass.
                    dbapi.run_async(lambda actual:actual.close())
                    raise ResetOwnershipError('reset_identity_invalid')
                lease.event('reset_entered')
                async def ordinary_reset(actual):
                    await actual.rollback();lease.event('rollback_completed')
                    barrier=self.barriers.get(lease.token)
                    if barrier is not None:
                        lease.event('barrier_entered')
                        try: await barrier.wait()
                        finally: lease.event('barrier_ended')
                    if time.monotonic()>=lease.deadline-.2:
                        lease.event('cutoff_claim');self.claim(lease,'cutoff')
                    if lease.claimed:
                        await asyncio.shield(lease.worker)
                        raise ClaimedResetError('reset_claimed')
                    # No await between this check and synchronous checkin retirement.
                    lease.event('reset_healthy')
                dbapi.run_async(ordinary_reset)
            except BaseException as error:
                expected=lease is not None and lease.claimed and isinstance(error,(asyncio.CancelledError,ClaimedResetError))
                if not expected:
                    self.reset_errors.append(error)
                    if lease is not None:lease.failure=lease.failure or type(error).__name__
                raise
        def checkin(dbapi,record):
            lease=self.by_record.get(id(record))
            if lease is None:
                if dbapi is not None:
                    dbapi.driver_connection.pgconn.finish();self.failures.append('checkin_identity_missing')
                return
            lease.event('checkin')
            if lease.record is not record or (dbapi is not None and dbapi.driver_connection is not lease.driver):
                lease.failure=lease.failure or 'checkin_identity_invalid'
                if dbapi is not None: dbapi.driver_connection.pgconn.finish()
            if (lease.claimed or dbapi is None) and not lease.driver.closed:
                # Public libpq finish is synchronous fail-closed protection only;
                # healthy/native paths must never need this emergency branch.
                lease.failure=lease.failure or 'unproven_driver_checked_in_open';lease.driver.pgconn.finish()
            lease.retire('checkin')
        self.checkout=checkout;self.reset=reset;self.checkin=checkin
        for name,handler in [('checkout',checkout),('reset',reset),('checkin',checkin)]:event.listen(engine.sync_engine,name,handler)

    def claim(self,lease,reason):
        if lease.claimed or not lease.active:return False
        lease.claimed=True;lease.event('expiry_claimed')
        # Claim precedes scheduling; worker tracking is independent of checkin.
        lease.worker=asyncio.create_task(finish_claimed_expiry(lease));self.workers.add(lease.worker)
        if lease.timer is not None and lease.timer is not asyncio.current_task():lease.timer.cancel()
        return True

    async def timer(self,lease):
        await asyncio.sleep(max(0,lease.deadline-.2-time.monotonic()))
        lease.event('alarm')
        try:
            check=self.alarm_checks.get(lease.token)
            if check is not None:check(lease.events[-1]['at'])
        except BaseException as error:lease.failure=type(error).__name__
        self.claim(lease,'alarm')
        if lease.worker is not asyncio.current_task():await asyncio.shield(lease.worker)

    async def execute(self,operation,evidence):
        started=time.monotonic();deadline=started+2;connection=None;lease=None;primary=None;caller_cancel=None
        async def owned():
            nonlocal connection,lease
            error=None
            try:
                async with asyncio.timeout_at(min(started+.25,deadline-.2)):connection=await self.engine.connect()
                raw=await connection.get_raw_connection();record,driver=self.pending.pop(asyncio.current_task())
                if raw.driver_connection is not driver:raise ResetOwnershipError('checkout_driver_changed')
                lease=Lease(uuid4().hex,driver,asyncio.current_task(),deadline,record)
                self.leases.add(lease);self.by_record[id(record)]=lease
                lease.timer=asyncio.create_task(self.timer(lease));lease.worker=lease.timer;self.workers.add(lease.timer)
                await operation(connection,lease);lease.event('operation_ended')
            except BaseException as failure:error=failure
            finally:
                if connection is not None:
                    try:
                        if lease:lease.event('explicit_close_started')
                        await connection.close()
                        if lease:lease.event('explicit_close_completed')
                    except BaseException as failure:error=error or failure
            if error is not None:raise error
        async def join_owned(awaitable):
            nonlocal caller_cancel
            future=asyncio.ensure_future(awaitable)
            while not future.done():
                try:await asyncio.shield(future)
                except asyncio.CancelledError as error:
                    # Retain the first caller cancellation while the independently
                    # owned join/disposition continues through subsequent requests.
                    if not future.cancelled():
                        caller_cancel=caller_cancel or error;evidence['caller_cancelled']=True
                    else:raise
            return future.result()
        owner=asyncio.create_task(owned());self.tasks.add(owner)
        try:await asyncio.shield(owner)
        except asyncio.CancelledError as error:
            if asyncio.current_task().cancelling():
                caller_cancel=error;evidence['caller_cancelled']=True
                if lease is not None:self.claim(lease,'caller')
                elif not owner.done():owner.cancel()
            elif lease is None or not lease.claimed:primary=error
        except BaseException as error:primary=error
        finally:
            if lease is not None:
                if not lease.claimed and owner.done():lease.retire('owner-ended')
                await join_owned(asyncio.gather(lease.worker,lease.timer,return_exceptions=True))
            outcomes=await join_owned(asyncio.gather(owner,return_exceptions=True))
            result=outcomes[0]
            if isinstance(result,BaseException) and not isinstance(result,asyncio.CancelledError):primary=primary or result
            if connection is not None and lease is not None and lease.claimed:
                try:
                    async def dispose_connection():
                        lease.event('explicit_invalidate_started');await connection.invalidate();await connection.close()
                    await join_owned(dispose_connection())
                except BaseException as error:primary=primary or error;evidence['disposition_failure_type']=type(error).__name__
            if self.reset_errors:primary=primary or self.reset_errors[0]
            self.pending.pop(owner,None)
            if lease is not None:
                evidence.update(deadline=deadline,elapsed_seconds=time.monotonic()-started,owner_done=owner.done(),
                    timer_done=all(t.done() for t in self.workers),driver_closed=lease.driver.closed,
                    expiry_claimed=lease.claimed,events=lease.events,cancellation=lease.cancellation,
                    failure_type=lease.failure,token=lease.token,record_identity=id(lease.record),driver_identity=id(lease.driver))
                if (lease.failure or self.failures) and primary is None and caller_cancel is None:primary=RuntimeError('normal_exit_cleanup_failed')
        if caller_cancel is not None:raise caller_cancel
        if primary is not None:raise primary
        assert time.monotonic()<deadline,'normal_exit_sql_wall_bound'
        return lease

    async def cleanup(self):
        async with asyncio.timeout(20):
            for lease in self.leases:
                if not lease.owner.done():self.claim(lease,'cleanup')
                elif not lease.claimed:lease.retire('cleanup')
            await asyncio.gather(*self.tasks,*self.workers,return_exceptions=True)
            assert self.engine.pool.checkedout()==0,'normal_exit_checkout_survived'
            await self.engine.dispose()

async def run_stages(stages,receipt,save,guard,cleanups):
    """Failure receipt writes follow owned resource cleanup, including save failures."""
    for name,operation in stages:
        guard();stage=dict(name=name,status='running');receipt['stages'].append(stage)
        started=time.monotonic()
        try:
            save()
            await operation(stage)
            stage.update(status='passed',stage_wall_seconds=time.monotonic()-started)
        except BaseException as error:
            stage.update(status='failed',failure_type=type(error).__name__,
                failure_id=str(error) if isinstance(error,AssertionError) else 'normal_exit_operation_failed',
                stage_wall_seconds=time.monotonic()-started)
            receipt.update(status='failed',first_nonpass_stage=name)
            await finalize_owned(receipt,cleanups,save)
            raise
        save()

async def run_matrix(fixture,nonce,output,plan,guard):
    import psycopg
    from sqlalchemy.ext.asyncio import create_async_engine
    require_capability();b3.validate_fixture(fixture,nonce);guard()
    output=Path(output)
    if output.exists() or output.is_symlink():raise ValueError('normal_exit_receipt_exists')
    receipt=dict(status='incomplete',started_at=datetime.now(timezone.utc).isoformat(),stages=[],
        database=fixture['database'],nonce=nonce,qualification=False,scope='clean-return then post-rollback barrier only',
        fd_before=len(list(Path('/proc/self/fd').iterdir())))
    observer=None;coordinators=[];emitted=[]
    def save():output.write_text(json.dumps(receipt,indent=2)+'\n')
    def emitted_sql(c,cursor,statement,parameters,context,executemany):
        source=str(context.compiled.statement) if context.compiled is not None else statement
        if source not in b3.ALLOWED_SQL:raise ValueError('normal_exit_undeclared_driver_sql')
        emitted.append(dict(sql=source,at=time.monotonic(),executemany=executemany))
    async def case(stage,fault):
        engine=create_async_engine(make_url(fixture['runtime_url']),pool_size=5,max_overflow=0,pool_timeout=.25,
            pool_reset_on_return=None,connect_args={'connect_timeout':2},echo=False)
        coordinator=Coordinator(engine);coordinators.append(coordinator)
        event.listen(engine.sync_engine,'before_cursor_execute',emitted_sql)
        stage.update(statements=[],caller={},fault='post-rollback barrier' if fault else None);held=[]
        async def operation(c,lease):
            held.append(lease);cutoff=lease.deadline-.2;a,o=str(uuid4()),str(uuid4())
            await b3.execute_sql(c,'SET TRANSACTION READ WRITE',None,stage['statements'],cutoff)
            await b3.execute_sql(c,b3.CONTEXT_SQL,dict(a=a,o=o),stage['statements'],cutoff)
            row=(await b3.execute_sql(c,b3.IDENTITY_SQL,None,stage['statements'],cutoff)).one()
            assert row[1:]==('access_runtime',a,o,'off','1500ms'),'normal_exit_actual_context_invalid'
            stage.update(backend=row[0],sql_start=lease.deadline-2,original_deadline=lease.deadline,
                alarm_due=cutoff,cancel_cutoff=lease.deadline-.15)
            await b3.execute_sql(c,b3.UPDATE_SQL,None,stage['statements'],cutoff)
            if fault:
                coordinator.barriers[lease.token]=asyncio.Event()
                def alarm_check(at):
                    names=[e['event'] for e in lease.events]
                    assert 'operation_ended' in names and 'rollback_completed' in names and 'barrier_entered' in names and 'barrier_ended' not in names,'normal_exit_barrier_witness_missing'
                    stage.update(alarm_at=at,barrier_pending_at_alarm=True)
                coordinator.alarm_checks[lease.token]=alarm_check
        lease=await coordinator.execute(operation,stage['caller']);deadline=stage['original_deadline']
        stage['server_recovery']=await observer.snapshot(stage['backend'],deadline)
        if fault:
            while stage['server_recovery']['state']['pid'] is not None:
                await asyncio.sleep(min(.005,max(0,deadline-time.monotonic())))
                stage['server_recovery']=await observer.snapshot(stage['backend'],deadline)
        stage['lock_reacquisition']=await observer.lock_value(deadline)
        snapshot=stage['server_recovery'];lock=stage['lock_reacquisition'];names=[e['event'] for e in lease.events]
        assert snapshot['end']<deadline and lock['end']<deadline and lock['value']==0 and snapshot['state']['value']==0,'normal_exit_rollback_not_observed'
        assert not snapshot['state']['transaction_open'] and not snapshot['state']['locked'],'normal_exit_transaction_survived'
        assert coordinator.engine.pool.checkedout()==0 and all(t.done() for t in coordinator.tasks|coordinator.workers),'normal_exit_work_survived'
        if fault:
            b3.validate_recovery(stage['caller'],snapshot,lock,deadline)
            assert stage.get('barrier_pending_at_alarm') and lease.claimed,'normal_exit_fault_unestablished'
            assert names.index('cancel_dispatched_and_finished')<names.index('driver_closed')<names.index('owner_cancelled'),'normal_exit_cleanup_order'
            assert lease.cancellation['finished'] and lease.cancellation['callbacks_active']==0,'normal_exit_cancel_handle_survived'
        else:
            assert not lease.claimed and not lease.active and 'retired_checkin' in names,'normal_exit_clean_not_retired'
            await asyncio.sleep(max(0,lease.deadline-.19-time.monotonic()))
            assert not lease.driver.closed and 'alarm' not in [e['event'] for e in lease.events],'normal_exit_late_alarm'
            stage['late_alarm_checked_at']=time.monotonic()
        stage['checkedout']=engine.pool.checkedout();stage['finished_at']=time.monotonic()
        assert stage['finished_at']<deadline,'normal_exit_stage_deadline'
        await coordinator.cleanup()
    try:
        async with asyncio.timeout(2):connection=await psycopg.AsyncConnection.connect(fixture['admin_url'],autocommit=True,connect_timeout=2)
        observer=b3.Observer(connection)
        async with asyncio.timeout(2):
            cursor=await connection.execute("SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()")
            assert await cursor.fetchone()==('access-b5:'+nonce,),'normal_exit_clone_comment_invalid'
            receipt['runtime_role_flags']=await b3.verify_restricted_role(connection)
            await connection.execute("SET statement_timeout='50ms'");await connection.execute("SET lock_timeout='50ms'")
        async def clean(stage):await case(stage,False)
        async def barrier(stage):await case(stage,True)
        async def reap_cases():
            for coordinator in coordinators:await coordinator.cleanup()
        await run_stages([('clean-return',clean),('return-barrier',barrier)],receipt,save,guard,[reap_cases])
        receipt['status']='passed'
    except BaseException as error:
        receipt.setdefault('first_nonpass_stage','setup-or-guard');receipt['status']='failed';receipt.setdefault('failure_type',type(error).__name__)
    finally:
        async def close_observer():
            if observer is not None and not observer.closed:
                async with asyncio.timeout(2):await observer.close()
        await finalize_owned(receipt,[c.cleanup for c in coordinators]+[close_observer],lambda:None)
        receipt.update(owned_tasks_done=all(t.done() for c in coordinators for t in c.tasks|c.workers),
            observer_closed=observer is None or observer.closed,checkedout=sum(c.engine.pool.checkedout() for c in coordinators),
            fd_after=len(list(Path('/proc/self/fd').iterdir())),emitted_sql=emitted,finished_at=datetime.now(timezone.utc).isoformat())
        if not receipt['owned_tasks_done'] or not receipt['observer_closed'] or receipt['checkedout'] or receipt['fd_after']!=receipt['fd_before']:receipt['status']='failed'
        await finalize_owned(receipt,[],save)
    if receipt['status']!='passed':raise RuntimeError('normal_exit_matrix_failed')
