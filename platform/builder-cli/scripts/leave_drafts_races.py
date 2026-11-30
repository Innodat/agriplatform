"""Focused D1 reprepare proof with actual Access/People HTTP and restricted Leave PG."""
import asyncio,json,sys,uuid
from pathlib import Path
from datetime import datetime,timezone,timedelta
import httpx,psycopg
f=json.loads(Path(sys.argv[1]).read_text())
sys.path.insert(0,f['api'])
from main import create_app
from work_timezone import ConfigurationRepository
from private_json import write_new_private_json

def raw(url):return url.replace('postgresql+psycopg:','postgresql:',1)
async def run():
    checks=[];env=f['environment'];org=f['org'];employee=f['employment'];subject=f['subject'];url=f'/v1/organizations/{org}/me/draft/start'
    class ChangedConfiguration(ConfigurationRepository):
        calls=0
        async def timezone(self,*args):
            observed=await super().timezone(*args);self.calls+=1
            if self.calls==1:
                # Actual isolated owner setup writer commits between shared read
                # and the protected D1 transaction, never under a business lock.
                with psycopg.connect(raw(f['admin'])) as c:
                    c.execute("SELECT set_config('app.actor_id',%s,true)",(subject['actor_id'],))
                    c.execute('UPDATE leave.work_profile SET display_name=display_name WHERE org_id=%s',(org,))
            return observed
    configuration=ChangedConfiguration(env['LEAVE_DATABASE_URL'])
    app=create_app(environment=env,configuration=configuration)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://leave') as client:
        operation=str(uuid.uuid4());r=await client.post(url,headers={'Authorization':'Bearer '+subject['access_token']},json={'operation_id':operation,'expected_scope_generation':'1'})
        assert r.status_code==200,(r.status_code,r.text)
        assert configuration.calls==2,'changed source did not cause one fresh outside-lock preparation'
        with psycopg.connect(raw(f['admin'])) as c:
            observation=c.execute('SELECT observation FROM leave.operation_receipt WHERE operation_id=%s',(operation,)).fetchone()[0]
            revision=c.execute('SELECT revision FROM leave.work_profile WHERE org_id=%s',(org,)).fetchone()[0]
            assert observation['timezone']['profile']['revision']==revision
            assert c.execute('SELECT count(*) FROM leave.operation_receipt WHERE operation_id=%s',(operation,)).fetchone()==(1,)
        checks.append('actual-source-change-rolls-back-reprepares-through-real-HTTP-once-and-commits-current-evidence')
    initial=datetime.now(timezone.utc);calls=0
    def midnight():
        nonlocal calls
        calls+=1;return initial if calls==1 else initial+timedelta(days=1)
    app=create_app(environment=env,clock=midnight)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://leave') as client:
        operation=str(uuid.uuid4());r=await client.post(url,headers={'Authorization':'Bearer '+subject['access_token']},json={'operation_id':operation,'expected_scope_generation':'1'})
        assert r.status_code==200,(r.status_code,r.text)
        assert calls>=4,'date change did not cause fresh preparation'
        from zoneinfo import ZoneInfo
        with psycopg.connect(raw(f['admin'])) as c:
            observation=c.execute('SELECT observation FROM leave.operation_receipt WHERE operation_id=%s',(operation,)).fetchone()[0]
            assert observation['as_of_date']==(initial+timedelta(days=1)).astimezone(ZoneInfo('Africa/Johannesburg')).date().isoformat()
            assert c.execute('SELECT count(*) FROM leave.operation_receipt WHERE operation_id=%s',(operation,)).fetchone()==(1,)
        checks.append('injected-local-midnight-real-HTTP-reprepare-and-atomic-current-date-evidence')
    write_new_private_json(Path(f['result']),{'status':'passed','checks':checks,'scope':'real owners/PG with explicitly injected configuration race and server-clock boundary'})
asyncio.run(run())
