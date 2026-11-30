"""B0 proof machinery only; never imported by the Access application.

Private fixture/nonce guards precede connection. Sequential native probes retain
the first nonpass and omit raw database errors and connection URLs from receipts.
"""
from pathlib import Path
import re
import sys

from sqlalchemy.engine import make_url

sys.path.insert(0, str(Path(__file__).resolve().parent))
from identity_native_guard import guard as native_guard, RUN, ROOT

PREFIX = 'apb_88a737ddad7b_'
TEMPLATE = 'pep_88a737ddad7b_637fdaa0'
POOL_SIZE = 5
POOL_TIMEOUT = .25
SQL_SECONDS = 2
CAPABILITY_SECONDS = 5
DISCOVERY_SECONDS = 3
SHUTDOWN_SECONDS = 20


def validate_fixture(fixture, nonce):
    """Refuse all selectors before native inspection or engine construction."""
    try:
        if (set(fixture) != {'schema_version','run_id','nonce','database','template','runtime_url','admin_url'}
            or type(fixture['schema_version']) is not int or fixture['schema_version'] != 1
            or fixture['run_id'] != RUN or fixture['nonce'] != nonce
            or not isinstance(nonce, str) or not re.fullmatch('[a-f0-9]{32}', nonce)
            or fixture['database'] != PREFIX + nonce or fixture['template'] != TEMPLATE):
            raise ValueError()
        for key, role in (('runtime_url','access_runtime'),('admin_url','supabase_admin')):
            url = make_url(fixture[key])
            if (url.drivername not in ('postgresql','postgresql+psycopg') or url.username != role
                or not url.password or url.host != '127.0.0.1' or url.port != 55582
                or url.database != fixture['database'] or url.query):
                raise ValueError()
    except (KeyError, TypeError, ValueError):
        raise ValueError('pool_probe_binding_invalid') from None
    native_guard()
    return fixture


def create_async_engine(*args, **kwargs):
    from sqlalchemy.ext.asyncio import create_async_engine as factory
    return factory(*args, **kwargs)


def make_engine(fixture, nonce):
    validate_fixture(fixture, nonce)
    return create_async_engine(make_url(fixture['runtime_url']).set(drivername='postgresql+psycopg'),
        pool_size=POOL_SIZE, max_overflow=0, pool_timeout=POOL_TIMEOUT,
        connect_args={'connect_timeout': 2}, echo=False)


def optional_observation(receipt, key, observe):
    """Diagnostics cannot replace a primary failure or skip owned cleanup."""
    try:
        receipt[key] = observe()
    except BaseException as error:
        receipt.setdefault('observation_failures', []).append(
            dict(observation=key, failure_type=type(error).__name__))


def assert_rollback_values(stage):
    assert stage['after_cleanup']['value'] == 0, 'cleanup_value_not_rolled_back'
    assert stage['lock_reacquired_value'] == 0, 'cleanup_lock_value_not_rolled_back'


async def finalize_probe(receipt, engine, observe, save):
    from datetime import datetime, timezone
    original_failure = receipt['status'] == 'failed'
    disposal_error = None
    try:
        optional_observation(receipt, 'before_final_dispose', observe)
        try:
            await engine.dispose()
        except BaseException as error:
            disposal_error = error
            receipt['disposal_failure'] = dict(failure_type=type(error).__name__)
            if not original_failure:
                receipt.update(status='failed', failure_type=type(error).__name__,
                               first_nonpass_stage='final-dispose')
        finally:
            optional_observation(receipt, 'after_final_dispose', observe)
    finally:
        receipt['finished_at'] = datetime.now(timezone.utc).isoformat()
        save()
    if disposal_error is not None and not original_failure:
        raise disposal_error


async def execute_stage(active, operation, receipt, save, observe):
    import asyncio, time
    tick = time.monotonic()
    try:
        async with asyncio.timeout(90):
            await operation(active)
        active.update(status='passed', stage_wall_seconds=time.monotonic()-tick)
    except BaseException as error:
        active.update(status='failed', stage_wall_seconds=time.monotonic()-tick,
                      failure_type=type(error).__name__,
                      failure_id=str(error) if isinstance(error, AssertionError) else 'pool_probe_operation_failed')
        receipt.update(status='failed', failure_type=type(error).__name__,
                       first_nonpass_stage=active['name'])
        save()  # Preserve the original nonpass before fallible diagnostic work.
        optional_observation(active, 'server_at_failure', observe)
        raise
    finally:
        save()


