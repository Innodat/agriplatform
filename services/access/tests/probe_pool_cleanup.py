"""B1 isolated acquired-lease proof; never imported by the Access application.

Uses public SQLAlchemy connection/pool events and public Psycopg driver close.
One operation task owns SQLAlchemy until it is quiescent. A per-checkout token
retires synchronously on checkin; its timer cannot affect the next borrower.
"""
import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import time
from uuid import uuid4

from sqlalchemy.engine import make_url
sys.path.insert(0, str(Path(__file__).resolve().parent))
from identity_native_guard import guard as native_guard, ROOT, RUN

PREFIX = 'apc_88a737ddad7b_'
TEMPLATE = 'pep_88a737ddad7b_637fdaa0'
SQL_SECONDS = 2
CLEANUP_RESERVE = .2
SHUTDOWN_SECONDS = 20
STAGES = ('exit-fault', 'driver-wait', 'reborrow', 'shutdown')


def validate_fixture(value, nonce):
    try:
        if (set(value) != {'schema_version','run_id','nonce','database','template','runtime_url','admin_url'}
            or type(value['schema_version']) is not int or value['schema_version'] != 1
            or value['run_id'] != RUN or value['nonce'] != nonce
            or not isinstance(nonce,str) or not re.fullmatch('[a-f0-9]{32}',nonce)
            or value['database'] != PREFIX+nonce or value['template'] != TEMPLATE): raise ValueError()
        for key,role in [('runtime_url','access_runtime'),('admin_url','supabase_admin')]:
            url=make_url(value[key])
            if (url.drivername not in ('postgresql','postgresql+psycopg') or url.username != role
                or not url.password or url.host != '127.0.0.1' or url.port != 55582
                or url.database != value['database'] or url.query): raise ValueError()
    except (KeyError,TypeError,ValueError): raise ValueError('cleanup_binding_invalid') from None
    native_guard()
    return value


def check_deadline(plan, now=None):
    if (now or datetime.now(timezone.utc)) >= datetime.fromisoformat(plan['deadline']):
        raise ValueError('cleanup_checkpoint_deadline')


def check_sources(root, expected):
    for name,digest in expected.items():
        path=Path(root)/name
        if not path.is_file() or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError('cleanup_source_mismatch')


def verify_bundle(bundle, provenance):
    sys.path.insert(0,str(ROOT/'services/access/deployment'))
    from verify_runtime import inventory
    expected=provenance['files'];actual=inventory(Path(bundle))
    if set(actual)!=set(expected): raise ValueError('cleanup_bundle_inventory')
    if actual!=expected: raise ValueError('cleanup_source_mismatch')
    return len(actual)


@dataclass(eq=False)
class Lease:
    token: str
    driver: object
    owner: object
    deadline: float
    active: bool = True
    disposition: str | None = None
    events: list = field(default_factory=list)
    timer: object = None
    record: object = None
    connection: object = None

    def retire(self, reason):
        self.active=False; self.disposition=reason
        if self.timer is not None and self.timer is not asyncio.current_task(): self.timer.cancel()

    def event(self, name):
        self.events.append({'event':name,'at':time.monotonic()})


async def expire_lease(lease, reason):
    if not lease.active: return
    lease.event('driver_close_started')
    await lease.driver.close()
    lease.event('driver_closed')
    if not lease.owner.done():
        lease.owner.cancel();lease.event('owner_cancelled')
    lease.disposition=reason


