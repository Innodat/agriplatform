"""Portable B6 controls use the sealed real SQLAlchemy queue and synthetic drivers."""

import asyncio
from types import SimpleNamespace

import pytest
from sqlalchemy.engine.default import DefaultDialect
from sqlalchemy.pool import AsyncAdaptedQueuePool
from sqlalchemy.util import await_only, greenlet_spawn

import probe_pool_terminal_ownership as probe


class Driver:
    def __init__(self):
        self.closed = False
        self.rollbacks = 0
        self.close_calls = 0
        self.rollback_error = None
        self.pgconn = SimpleNamespace(finish=self.finish)

    async def rollback(self):
        if self.rollback_error is not None:
            raise self.rollback_error
        self.rollbacks += 1

    async def close(self):
        self.finish()

    def finish(self):
        self.closed = True
        self.close_calls += 1


class Dialect(DefaultDialect):
    is_async = True

    def get_driver_connection(self, dbapi):
        return dbapi.driver_connection


class Connection:
    def __init__(self, engine):
        self.engine = engine
        self.calls = []
        self.raw = None

    async def start(self):
        self.raw = await greenlet_spawn(self.engine.pool.connect)
        return self

    async def close(self):
        self.calls.append("close")
        await greenlet_spawn(self.raw.close)

    async def run_sync(self, callback):
        def invalidate():
            self.calls.append("invalidate")
            self.raw.invalidate()

        def close():
            self.calls.append("close")
            self.raw.close()

        return await greenlet_spawn(
            callback, SimpleNamespace(invalidate=invalidate, close=close)
        )


class Engine:
    def __init__(self):
        self.drivers = []
        self.disposals = 0
        self.pool = AsyncAdaptedQueuePool(
            self.create, pool_size=5, max_overflow=0, timeout=.25,
            reset_on_return=None, dialect=Dialect(),
        )
        self.sync_engine = self.pool

    def create(self):
        driver = Driver()
        self.drivers.append(driver)
        return SimpleNamespace(
            driver_connection=driver,
            run_async=lambda fn: await_only(fn(driver)),
            close=driver.finish,
            rollback=lambda: await_only(driver.rollback()),
        )

    def connect(self):
        return Connection(self)

    async def dispose(self):
        self.disposals += 1
        await greenlet_spawn(self.pool.dispose)
        self.pool = self.pool.recreate()


def test_swallowed_reset_error_stays_with_its_operation():
    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        first_failure = LookupError("synthetic rollback failure")

        async def corrupt_reset(connection, lease):
            lease.driver.rollback_error = first_failure

        async def unaffected(connection, lease):
            assert not lease.driver.closed

        try:
            with pytest.raises(LookupError) as caught:
                await coordinator.execute(corrupt_reset, {})
            assert caught.value is first_failure
            first, = engine.drivers
            assert first.closed
            evidence = {}
            lease = await coordinator.execute(unaffected, evidence)
            assert lease.driver is not first
            assert lease.driver.rollbacks == 1
            assert engine.pool.checkedout() == 0
        finally:
            await coordinator.shutdown()

    asyncio.run(scenario())


async def successful_dispatch(pgconn, cutoff, evidence):
    assert probe.now() < cutoff
    evidence.update(
        handle_created_at=probe.now(), dispatched_at=probe.now(), finished=True,
        callbacks_active=0,
    )


async def noop(connection, lease):
    pass


async def until(predicate, cutoff):
    while not predicate():
        assert probe.now() < cutoff, "portable barrier did not become ready"
        await asyncio.sleep(0)


async def fill(coordinator, slots, gate, count):
    ready = asyncio.Event()
    holders = []

    async def hold(connection, lease):
        holders.append(lease)
        if len(holders) == count:
            ready.set()
        await gate.wait()

    for _ in range(count):
        slots.append(coordinator.start(hold, {}))
    async with asyncio.timeout_at(min(op.acquisition_cutoff for op in slots)):
        await ready.wait()
    return holders


