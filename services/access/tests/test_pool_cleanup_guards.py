"""Portable B1 refusal/control tests; no database or retained frame required."""
import asyncio
from datetime import datetime, timezone, timedelta
from hashlib import sha256
from pathlib import Path
import sys
from uuid import uuid4

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_pool_cleanup as probe


def fixture():
    nonce = uuid4().hex
    database = probe.PREFIX + nonce
    return dict(schema_version=1, run_id=probe.RUN, nonce=nonce, database=database,
                template=probe.TEMPLATE,
                runtime_url=f'postgresql+psycopg://access_runtime:synthetic@127.0.0.1:55582/{database}',
                admin_url=f'postgresql://supabase_admin:synthetic@127.0.0.1:55582/{database}')


@pytest.mark.parametrize('defect', ['database', 'nonce', 'template', 'role', 'host', 'query', 'run', 'runtime_database', 'admin_database'])
def test_binding_refused_before_native_guard(monkeypatch, defect):
    value = fixture(); expected = value['nonce']
    if defect == 'database': value['database'] = 'apb_88a737ddad7b_' + expected
    elif defect == 'nonce': value['nonce'] = uuid4().hex
    elif defect == 'template': value['template'] = 'borrowed'
    elif defect == 'role': value['runtime_url'] = value['runtime_url'].replace('access_runtime:', 'supabase_admin:')
    elif defect == 'host': value['runtime_url'] = value['runtime_url'].replace('127.0.0.1', 'localhost')
    elif defect == 'query': value['runtime_url'] += '?options=unsafe'
    elif defect == 'run': value['run_id'] = str(uuid4())
    elif defect in ('runtime_database', 'admin_database'):
        key = 'runtime_url' if defect == 'runtime_database' else 'admin_url'
        value[key] = value[key].rsplit('/', 1)[0] + '/borrowed'
    monkeypatch.setattr(probe, 'native_guard', lambda: pytest.fail('invalid binding reached native guard'))
    with pytest.raises(ValueError, match='cleanup_binding_invalid'):
        probe.validate_fixture(value, expected)


def test_good_binding_does_not_connect(monkeypatch):
    value = fixture(); monkeypatch.setattr(probe, 'native_guard', lambda: None)
    assert probe.validate_fixture(value, value['nonce']) == value


def test_original_absolute_deadline_not_restarted():
    now = datetime.now(timezone.utc)
    with pytest.raises(ValueError, match='cleanup_checkpoint_deadline'):
        probe.check_deadline({'deadline': (now-timedelta(seconds=1)).isoformat()}, now)
    probe.check_deadline({'deadline': (now+timedelta(seconds=1)).isoformat()}, now)


def test_source_guard_refuses_changed_or_missing_file(tmp_path):
    path = tmp_path/'source.py'; path.write_text('original')
    expected = {'source.py': sha256(path.read_bytes()).hexdigest()}
    probe.check_sources(tmp_path, expected)
    path.write_text('changed')
    with pytest.raises(ValueError, match='cleanup_source_mismatch'): probe.check_sources(tmp_path, expected)
    path.unlink()
    with pytest.raises(ValueError, match='cleanup_source_mismatch'): probe.check_sources(tmp_path, expected)


def test_bundle_guard_hashes_every_file_and_rejects_extra(tmp_path):
    (tmp_path/'payload').write_text('retained')
    provenance = {'files': {'payload': {'sha256': sha256(b'retained').hexdigest()}}}
    probe.verify_bundle(tmp_path, provenance)
    (tmp_path/'extra').write_text('drift')
    with pytest.raises(ValueError, match='cleanup_bundle_inventory'): probe.verify_bundle(tmp_path, provenance)
    (tmp_path/'extra').unlink(); (tmp_path/'payload').write_text('drift')
    with pytest.raises(ValueError, match='cleanup_source_mismatch'): probe.verify_bundle(tmp_path, provenance)


def test_first_failure_saved_before_diagnostic_and_stops_sequence():
    async def scenario():
        receipt = {'status': 'incomplete', 'stages': []}; saves=[]; calls=[]
        async def fail(stage): calls.append('first'); raise AssertionError('primary_failure')
        async def later(stage): calls.append('later')
        def observe(): raise RuntimeError('diagnostic_failed')
        def save(): saves.append(receipt['status'])
        with pytest.raises(AssertionError, match='primary_failure'):
            await probe.run_stages([('first', fail), ('later', later)], receipt, save, lambda: None, observe)
        assert calls == ['first'] and saves[1] == 'failed'
        assert receipt['first_nonpass_stage'] == 'first'
        assert receipt['stages'][0]['failure_id'] == 'primary_failure'
        assert receipt['stages'][0]['observation_failure'] == 'RuntimeError'
    asyncio.run(scenario())


def test_retired_token_never_closes_a_new_borrower():
    async def scenario():
        class Driver:
            closed = False
            async def close(self): self.closed = True
        first = Driver(); second = Driver(); owner = asyncio.current_task()
        lease = probe.Lease('first', first, owner, asyncio.get_running_loop().time()+.01)
        lease.retire('checkin')
        await probe.expire_lease(lease, 'deadline')
        assert not first.closed and not second.closed and lease.events == []
    asyncio.run(scenario())


def test_driver_close_precedes_owner_cancel():
    async def scenario():
        order=[]
        class Driver:
            async def close(self): order.append('close')
        class Owner:
            def done(self): return False
            def cancel(self): order.append('cancel')
        lease = probe.Lease('owned', Driver(), Owner(), asyncio.get_running_loop().time())
        await probe.expire_lease(lease, 'deadline')
        assert order == ['close', 'cancel']
        assert [e['event'] for e in lease.events] == ['driver_close_started', 'driver_closed', 'owner_cancelled']
    asyncio.run(scenario())


