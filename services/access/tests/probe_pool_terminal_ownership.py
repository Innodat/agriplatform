"""B6 isolated acquired-lease and confirmed full-pool waiter proof."""

import asyncio
from dataclasses import dataclass, field
from uuid import uuid4

from sqlalchemy import event

from probe_pool_cancel import dispatch_cancel

POOL_SIZE = 5
ACQUISITION_SECONDS = .250
SQL_SECONDS = 2
CLEANUP_RESERVE = .200
CANCEL_SECONDS = .050
SHUTDOWN_SECONDS = 20
TOKEN_KEY = "access_b6_lease"


def now():
    return asyncio.get_running_loop().time()


async def join_before(task, deadline):
    """Bound the join without cancelling the task or giving it a new deadline."""
    if not task.done() and now() < deadline:
        await asyncio.wait({task}, timeout=max(0, deadline - now()))
    return task.done() and now() < deadline


class AdmissionRejected(RuntimeError):
    pass


class OwnershipError(RuntimeError):
    pass


class ClaimedReset(RuntimeError):
    pass


@dataclass(eq=False)
class Operation:
    work: object
    evidence: dict
    started: float
    acquisition_cutoff: float
    deadline: float
    setup_count: int
    before_disposition: object = None
    phase: str = "admitted"
    connection: object = None
    outer: object = None
    inner: object = None
    disposition: object = None
    leases: list = field(default_factory=list)
    failures: list = field(default_factory=list)
    cancel_reason: str | None = None
    acquisition_entered: float | None = None
    queue_confirmed: float | None = None

    def fail(self, boundary, error):
        self.failures.append((boundary, error, now()))

    def children(self):
        return [task for task in (self.inner, self.disposition) if task is not None] + [
            task for lease in self.leases for task in (lease.timer, lease.worker)
            if task is not None
        ]


@dataclass(eq=False)
class Lease:
    operation: Operation
    record: object
    driver: object
    token: str = field(default_factory=lambda: uuid4().hex)
    returned_at: float | None = None
    claimed_at: float | None = None
    timer: object = None
    worker: object = None
    reset_barrier: object = None
    healthy_reset: bool = False
    events: list = field(default_factory=list)
    cancellation: dict = field(default_factory=dict)
    wrapper_calls: list = field(default_factory=list)

    @property
    def deadline(self):
        return self.operation.deadline

    def record_event(self, name, **details):
        at = now()
        self.events.append(dict(event=name, at=at, **details))
        return at


