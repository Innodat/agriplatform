"""Dedicated Access database adapters and bounded transaction-local context."""
import asyncio
import psycopg
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from access_errors import AccessFailure,remaining

async def transaction(db,account,deadline,sql,parameters=None,readonly=False,error_id='authorization_unavailable'):
    if db is None:raise AccessFailure(503,error_id)
    try:
        async with asyncio.timeout(remaining(deadline)):
            async with (db.begin(deadline) if isinstance(db,AsyncDatabase) else db.begin()) as conn:
                if readonly:await conn.execute(text('SET TRANSACTION READ ONLY'))
                # All values are positive; zero would silently disable PostgreSQL bounds.
                milliseconds=max(1,int(remaining(deadline)*1000))
                await conn.execute(text("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',:account,true),set_config('app.actor_id','',true),set_config('app.org_id','',true),set_config('statement_timeout',:statement,true),set_config('lock_timeout',:lock,true),set_config('idle_in_transaction_session_timeout',:idle,true)"),
                    {'account':str(account),'statement':str(min(2000,milliseconds)),
                     'lock':str(min(1000,milliseconds)),'idle':str(milliseconds)})
                remaining(deadline)
                row=(await conn.execute(text(sql),parameters or {})).mappings().one_or_none()
                remaining(deadline)
            remaining(deadline)
            return row
    except AccessFailure:raise
    except (SQLAlchemyError,psycopg.Error,TimeoutError,OSError) as error:
        state=getattr(getattr(error,'orig',error),'sqlstate',None)
        if state=='IS003':raise AccessFailure(403,'access_denied') from None
        if state=='IS006':raise AccessFailure(403,'identity.verification_required') from None
        raise AccessFailure(503,error_id) from None

class AsyncDatabase:
    """Dedicated async psycopg connections; no blocking adapter or write thread.

    Connections close after each transaction so verified context never crosses requests.
    No new pool dependency is required by this first consumer.
    """
    def __init__(self,url):self.url=url.replace('postgresql+psycopg://','postgresql://',1)
    def begin(self,deadline):
        from contextlib import asynccontextmanager
        import psycopg
        from psycopg.rows import dict_row
        @asynccontextmanager
        async def begin():
            connection=await psycopg.AsyncConnection.connect(self.url,connect_timeout=1,row_factory=dict_row)
            # libpq's public finish closes the dedicated socket synchronously.
            # This runs before cancellation cleanup can wait for psycopg's two
            # five-second cancel phases. Closing never proves server rollback.
            timer=asyncio.get_running_loop().call_at(deadline,connection.pgconn.finish)
            try:
                async with connection.transaction():
                    yield AsyncConnection(connection)
            finally:
                timer.cancel()
                await connection.close()
        return begin()

class AsyncConnection:
    def __init__(self,connection):self.connection=connection
    async def execute(self,statement,parameters=None):
        # Every statement is owner-authored. psycopg binds parameters itself.
        import re
        sql=re.sub(r'(?<!:):([a-z_]+)',r'%(\1)s',str(statement))
        cursor=await self.connection.execute(sql,parameters)
        rows=await cursor.fetchall() if cursor.description else []
        return AsyncRows(rows)
class AsyncRows:
    def __init__(self,rows):self.rows=rows
    def mappings(self):return self
    def all(self):return self.rows
    def one_or_none(self):
        if len(self.rows)>1:raise ValueError('owner_row_count')
        return self.rows[0] if self.rows else None
