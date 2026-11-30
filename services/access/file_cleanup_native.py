"""Identity-only digest receipts; no raw credential, refresh or read authority."""
import asyncio
import re
import time
from uuid import UUID

from psycopg import AsyncConnection
from current_session_native import _PRIVATE_DRIVER_OPERATION, NativeReadFailure, _Outcome


class NativeFileCleanup:
    __slots__ = ('_acquire',)
    def __init__(self, acquire): self._acquire = acquire
    def __repr__(self): return '<IdentityFileCleanup private>'

    async def prepare(self, credential, digest, deadline):
        rows = await self._execute('SELECT identity.prepare_file_cleanup(%s::uuid,%s::uuid,%s::text,%s::bigint)',
            (credential.account_id, credential.session_id, digest, credential.expires_at), digest, deadline, write=True)
        if len(rows) != 1 or type(rows[0]) is not tuple or len(rows[0]) != 1 or type(rows[0][0]) is not bool:
            raise NativeReadFailure()
        return rows[0][0]

    async def check(self, digest, deadline):
        rows = await self._execute('SELECT account_id,session_id,provider_session_present FROM identity.file_cleanup_proof(%s::text)',
                                   (digest,), digest, deadline)
        if not rows: return None
        if (len(rows) != 1 or type(rows[0]) is not tuple or len(rows[0]) != 3
            or any(not isinstance(value, UUID) or not value.int for value in rows[0][:2])
            or type(rows[0][2]) is not bool): raise NativeReadFailure()
        return rows[0]

    async def _execute(self, query, arguments, digest, deadline, write=False):
        if not isinstance(digest, str) or not re.fullmatch('[a-f0-9]{64}', digest) or time.monotonic() >= deadline:
            raise NativeReadFailure()
        connection = None
        cleanup_failed = False
        def finish():
            nonlocal cleanup_failed
            if connection is not None:
                try: connection.pgconn.finish()
                except Exception: cleanup_failed = True
        async def operation():
            nonlocal connection
            token = _PRIVATE_DRIVER_OPERATION.set(True)
            try:
                connection = await self._acquire()
                if not isinstance(connection, AsyncConnection) or getattr(connection, '_pool', None) is not None:
                    raise NativeReadFailure()
                await connection.execute('BEGIN' if write else 'BEGIN READ ONLY')
                remaining = int((deadline - time.monotonic() - .02) * 1000)
                if remaining < 1: raise NativeReadFailure()
                await connection.execute("SELECT set_config('statement_timeout',%s,true),set_config('lock_timeout',%s,true)",
                                         (str(remaining) + 'ms', str(remaining) + 'ms'))
                cursor = await connection.execute(query, arguments)
                rows = await cursor.fetchmany(2)
                await connection.execute('COMMIT' if write else 'ROLLBACK')
                if time.monotonic() >= deadline: raise NativeReadFailure()
                return _Outcome(rows=rows)
            except Exception:
                return _Outcome(failed=True)
            finally:
                try: finish()
                finally: _PRIVATE_DRIVER_OPERATION.reset(token)
        task = asyncio.create_task(operation())
        try:
            async with asyncio.timeout_at(deadline - .01): outcome = await asyncio.shield(task)
        except BaseException:
            finish(); task.cancel()
            while not task.done():
                try: await asyncio.shield(task)
                except asyncio.CancelledError: finish(); task.cancel()
            if not task.cancelled(): task.result()
            raise
        if outcome.failed or cleanup_failed: raise NativeReadFailure()
        return outcome.rows