class Coordinator:
    """One loop owns admission, the original pool, and each admitted finalizer."""

    def __init__(self, engine, *, setup_count=None, setup_drivers=()):
        self.engine = engine
        self.original_pool = engine.pool
        self.setup_count = setup_count or (lambda: 0)
        self.drivers = set(setup_drivers)
        self.state = "OPEN"
        self.admitted = set()
        self.operations = []
        self.by_owner = {}
        self.by_record = {}
        self.failures = []
        self.shutdown_task = None
        self.shutdown_operations = ()
        self.shutdown_started = None
        self.shutdown_deadline = None
        self.disposal = None
        self.shutdown_evidence = {}
        self.handlers = {
            "checkout": self.checkout, "reset": self.reset, "checkin": self.checkin
        }
        for name, handler in self.handlers.items():
            event.listen(self.engine.sync_engine, name, handler)

    def fault(self, boundary, error):
        self.failures.append((boundary, error, now()))
        if self.state == "OPEN":
            self.state = "FAULTED"

    def start(self, work, evidence, *, before_disposition=None):
        if self.state != "OPEN":
            raise AdmissionRejected("access_b6_gate_closed")
        started = now()
        op = Operation(
            work, evidence, started, started + ACQUISITION_SECONDS,
            started + SQL_SECONDS, self.setup_count(), before_disposition,
        )
        self.admitted.add(op)
        self.operations.append(op)
        try:
            op.outer = self.spawn(self.finish_operation(op))
        except Exception as error:
            op.fail("outer_schedule", error)
            self.complete(op)
            raise
        return op

    @staticmethod
    def spawn(coroutine):
        try:
            return asyncio.create_task(coroutine)
        except BaseException:
            coroutine.close()
            raise

    async def execute(self, work, evidence, *, before_disposition=None):
        return await self.wait(self.start(work, evidence, before_disposition=before_disposition))

    async def wait(self, op):
        first_cancellation = None
        while not op.outer.done():
            try:
                await asyncio.shield(op.outer)
            except asyncio.CancelledError as error:
                if not asyncio.current_task().cancelling():
                    raise
                if first_cancellation is None:
                    first_cancellation = error
                    op.evidence["caller_cancelled"] = True
                    self.cancel(op, "caller")
        op.evidence["caller_completed_at"] = now()
        if now() >= op.deadline:
            op.evidence["caller_late"] = True
        if first_cancellation is not None:
            raise first_cancellation
        if op.failures:
            raise op.failures[0][1]
        if op.evidence.get("caller_late"):
            raise TimeoutError("access_b6_caller_deadline")
        return op.outer.result()

    def confirm_waiter(self, op):
        if not (
            self.state == "OPEN" and self.engine.pool is self.original_pool
            and op.phase == "acquiring" and op.acquisition_entered is not None
            and op.inner is not None and not op.inner.done() and not op.leases
            and len(self.by_record) == self.original_pool.checkedout() == POOL_SIZE
            and all(record.in_use for record in self.by_record)
            and self.setup_count() == op.setup_count
            and now() < op.acquisition_cutoff
        ):
            raise OwnershipError("access_b6_queue_wait_unestablished")
        # Single-loop scheduling places this observation after start suspended.
        op.queue_confirmed = now()
        op.evidence["queue_witness"] = dict(
            at=op.queue_confirmed, connect_entered=op.acquisition_entered,
            checkedout=POOL_SIZE, setup_count=op.setup_count,
        )

    def checkout(self, dbapi, record, proxy):
        op = self.by_owner.get(asyncio.current_task())
        if op is None:
            error = OwnershipError("access_b6_unadmitted_checkout")
            self.fault("checkout", error)
            raise error
        driver = dbapi.driver_connection
        lease = Lease(op, record, driver)
        op.leases.append(lease)
        lease.record_event("checkout")
        if driver is not None:
            self.drivers.add(driver)
        if record in self.by_record or TOKEN_KEY in record.record_info:
            error = OwnershipError("access_b6_overlapping_checkout")
            op.fail("checkout", error)
            self.fault("checkout", error)
            raise error
        self.by_record[record] = lease
        record.record_info[TOKEN_KEY] = lease.token
        try:
            lease.timer = self.spawn(self.alarm(lease))
        except Exception as error:
            op.fail("timer_schedule", error)
            raise
        if driver is None:
            error = OwnershipError("access_b6_checkout_without_driver")
            op.fail("checkout", error)
            self.fault("checkout", error)
            raise error
        if now() >= op.acquisition_cutoff:
            op.fail("checkout_cutoff", TimeoutError("access_b6_acquisition_cutoff"))
        if self.state != "OPEN" or op.cancel_reason or now() >= op.acquisition_cutoff:
            self.claim(lease, "checkout_rejected")
            raise AdmissionRejected("access_b6_checkout_rejected")

    def reset(self, dbapi, record, state):
        lease = self.by_record.get(record)
        try:
            if not (
                lease is not None and lease.returned_at is None
                and record.record_info.get(TOKEN_KEY) == lease.token
                and lease.driver is not None and dbapi.driver_connection is lease.driver
                and state.asyncio_safe and not state.terminate_only
            ):
                error = OwnershipError("access_b6_reset_identity")
                if lease is not None:
                    self.fault("reset_identity", error)
                raise error
            dbapi.run_async(lambda driver: self.reset_driver(lease, driver))
        except BaseException as error:
            expected = lease is not None and lease.claimed_at is not None and isinstance(
                error, (asyncio.CancelledError, ClaimedReset)
            )
            if not expected:
                if lease is None:
                    self.fault("reset", error)
                else:
                    lease.operation.fail("reset", error)
            raise

    async def reset_driver(self, lease, driver):
        # Psycopg rollback remains necessary with pool_reset_on_return=None.
        lease.record_event("reset_entered")
        if lease.claimed_at is None:
            await driver.rollback()
            lease.record_event("rollback_completed")
            if lease.reset_barrier is not None:
                lease.record_event("reset_barrier")
                await lease.reset_barrier()
        if now() >= lease.deadline - CLEANUP_RESERVE:
            self.claim(lease, "reset_cutoff")
        if lease.claimed_at is not None:
            if lease.worker is not None:
                await asyncio.shield(lease.worker)
            raise ClaimedReset("access_b6_claimed_reset")
        # No suspension after this gate before synchronous checkin.
        lease.healthy_reset = True
        lease.record_event("healthy_reset")

    def checkin(self, dbapi, record):
        """Publish terminal ownership synchronously, even on a bad checkin."""
        lease = self.by_record.get(record)
        if lease is not None:
            lease.returned_at = now()
        observed = None
        try:
            token = record.record_info.get(TOKEN_KEY)
            observed = None if dbapi is None else dbapi.driver_connection
            if (lease is None or token != lease.token or (
                dbapi is not None and (observed is None or observed is not lease.driver)
            )):
                error = OwnershipError("access_b6_checkin_identity")
                self.fault("checkin", error)
                if lease is not None:
                    lease.operation.fail("checkin", error)
            if lease is None:
                self.emergency_finish(observed, None)
                return
            lease.record_event(
                "checkin", dbapi_none=dbapi is None, observed_driver=id(observed)
                if observed is not None else None,
                original_closed=lease.driver is not None and lease.driver.closed,
            )
            if token == lease.token:
                record.record_info.pop(TOKEN_KEY)
            worker_pending = lease.worker is not None and not lease.worker.done()
            healthy = (
                token == lease.token and observed is not None and observed is lease.driver
                and not lease.driver.closed and lease.healthy_reset
                and lease.claimed_at is None and not worker_pending
            )
            discarded = (
                token == lease.token and dbapi is None and lease.driver is not None
                and lease.driver.closed
            )
            if not healthy and not discarded:
                lease.operation.fail("checkin", OwnershipError("access_b6_checkin_unproved"))
                self.emergency_finish(lease.driver, lease)
                if observed is not lease.driver:
                    self.emergency_finish(observed, lease)
        except BaseException as error:
            self.fault("checkin_callback", error)
            if lease is not None:
                lease.operation.fail("checkin_callback", error)
                self.emergency_finish(lease.driver, lease)
            if lease is None or observed is not lease.driver:
                self.emergency_finish(observed, lease)
        finally:
            if lease is not None:
                if self.by_record.get(record) is lease:
                    self.by_record.pop(record)
                if lease.timer is not None and lease.timer is not asyncio.current_task():
                    lease.timer.cancel()

    def emergency_finish(self, driver, lease):
        """Finish a positively captured driver without awaiting or touching a wrapper."""
        try:
            if driver is not None and not driver.closed:
                error = OwnershipError("access_b6_emergency_driver_finish")
                if lease is None:
                    self.fault("emergency_finish", error)
                else:
                    lease.operation.fail("emergency_finish", error)
                driver.pgconn.finish()
        except BaseException as error:
            self.fault("emergency_finish_failed", error)
            if lease is not None:
                lease.operation.fail("emergency_finish_failed", error)

    def claim(self, lease, reason):
        if lease.returned_at is not None or lease.claimed_at is not None:
            return False
        lease.claimed_at = now()
        cutoff = min(lease.claimed_at + CANCEL_SECONDS, lease.deadline - .150)
        lease.record_event("claimed", reason=reason, cancel_cutoff=cutoff)
        try:
            lease.worker = self.spawn(self.finish_claim(lease, cutoff))
        except Exception as error:
            lease.operation.fail("worker_schedule", error)
            self.emergency_finish(lease.driver, lease)
            if not lease.operation.inner.done():
                lease.operation.inner.cancel()
        if lease.timer is not None and lease.timer is not asyncio.current_task():
            lease.timer.cancel()
        return True

    async def alarm(self, lease):
        await asyncio.sleep(max(0, lease.deadline - CLEANUP_RESERVE - now()))
        self.claim(lease, "alarm")

    async def finish_claim(self, lease, cutoff):
        op = lease.operation
        try:
            if now() >= cutoff:
                raise TimeoutError("access_b6_cancel_dispatch_cutoff")
            if lease.driver is not None and not lease.driver.closed:
                await dispatch_cancel(lease.driver.pgconn, cutoff, lease.cancellation)
        except BaseException as error:
            op.fail("cancel_dispatch", error)
        finally:
            try:
                if lease.driver is not None and not lease.driver.closed:
                    if now() >= lease.deadline:
                        raise TimeoutError("access_b6_driver_close_cutoff")
                    async with asyncio.timeout_at(lease.deadline):
                        await lease.driver.close()
                    if now() >= lease.deadline or not lease.driver.closed:
                        raise OwnershipError("access_b6_driver_close_unproved")
                    lease.record_event("driver_closed")
            except BaseException as error:
                op.fail("driver_close", error)
                if now() < lease.deadline:
                    self.emergency_finish(lease.driver, lease)
            finally:
                if not op.inner.done():
                    op.inner.cancel()
                    lease.record_event("inner_cancelled")

    def cancel(self, op, reason):
        if op.cancel_reason is not None:
            return
        op.cancel_reason = reason
        for lease in op.leases:
            self.claim(lease, reason)
        if not op.leases and op.inner is not None and not op.inner.done():
            if op.phase == "acquiring" and op.queue_confirmed is None:
                op.fail("acquisition", OwnershipError("access_b6_acquisition_unproved"))
            op.inner.cancel()

    async def own_connection(self, op):
        try:
            if self.state != "OPEN" or op.cancel_reason:
                return
            op.connection = self.engine.connect()
            op.phase = "acquiring"
            op.acquisition_entered = now()
            async with asyncio.timeout_at(op.acquisition_cutoff):
                await op.connection.start()
            if len(op.leases) != 1:
                raise OwnershipError("access_b6_lease_missing")
            lease = op.leases[0]
            if now() >= op.acquisition_cutoff:
                op.fail("start_cutoff", TimeoutError("access_b6_acquisition_cutoff"))
            if self.state != "OPEN" or op.cancel_reason or now() >= op.acquisition_cutoff:
                self.claim(lease, "start_rejected")
                raise AdmissionRejected("access_b6_start_rejected")
            op.phase = "running"
            await op.work(op.connection, lease)
        except (AdmissionRejected, asyncio.CancelledError) as error:
            if not (op.cancel_reason or any(lease.claimed_at is not None for lease in op.leases)):
                op.fail("inner_interrupted", error)
        except BaseException as error:
            op.fail("operation", error)
        finally:
            if op.phase == "running":
                op.phase = "returning"
                lease = op.leases[0]
                if lease.returned_at is None:
                    lease.wrapper_calls.append("inner_close")
                    close_started = lease.record_event("inner_close_started")
                    try:
                        await op.connection.close()
                    except (asyncio.CancelledError, ClaimedReset) as error:
                        if lease.claimed_at is None:
                            op.fail("inner_close", error)
                    except BaseException as error:
                        if not self.claimed_disconnect(lease, error, close_started):
                            op.fail("inner_close", error)

    @staticmethod
    def claimed_disconnect(lease, error, close_started):
        from psycopg import OperationalError
        from sqlalchemy.exc import DBAPIError

        # SQLAlchemy can attempt transaction rollback during close. Attribute
        # the disconnect to our worker only when its close was already confirmed.
        return (
            lease.claimed_at is not None and lease.returned_at is not None
            and lease.driver is not None and lease.driver.closed
            and isinstance(error, DBAPIError) and error.connection_invalidated
            and isinstance(error.orig, OperationalError) and error.orig.sqlstate is None
            and any(item["event"] == "driver_closed" and item["at"] < close_started
                    for item in lease.events)
        )

    def enforce_exclusive(self, lease):
        record = lease.record
        if not (
            now() < lease.deadline and lease.returned_at is None and lease.driver is not None
            and self.engine.pool is self.original_pool
            and self.by_record.get(record) is lease
            and record.record_info.get(TOKEN_KEY) == lease.token
            and record.in_use
            and (record.driver_connection is None or record.driver_connection is lease.driver)
        ):
            raise OwnershipError("access_b6_exclusive_owner_unproved")

    async def dispose_lease(self, lease):
        op = lease.operation
        if op.before_disposition is not None:
            await op.before_disposition(lease)
        if lease.returned_at is not None:
            return
        for name in ("invalidate", "close"):
            if lease.returned_at is not None:
                break

            def mutate(connection):
                self.enforce_exclusive(lease)
                lease.wrapper_calls.append("outer_" + name)
                getattr(connection, name)()

            try:
                await op.connection.run_sync(mutate)
            except BaseException as error:
                op.fail("outer_" + name, error)
                # A public API error may follow irreversible terminal checkin.
                if lease.returned_at is not None or isinstance(error, OwnershipError):
                    break
        if lease.returned_at is None:
            op.fail("disposition", OwnershipError("access_b6_terminal_checkin_missing"))
            if now() < op.deadline:
                self.emergency_finish(lease.driver, lease)

    async def finish_operation(self, op):
        try:
            if self.state == "OPEN" and op.cancel_reason is None:
                op.inner = self.spawn(self.own_connection(op))
                self.by_owner[op.inner] = op
                if not await join_before(op.inner, op.deadline):
                    op.fail("inner_join", TimeoutError("access_b6_inner_deadline"))
                    return
                if not op.inner.cancelled():
                    op.inner.result()
                elif not op.cancel_reason:
                    op.fail("inner_cancelled", OwnershipError("access_b6_inner_cancelled"))
                self.by_owner.pop(op.inner)
            op.phase = "disposition"
            for lease in op.leases:
                if lease.returned_at is None:
                    self.claim(lease, "exclusive_disposition")
                for task in (lease.timer, lease.worker):
                    if task is not None and not await join_before(task, op.deadline):
                        op.fail("child_join", TimeoutError("access_b6_lease_child_deadline"))
                        return
                    if task is not None and not task.cancelled():
                        task.result()
                op.disposition = self.spawn(self.dispose_lease(lease))
                if not await join_before(op.disposition, op.deadline):
                    op.fail("disposition_join", TimeoutError("access_b6_disposition_deadline"))
                    return
                op.disposition.result()
        except BaseException as error:
            op.fail("finalizer", error)
        finally:
            self.complete(op)
        return op.leases[0] if op.leases else None

    def complete(self, op):
        completed = now()
        if completed >= op.deadline:
            op.fail("deadline", TimeoutError("access_b6_operation_deadline"))
        pending = [task.get_coro().__qualname__ for task in op.children() if not task.done()]
        terminal = all(lease.returned_at is not None for lease in op.leases)
        op.phase = "complete" if not pending and terminal else "unresolved"
        op.evidence.update(
            admitted_at=op.started, acquisition_cutoff=op.acquisition_cutoff,
            deadline=op.deadline, completed_at=completed,
            elapsed_seconds=completed - op.started, phase=op.phase, pending=pending,
            cancel_reason=op.cancel_reason,
            failures=[dict(boundary=boundary, type=type(error).__name__, at=at)
                      for boundary, error, at in op.failures],
            leases=[self.lease_evidence(lease) for lease in op.leases],
        )
        if op.phase == "complete":
            self.admitted.discard(op)
            op.connection = None

    @staticmethod
    def lease_evidence(lease):
        return {
            "token": lease.token,
            "record_identity": id(lease.record),
            "driver_identity": id(lease.driver) if lease.driver is not None else None,
            "returned_at": lease.returned_at,
            "claimed_at": lease.claimed_at,
            "original_driver_closed": lease.driver is not None and lease.driver.closed,
            "events": list(lease.events),
            "wrapper_calls": list(lease.wrapper_calls),
            "cancellation": dict(lease.cancellation),
        }

    def begin_shutdown(self):
        if self.shutdown_task is None:
            if self.shutdown_started is not None:
                raise OwnershipError("access_b6_shutdown_schedule_failed")
            self.shutdown_started = now()
            self.shutdown_deadline = self.shutdown_started + SHUTDOWN_SECONDS
            self.state = "STOPPING"
            self.shutdown_operations = tuple(self.admitted)
            try:
                self.shutdown_task = self.spawn(self.drain())
            except BaseException as error:
                self.state = "FAILED"
                self.fault("shutdown_schedule", error)
                raise
        return self.shutdown_task

    async def shutdown(self):
        return await asyncio.shield(self.begin_shutdown())

    def drain_state(self):
        pending = [
            dict(admitted_at=op.started, phase=op.phase, outer_done=op.outer is not None and op.outer.done(),
                 active_children=sum(not task.done() for task in op.children()))
            for op in self.operations
            if op in self.admitted or (op.outer is not None and not op.outer.done())
            or any(not task.done() for task in op.children())
        ]
        active_handles = [
            lease.token for op in self.operations for lease in op.leases
            if lease.cancellation.get("callbacks_active")
            or ("handle_created_at" in lease.cancellation and not lease.cancellation.get("finished"))
        ]
        return dict(
            pending=pending, active_handles=active_handles,
            records=len(self.by_record), pending_checkouts=len(self.by_owner),
            original_checkedout=self.original_pool.checkedout(),
        )

    async def drain(self):
        try:
            for op in self.shutdown_operations:
                if op in self.admitted:
                    self.cancel(op, "shutdown")
            for op in self.operations:
                if op.outer is not None and not op.outer.done():
                    await join_before(op.outer, min(op.deadline, self.shutdown_deadline))
            before = self.drain_state()
            self.shutdown_evidence["before_disposal"] = before
            if any(before.values()) or self.failures or any(
                op.failures for op in self.shutdown_operations
            ) or self.engine.pool is not self.original_pool:
                raise OwnershipError("access_b6_shutdown_drain_failed")
            if now() >= self.shutdown_deadline:
                raise TimeoutError("access_b6_shutdown_deadline")
            self.disposal = self.spawn(self.engine.dispose())
            if not await join_before(self.disposal, self.shutdown_deadline):
                raise TimeoutError("access_b6_disposal_deadline")
            self.disposal.result()
            after = self.drain_state()
            self.shutdown_evidence["after_disposal"] = after
            self.shutdown_evidence["open_drivers_after_disposal"] = sum(
                not driver.closed for driver in self.drivers
            )
            if any(after.values()) or self.shutdown_evidence["open_drivers_after_disposal"]:
                raise OwnershipError("access_b6_shutdown_quiescence_failed")
            for name, handler in self.handlers.items():
                event.remove(self.engine.sync_engine, name, handler)
            finished = now()
            if finished >= self.shutdown_deadline:
                raise TimeoutError("access_b6_shutdown_final_checks_deadline")
            self.shutdown_evidence.update(
                ended_at=finished, survivors=after, disposal_pending=False,
            )
            self.state = "STOPPED"
        except BaseException as error:
            self.state = "FAILED"
            self.shutdown_evidence["failure_type"] = type(error).__name__
            raise
        finally:
            if self.state != "STOPPED":
                survivors = self.drain_state()
                self.shutdown_evidence.update(
                    ended_at=now(), survivors=survivors,
                    disposal_pending=self.disposal is not None and not self.disposal.done(),
                )
            self.shutdown_evidence.update(
                status=self.state, started_at=self.shutdown_started, deadline=self.shutdown_deadline,
            )
        return self.shutdown_evidence


