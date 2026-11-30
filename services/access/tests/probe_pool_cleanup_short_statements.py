"""B2 isolated acquired-lease proof, with prepared bounded async observations.

No active Access integration. B0/B1 sources and runtime remain read-only.
The B1 public lifecycle coordinator is reused unchanged; acquisition stays unproved.
"""
import asyncio
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from uuid import uuid4
from sqlalchemy.engine import make_url
import probe_pool_cleanup as b1

FAULT=dict(statement_ms=1500,count=8,sleep_seconds=.4,sql_seconds=2,reserve=.2)
STAGES=('short-statements','reborrow','shutdown')
PREFIX='aps_88a737ddad7b_'
SLEEP_SQL="SELECT pg_sleep(0.4),current_setting('statement_timeout'),pg_backend_pid()"
CONTEXT_SQL="SELECT set_config('app.account_id',:a,true),set_config('app.org_id',:o,true),set_config('statement_timeout','1500ms',true)"
IDENTITY_SQL="SELECT pg_backend_pid(),current_user,current_setting('app.account_id'),current_setting('app.org_id'),current_setting('transaction_read_only'),current_setting('statement_timeout')"
UPDATE_SQL='UPDATE public.b2_pool_state SET value=value+1 WHERE id=1'
CLEAN_SQL="SELECT COALESCE(current_setting('app.account_id',true),''),COALESCE(current_setting('app.org_id',true),''),current_setting('transaction_read_only')"
LATE_SQL="SELECT pg_backend_pid(),current_setting('transaction_read_only')"
ALLOWED_SQL={'SET TRANSACTION READ ONLY','SET TRANSACTION READ WRITE',CONTEXT_SQL,IDENTITY_SQL,UPDATE_SQL,SLEEP_SQL,CLEAN_SQL,LATE_SQL}


def validate_fault(settings):
    if settings!=dict(statement_ms=1500,count=8,sleep_seconds=.4,sql_seconds=2,reserve=.2) or type(settings.get('count')) is not int:
        raise ValueError('short_fault_conditions')


def validate_fixture(value,nonce):
    # Reuse B1 strict role/host/template/nonce checks without weakening its prefix.
    translated=dict(value)
    if value.get('database')!=PREFIX+nonce:raise ValueError('short_binding_invalid')
    translated['database']=b1.PREFIX+nonce
    for key in ('admin_url','runtime_url'):
        url=make_url(value[key])
        if url.database!=value['database']:raise ValueError('short_binding_invalid')
        translated[key]=url.set(database=translated['database']).render_as_string(hide_password=False)
    b1.validate_fixture(translated,nonce)
    return value


def validate_alarm_witness(observation,statement,alarm):
    assert observation is not None and statement is not None,'short_alarm_witness_missing'
    s=observation['state']
    assert (alarm-.05<=observation['start']<=observation['end']<=alarm
            and statement['start']<=observation['start'] and statement['end'] is None
            and statement['cap_ms']==1500 and statement['pid']==s['pid']
            and s['pid'] is not None and s['transaction_open'] and s['locked']
            and s['wait_event']=='PgSleep' and s['value']==0),'short_alarm_witness_unestablished'


def validate_recovery(caller,snapshot,lock,deadline):
    assert (caller['deadline']==deadline and caller['elapsed_seconds']<2
            and all(caller[k] for k in ('owner_done','timer_done','driver_closed'))
            and snapshot['start']<=snapshot['end']<=deadline
            and lock['start']<=lock['end']<=deadline
            and snapshot['state']['pid'] is None and not snapshot['state']['transaction_open']
            and not snapshot['state']['locked'] and snapshot['state']['value']==0
            and lock['value']==0),'short_recovery_unestablished'