def test_healthy_reborrow_uses_same_driver_across_old_alarm(monkeypatch):
    monkeypatch.setattr(probe, "dispatch_cancel", successful_dispatch)

    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        slots, release = [], asyncio.Event()
        await fill(coordinator, slots, release, 4)
        first = await coordinator.execute(noop, {})
        await asyncio.sleep(.03)

        async def reuse(connection, lease):
            assert lease.record is first.record and lease.driver is first.driver
            await asyncio.sleep(max(0, first.deadline - probe.CLEANUP_RESERVE - probe.now() + .01))
            assert not lease.driver.closed and first.worker is None and first.timer.cancelled()
            assert first.wrapper_calls == ["inner_close"]

        second = coordinator.start(reuse, {})
        await until(lambda: second.phase == "running", second.acquisition_cutoff)
        release.set()
        await asyncio.gather(*(coordinator.wait(op) for op in slots))
        await coordinator.wait(second)
        assert (await coordinator.shutdown())["status"] == "STOPPED"

    asyncio.run(scenario())


def test_replacement_reborrows_while_stale_finalizer_is_still_held(monkeypatch):
    monkeypatch.setattr(probe, "dispatch_cancel", successful_dispatch)

    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        slots, release = [], asyncio.Event()
        await fill(coordinator, slots, release, 4)
        reset_ready, outer_ready, outer_release = (asyncio.Event() for _ in range(3))
        held = []

        async def fault(connection, lease):
            held.append(connection)

            async def after_rollback():
                reset_ready.set()
                await asyncio.Event().wait()

            lease.reset_barrier = after_rollback

        async def before_disposition(lease):
            assert lease.returned_at is not None and lease.driver.closed
            outer_ready.set()
            await outer_release.wait()

        first = coordinator.start(fault, {}, before_disposition=before_disposition)
        caller = asyncio.create_task(coordinator.wait(first))
        await reset_ready.wait()
        caller.cancel("original")
        await outer_ready.wait()
        caller.cancel("repeat")
        await asyncio.sleep(0)
        assert not caller.done()
        first_lease = first.leases[0]

        async def replace(connection, lease):
            assert lease.record is first_lease.record
            assert lease.driver is not first_lease.driver
            assert first.connection is held[0] and not first.outer.done()
            outer_release.set()
            with pytest.raises(asyncio.CancelledError, match="original"):
                await caller
            assert first.evidence["failures"] == []
            assert not lease.driver.closed

        await coordinator.execute(replace, {})
        assert held[0].calls == ["close"] and first_lease.wrapper_calls == ["inner_close"]
        release.set()
        await asyncio.gather(*(coordinator.wait(op) for op in slots))
        assert (await coordinator.shutdown())["status"] == "STOPPED"

    asyncio.run(scenario())


def test_shutdown_joins_full_pool_waiter_workers_and_terminal_finalizer(monkeypatch):
    dispatching = asyncio.Event()
    finish_dispatch = asyncio.Event()

    async def paused_dispatch(pgconn, cutoff, evidence):
        dispatching.set()
        await finish_dispatch.wait()
        await successful_dispatch(pgconn, cutoff, evidence)

    monkeypatch.setattr(probe, "dispatch_cancel", paused_dispatch)

    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine, setup_count=lambda: len(engine.drivers))
        held, release = [], asyncio.Event()
        finalizer_ready, release_finalizer = asyncio.Event(), asyncio.Event()

        async def barrier(lease):
            finalizer_ready.set()
            await release_finalizer.wait()

        coordinator.start(noop, {}, before_disposition=barrier)
        await finalizer_ready.wait()
        await fill(coordinator, held, release, 5)
        queued = coordinator.start(noop, {})
        await until(lambda: queued.acquisition_entered is not None, queued.acquisition_cutoff)
        coordinator.confirm_waiter(queued)
        waiting_shutdown = asyncio.create_task(coordinator.shutdown())
        await dispatching.wait()
        started = coordinator.shutdown_started
        waiting_shutdown.cancel()
        with pytest.raises(asyncio.CancelledError):
            await waiting_shutdown
        with pytest.raises(probe.AdmissionRejected):
            await coordinator.execute(noop, {})
        assert len(coordinator.operations) == 7 and not coordinator.shutdown_task.done()
        finish_dispatch.set()
        await until(lambda: coordinator.original_pool.checkedout() == 0, min(op.deadline for op in held))
        assert queued.outer.done() and queued.leases == []
        assert not coordinator.shutdown_task.done() and engine.disposals == 0
        release_finalizer.set()
        result = await coordinator.shutdown()
        assert result["status"] == "STOPPED" and result["started_at"] == started
        assert result["deadline"] == started + probe.SHUTDOWN_SECONDS
        assert result["before_disposal"] == result["after_disposal"]
        assert not any(result["before_disposal"].values())
        assert engine.disposals == 1 and all(driver.closed for driver in engine.drivers)
        for op in held:
            lease = op.leases[0]
            claimed = next(event for event in lease.events if event["event"] == "claimed")
            assert lease.worker.done() and lease.returned_at < op.deadline
            assert claimed["cancel_cutoff"] - claimed["at"] <= .050001
            assert claimed["reason"] == "shutdown"

    asyncio.run(scenario())