class WitnessFailure(RuntimeError):
    """A stable diagnostic identifier for a declared native witness."""


def require_witness(condition, code):
    if not condition:
        raise WitnessFailure(code)


async def wait_event(signal, cutoff):
    if now() >= cutoff:
        raise TimeoutError("access_b6_barrier_cutoff")
    async with asyncio.timeout_at(cutoff):
        await signal.wait()
    if now() >= cutoff:
        raise TimeoutError("access_b6_barrier_cutoff")


def fd_count():
    from pathlib import Path
    return len(list(Path("/proc/self/fd").iterdir()))


class NativeCase:
    """One engine and one declared row, with evidence for every native caller."""

    def __init__(self, fixture, observer, receipt):
        import psycopg
        from sqlalchemy.engine import make_url
        from sqlalchemy.ext.asyncio import create_async_engine
        import probe_pool_cleanup_short_statements as fixture_sql

        self.fixture_sql = fixture_sql
        self.observer = observer
        self.receipt = receipt
        self.receipt.update(operations=[], setup_acquisition=[], statements=[], emitted_sql=[])
        self.coordinator = None
        self.setup_pool = None
        self.drivers = []
        self.callers = {}
        self.backends = {}
        self.setup_phase = "five-slot-warmup"
        uri = make_url(fixture["runtime_url"]).set(drivername="postgresql")
        uri = uri.render_as_string(hide_password=False)

        async def create_driver():
            point = dict(phase=self.setup_phase, started_at=now())
            self.receipt["setup_acquisition"].append(point)
            try:
                driver = await psycopg.AsyncConnection.connect(
                    uri, connect_timeout=2, options="-c statement_timeout=1500"
                )
                self.drivers.append(driver)
                point["driver_identity"] = id(driver)
                return driver
            finally:
                point["ended_at"] = now()

        self.engine = create_async_engine(
            make_url(fixture["runtime_url"]), pool_size=POOL_SIZE, max_overflow=0,
            pool_timeout=ACQUISITION_SECONDS, pool_reset_on_return=None,
            pool_pre_ping=False, pool_recycle=-1, async_creator=create_driver, echo=False,
        )

    async def prepare(self):
        original = self.engine.pool
        self.setup_pool = original
        warm = []
        cutoff = now() + SQL_SECONDS
        try:
            async with asyncio.timeout_at(cutoff):
                for _ in range(POOL_SIZE):
                    connection = self.engine.connect()
                    await connection.start()
                    warm.append(connection)
                require_witness(original.checkedout() == POOL_SIZE, "warmup_slots")
        finally:
            close_errors = []
            for connection in warm:
                try:
                    async with asyncio.timeout_at(cutoff):
                        await connection.close()
                except BaseException as error:
                    close_errors.append(type(error).__name__)
            if close_errors:
                self.receipt["warmup_close_failures"] = close_errors
        require_witness(
            not close_errors and now() < cutoff and original.checkedout() == 0
            and len(self.drivers) == POOL_SIZE, "warmup_disposition",
        )
        self.setup_phase = "measured-physical-attempt"
        self.coordinator = Coordinator(
            self.engine, setup_count=lambda: len(self.receipt["setup_acquisition"]),
            setup_drivers=self.drivers,
        )

        def emitted(connection, cursor, statement, parameters, context, executemany):
            source = str(context.compiled.statement) if context.compiled is not None else statement
            require_witness(source in self.fixture_sql.ALLOWED_SQL and not executemany,
                            "undeclared_application_sql")
            self.receipt["emitted_sql"].append(dict(sql=source, at=now()))

        event.listen(self.engine.sync_engine, "before_cursor_execute", emitted)

    async def sql(self, connection, lease, statement, parameters=None):
        return await self.fixture_sql.execute_sql(
            connection, statement, parameters, self.receipt["statements"],
            lease.deadline - CLEANUP_RESERVE,
        )

    async def open_transaction(self, connection, lease, *, write=False):
        sql = self.fixture_sql
        scope = dict(a=str(uuid4()), o=str(uuid4()))
        await self.sql(connection, lease, "SET TRANSACTION READ WRITE" if write else "SET TRANSACTION READ ONLY")
        await self.sql(connection, lease, sql.CONTEXT_SQL, scope)
        identity = (await self.sql(connection, lease, sql.IDENTITY_SQL)).one()
        require_witness(
            identity[1:] == ("access_runtime", scope["a"], scope["o"],
                             "off" if write else "on", "1500ms"), "runtime_role_context_or_cap",
        )
        self.backends[lease] = identity[0]
        lease.operation.evidence["backend_pid"] = identity[0]
        if write:
            update = await self.sql(connection, lease, sql.UPDATE_SQL)
            require_witness(update.rowcount == 1, "fixture_update_row_count")
        return identity[0]

    def start(self, name, work, *, before_disposition=None):
        evidence = dict(name=name)
        self.receipt["operations"].append(evidence)
        op = self.coordinator.start(work, evidence, before_disposition=before_disposition)
        self.callers[op] = Coordinator.spawn(self.coordinator.wait(op))
        return op

    async def finished(self, op, *, cancelled=False):
        caller = self.callers[op]
        if not caller.done() and not await join_before(caller, op.deadline):
            raise TimeoutError("access_b6_witness_caller_deadline")
        if cancelled:
            require_witness(caller.cancelled(), "caller_cancellation_unestablished")
        else:
            caller.result()
        require_witness(
            not op.failures and not op.evidence["pending"] and op.phase == "complete"
            and op.evidence.get("caller_completed_at", op.deadline) < op.deadline,
            "operation_disposition_unestablished",
        )
        if op.leases:
            lease, = op.leases
            require_witness(lease.returned_at is not None and lease.returned_at < op.deadline,
                            "operation_terminal_unestablished")
            if lease.claimed_at is not None:
                cancel = lease.cancellation
                claimed = next(e for e in lease.events if e["event"] == "claimed")
                require_witness(
                    lease.driver.closed and lease.worker.done() and cancel.get("finished")
                    and cancel.get("callbacks_active") == 0
                    and claim_timing(claimed, cancel, op.deadline), "cancel_disposition_unestablished",
                )
        return op.leases[0] if op.leases else None

    async def hold_slots(self, count, release, *, writer=False):
        entered = asyncio.Event()
        live = []

        def hold(slot):
            async def work(connection, lease):
                await self.open_transaction(connection, lease, write=writer and slot == 0)
                live.append(lease)
                if len(live) == count:
                    entered.set()
                await release.wait()
            return work

        ops = [self.start("holder-" + str(i + 1), hold(i)) for i in range(count)]
        await wait_event(entered, min(op.deadline - CLEANUP_RESERVE for op in ops))
        require_witness(
            self.coordinator.original_pool.checkedout() == count
            and len(set(self.backends[lease] for lease in live)) == count,
            "holders_not_independent",
        )
        return ops

    async def observe(self, lease, *, transaction, locked=False, disappeared=False):
        pid = self.backends[lease]
        while True:
            snapshot = await self.observer.snapshot(pid, lease.deadline)
            state = snapshot["state"]
            if not disappeared or state["pid"] is None:
                break
            await asyncio.sleep(min(.005, max(0, lease.deadline - now())))
        require_witness(
            snapshot["end"] < lease.deadline and state["value"] == 0
            and state["pid"] == (None if disappeared else pid)
            and state["transaction_open"] is transaction and state["locked"] is locked,
            "independent_backend_state",
        )
        lease.operation.evidence.setdefault("server_observations", []).append(snapshot)
        return snapshot

    async def prove_original_value(self, lease):
        lock = await self.observer.lock_value(lease.deadline)
        require_witness(lock["end"] < lease.deadline and lock["value"] == 0,
                        "original_value_or_lock_reacquisition")
        lease.operation.evidence["lock_reacquisition"] = lock

    async def stop(self):
        if self.coordinator is None:
            original = self.setup_pool or self.engine.pool
            self.receipt["warmup_checkedout_at_stop"] = original.checkedout()
            require_witness(original.checkedout() == 0, "failed_warmup_checkouts_survived")
            async with asyncio.timeout(SHUTDOWN_SECONDS):
                await self.engine.dispose()
            self.receipt["warmup_open_drivers_at_stop"] = sum(not driver.closed for driver in self.drivers)
            return
        try:
            self.receipt["shutdown"] = await self.coordinator.shutdown()
        finally:
            self.receipt["shutdown"] = self.coordinator.shutdown_evidence
            deadline = self.coordinator.shutdown_deadline
            pending = [caller for caller in self.callers.values() if not caller.done()]
            if pending and now() < deadline:
                await asyncio.wait(pending, timeout=max(0, deadline - now()))
            # Collect children even on a failed row without changing its outcome.
            for caller in self.callers.values():
                if caller.done() and not caller.cancelled():
                    caller.exception()
            self.receipt["pending_callers"] = sum(not caller.done() for caller in self.callers.values())
        require_witness(
            self.receipt["pending_callers"] == 0 and self.coordinator.state == "STOPPED"
            and self.coordinator.shutdown_evidence["ended_at"] < deadline,
            "shutdown_not_quiescent",
        )