def _coordinator(monkeypatch, *, invalidation_error=False, disposal_delay=0):
    from types import SimpleNamespace
    import sqlalchemy
    monkeypatch.setattr(sqlalchemy.event, 'listen', lambda *args: None)
    class Driver:
        closed = False
        async def close(self): self.closed = True
    driver = Driver(); record = SimpleNamespace(info={})
    class Connection:
        async def get_raw_connection(self): return SimpleNamespace(driver_connection=driver)
        async def invalidate(self):
            if invalidation_error: raise RuntimeError('disposal_failed')
            driver.closed = True
        async def close(self): return None
    connection = Connection()
    class Engine:
        sync_engine = object()
        pool = SimpleNamespace(checkedout=lambda: 0)
        async def connect(self):
            coordinator.pending[asyncio.current_task()] = record
            return connection
        async def dispose(self): await asyncio.sleep(disposal_delay)
    coordinator = probe.Coordinator(Engine())
    return coordinator


def test_disposition_failure_preserves_primary_operation_error(monkeypatch):
    async def scenario():
        coordinator = _coordinator(monkeypatch, invalidation_error=True); evidence = {}
        async def fail(c, lease): raise ValueError('primary_operation')
        with pytest.raises(ValueError, match='primary_operation'):
            await coordinator.execute(fail, evidence)
        assert evidence['cleanup_failures'] == ['RuntimeError']
    asyncio.run(scenario())


def test_disposition_failure_always_retires_completion_bookkeeping(monkeypatch):
    async def scenario():
        coordinator = _coordinator(monkeypatch, invalidation_error=True)
        async def fail(c, lease): raise ValueError('primary_operation')
        try: await coordinator.execute(fail, {})
        except BaseException: pass
        assert asyncio.current_task() not in coordinator.completions
    asyncio.run(scenario())


def test_observation_failure_cannot_skip_owned_shutdown():
    async def scenario():
        calls=[]; receipt={'status':'failed','first_nonpass_stage':'original'}
        def observe(): calls.append('observe'); raise RuntimeError('observation_failed')
        async def shutdown(): calls.append('shutdown'); return .01
        await probe._finalize_matrix(receipt, observe, shutdown, lambda: None, lambda: True)
        assert 'shutdown' in calls
        assert receipt['first_nonpass_stage'] == 'original'
        assert receipt['before_final_observation_failure'] == 'RuntimeError'
        assert receipt['final_cleanup_seconds'] == .01
    asyncio.run(scenario())


def test_cleanup_only_failure_is_a_failed_process_outcome():
    async def scenario():
        receipt={'status':'passed'}
        async def shutdown(): raise RuntimeError('cleanup_failed')
        await probe._finalize_matrix(receipt, lambda: {}, shutdown, lambda: None, lambda: False)
        assert receipt['status'] == 'failed'
        with pytest.raises(RuntimeError, match='cleanup_matrix_failed'):
            probe._require_matrix_success(receipt)
    asyncio.run(scenario())


def test_shutdown_wait_has_an_executing_bound(monkeypatch):
    async def scenario():
        monkeypatch.setattr(probe, 'SHUTDOWN_SECONDS', .02, raising=False)
        coordinator = _coordinator(monkeypatch, disposal_delay=1)
        with pytest.raises(TimeoutError, match='cleanup_shutdown_wall_bound'):
            await coordinator.shutdown()
        await asyncio.sleep(0)
        assert not any(not task.done() for task in coordinator.shutdown_tasks)
    asyncio.run(scenario())


def test_diagnostic_observation_does_not_block_deadline_loop():
    import threading
    async def scenario():
        release=threading.Event(); completed=threading.Event(); receipt={'status':'incomplete','stages':[]}
        async def fail(stage): raise AssertionError('primary')
        def observe():
            release.wait(.2);completed.set();return {}
        task=asyncio.create_task(probe.run_stages([('first',fail)],receipt,lambda:None,lambda:None,observe))
        try:
            await asyncio.sleep(.01)
            assert not completed.is_set(), 'synchronous observer blocked the event loop'
        finally:
            release.set()
            with pytest.raises(AssertionError,match='primary'): await task
    asyncio.run(scenario())


def test_complete_driver_wait_sql_keeps_the_original_server_timeout():
    from types import SimpleNamespace
    async def scenario():
        calls=[];context={}
        class Connection:
            async def execute(self, statement, params=None):
                calls.append(str(statement))
                if params: context.update(params)
                return SimpleNamespace(one=lambda:(123,'access_runtime',context.get('a'),context.get('o'),'off'))
        backend=[];leases=[];started=asyncio.Event();lease=object()
        await probe._driver_wait_operation(Connection(),lease,backend,leases,started)
        assert backend == [123] and leases == [lease] and started.is_set()
        assert 'pg_sleep(10)' in calls[-1]
        assert any("set_config('statement_timeout','1500ms',true)" in call for call in calls)
        assert not any('SET LOCAL statement_timeout' in call or '10s' in call for call in calls)
    asyncio.run(scenario())


def test_ineligible_driver_wait_fault_refuses_without_relaxing_server_timeout():
    with pytest.raises(ValueError,match='cleanup_driver_wait_fault_not_eligible'):
        probe._require_driver_wait_eligible()