def test_late_queue_grant_is_bound_and_rejected_in_checkout(monkeypatch):
    from sqlalchemy import event

    monkeypatch.setattr(probe, "dispatch_cancel", successful_dispatch)

    async def scenario():
        engine = Engine()
        late = None

        def close_gate_during_grant(dbapi, record, proxy):
            if late is not None and asyncio.current_task() is late.inner:
                coordinator.begin_shutdown()

        event.listen(engine.pool, "checkout", close_gate_during_grant)
        coordinator = probe.Coordinator(engine, setup_count=lambda: len(engine.drivers))
        slots, release = [], asyncio.Event()
        await fill(coordinator, slots, release, 5)

        async def should_not_run(connection, lease):
            pytest.fail("late grant reached user work")

        late = coordinator.start(should_not_run, {})
        await until(lambda: late.acquisition_entered is not None, late.acquisition_cutoff)
        coordinator.confirm_waiter(late)
        release.set()
        lease = await coordinator.wait(late)
        assert lease.returned_at is not None and lease.worker.done()
        assert lease.driver.closed and lease.wrapper_calls == []
        assert not late.failures
        assert (await coordinator.shutdown())["status"] == "STOPPED"

    asyncio.run(scenario())


@pytest.mark.parametrize("fault", ["missing_token", "driver_none"])
def test_unknown_checkin_fails_without_throwing_or_hiding_return(fault):
    async def scenario():
        engine = Engine()
        if fault == "driver_none":
            from sqlalchemy import event

            def clear_driver(dbapi, record, proxy):
                dbapi.driver_connection = None

            event.listen(engine.pool, "checkout", clear_driver)
        coordinator = probe.Coordinator(engine)
        evidence = {}

        async def damage(connection, lease):
            del lease.record.record_info[probe.TOKEN_KEY]

        with pytest.raises(probe.OwnershipError):
            await coordinator.execute(damage, evidence)
        assert evidence["leases"][0]["returned_at"] is not None
        assert engine.pool.checkedout() == 0
        assert engine.drivers[0].closed
        if fault == "driver_none":
            assert evidence["leases"][0]["driver_identity"] is None
        with pytest.raises(probe.AdmissionRejected):
            coordinator.start(noop, {})
        with pytest.raises(probe.OwnershipError, match="drain_failed"):
            await coordinator.shutdown()
        assert engine.disposals == 0

    asyncio.run(scenario())