def claim_timing(claimed, cancel, deadline):
    cutoff = claimed["cancel_cutoff"]
    return (
        cutoff <= min(claimed["at"] + CANCEL_SECONDS, deadline - .150)
        and claimed["at"] <= cancel.get("handle_created_at", 0)
        <= cancel.get("dispatched_at", 0) <= cancel.get("finished_at", 0) < cutoff
    )


async def healthy_reuse(case):
    release_holders = asyncio.Event()
    holders = await case.hold_slots(POOL_SIZE - 1, release_holders)
    updated, release_a = asyncio.Event(), asyncio.Event()

    async def first(connection, lease):
        await case.open_transaction(connection, lease, write=True)
        updated.set()
        await release_a.wait()

    op_a = case.start("A", first)
    await wait_event(updated, op_a.deadline - CLEANUP_RESERVE)
    lease_a = op_a.leases[0]
    await case.observe(lease_a, transaction=True, locked=True)
    release_a.set()
    await case.finished(op_a)
    await case.observe(lease_a, transaction=False)
    await case.prove_original_value(lease_a)
    # Give B a distinct original deadline while retaining A's original alarm.
    await asyncio.sleep(max(0, op_a.started + .050 - now()))
    b_ready, release_b = asyncio.Event(), asyncio.Event()
    former_alarm = op_a.deadline - CLEANUP_RESERVE

    async def second(connection, lease):
        require_witness(
            lease.record is lease_a.record and lease.driver is lease_a.driver,
            "healthy_same_record_driver",
        )
        await case.open_transaction(connection, lease)
        require_witness(case.backends[lease] == case.backends[lease_a], "healthy_same_backend")
        b_ready.set()
        await release_b.wait()
        await case.sql(connection, lease, case.fixture_sql.IDENTITY_SQL)

    op_b = case.start("B", second)
    await wait_event(b_ready, former_alarm)
    lease_b = op_b.leases[0]
    before = await case.observe(lease_b, transaction=True)
    release_holders.set()
    for op in holders:
        holder = await case.finished(op)
        await case.observe(holder, transaction=False)
    await asyncio.sleep(max(0, former_alarm + .001 - now()))
    after = await case.observe(lease_b, transaction=True)
    require_witness(
        before["end"] < former_alarm < after["start"]
        and lease_a.timer.cancelled() and lease_a.worker is None
        and lease_a.wrapper_calls == ["inner_close"] and not lease_b.driver.closed,
        "healthy_alarm_overlap",
    )
    case.receipt["former_a_alarm"] = former_alarm
    release_b.set()
    await case.finished(op_b)
    await case.observe(lease_b, transaction=False)
    require_witness(len(case.drivers) == POOL_SIZE, "healthy_unexpected_creation")