class Coordinator:
    def __init__(self, engine):
        from sqlalchemy import event
        self.engine=engine;self.admitting=True;self.leases=set();self.tasks=set();self.timers=set()
        self.pending={};self.completions=set();self.shutdown_tasks=set()
        def checkout(dbapi,record,proxy):
            # Assign exact public pool record while engine.connect owns this checkout.
            owner=asyncio.current_task();self.pending[owner]=record
        def checkin(dbapi,record):
            lease=record.info.pop('b1_lease',None)
            if lease is not None: lease.retire('checkin')
        self.checkout=checkout;self.checkin=checkin
        event.listen(engine.sync_engine,'checkout',checkout)
        event.listen(engine.sync_engine,'checkin',checkin)

    async def timer(self, lease):
        try:
            await asyncio.sleep(max(0,lease.deadline-CLEANUP_RESERVE-asyncio.get_running_loop().time()))
            await expire_lease(lease,'deadline')
        except asyncio.CancelledError: pass

    async def execute(self, operation, evidence, *, hold_deadline=None):
        if not self.admitting: raise ValueError('cleanup_admission_stopped')
        completion=asyncio.current_task();self.completions.add(completion)
        loop=asyncio.get_running_loop();started=loop.time();deadline=started+SQL_SECONDS
        c=None;lease=None;owner=None
        async def owned():
            nonlocal c,lease,owner
            owner=asyncio.current_task()
            # Known open gap: pre-driver acquisition is not proved by this candidate.
            async with asyncio.timeout_at(min(deadline-CLEANUP_RESERVE,started+.25)):
                c=await self.engine.connect()
            raw=await c.get_raw_connection()
            record=self.pending.pop(owner)
            lease=Lease(uuid4().hex,raw.driver_connection,owner,deadline,record=record,connection=c)
            record.info['b1_lease']=lease;self.leases.add(lease)
            lease.timer=asyncio.create_task(self.timer(lease));self.timers.add(lease.timer)
            try:
                if loop.time()>=deadline-CLEANUP_RESERVE: raise TimeoutError('cleanup_no_sql_budget')
                await operation(c,lease)
                await c.close()
            except BaseException:
                # SQLAlchemy disposition is serialized by execute after this task exits.
                raise
        task=asyncio.create_task(owned());self.tasks.add(task)
        primary=None
        try:
            await task
        except asyncio.CancelledError:
            evidence['cancelled']=True
        except BaseException as error:
            primary=error
            evidence['primary_failure_type']=type(error).__name__
        finally:
            # The owner is now quiescent, so public invalidation cannot race its SQL.
            try:
                if lease is not None:
                    evidence.update(token=lease.token,driver_identity=id(lease.driver),deadline=deadline,
                                    owner_done=task.done(),events=lease.events)
                    if lease.active:
                        lease.retire('invalidated-after-owner')
                        if c is not None:
                            await c.invalidate()
                            await c.close()
                elif c is not None: await c.close()
            except BaseException as error:
                evidence.setdefault('cleanup_failures',[]).append(type(error).__name__)
                if primary is None: primary=error
            finally:
                try:
                    if lease is not None:
                        if lease.timer is not None:
                            lease.timer.cancel()
                            await asyncio.gather(lease.timer,return_exceptions=True)
                        evidence.update(driver_closed=lease.driver.closed,disposition=lease.disposition,
                                        timer_done=lease.timer.done(),elapsed_seconds=loop.time()-started)
                        if hold_deadline is not None: hold_deadline.append(lease)
                finally:
                    self.pending.pop(task,None)
                    self.completions.discard(completion)
        if primary is not None: raise primary
        assert loop.time()<deadline,'cleanup_sql_wall_bound_failed'
        return lease

    async def shutdown(self):
        started=time.monotonic();self.admitting=False
        async def owned_shutdown():
            for lease in self.leases:
                if lease.active: await expire_lease(lease,'shutdown')
            if self.tasks: await asyncio.gather(*list(self.tasks),return_exceptions=True)
            if self.completions: await asyncio.gather(*list(self.completions),return_exceptions=True)
            for timer in self.timers:
                if not timer.done(): timer.cancel()
            if self.timers: await asyncio.gather(*self.timers,return_exceptions=True)
            assert not any(not t.done() for t in self.tasks|self.timers),'cleanup_shutdown_task_survived'
            assert self.engine.pool.checkedout()==0,'cleanup_shutdown_checkout_survived'
            await self.engine.dispose()
        work=asyncio.create_task(owned_shutdown());self.shutdown_tasks.add(work)
        _,pending=await asyncio.wait({work},timeout=SHUTDOWN_SECONDS)
        if pending:
            work.cancel()
            # One cooperative turn only: cancellation-resistant disposal is not
            # awaited past the bound or claimed as completed shutdown/recovery.
            await asyncio.sleep(0)
            raise TimeoutError('cleanup_shutdown_wall_bound')
        await work
        assert time.monotonic()-started<SHUTDOWN_SECONDS,'cleanup_shutdown_wall_bound_failed'
        return time.monotonic()-started