@pytest.mark.parametrize("changed", ["never", "before_invalidate", "after_failed_invalidate"])
def test_exclusive_guard_runs_inside_run_sync_and_after_invalidate(changed, monkeypatch):
    monkeypatch.setattr(probe, "dispatch_cancel", successful_dispatch)

    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        evidence = {}

        async def interrupted(connection, lease):
            async def interrupted_close():
                raise InterruptedError("before actual close")

            original = connection.run_sync

            async def run_sync(callback):
                if changed == "before_invalidate":
                    lease.record.record_info[probe.TOKEN_KEY] = "foreign-owner"

                def during_invalidate(sync_connection):
                    def invalidate():
                        connection.calls.append("invalidate")
                        lease.record.record_info[probe.TOKEN_KEY] = "foreign-owner"
                        raise InterruptedError("invalidate failed before terminal checkin")

                    if changed == "after_failed_invalidate":
                        sync_connection.invalidate = invalidate
                    return callback(sync_connection)

                return await original(during_invalidate)

            connection.close = interrupted_close
            connection.run_sync = run_sync

        with pytest.raises(InterruptedError):
            await coordinator.execute(interrupted, evidence)
        lease, = coordinator.operations[0].leases
        if changed != "never":
            expected = ["inner_close"]
            if changed == "after_failed_invalidate":
                expected.append("outer_invalidate")
                assert any(boundary == "outer_close" for boundary, _, _ in lease.operation.failures)
            assert lease.wrapper_calls == expected
            assert "close" not in lease.operation.connection.calls
            assert lease.returned_at is None and lease.driver.closed
            with pytest.raises(probe.OwnershipError, match="drain_failed"):
                await coordinator.shutdown()
            assert engine.disposals == 0
            # Return the synthetic fairy only after capturing the failed witness.
            await greenlet_spawn(coordinator.operations[0].connection.raw.invalidate)
        else:
            assert lease.wrapper_calls == ["inner_close", "outer_invalidate"]
            assert lease.returned_at is not None and lease.driver.closed
            await coordinator.shutdown()

    asyncio.run(scenario())


def test_original_deadline_reports_surviving_finalizer_without_cancelling_it():
    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        finalizing, release = asyncio.Event(), asyncio.Event()

        async def finalizer(lease):
            finalizing.set()
            await release.wait()

        op = coordinator.start(noop, {}, before_disposition=finalizer)
        op.deadline = probe.now() + .04
        await finalizing.wait()
        with pytest.raises(TimeoutError):
            await coordinator.wait(op)
        assert op.evidence["deadline"] == op.deadline and op.evidence["pending"]
        assert not op.disposition.done() and engine.pool.checkedout() == 0
        with pytest.raises(probe.OwnershipError, match="drain_failed"):
            await coordinator.shutdown()
        assert engine.disposals == 0
        release.set()
        await op.disposition
        assert op.evidence["pending"] and coordinator.state == "FAILED"

    asyncio.run(scenario())


@pytest.mark.parametrize("failure", ["dispatch", "close", "schedule", "cutoff"])
def test_worker_nonpass_is_retained_and_prevents_successful_drain(monkeypatch, failure):
    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        work_ready = asyncio.Event()

        async def dispatch(pgconn, cutoff, evidence):
            if failure == "dispatch":
                raise LookupError("synthetic cancellation failure")
            if failure == "cutoff":
                pytest.fail("expired dispatch was attempted")
            await successful_dispatch(pgconn, cutoff, evidence)

        monkeypatch.setattr(probe, "dispatch_cancel", dispatch)
        original_spawn = coordinator.spawn

        def spawn(coroutine):
            if failure == "schedule" and coroutine.cr_code.co_name == "finish_claim":
                coroutine.close()
                raise RuntimeError("synthetic scheduling failure")
            return original_spawn(coroutine)

        coordinator.spawn = spawn

        async def refuse_close():
            raise LookupError("synthetic driver close failure")

        async def work(connection, lease):
            if failure == "close":
                lease.driver.close = refuse_close
            if failure == "cutoff":
                lease.operation.deadline = probe.now() + .1
            work_ready.set()
            await asyncio.Event().wait()

        op = coordinator.start(work, {})
        await work_ready.wait()
        with pytest.raises(probe.OwnershipError, match="shutdown_drain_failed"):
            await coordinator.shutdown()
        assert engine.disposals == 0
        expected = {
            "dispatch": "cancel_dispatch", "close": "driver_close",
            "schedule": "worker_schedule", "cutoff": "cancel_dispatch",
        }[failure]
        assert op.evidence["failures"][0]["boundary"] == expected
        assert op.leases[0].driver.closed and op.leases[0].returned_at is not None
        assert coordinator.original_pool.checkedout() == 0

    asyncio.run(scenario())