async def execute_sql(c,sql,params,records,cutoff):
    from sqlalchemy import text
    if sql not in ALLOWED_SQL:raise ValueError('short_undeclared_sql')
    if time.monotonic()>=cutoff:raise TimeoutError('short_no_sql_budget')
    record=dict(sql=sql,start=time.monotonic(),end=None,index=len(records))
    records.append(record)
    try:return await c.execute(text(sql),params or {})
    finally:record['end']=time.monotonic()


class Observer:
    """One already-connected admin socket; every actual await shares a cutoff."""
    def __init__(self,connection):
        self.connection=connection;self.inflight=None;self.history=[];self.closed=False

    async def query(self,sql,params,deadline):
        if time.monotonic()>=deadline:raise TimeoutError('short_observer_late')
        started=time.monotonic();self.inflight=asyncio.current_task()
        try:
            async with asyncio.timeout_at(deadline):
                cursor=await self.connection.execute(sql,params)
                row=await cursor.fetchone() if cursor.description is not None else None
            return dict(start=started,end=time.monotonic(),row=row)
        finally:self.inflight=None

    async def snapshot(self,pid,deadline):
        # Backend wait, open transaction and relation lock come from ONE statement.
        result=await self.query("""SELECT a.pid,a.xact_start IS NOT NULL,a.wait_event,
          EXISTS(SELECT 1 FROM pg_locks l WHERE l.pid=a.pid
            AND l.relation='public.b2_pool_state'::regclass
            AND l.mode='RowExclusiveLock' AND l.granted),
          (SELECT value FROM public.b2_pool_state WHERE id=1)
          FROM (SELECT 1) seed LEFT JOIN pg_stat_activity a
          ON a.pid=%s AND a.datname=current_database() AND a.usename='access_runtime'""",(pid,),deadline)
        row=result.pop('row');result['state']=dict(zip(('pid','transaction_open','wait_event','locked','value'),row))
        self.history.append(result);return result

    async def lock_value(self,deadline):
        # Explicit BEGIN/ROLLBACK, each bounded by the same original SQL deadline.
        started=time.monotonic()
        try:
            await self.query('BEGIN',None,deadline)
            result=await self.query('SELECT value FROM public.b2_pool_state WHERE id=1 FOR UPDATE',None,deadline)
            await self.query('ROLLBACK',None,deadline)
        except BaseException:raise
        return dict(start=started,end=time.monotonic(),value=result['row'][0])

    async def close(self):
        await self.connection.close();self.closed=self.connection.closed


class Coordinator(b1.Coordinator):
    def __init__(self,engine):
        super().__init__(engine);self.alarm_checks={}

    async def timer(self,lease):
        try:
            await asyncio.sleep(max(0,lease.deadline-.2-time.monotonic()))
            lease.event('alarm')
            check=self.alarm_checks.get(lease.token)
            if check is not None:
                # Missing evidence never prevents owned driver shutdown.
                try:check(lease.events[-1]['at'])
                except BaseException as error:lease.witness_failure=str(error)
            await b1.expire_lease(lease,'deadline')
        except asyncio.CancelledError:pass


async def verify_restricted_role(connection):
    cursor=await connection.execute("SELECT rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls FROM pg_roles WHERE rolname='access_runtime'")
    flags=await cursor.fetchone()
    assert flags==(False,False,False,False,False),'short_runtime_role_unrestricted'
    return flags


def persist_receipt(receipt,save):
    try:save();return True
    except BaseException as error:
        receipt.setdefault('persistence_failures',[]).append(type(error).__name__)
        receipt.setdefault('first_nonpass_stage','receipt-persistence')
        receipt['status']='failed'
        return False