async def run_stages(stages,receipt,save,guard,observe):
    for name,operation in stages:
        guard();active={'name':name,'status':'running'};receipt['stages'].append(active);save()
        started=time.monotonic()
        try:
            async with asyncio.timeout(90): await operation(active)
            active.update(status='passed',stage_wall_seconds=time.monotonic()-started)
        except BaseException as error:
            active.update(status='failed',failure_type=type(error).__name__,
                          failure_id=str(error) if isinstance(error,AssertionError) else 'cleanup_operation_failed',
                          stage_wall_seconds=time.monotonic()-started)
            receipt.update(status='failed',first_nonpass_stage=name,failure_type=type(error).__name__)
            save()
            try: active['server_at_failure']=await asyncio.to_thread(observe)
            except BaseException as diagnostic: active['observation_failure']=type(diagnostic).__name__
            save();raise
        save()


async def _prepare_connection(c, readonly=True):
    from sqlalchemy import text
    a,o=str(uuid4()),str(uuid4())
    await c.execute(text('SET TRANSACTION READ ONLY' if readonly else 'SET TRANSACTION READ WRITE'))
    await c.execute(text("SELECT set_config('app.account_id',:a,true),set_config('app.org_id',:o,true),set_config('statement_timeout','1500ms',true)"),{'a':a,'o':o})
    row=(await c.execute(text("SELECT pg_backend_pid(),current_user,current_setting('app.account_id'),current_setting('app.org_id'),current_setting('transaction_read_only')"))).one()
    assert row[1:]==('access_runtime',a,o,'on' if readonly else 'off'),'cleanup_context_invalid'
    return row[0]


async def _driver_wait_operation(c, lease, backend, lease_ref, started):
    from sqlalchemy import text
    backend.append(await _prepare_connection(c,readonly=False));lease_ref.append(lease)
    started.set()
    await c.execute(text('WITH changed AS (UPDATE public.b1_pool_state SET value=value+1 WHERE id=1 RETURNING value) SELECT value,pg_sleep(10) FROM changed'))


def _require_driver_wait_eligible():
    # The retained1500ms server cap precedes the1800ms lease alarm. The old
    # undeclared10s override is not an eligible way to force this witness.
    # A future native checkpoint needs a separately designed eligible fault.
    if 1.5 <= SQL_SECONDS-CLEANUP_RESERVE:
        raise ValueError('cleanup_driver_wait_fault_not_eligible')


async def _finalize_matrix(receipt, observe, shutdown, save, owned_done):
    def failed(stage):
        if receipt['status']!='failed': receipt.update(status='failed',first_nonpass_stage=stage)
    try: receipt['before_final_cleanup']=await asyncio.to_thread(observe)
    except BaseException as error:
        receipt['before_final_observation_failure']=type(error).__name__;failed('final-observation')
    # A failed diagnostic must never skip the owned shutdown attempt.
    try: receipt['final_cleanup_seconds']=await shutdown()
    except BaseException as error:
        receipt['final_cleanup_failure']=type(error).__name__;failed('final-cleanup')
    try: receipt['after_final_cleanup']=await asyncio.to_thread(observe)
    except BaseException as error:
        receipt['after_final_observation_failure']=type(error).__name__;failed('final-observation')
    receipt['owned_tasks_done']=owned_done()
    if not receipt['owned_tasks_done']: failed('final-cleanup')
    save()


def _require_matrix_success(receipt):
    if receipt['status']!='passed': raise RuntimeError('cleanup_matrix_failed')