def test_disposal_timeout_retains_running_task_and_never_retries(monkeypatch):
    monkeypatch.setattr(probe, "SHUTDOWN_SECONDS", .035)

    async def scenario():
        engine = Engine()
        release = asyncio.Event()

        async def delayed_dispose():
            await release.wait()

        engine.dispose = delayed_dispose
        coordinator = probe.Coordinator(engine)
        with pytest.raises(TimeoutError):
            await coordinator.shutdown()
        task = coordinator.disposal
        deadline = coordinator.shutdown_deadline
        assert coordinator.shutdown_evidence["disposal_pending"] and not task.done()
        with pytest.raises(TimeoutError):
            await coordinator.shutdown()
        assert coordinator.disposal is task and coordinator.shutdown_deadline == deadline
        release.set()
        await task
        assert coordinator.state == "FAILED"

    asyncio.run(scenario())


@pytest.mark.parametrize("mode", [
    "worker_closed_first", "rollback_started_first", "not_invalidated", "server_sqlstate",
])
def test_claimed_transaction_close_accepts_only_the_captured_disconnect(monkeypatch, mode):
    """The sealed SQLAlchemy Connection owns its transaction rollback."""
    import psycopg
    from sqlalchemy.engine import Engine as SyncEngine, URL
    from sqlalchemy.ext.asyncio import AsyncEngine
    from sqlalchemy.exc import DBAPIError

    class TransactionDialect(Dialect):
        def do_begin(self, conn):
            pass

        def is_disconnect(self, error, dbapi, cursor):
            return mode != "not_invalidated" and dbapi.driver_connection.closed

    async def scenario():
        driver = Driver()
        dispatching, rollback_started, driver_closed = (asyncio.Event() for _ in range(3))
        release_operation = asyncio.Event()
        error = (
            psycopg.errors.AdminShutdown("synthetic administrator shutdown")
            if mode == "server_sqlstate"
            else psycopg.OperationalError("synthetic disconnect at transaction rollback")
        )

        async def dispatch(pgconn, cutoff, evidence):
            dispatching.set()
            if mode == "rollback_started_first":
                await rollback_started.wait()
            await successful_dispatch(pgconn, cutoff, evidence)

        async def close_driver():
            driver.finish()
            driver_closed.set()
            if mode == "rollback_started_first":
                # The independently started rollback can report its error
                # before the worker resumes and confirms its own close.
                await asyncio.sleep(0)

        async def rollback():
            rollback_started.set()
            if mode == "rollback_started_first":
                assert not driver.closed
                await driver_closed.wait()
            raise error

        monkeypatch.setattr(probe, "dispatch_cancel", dispatch)
        driver.close = close_driver
        adapted = SimpleNamespace(
            driver_connection=driver,
            run_async=lambda fn: await_only(fn(driver)),
            close=driver.finish,
            rollback=lambda: await_only(rollback()),
        )
        dialect = TransactionDialect(dbapi=psycopg)
        pool = AsyncAdaptedQueuePool(
            lambda: adapted, pool_size=5, max_overflow=0, timeout=.25,
            reset_on_return=None, dialect=dialect,
        )
        engine = AsyncEngine(SyncEngine(pool, dialect, URL.create("postgresql+psycopg")))
        coordinator = probe.Coordinator(engine)
        ready = asyncio.Event()

        async def hold(connection, lease):
            await connection.begin()
            assert connection.in_transaction()
            ready.set()
            await release_operation.wait()

        op = coordinator.start(hold, {})
        await ready.wait()
        if mode == "rollback_started_first":
            coordinator.begin_shutdown()
            await dispatching.wait()
            release_operation.set()
        if mode == "worker_closed_first":
            await coordinator.shutdown()
            assert coordinator.state == "STOPPED"
            assert op.failures == []
            assert op.leases[0].returned_at < op.deadline
        else:
            with pytest.raises(probe.OwnershipError, match="drain_failed"):
                await coordinator.shutdown()
            with pytest.raises(DBAPIError) as caught:
                await coordinator.wait(op)
            assert caught.value.orig is error
            assert caught.value.connection_invalidated is (mode != "not_invalidated")
            if mode == "server_sqlstate":
                assert caught.value.orig.sqlstate == "57P01"
        timings = {item["event"]: item["at"] for item in op.leases[0].events}
        if mode == "rollback_started_first":
            assert timings["inner_close_started"] < timings["driver_closed"]
        else:
            assert timings["driver_closed"] < timings["inner_close_started"]

    asyncio.run(scenario())