async def interrupted_replacement(case):
    release_holders = asyncio.Event()
    holders = await case.hold_slots(POOL_SIZE - 1, release_holders)
    updated, enter_reset, resetting, finalizing, retire_a = (
        asyncio.Event() for _ in range(5)
    )

    async def first(connection, lease):
        await case.open_transaction(connection, lease, write=True)

        async def delay_after_rollback():
            resetting.set()
            await asyncio.Event().wait()

        lease.reset_barrier = delay_after_rollback
        updated.set()
        await enter_reset.wait()

    async def retain_wrapper(lease):
        require_witness(
            lease.returned_at is not None and lease.operation.connection is not None
            and lease.driver.closed, "interrupted_implicit_return",
        )
        finalizing.set()
        await retire_a.wait()

    op_a = case.start("A", first, before_disposition=retain_wrapper)
    await wait_event(updated, op_a.deadline - CLEANUP_RESERVE)
    lease_a = op_a.leases[0]
    await case.observe(lease_a, transaction=True, locked=True)
    enter_reset.set()
    await wait_event(resetting, op_a.deadline - CLEANUP_RESERVE)
    await case.observe(lease_a, transaction=False)
    case.callers[op_a].cancel("declared post-rollback caller cancellation")
    await wait_event(finalizing, op_a.deadline)
    b_ready, verify_b, b_verified, finish_b = (asyncio.Event() for _ in range(4))

    async def second(connection, lease):
        require_witness(
            lease.record is lease_a.record and lease.driver is not lease_a.driver
            and not op_a.outer.done() and not op_a.disposition.done()
            and op_a.connection is not None, "interrupted_replacement_overlap",
        )
        await case.open_transaction(connection, lease)
        require_witness(case.backends[lease] != case.backends[lease_a], "replacement_backend_reused")
        b_ready.set()
        await verify_b.wait()
        await case.sql(connection, lease, case.fixture_sql.IDENTITY_SQL)
        b_verified.set()
        await finish_b.wait()

    op_b = case.start("B", second)
    await wait_event(b_ready, min(op_a.deadline, op_b.deadline - CLEANUP_RESERVE))
    lease_b = op_b.leases[0]
    require_witness(not op_a.outer.done(), "replacement_finalizer_already_done")
    case.receipt["replacement_checkout_while_a_pending_at"] = now()
    await case.observe(lease_a, transaction=False, disappeared=True)
    await case.prove_original_value(lease_a)
    retire_a.set()
    await case.finished(op_a, cancelled=True)
    require_witness(lease_a.wrapper_calls == ["inner_close"], "stale_wrapper_reused")
    verify_b.set()
    await wait_event(b_verified, op_b.deadline - CLEANUP_RESERVE)
    await case.observe(lease_b, transaction=True)
    finish_b.set()
    release_holders.set()
    for op in [op_b, *holders]:
        lease = await case.finished(op)
        await case.observe(lease, transaction=False)
    require_witness(len(case.drivers) == POOL_SIZE + 1, "replacement_acquisition_count")