async def query_cancel_probe(stage, engine, observe, unlocked, clean_borrow):
    import asyncio, time
    from sqlalchemy import text
    backend=[];started=asyncio.Event()
    async def write():
        async with engine.begin() as c:
            await c.execute(text("SET LOCAL statement_timeout='1500ms'"))
            backend.append((await c.execute(text('SELECT pg_backend_pid()'))).scalar_one());started.set()
            await c.execute(text('WITH changed AS (UPDATE public.b0_pool_state SET value=value+1 WHERE id=1 RETURNING value) SELECT value,pg_sleep(5) FROM changed'))
    tick=time.monotonic();task=asyncio.create_task(write())
    try:
        await asyncio.wait_for(started.wait(),.5)
        witnessed=False
        for _ in range(40):
            snapshot=observe()
            if any(r[0]==backend[0] and r[1]=='RowExclusiveLock' for r in snapshot['locks']): witnessed=True;break
            await asyncio.sleep(.005)
        assert witnessed,'query_row_lock_not_witnessed'
        stage['before_cancel']=snapshot;cancel=time.monotonic();task.cancel()
        try: await task
        except asyncio.CancelledError: pass
        else: raise AssertionError('query_cancellation_not_observed')
        stage['query_before_cancel_seconds']=cancel-tick
        stage['cleanup_seconds']=time.monotonic()-cancel
        stage['total_seconds']=time.monotonic()-tick
        stage['after_cancel']=observe()
        assert stage['total_seconds']<SQL_SECONDS,'query_total_wall_bound_failed'
        assert unlocked()==0 and stage['after_cancel']['value']==0,'query_rollback_not_witnessed'
        stage['next_backend']=await clean_borrow()
        # No socket-finishing callback is installed; a later borrower survives old deadlines.
        await asyncio.sleep(2.05)
        stage['later_backend']=await clean_borrow()
    finally:
        if not task.done(): task.cancel()
        await asyncio.gather(task,return_exceptions=True)



