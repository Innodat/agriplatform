"""A cancelled established transaction must not outlive its connection deadline."""
import asyncio
import sys
import time
from pathlib import Path
from uuid import UUID

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from repository import Repository


@pytest.mark.parametrize('cancellation', ['deadline', 'caller'])
def test_stalled_transaction_rollback_is_bounded_by_read_deadline(monkeypatch, cancellation):
    async def scenario():
        closed = asyncio.Event()
        executing = asyncio.Event()

        class Connection:
            rollback_started = False

            def __init__(self):
                self.pgconn = self

            def finish(self):
                closed.set()

            async def close(self):
                self.finish()

            async def __aenter__(self):
                return self

            async def __aexit__(self, *exception):
                await self.close()

            def transaction(self):
                connection = self

                class Transaction:
                    async def __aenter__(self):
                        return self

                    async def __aexit__(self, *exception):
                        connection.rollback_started = True
                        # Model established-transaction cleanup waiting on the
                        # connection even after further task cancellation.
                        while not closed.is_set():
                            try:
                                await closed.wait()
                            except asyncio.CancelledError:
                                pass

                return Transaction()

            async def execute(self, statement, parameters=None):
                if statement.startswith('SELECT e.id'):
                    executing.set()
                    await asyncio.Future()
                return self

        connection = Connection()

        async def connect(*args, **kwargs):
            return connection

        monkeypatch.setattr('repository.psycopg.AsyncConnection.connect', connect)
        loop = asyncio.get_running_loop()
        started = time.monotonic()
        deadline = started + .03
        # Keep a broken implementation finite so the regression fails promptly.
        rescue = loop.call_later(.2, connection.finish)
        task = asyncio.create_task(Repository('postgresql+psycopg://people_runtime@localhost/fixture').read(UUID(int=1), UUID(int=2), deadline))
        try:
            await executing.wait()
            if cancellation == 'caller':
                task.cancel()
            expected = TimeoutError if cancellation == 'deadline' else asyncio.CancelledError
            with pytest.raises(expected):
                await task
            assert connection.rollback_started
            assert closed.is_set()
            assert time.monotonic() - started < .1
        finally:
            rescue.cancel()
            connection.finish()
            if not task.done():
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    asyncio.run(scenario())