async def live_shutdown(case):
    coordinator = case.coordinator
    holders = await case.hold_slots(POOL_SIZE, asyncio.Event(), writer=True)
    original_count = len(case.drivers)

    async def forbidden_work(connection, lease):
        raise WitnessFailure("shutdown_waiter_executed_sql")

    for index, op in enumerate(holders):
        await case.observe(op.leases[0], transaction=True, locked=index == 0)
    waiter = case.start("confirmed-full-pool-waiter", forbidden_work)
    while waiter.acquisition_entered is None:
        require_witness(now() < waiter.acquisition_cutoff, "waiter_did_not_enter")
        await asyncio.sleep(0)
    coordinator.confirm_waiter(waiter)
    queue_snapshot = dict(waiter.evidence["queue_witness"])
    case.receipt["queue_before_gate"] = queue_snapshot
    coordinator.begin_shutdown()
    try:
        coordinator.start(forbidden_work, {})
    except AdmissionRejected:
        case.receipt["post_gate_rejected_at"] = now()
    else:
        raise WitnessFailure("post_gate_admission")
    await case.stop()
    require_witness(
        len(coordinator.operations) == POOL_SIZE + 1 and len(case.drivers) == original_count
        and queue_snapshot["at"] <= coordinator.shutdown_started < waiter.acquisition_cutoff
        and not waiter.leases and coordinator.original_pool.checkedout() == 0,
        "shutdown_waiter_disposition",
    )
    await case.finished(waiter)
    for op in holders:
        lease = await case.finished(op)
        require_witness(
            [e["reason"] for e in lease.events if e["event"] == "claimed"] == ["shutdown"],
            "shutdown_holder_claimed_by_other_trigger",
        )
        await case.observe(lease, transaction=False, disappeared=True)
        await case.prove_original_value(lease)