def test_shutdown_captures_failed_finalizer_before_its_drain_task_runs():
    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        at_finalizer, fail_finalizer, run_drain = (asyncio.Event() for _ in range(3))
        original_drain = coordinator.drain

        async def delayed_drain():
            await run_drain.wait()
            return await original_drain()

        coordinator.drain = delayed_drain

        async def fail(lease):
            at_finalizer.set()
            await fail_finalizer.wait()
            raise LookupError("terminal finalizer failed after the gate closed")

        op = coordinator.start(noop, {}, before_disposition=fail)
        await at_finalizer.wait()
        coordinator.begin_shutdown()
        fail_finalizer.set()
        with pytest.raises(LookupError):
            await coordinator.wait(op)
        assert op not in coordinator.admitted
        run_drain.set()
        with pytest.raises(probe.OwnershipError, match="drain_failed"):
            await coordinator.shutdown()
        assert engine.disposals == 0

    asyncio.run(scenario())


def test_post_disposal_checks_cannot_report_stopped_after_deadline(monkeypatch):
    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        original_now = probe.now
        original_remove = probe.event.remove
        late = False

        def remove(*args):
            nonlocal late
            original_remove(*args)
            late = True

        monkeypatch.setattr(probe.event, "remove", remove)
        monkeypatch.setattr(probe, "now", lambda: coordinator.shutdown_deadline if late else original_now())
        with pytest.raises(TimeoutError):
            await coordinator.shutdown()
        assert engine.disposals == 1 and coordinator.state == "FAILED"
        assert coordinator.shutdown_evidence["ended_at"] >= coordinator.shutdown_deadline

    asyncio.run(scenario())


@pytest.mark.parametrize("pipe_state", ["available", "missing", "full", "unreadable"])
def test_first_native_row_failure_publishes_before_cleanup(monkeypatch, tmp_path, pipe_state):
    import json
    import logging
    import os
    import psycopg
    import probe_pool_cancel
    import probe_pool_cleanup_short_statements as fixture_sql

    async def scenario():
        second_entered, fail_second, cleanup_at, release = (asyncio.Event() for _ in range(4))
        output = tmp_path / "result.json"
        checkpoints_at_guard = []
        read_fd, write_fd = os.pipe2(os.O_NONBLOCK)
        if pipe_state == "missing":
            monkeypatch.delenv("B6_FIRST_FAILURE_FD", raising=False)
        else:
            monkeypatch.setenv("B6_FIRST_FAILURE_FD", str(write_fd))
        if pipe_state == "full":
            capacity = os.fpathconf(write_fd, "PC_PIPE_BUF")
            with pytest.raises(BlockingIOError):
                while True:
                    os.write(write_fd, b"x" * capacity)
        if pipe_state == "unreadable":
            os.close(read_fd)

        async def connect(*args, **kwargs):
            async def execute(query):
                return SimpleNamespace(fetchone=nonce_row)
            return SimpleNamespace(execute=execute)

        async def nonce_row():
            return ("access-b6:test-nonce",)

        class Observer:
            def __init__(self, connection):
                self.closed = False

            async def close(self):
                self.closed = True

        class Case:
            def __init__(self, fixture, observer, receipt):
                self.receipt = receipt
                self.first = receipt["name"] == "healthy-same-driver"

            async def prepare(self):
                if not self.first:
                    second_entered.set()
                    await fail_second.wait()
                    raise probe.WitnessFailure("first_declared_failure")

            async def stop(self):
                if not self.first:
                    cleanup_at.set()
                    await release.wait()

        async def pass_first(case):
            case.receipt["observed"] = "first_case_evidence"

        def guard():
            if output.exists():
                checkpoints_at_guard.append(json.loads(output.read_text())["stages"])

        async def restricted(connection):
            return (False,) * 5

        monkeypatch.setattr(psycopg.AsyncConnection, "connect", connect)
        monkeypatch.setattr(probe_pool_cancel, "require_capability", lambda: {})
        monkeypatch.setattr(fixture_sql, "validate_fixture", lambda *args: None)
        monkeypatch.setattr(fixture_sql, "verify_restricted_role", restricted)
        monkeypatch.setattr(fixture_sql, "Observer", Observer)
        monkeypatch.setattr(probe, "NativeCase", Case)
        monkeypatch.setattr(probe, "healthy_reuse", pass_first)
        monkeypatch.setattr(probe, "fd_count", lambda: 0)
        run = asyncio.create_task(probe.run_matrix(
            {"database": "fixture", "admin_url": "synthetic"}, "test-nonce", output, guard,
        ))
        try:
            try:
                async with asyncio.timeout(.250):
                    await second_entered.wait()
                checkpoint = output.read_bytes()
                first, second = json.loads(checkpoint)["stages"]
                assert checkpoints_at_guard == [[], [first]]
                assert first["name"] == "healthy-same-driver" and first["status"] == "passed"
                assert first["observed"] == "first_case_evidence"
                assert first["fd_after"] == first["fd_before"] and first["pending_asyncio_tasks"] == 0
                assert second["name"] == "interrupted-replacement" and second["status"] == "running"
                fail_second.set()
                async with asyncio.timeout(.250):
                    await cleanup_at.wait()
                # Between cases the shared observer is idle. Once failure is
                # observed, only the pipe may publish until case cleanup joins.
                assert output.read_bytes() == checkpoint
                if pipe_state == "available":
                    raw = os.read(read_fd, 4096)
                    assert raw.count(b"\n") == 1 and len(raw) <= 4096
                    message = json.loads(raw)
                    assert message["stage"] == "interrupted-replacement"
                    assert message["failure_id"] == "first_declared_failure"
                    assert message["failure_type"] == "WitnessFailure"
                    assert isinstance(message["at"], float)
            finally:
                fail_second.set()
                release.set()
                with pytest.raises(probe.WitnessFailure, match="matrix_failed"):
                    await run
            receipt = json.loads(output.read_text())
            assert receipt["failure_id"] == "first_declared_failure"
            assert [stage["status"] for stage in receipt["stages"]] == ["passed", "failed"]
            expected = "published" if pipe_state == "available" else "unavailable"
            assert receipt["first_failure_publication"] == expected
            if pipe_state == "available":
                with pytest.raises(BlockingIOError):
                    os.read(read_fd, 4096)
        finally:
            if pipe_state != "unreadable":
                os.close(read_fd)
            os.close(write_fd)

    logger = logging.getLogger("sqlalchemy.pool")
    previous_level = logger.level
    try:
        asyncio.run(scenario())
    finally:
        logger.setLevel(previous_level)