async def run_matrix(fixture,nonce,output,plan,guard):
    import psycopg
    from sqlalchemy import event,text
    from sqlalchemy.ext.asyncio import create_async_engine
    validate_fixture(fixture,nonce);guard()
    output=Path(output)
    if output.exists() or output.is_symlink(): raise ValueError('cleanup_receipt_exists')
    engine=create_async_engine(make_url(fixture['runtime_url']).set(drivername='postgresql+psycopg'),
                               pool_size=5,max_overflow=0,pool_timeout=.25,connect_args={'connect_timeout':2},echo=False)
    coordinator=Coordinator(engine)
    admin=make_url(fixture['admin_url']).set(drivername='postgresql').render_as_string(hide_password=False)
    receipt={'status':'incomplete','started_at':datetime.now(timezone.utc).isoformat(),'database':fixture['database'],
             'nonce':nonce,'stages':[],'fixed_bounds':{'sql':2,'cleanup_reserve':.2,'shutdown':20},
             'qualification':False,'scope':'acquired leases only; pre-driver acquisition remains unproved'}
    def save(): output.write_text(json.dumps(receipt,indent=2)+'\n')
    def observe():
        with psycopg.connect(admin,autocommit=True,connect_timeout=2) as c:
            c.execute("SET statement_timeout='500ms'")
            return {'backends':[dict(pid=r[0],state=r[1],transaction_open=r[2],wait_type=r[3],wait_event=r[4])
                    for r in c.execute("SELECT pid,state,xact_start IS NOT NULL,wait_event_type,wait_event FROM pg_stat_activity WHERE datname=current_database() AND usename='access_runtime' ORDER BY pid")],
                    'value':c.execute('SELECT value FROM public.b1_pool_state WHERE id=1').fetchone()[0],
                    'locks':[list(r) for r in c.execute("SELECT pid,mode,granted FROM pg_locks WHERE relation='public.b1_pool_state'::regclass ORDER BY pid,mode")]}
    def unlocked():
        with psycopg.connect(admin,connect_timeout=2) as c:
            c.execute("SET LOCAL lock_timeout='300ms'")
            return c.execute('SELECT value FROM public.b1_pool_state WHERE id=1 FOR UPDATE').fetchone()[0]
    async def replacement(stage):
        async def check(c,lease):
            row=(await c.execute(text("SELECT COALESCE(current_setting('app.account_id',true),''),COALESCE(current_setting('app.org_id',true),''),current_setting('transaction_read_only')"))).one()
            assert row==('','','off'),'cleanup_replacement_context_leaked'
            await c.rollback();stage['next_backend']=await _prepare_connection(c)
        stage['replacement']={};await coordinator.execute(check,stage['replacement'])
    async def rollback_witness(stage):
        # Server observations are distinct from caller completion/driver-close claims.
        stage['server_after']=await asyncio.to_thread(observe);stage['lock_reacquired_value']=await asyncio.to_thread(unlocked)
        assert stage['server_after']['value']==0 and stage['lock_reacquired_value']==0,'cleanup_rollback_not_observed'
        assert not stage['server_after']['locks'],'cleanup_lock_survived'
        assert not any(b['transaction_open'] for b in stage['server_after']['backends']),'cleanup_transaction_survived'
    async def exit_fault(stage):
        entered=asyncio.Event();fired=[]
        def delay(c):
            if not fired:
                fired.append(True);entered.set()
                c.connection.dbapi_connection.run_async(lambda _:asyncio.sleep(2.2))
        event.listen(engine.sync_engine,'rollback',delay)
        async def work(c,lease):
            await _prepare_connection(c,readonly=False)
            # Deliberately writable fault transaction only, under the restricted role.
            await c.execute(text('UPDATE public.b1_pool_state SET value=value+1 WHERE id=1'))
            stage['before_cleanup']=await asyncio.to_thread(observe)
        try:
            stage['caller']={};await coordinator.execute(work,stage['caller'])
            assert entered.is_set() and stage['caller'].get('cancelled'),'cleanup_exit_fault_not_triggered'
            assert stage['caller']['driver_closed'] and stage['caller']['owner_done'],'cleanup_exit_not_discarded'
        finally: event.remove(engine.sync_engine,'rollback',delay)
        stage['injected_cleanup_delay_seconds']=2.2
        await rollback_witness(stage);await replacement(stage)
    async def driver_wait(stage):
        _require_driver_wait_eligible()
        started=asyncio.Event();backend=[];lease_ref=[]
        stage['caller']={};task=asyncio.create_task(coordinator.execute(
            lambda c,lease:_driver_wait_operation(c,lease,backend,lease_ref,started),stage['caller']))
        try:
            await asyncio.wait_for(started.wait(),.5)
            for _ in range(60):
                snapshot=await asyncio.to_thread(observe)
                if any(b['pid']==backend[0] and b['wait_event']=='PgSleep' for b in snapshot['backends']):break
                await asyncio.sleep(.005)
            else: raise AssertionError('cleanup_driver_wait_not_observed')
            stage['before_cancel']=snapshot
            assert any(r[0]==backend[0] and r[1]=='RowExclusiveLock' for r in snapshot['locks']),'cleanup_query_lock_missing'
            # Exercise the real lease deadline, rather than an arbitrary external timeout.
            await task
            assert stage['caller'].get('cancelled') and stage['caller']['driver_closed'],'cleanup_driver_wait_not_cancelled'
            names=[e['event'] for e in stage['caller']['events']]
            assert names==['driver_close_started','driver_closed','owner_cancelled'],'cleanup_close_cancel_order_invalid'
        finally:
            if not task.done():
                if lease_ref: await expire_lease(lease_ref[0],'owned-finalization')
                else: task.cancel()
                await asyncio.gather(task,return_exceptions=True)
        await rollback_witness(stage);await replacement(stage)
    async def reborrow(stage):
        prior=[];current=[]
        async def first(c,lease): stage['old_backend']=await _prepare_connection(c)
        stage['old']={};await coordinator.execute(first,stage['old'],hold_deadline=prior)
        assert not prior[0].active and prior[0].disposition=='checkin','cleanup_old_token_not_retired'
        # Start the second lease late enough that the old horizon falls inside its2s budget.
        await asyncio.sleep(max(0,prior[0].deadline-asyncio.get_running_loop().time()-.5))
        async def second(c,lease):
            stage['new_backend']=await _prepare_connection(c);current.append(lease)
            stage['new_driver_identity']=id(lease.driver)
            assert stage['new_backend']==stage['old_backend'],'cleanup_actual_reborrow_missing'
            assert lease.driver is prior[0].driver,'cleanup_driver_identity_changed'
            await asyncio.sleep(max(0,prior[0].deadline-asyncio.get_running_loop().time()+.1))
            stage['late_horizon_at']=asyncio.get_running_loop().time()
            assert not lease.driver.closed,'cleanup_retired_timer_closed_borrower'
            row=(await c.execute(text("SELECT pg_backend_pid(),current_setting('transaction_read_only')"))).one()
            assert row==(stage['new_backend'],'on'),'cleanup_late_context_invalid'
        stage['new']={};await coordinator.execute(second,stage['new'])
        assert prior[0].timer.done() and not prior[0].events,'cleanup_old_deadline_task_survived'
        stage['server_after']=await asyncio.to_thread(observe)
    async def shutdown(stage):
        entered=asyncio.Event();held=[]
        async def work(c,lease):
            stage['backend']=await _prepare_connection(c);held.append(lease);entered.set()
            await asyncio.Event().wait()
        stage['caller']={};task=asyncio.create_task(coordinator.execute(work,stage['caller']))
        try:
            await asyncio.wait_for(entered.wait(),.5)
            assert held[0].active and engine.pool.checkedout()>=1,'cleanup_shutdown_no_active_lease'
            stage['before_shutdown']=await asyncio.to_thread(observe)
            stage['elapsed_seconds']=await coordinator.shutdown();await task
            stage['after_shutdown']=await asyncio.to_thread(observe)
            assert not stage['after_shutdown']['backends'],'cleanup_shutdown_backend_survived'
            assert all(t.done() for t in coordinator.tasks|coordinator.timers),'cleanup_shutdown_task_survived'
            async def forbidden(c,lease): raise AssertionError('cleanup_shutdown_admitted')
            try: await coordinator.execute(forbidden,{})
            except ValueError as e: assert str(e)=='cleanup_admission_stopped'
            else: raise AssertionError('cleanup_shutdown_admitted')
            stage['admission_stopped']=True;stage['checkedout']=engine.pool.checkedout()
        finally:
            if not task.done():
                if held: await expire_lease(held[0],'owned-finalization')
                else: task.cancel()
                await asyncio.gather(task,return_exceptions=True)
    save()
    try:
        with psycopg.connect(admin,connect_timeout=2) as c:
            assert c.execute("SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()==('access-b1:'+nonce,),'cleanup_clone_comment_invalid'
            assert c.execute("SELECT rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls FROM pg_roles WHERE rolname='access_runtime'").fetchone()==(False,False,False,False,False),'cleanup_runtime_role_unrestricted'
        await run_stages(list(zip(STAGES,[exit_fault,driver_wait,reborrow,shutdown])),receipt,save,guard,observe)
        receipt['status']='passed'
    except BaseException:
        if receipt['status']!='failed':receipt.update(status='failed',first_nonpass_stage='guard')
        save();raise
    finally:
        # Owned terminal cleanup is separate from shutdown acceptance, including on failure.
        await _finalize_matrix(receipt,observe,coordinator.shutdown,save,
            lambda:all(t.done() for t in coordinator.tasks|coordinator.timers|coordinator.shutdown_tasks))
        receipt['unexecuted_stages']=[name for name in STAGES if name not in [s['name'] for s in receipt['stages']]]
        receipt['finished_at']=datetime.now(timezone.utc).isoformat();save()
    _require_matrix_success(receipt)