async def finalize_owned(receipt,coordinator,pollers,observers,save):
    # Failed persistence must never prevent attempting every owned cleanup.
    persist_receipt(receipt,save);receipt['cleanup_started']=time.monotonic()
    try:receipt['cleanup_seconds']=await coordinator.shutdown()
    except BaseException as error:
        receipt['cleanup_failure']=type(error).__name__;receipt['status']='failed'
    try:
        for task in pollers:
            if not task.done():task.cancel()
        if pollers:await asyncio.gather(*pollers,return_exceptions=True)
    except BaseException as error:
        receipt['poller_cleanup_failure']=type(error).__name__;receipt['status']='failed'
    for observed in observers:
        if not observed.closed:
            try:
                async with asyncio.timeout(2):await observed.close()
            except BaseException as error:
                receipt.setdefault('observer_close_failures',[]).append(type(error).__name__);receipt['status']='failed'
    receipt['owned_tasks_done']=all(t.done() for t in coordinator.tasks|coordinator.timers|coordinator.shutdown_tasks|pollers)
    receipt['observer_closed']=all(o.closed for o in observers)
    if not receipt['owned_tasks_done'] or not receipt['observer_closed']:receipt['status']='failed'
    persist_receipt(receipt,save)


async def run_stages(stages,receipt,save,guard):
    for name,operation in stages:
        guard();stage=dict(name=name,status='running');receipt['stages'].append(stage);save()
        started=time.monotonic()
        try:
            async with asyncio.timeout(90):await operation(stage)
            stage.update(status='passed',stage_wall_seconds=time.monotonic()-started)
        except BaseException as error:
            stage.update(status='failed',failure_type=type(error).__name__,
                         failure_id=str(error) if isinstance(error,AssertionError) else 'short_operation_failed',
                         stage_wall_seconds=time.monotonic()-started)
            receipt.update(status='failed',first_nonpass_stage=name);persist_receipt(receipt,save);raise
        save()