async def run_matrix(fixture, nonce, output, source_inputs):
    """Sequential restricted-role witnesses; stop at the first nonpass.

    Cleanup faults use SQLAlchemy's public rollback event and adapted connection
    run_async hook. They do not modify library code. The injected2.2s delay is a
    fault, not a measurement of normal PostgreSQL rollback latency.
    """
    import asyncio
    from datetime import datetime, timezone
    from hashlib import sha256
    import json
    import time
    from uuid import uuid4
    import psycopg
    from sqlalchemy import event, text
    from sqlalchemy.exc import TimeoutError as PoolTimeout

    validate_fixture(fixture, nonce)
    output = Path(output)
    if output.exists() or output.is_symlink(): raise ValueError('pool_probe_receipt_exists')
    label = 'access-b0-' + nonce
    engine = make_engine(fixture, nonce)
    # Application name binds server observations to this run without credentials.
    engine.sync_engine.dialect  # construct only; no import-time connection
    active = None
    receipt = dict(started_at=datetime.now(timezone.utc).isoformat(), status='incomplete',
                   database=fixture['database'], nonce=nonce, role='access_runtime',
                   qualification=False, stages=[], source_inputs=source_inputs,
                   fixed_bounds=dict(sql=2, capability=5, discovery=3, shutdown=20),
                   fault_note='rollback/exit inject2.2s before rollback through public hooks')
    admin_url = make_url(fixture['admin_url']).set(drivername='postgresql').render_as_string(hide_password=False)

    def save():
        output.write_text(json.dumps(receipt, indent=2)+'\n')

    def current():
        if not all(sha256((ROOT/'services/access'/n).read_bytes()).hexdigest() == h for n,h in source_inputs.items()):
            raise AssertionError('pool_probe_active_source_changed')

    def observe():
        with psycopg.connect(admin_url, connect_timeout=2, autocommit=True) as c:
            c.execute("SET statement_timeout='500ms'")
            return dict(backends=[dict(pid=r[0],state=r[1],transaction_open=r[2],wait_type=r[3],wait_event=r[4])
                for r in c.execute("SELECT pid,state,xact_start IS NOT NULL,wait_event_type,wait_event FROM pg_stat_activity WHERE datname=current_database() AND usename='access_runtime' ORDER BY pid")],
                value=c.execute('SELECT value FROM public.b0_pool_state WHERE id=1').fetchone()[0],
                locks=[list(r) for r in c.execute("SELECT pid,mode,granted FROM pg_locks WHERE relation='public.b0_pool_state'::regclass ORDER BY pid,mode")])

    def unlocked():
        with psycopg.connect(admin_url, connect_timeout=2) as c:
            c.execute("SET LOCAL lock_timeout='300ms'")
            return c.execute('SELECT value FROM public.b0_pool_state WHERE id=1 FOR UPDATE').fetchone()[0]

    async def setup(c, account=None, org=None):
        await c.execute(text('SET TRANSACTION READ ONLY'))
        await c.execute(text("SELECT set_config('statement_timeout','500ms',true),set_config('app.account_id',:a,true),set_config('app.org_id',:o,true)"),
                        dict(a=account or str(uuid4()),o=org or str(uuid4())))

    async def clean_borrow():
        tick=time.monotonic()
        async with asyncio.timeout(1.5):
            async with engine.connect() as c:
                row=(await c.execute(text("SELECT pg_backend_pid(),COALESCE(current_setting('app.account_id',true),''),COALESCE(current_setting('app.org_id',true),''),current_setting('transaction_read_only')"))).one()
                assert row[1:] == ('','','off'), 'returned_context_not_clean'
        assert time.monotonic()-tick<SQL_SECONDS
        return row[0]

    async def reuse(stage):
        pids=[]
        for _ in range(3):
            a,o=str(uuid4()),str(uuid4());tick=time.monotonic()
            async with asyncio.timeout(1.5):
                async with engine.begin() as c:
                    await setup(c,a,o)
                    row=(await c.execute(text("SELECT pg_backend_pid(),current_user,current_setting('app.account_id'),current_setting('app.org_id'),current_setting('transaction_read_only')"))).one()
                    assert row[1:] == ('access_runtime',a,o,'on')
                    pids.append(row[0])
            assert time.monotonic()-tick<SQL_SECONDS
            assert await clean_borrow()==pids[-1]
        assert len(set(pids))==1, 'same_backend_reuse_not_observed'
        stage.update(backend_ids=pids,transaction_local_context_cleared=True,readonly_each_transaction=True,
                     authority_claim='none; GUCs are synthetic context only')

    async def exhaustion(stage):
        held=[]
        try:
            for _ in range(5):
                c=await engine.connect();held.append(c)
                await c.execute(text("SET statement_timeout='500ms'"))
            pids=[(await c.execute(text('SELECT pg_backend_pid()'))).scalar_one() for c in held]
            assert len(set(pids))==5 and engine.pool.checkedout()==5 and engine.pool.overflow()==0
            stage['backend_ids']=pids;stage['attempts']=[]
            for bound in (.25,.08):
                tick=time.monotonic()
                # Ten milliseconds is an inner reserve, not extra deadline allowance.
                try:
                    async with asyncio.timeout(bound-.01):
                        async with engine.connect(): raise AssertionError('sixth_checkout_succeeded')
                except (TimeoutError,PoolTimeout) as error:
                    elapsed=time.monotonic()-tick
                    stage['attempts'].append(dict(remaining_bound_seconds=bound,inner_wait_seconds=bound-.01,
                                                 elapsed_seconds=elapsed,error_type=type(error).__name__))
                    assert elapsed<bound, 'checkout_wall_bound_failed'
                assert engine.pool.checkedout()==5 and engine.pool.overflow()==0
        finally:
            for c in held: await c.close()
        stage['next_backend']=await clean_borrow()

    async def connect_cancel(stage):
        from sqlalchemy import event
        fresh=make_engine(fixture,nonce);entered=asyncio.Event();connect_times=[]
        def entering(*args): connect_times.append(time.monotonic());entered.set()
        event.listen(fresh.sync_engine,'do_connect',entering)
        async def acquire():
            async with fresh.connect() as c: await c.execute(text('SELECT 1'))
        task=asyncio.create_task(acquire());tick=time.monotonic()
        try:
            await asyncio.wait_for(entered.wait(),.5)
            stage['connect_path_entered_seconds']=connect_times[0]-tick
            task.cancel();cancel=time.monotonic()
            try: await task
            except asyncio.CancelledError: pass
            else: raise AssertionError('connect_cancellation_not_observed')
            stage['cancel_to_end_seconds']=time.monotonic()-cancel
            stage['total_seconds']=time.monotonic()-tick
            assert stage['total_seconds']<SQL_SECONDS
            async with fresh.connect() as c:
                assert (await c.execute(text('SELECT current_user'))).scalar_one()=='access_runtime'
            stage['subsequent_driver_operation']=True
            stage['witness_scope']='cancellation after real dialect do_connect entry; no injected network delay'
        finally:
            if not task.done(): task.cancel();await asyncio.gather(task,return_exceptions=True)
            event.remove(fresh.sync_engine,'do_connect',entering)
            await fresh.dispose()
        stage['server_after']=observe()

    async def query_cancel(stage):
        await query_cancel_probe(stage, engine, observe, unlocked, clean_borrow)

    async def cleanup_cancel(stage, mode):
        entered=asyncio.Event();backend=[]
        def delay_rollback(c):
            entered.set()
            c.connection.dbapi_connection.run_async(lambda _:asyncio.sleep(2.2))
        event.listen(engine.sync_engine,'rollback',delay_rollback)
        class RollbackSignal(Exception): pass
        async def operation():
            if mode=='rollback':
                async with engine.begin() as c:
                    await c.execute(text("SET LOCAL statement_timeout='500ms'"))
                    backend.append((await c.execute(text('SELECT pg_backend_pid()'))).scalar_one())
                    await c.execute(text('UPDATE public.b0_pool_state SET value=value+1 WHERE id=1'))
                    raise RollbackSignal()
            else:
                async with engine.connect() as c:
                    await c.execute(text("SET LOCAL statement_timeout='500ms'"))
                    backend.append((await c.execute(text('SELECT pg_backend_pid()'))).scalar_one())
                    await c.execute(text('UPDATE public.b0_pool_state SET value=value+1 WHERE id=1'))
        tick=time.monotonic();task=asyncio.create_task(operation())
        try:
            await asyncio.wait_for(entered.wait(),.75)
            stage.update(fault_injected=True,injected_cleanup_delay_seconds=2.2,backend_id=backend[0],
                         before_cancel=observe(),cleanup_entered_seconds=time.monotonic()-tick)
            cancel=time.monotonic();task.cancel()
            try: await task
            except (asyncio.CancelledError,RollbackSignal): pass
            else:
                if mode=='rollback':raise AssertionError('rollback_cancellation_not_observed')
            stage['cancel_to_cleanup_end_seconds']=time.monotonic()-cancel
            stage['total_seconds']=time.monotonic()-tick
            stage['after_cleanup']=observe()
            # Collect disposition even on deadline failure, before stopping later rows.
            stage['lock_reacquired_value']=unlocked()
            assert_rollback_values(stage)
            assert stage['total_seconds']<SQL_SECONDS,mode+'_total_wall_bound_failed'
        finally:
            event.remove(engine.sync_engine,'rollback',delay_rollback)
            if not task.done():task.cancel();await asyncio.gather(task,return_exceptions=True)
        stage['next_backend']=await clean_borrow()

    async def shutdown(stage):
        entered=asyncio.Event()
        async def lease():
            async with engine.begin() as c:
                await c.execute(text("SET LOCAL statement_timeout='1500ms'"));entered.set()
                await c.execute(text('SELECT pg_sleep(10)'))
        task=asyncio.create_task(lease());await asyncio.wait_for(entered.wait(),.5)
        tick=time.monotonic();task.cancel();await asyncio.gather(task,return_exceptions=True)
        assert engine.pool.checkedout()==0
        await engine.dispose()
        stage.update(elapsed_seconds=time.monotonic()-tick,owned_work_done=task.done(),server=observe())
        assert stage['elapsed_seconds']<SHUTDOWN_SECONDS
        assert not stage['server']['backends'],'shutdown_backend_survived'

    try:
        current()
        with psycopg.connect(admin_url,connect_timeout=2) as c:
            assert c.execute("SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()==('access-b0:'+nonce,),'clone_nonce_comment_invalid'
            roles=c.execute("SELECT rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls FROM pg_roles WHERE rolname='access_runtime'").fetchone()
            assert roles==(False,False,False,False,False),'runtime_role_not_restricted'
        for name,fn in [('reuse',reuse),('exhaustion',exhaustion),('connect-cancel',connect_cancel),('query-cancel',query_cancel),
                        ('rollback-cancel',lambda s:cleanup_cancel(s,'rollback')),('exit-cancel',lambda s:cleanup_cancel(s,'exit')),('shutdown',shutdown)]:
            current();active=dict(name=name,status='running');receipt['stages'].append(active);save()
            await execute_stage(active, fn, receipt, save, observe)
        receipt['status']='passed'
    except BaseException as error:
        receipt.update(status='failed',failure_type=type(error).__name__,first_nonpass_stage=active['name'] if active else 'guard')
        save()
        raise
    finally:
        # This disposal is evidence-preserving owned cleanup, never another matrix row.
        await finalize_probe(receipt, engine, observe, save)


def main():
    import argparse, asyncio, json
    from qualify_capabilities import private_json
    parser=argparse.ArgumentParser()
    parser.add_argument('--fixture',type=Path,required=True);parser.add_argument('--nonce',required=True)
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--source-plan',type=Path,required=True)
    args=parser.parse_args()
    fixture=private_json(args.fixture);source_inputs=json.loads(args.source_plan.read_text())['source_inputs']
    try: asyncio.run(run_matrix(fixture,args.nonce,args.output,source_inputs))
    except BaseException: raise SystemExit('pool_probe_nonpass_see_sanitized_receipt') from None
    print('pool_probe_passed')


if __name__=='__main__': main()