def publish_first_failure(stage, failure_type, failure_id):
    """Best-effort atomic event to the supervisor before awaiting owned cleanup."""
    import json
    import os
    import re
    import stat

    def safe_id(value):
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,95}", value):
            return value
        return "unknown"

    try:
        fd = int(os.environ["B6_FIRST_FAILURE_FD"])
        if not stat.S_ISFIFO(os.fstat(fd).st_mode) or os.get_blocking(fd):
            return "unavailable"
        payload = (json.dumps(dict(
            stage=safe_id(stage), failure_type=safe_id(failure_type),
            failure_id=safe_id(failure_id), at=now(),
        ), separators=(",", ":")) + "\n").encode("ascii")
        if len(payload) <= 4096 and os.write(fd, payload) == len(payload):
            return "published"
    except (KeyError, ValueError, OSError):
        pass
    return "unavailable"


async def run_matrix(fixture, nonce, output, guard):
    """Run only from the external, separately approved, nonce-bound entrypoint."""
    from datetime import datetime, timezone
    import json
    import logging
    import os
    from pathlib import Path
    from tempfile import NamedTemporaryFile

    import psycopg
    from probe_pool_cancel import require_capability
    from probe_pool_cleanup_short_statements import Observer, validate_fixture, verify_restricted_role

    guard()
    validate_fixture(fixture, nonce)
    capability = require_capability()
    # This native child persists typed boundary failures in the receipt.
    # Suppress the pool's raw exception traceback, which can include DSNs or SQL.
    logging.getLogger("sqlalchemy.pool").setLevel(logging.CRITICAL + 1)
    initial_tasks = asyncio.all_tasks()
    output = Path(output)
    receipt = dict(
        status="running", nonce=nonce, database=fixture["database"], stages=[],
        capability=capability, fd_before=fd_count(),
        scope="Acquired leases and independently confirmed full-pool waiters",
        acquisition_scope="Five disclosed warmup connections per case and one measured replacement attempt",
        fixed_bounds=dict(pool_size=POOL_SIZE, overflow=0, acquisition_seconds=ACQUISITION_SECONDS,
                          sql_seconds=SQL_SECONDS, statement_ms=1500, reserve_seconds=CLEANUP_RESERVE,
                          max_cancel_seconds=CANCEL_SECONDS, shutdown_seconds=SHUTDOWN_SECONDS,
                          capability_seconds=5, discovery_seconds=3),
    )

    def save():
        with NamedTemporaryFile("w", dir=output.parent, prefix=output.name + ".",
                                delete=False) as temporary:
            try:
                json.dump(receipt, temporary, indent=2)
                temporary.write("\n")
                temporary.flush()
                os.fsync(temporary.fileno())
                os.replace(temporary.name, output)
            finally:
                Path(temporary.name).unlink(missing_ok=True)

    def record_failure(error):
        kind = type(error).__name__
        code = str(error) if isinstance(error, WitnessFailure) else kind
        if active is not None:
            active.update(status="failed", failure_type=kind, failure_id=code)
        receipt.update(status="failed", failure_type=kind, failure_id=code)
        stage = active["name"] if active else "setup"
        receipt["first_nonpass_stage"] = stage
        receipt["first_failure_publication"] = publish_first_failure(stage, kind, code)

    # Reserve the receipt once. A prior attempt cannot be overwritten.
    with output.open("x", encoding="utf-8") as reservation:
        reservation.write('{"status": "reserved"}\n')
    observer = None
    active = None
    try:
        save()
        async with asyncio.timeout(SQL_SECONDS):
            connection = await psycopg.AsyncConnection.connect(
                fixture["admin_url"], autocommit=True, connect_timeout=2,
                options="-c statement_timeout=50 -c lock_timeout=50",
            )
            observer = Observer(connection)
            cursor = await connection.execute(
                "SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()"
            )
            require_witness(await cursor.fetchone() == ("access-b6:" + nonce,), "clone_identity")
            receipt["runtime_role_flags"] = await verify_restricted_role(connection)
        for name, row in (
            ("healthy-same-driver", healthy_reuse),
            ("interrupted-replacement", interrupted_replacement),
            ("live-shutdown", live_shutdown),
        ):
            active = dict(name=name, status="running", started_at=now(), fd_before=fd_count())
            receipt["stages"].append(active)
            guard()
            # The shared autocommit observer is idle between cases.
            # The next case's deadlines start after this checkpoint.
            save()
            case = NativeCase(fixture, observer, active)
            failure = None
            try:
                await case.prepare()
                await row(case)
            except BaseException as error:
                failure = error
                record_failure(error)
            finally:
                try:
                    await case.stop()
                except BaseException as error:
                    active["cleanup_failure_type"] = type(error).__name__
                    if failure is None:
                        failure = error
                active["fd_after"] = fd_count()
                active["pending_asyncio_tasks"] = len(asyncio.all_tasks() - initial_tasks)
                active["ended_at"] = now()
            if failure is not None:
                raise failure
            require_witness(active["fd_after"] == active["fd_before"], "case_fd_survived")
            require_witness(active["pending_asyncio_tasks"] == 0, "case_task_survived")
            active["status"] = "passed"
            # The case's cleanup and quiescence checks are complete.
            save()
        receipt["status"] = "passed"
    except BaseException as error:
        if receipt["status"] != "failed":
            record_failure(error)
    finally:
        if observer is not None:
            try:
                async with asyncio.timeout(SQL_SECONDS):
                    await observer.close()
            except BaseException as error:
                receipt["observer_cleanup_failure_type"] = type(error).__name__
        receipt.update(
            fd_after=fd_count(), finished_at=datetime.now(timezone.utc).isoformat(),
            observer_closed=observer is None or observer.closed,
            pending_asyncio_tasks=len(asyncio.all_tasks() - initial_tasks),
        )
        if (not receipt["observer_closed"] or receipt["fd_after"] != receipt["fd_before"]
                or receipt["pending_asyncio_tasks"]):
            receipt["status"] = "failed"
            receipt.setdefault("first_nonpass_stage", "owned-cleanup")
        save()
    if receipt["status"] != "passed":
        raise WitnessFailure("access_b6_matrix_failed")
