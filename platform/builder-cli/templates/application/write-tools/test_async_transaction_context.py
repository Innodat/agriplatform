# GENERATED neutral owner-copy tests; update builder source and regenerate consumers.
"""Deterministic asynchronous adapter bounds; actual permissions need native proof."""
import asyncio,time,unittest
from types import SimpleNamespace
from psycopg import OperationalError
from psycopg.errors import LockNotAvailable
from psycopg.pq import TransactionStatus
from transaction_context import Budget,VerifiedContext,OutcomeKey,WriteError,outcome_lock_key
from async_transaction_context import transaction,execute,outcome_lock
U='00000000-0000-4000-8000-000000000001'
V='00000000-0000-4000-8000-000000000002'
W='00000000-0000-4000-8000-000000000003'
class Conn:
    def __init__(self):self.autocommit=False;self.info=SimpleNamespace(transaction_status=TransactionStatus.IDLE);self.calls=[];self.failure=None;self.late=False
    async def execute(self,statement,parameters=None):
        self.calls.append((statement,parameters))
        if self.failure:raise self.failure
        return 'cursor'
    def transaction(self):
        parent=self
        class Scope:
            async def __aenter__(self):parent.info.transaction_status=TransactionStatus.INTRANS
            async def __aexit__(self,*args):
                parent.info.transaction_status=TransactionStatus.IDLE
                if parent.failure:raise parent.failure
                if parent.late:parent.budget.deadline=time.monotonic()-1
        return Scope()
class Tests(unittest.IsolatedAsyncioTestCase):
    def context(self):return VerifiedContext(U,V,W,'all_write',time.monotonic())
    async def test_context_limits_and_exact_scoped_lock(self):
        conn=Conn();budget=Budget();context=self.context();key=OutcomeKey('reference',U,V,'reference.record.create',W)
        async with transaction(conn,budget,context):
            await outcome_lock(conn,budget,key,context)
            self.assertEqual(await execute(conn,budget,'SELECT fixture'),'cursor')
        self.assertIn(('SELECT pg_advisory_xact_lock(%s)',(outcome_lock_key(key),)),conn.calls)
        installed=[p for q,p in conn.calls if "app.org_id" in q][0]
        self.assertEqual(installed[1:],(U,V,W,'all_write'))
        self.assertTrue(0<int(installed[0])<=10000)
    async def test_foreign_account_and_missing_transaction_refuse(self):
        conn=Conn();budget=Budget();context=self.context()
        with self.assertRaisesRegex(WriteError,'invalid_write_context'):await outcome_lock(conn,budget,OutcomeKey('reference',U,W,'reference.record.create',W),context)
        self.assertEqual(conn.calls,[])
    async def test_autocommit_and_stale_observation_refuse(self):
        for mode in ('autocommit','stale'):
            conn=Conn();budget=Budget();context=self.context()
            if mode=='autocommit':conn.autocommit=True
            else:context=VerifiedContext(U,V,W,'all_write',budget.started_at-2)
            with self.assertRaises(WriteError):
                async with transaction(conn,budget,context):self.fail('entered')
            self.assertEqual(conn.calls,[])
    async def test_commit_transport_failure_is_unresolved(self):
        conn=Conn();budget=Budget();context=self.context()
        original=conn.transaction
        class Scope:
            async def __aenter__(self):conn.info.transaction_status=TransactionStatus.INTRANS
            async def __aexit__(self,*args):raise OperationalError('SQL_SECRET_SENTINEL')
        conn.transaction=lambda:Scope()
        with self.assertRaisesRegex(WriteError,'outcome_unresolved') as error:
            async with transaction(conn,budget,context):pass
        self.assertNotIn('SECRET',str(error.exception))
    async def test_late_acknowledgement_cannot_claim_timely_success(self):
        conn=Conn();budget=Budget();conn.budget=budget;conn.late=True
        with self.assertRaisesRegex(WriteError,'execution_timeout'):
            async with transaction(conn,budget,self.context()):pass
    async def test_owner_error_preserved(self):
        conn=Conn()
        with self.assertRaisesRegex(WriteError,'operation_payload_mismatch'):
            async with transaction(conn,Budget(),self.context()):raise WriteError('operation_payload_mismatch')
    async def test_connection_failure_before_commit_remains_unresolved(self):
        conn=Conn();conn.failure=OperationalError('SQL_SECRET_SENTINEL')
        with self.assertRaisesRegex(WriteError,'outcome_unresolved'):
            async with transaction(conn,Budget(),self.context()):self.fail('entered')
    async def test_actual_lock_timeout_exception_is_busy(self):
        self.assertTrue(issubclass(LockNotAvailable,OperationalError))
        conn=Conn();conn.info.transaction_status=TransactionStatus.INTRANS
        original=conn.execute
        async def locked(statement,parameters=None):
            if 'pg_advisory_xact_lock' in statement:raise LockNotAvailable('PRIVATE_LOCK_DETAIL')
            return await original(statement,parameters)
        conn.execute=locked
        with self.assertRaisesRegex(WriteError,'^operation_busy$'):
            await outcome_lock(conn,Budget(),OutcomeKey('reference',U,V,'reference.record.create',W),self.context())
if __name__=='__main__':unittest.main()
