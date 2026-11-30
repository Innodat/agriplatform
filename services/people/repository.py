"""Runtime role, local scope context and one statement/snapshot per own read."""
import asyncio,time
from contextlib import asynccontextmanager
import psycopg
from psycopg.rows import dict_row
from runtime_database import validated_url

class Repository:
    def __init__(self,url):
        parsed = validated_url(url)
        self.url=parsed.set(drivername='postgresql').render_as_string(hide_password=False)
    async def read(self,org,person,deadline):
        expires=min(deadline,time.monotonic()+2)
        if expires<=time.monotonic():raise TimeoutError()
        async with asyncio.timeout_at(expires):
            c=await psycopg.AsyncConnection.connect(self.url,connect_timeout=2,row_factory=dict_row)
            # This dedicated connection cannot be reused. Close libpq locally at
            # expiry so cancellation cannot leave rollback waiting on the server.
            expiry=asyncio.get_running_loop().call_at(expires,c.pgconn.finish)
            try:
                async with c:
                    async with c.transaction():
                        await c.execute('SET TRANSACTION READ ONLY')
                        await c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.person_id',%s,true),set_config('statement_timeout','1800',true),set_config('lock_timeout','500',true)",(str(org),str(person)))
                        cursor=await c.execute("SELECT e.id,e.revision,coalesce((SELECT jsonb_agg(jsonb_build_object('id',p.id,'start_date',p.start_date,'end_date',p.end_date) ORDER BY p.start_date) FROM people.employment_period p WHERE p.org_id=e.org_id AND p.employment_id=e.id),'[]'::jsonb) AS periods FROM people.employment e WHERE e.org_id=%s AND e.person_id=%s",(org,person))
                        return await cursor.fetchone()
            finally:expiry.cancel()