@pytest.mark.parametrize("scan_to_cross", [2, 3])
def test_shutdown_survivor_scan_stays_inside_original_deadline(monkeypatch, scan_to_cross):
    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)
        original_now = probe.now
        original_scan = coordinator.drain_state
        scans = 0

        def scan():
            nonlocal scans
            scans += 1
            return original_scan()

        monkeypatch.setattr(coordinator, "drain_state", scan)
        monkeypatch.setattr(
            probe, "now",
            lambda: coordinator.shutdown_deadline if scans >= scan_to_cross else original_now(),
        )
        if scan_to_cross == 2:
            with pytest.raises(TimeoutError):
                await coordinator.shutdown()
            assert coordinator.state == "FAILED"
        else:
            result = await coordinator.shutdown()
            assert scans == 2
            assert result["status"] == "STOPPED" and probe.now() < result["deadline"]
            assert result["survivors"] == result["after_disposal"]

    asyncio.run(scenario())


def test_reserve_alarm_owns_acquired_connection_through_terminal_join(monkeypatch):
    monkeypatch.setattr(probe, "dispatch_cancel", successful_dispatch)

    async def scenario():
        engine = Engine()
        coordinator = probe.Coordinator(engine)

        async def hold(connection, lease):
            await asyncio.Event().wait()

        op = coordinator.start(hold, {})
        lease = await coordinator.wait(op)
        claim, = [event for event in lease.events if event["event"] == "claimed"]
        assert claim["reason"] == "alarm"
        assert op.deadline - probe.CLEANUP_RESERVE <= claim["at"] < lease.returned_at < op.deadline
        assert op.cancel_reason is None and lease.driver.closed
        assert lease.worker.done() and not op.evidence["pending"]
        assert op.evidence["caller_completed_at"] < op.deadline
        await coordinator.shutdown()

    asyncio.run(scenario())