async def run_matrix(fixture,nonce,output,plan,guard):
    import psycopg
    from sqlalchemy import event
    from sqlalchemy.ext.asyncio import create_async_engine
    validate_fault(FAULT);validate_fixture(fixture,nonce);guard()
    output=Path(output)
    if output.exists() or output.is_symlink():raise ValueError('short_receipt_exists')
    receipt=dict(status='incomplete',started_at=datetime.now(timezone.utc).isoformat(),stages=[],
      database=fixture['database'],nonce=nonce,fixed_bounds=FAULT,qualification=False,
      scope='acquired leases only; pre-driver acquisition and owner integration deferred')
    def save():output.write_text(json.dumps(receipt,indent=2)+'\n')
    engine=create_async_engine(make_url(fixture['runtime_url']),pool_size=5,max_overflow=0,pool_timeout=.25,
       connect_args={'connect_timeout':2},echo=False)
    coordinator=Coordinator(engine);observers=set();observer=None;pollers=set()
    emitted=[]
    def emitted_sql(c,cursor,statement,parameters,context,executemany):
        # Driver-expanded parameter syntax differs; compare to the compiled source.
        source=str(context.compiled.statement) if context.compiled is not None else statement
        if source not in ALLOWED_SQL:raise ValueError('short_undeclared_driver_sql')
        emitted.append(dict(sql=source,at=time.monotonic(),executemany=executemany))
    event.listen(engine.sync_engine,'before_cursor_execute',emitted_sql)
    async def prepare(c,lease,records,readonly=True):
        cutoff=lease.deadline-.2;a,o=str(uuid4()),str(uuid4())
        await execute_sql(c,'SET TRANSACTION READ ONLY' if readonly else 'SET TRANSACTION READ WRITE',None,records,cutoff)
        await execute_sql(c,CONTEXT_SQL,dict(a=a,o=o),records,cutoff)
        row=(await execute_sql(c,IDENTITY_SQL,None,records,cutoff)).one()
        assert row[1:]==('access_runtime',a,o,'on' if readonly else 'off','1500ms'),'short_actual_context_or_cap_invalid'
        return row[0]
    async def short(stage):
        stage.update(statements=[],caller={});pid=[];leases=[];latest=[];active=[];poll_error=[];ready=asyncio.Event()
        async def poll(lease):
            try:
                while time.monotonic()<lease.deadline-.2:
                    snapshot=await observer.snapshot(pid[0],min(lease.deadline-.2,time.monotonic()+.05))
                    latest[:]=[snapshot]
                    await asyncio.sleep(.01)
            except BaseException as error:
                if not isinstance(error,asyncio.CancelledError):poll_error.append(type(error).__name__)
        async def operation(c,lease):
            leases.append(lease);pid.append(await prepare(c,lease,stage['statements'],False))
            stage.update(backend=pid[0],sql_start=lease.deadline-2,original_deadline=lease.deadline,alarm_due=lease.deadline-.2)
            await execute_sql(c,UPDATE_SQL,None,stage['statements'],lease.deadline-.2)
            def alarm_check(alarm):
                stage['alarm_at']=alarm;stage['near_alarm']=latest[-1] if latest else None
                stage['active_at_alarm']=dict(active[-1]) if active else None
                validate_alarm_witness(stage['near_alarm'],stage['active_at_alarm'],alarm)
                assert not poll_error,'short_observer_uncertainty'
                intervals=[b['start']-a['start'] for a,b in zip(observer.history,observer.history[1:])]
                stage['observer_start_intervals']=intervals
                assert all(0<=gap<=.05 for gap in intervals),'short_observer_interval_exceeded'
            coordinator.alarm_checks[lease.token]=alarm_check
            task=asyncio.create_task(poll(lease));pollers.add(task);ready.set()
            for index in range(8):
                if time.monotonic()>=lease.deadline-.2:raise TimeoutError('short_no_sql_budget')
                current=dict(index=index,start=time.monotonic(),end=None,cap_ms=1500,pid=pid[0]);active[:]=[current]
                try:
                    row=(await execute_sql(c,SLEEP_SQL,None,stage['statements'],lease.deadline-.2)).one()
                    assert row[1:]==('1500ms',pid[0]),'short_actual_statement_cap_invalid'
                finally:current['end']=time.monotonic()
            raise AssertionError('short_sequence_finished_before_alarm')
        try:
            await coordinator.execute(operation,stage['caller'])
            assert leases and not hasattr(leases[0],'witness_failure'),getattr(leases[0],'witness_failure','short_lease_missing') if leases else 'short_lease_missing'
            assert stage['caller'].get('cancelled'),'short_server_timeout_or_no_alarm'
            names=[e['event'] for e in stage['caller']['events']]
            assert names==['alarm','driver_close_started','driver_closed','owner_cancelled'],'short_close_cancel_order'
            deadline=stage['original_deadline']
            # Observer is already connected. No fresh connect or thread enters reserve.
            for task in pollers:
                if not task.done():task.cancel()
            if pollers:await asyncio.gather(*pollers,return_exceptions=True)
            # Probe disappearance in bounded intervals; do not infer from socket close.
            while True:
                stage['server_recovery']=await observer.snapshot(pid[0],deadline)
                if stage['server_recovery']['state']['pid'] is None:break
                await asyncio.sleep(min(.005,max(0,deadline-time.monotonic())))
            stage['lock_reacquisition']=await observer.lock_value(deadline)
            validate_recovery(stage['caller'],stage['server_recovery'],stage['lock_reacquisition'],deadline)
        finally:
            for task in pollers:
                if not task.done():task.cancel()
            if pollers:await asyncio.gather(*pollers,return_exceptions=True)
            stage['pollers_done']=all(t.done() for t in pollers)
            stage['observer_failures']=poll_error
    async def reborrow(stage):
        previous=[];stage.update(old={},new={},statements=[])
        async def first(c,lease):stage['old_backend']=await prepare(c,lease,stage['statements'])
        await coordinator.execute(first,stage['old'],hold_deadline=previous)
        old=previous[0]
        assert not old.active and old.disposition=='checkin','short_old_token_not_retired'
        await asyncio.sleep(max(0,old.deadline-time.monotonic()-.5))
        async def second(c,lease):
            stage['new_backend']=await prepare(c,lease,stage['statements'])
            assert stage['new_backend']==stage['old_backend'] and lease.driver is old.driver,'short_reborrow_identity_missing'
            stage['new_driver_identity']=id(lease.driver)
            await asyncio.sleep(max(0,old.deadline-time.monotonic()+.1))
            stage['late_horizon_at']=time.monotonic()
            assert not lease.driver.closed,'short_old_alarm_closed_new_lease'
            row=(await execute_sql(c,LATE_SQL,None,stage['statements'],lease.deadline-.2)).one()
            assert row==(stage['new_backend'],'on'),'short_reborrow_context_invalid'
        await coordinator.execute(second,stage['new'])
        assert old.timer.done() and not old.events,'short_old_alarm_survived'
    async def shutdown(stage):
        ready=asyncio.Event();held=[];stage.update(caller={},statements=[])
        async def operation(c,lease):
            stage['backend']=await prepare(c,lease,stage['statements']);held.append(lease);ready.set()
            await asyncio.Event().wait()
        task=asyncio.create_task(coordinator.execute(operation,stage['caller']))
        try:
            await asyncio.wait_for(ready.wait(),.5)
            assert held[0].active and engine.pool.checkedout()==1,'short_shutdown_missing_active_lease'
            stage['shutdown_started']=time.monotonic()
            await coordinator.shutdown();await task
            cutoff=stage['shutdown_started']+20
            stage['server_after']=await observer.snapshot(stage['backend'],cutoff)
            await observer.close();stage['observer_closed']=observer.closed
            stage['shutdown_finished']=time.monotonic()
            assert stage['server_after']['state']['pid'] is None,'short_shutdown_backend_survived'
            assert all(t.done() for t in coordinator.tasks|coordinator.timers|coordinator.shutdown_tasks|pollers),'short_shutdown_work_survived'
            assert observer.closed and engine.pool.checkedout()==0 and stage['shutdown_finished']<cutoff,'short_shutdown_bound'
            try:await coordinator.execute(lambda *_:None,{})
            except ValueError as error:assert str(error)=='cleanup_admission_stopped'
            else:raise AssertionError('short_shutdown_admitted')
            stage['admission_stopped']=True
        finally:
            if not task.done():
                if held:await b1.expire_lease(held[0],'owned-finalization')
                else:task.cancel()
                await asyncio.gather(task,return_exceptions=True)
    try:
        save()
        # Connection establishment is before SQL proof timing; it is not acquisition acceptance.
        async with asyncio.timeout(2):
            connection=await psycopg.AsyncConnection.connect(fixture['admin_url'],autocommit=True,connect_timeout=2)
        observer=Observer(connection);observers.add(observer)
        async with asyncio.timeout(2):
            cursor=await connection.execute("SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()")
            assert await cursor.fetchone()==('access-b2:'+nonce,),'short_clone_comment_invalid'
            receipt['runtime_role_flags']=await verify_restricted_role(connection)
            await connection.execute("SET statement_timeout='50ms'")
            await connection.execute("SET lock_timeout='50ms'")
        # Warm ordinary dialect setup outside the acquired-lease fault. No business SQL.
        async with asyncio.timeout(2):
            c=await engine.connect();await c.close()
        await run_stages(list(zip(STAGES,(short,reborrow,shutdown))),receipt,save,guard)
        receipt['status']='passed'
    except BaseException as error:
        receipt.setdefault('first_nonpass_stage','guard-or-setup');receipt['status']='failed'
        receipt.setdefault('failure_type',type(error).__name__);persist_receipt(receipt,save)
    finally:
        await finalize_owned(receipt,coordinator,pollers,observers,save)
        receipt['unexecuted_stages']=[name for name in STAGES if name not in [s['name'] for s in receipt['stages']]]
        receipt['emitted_sql']=emitted;receipt['finished_at']=datetime.now(timezone.utc).isoformat();persist_receipt(receipt,save)
    if receipt['status']!='passed':raise RuntimeError('short_matrix_failed')
