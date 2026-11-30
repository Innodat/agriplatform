"""Actual restricted-role composed-read snapshot across a concurrent HTTP save."""
import asyncio,json,sys,time,uuid
from contextlib import asynccontextmanager
from pathlib import Path
import httpx
f=json.loads(Path(sys.argv[1]).read_text());sys.path.insert(0,f['api'])
from main import create_app
from drafts import DraftRepository
from private_json import write_new_private_json

async def run():
    checks=[];samples=[];env=f['environment'];headers={'Authorization':'Bearer '+f['subject']['access_token']};path=f"/v1/organizations/{f['org']}/drafts/{f['draft']}"
    async with httpx.AsyncClient(timeout=1.4,trust_env=False,headers=headers) as writer:
        async def read():
            response=await writer.get(f['writer']+path);assert response.status_code==200,'fresh_read_failed';return response.json()
        for repeatable in (False,True):
            before=await read();original=before['input'];events={};trace=[]
            async def after_row(row):
                assert row and str(row['revision'])==before['revision'],'unexpected_first_revision'
                events['first_revision']=str(row['revision']);trace.append('first_row_fetched')
                changed={**original,'note':'Synthetic concurrent snapshot '+str(uuid.uuid4())}
                response=await writer.put(f['writer']+path+'/input',json={'operation_id':str(uuid.uuid4()),'expected_revision':before['revision'],'input':changed})
                assert response.status_code==200,'concurrent_save_failed'
                events['committed_revision']=response.json()['result']['revision'];trace.append('other_owner_save_committed')
            class Cursor:
                def __init__(self,cursor):self.cursor=cursor
                async def fetchone(self):
                    row=await self.cursor.fetchone();await after_row(row);return row
            class Connection:
                def __init__(self,connection):self.connection=connection
                async def execute(self,query,*args,**kwargs):
                    if query.startswith('SELECT s.generation'):trace.append('summary_read_dispatched')
                    cursor=await self.connection.execute(query,*args,**kwargs)
                    return Cursor(cursor) if query.startswith('SELECT id,revision,state,input,updated_at,discarded_at FROM leave.draft') else cursor
            class PausedRepository(DraftRepository):
                @asynccontextmanager
                async def connection(self,prepared,budget,write=False,*,local=None,snapshot=False):
                    async with super().connection(prepared,budget,write,local=local,snapshot=snapshot and repeatable) as connection:
                        events['isolation']=(await (await connection.execute('SHOW transaction_isolation')).fetchone())['transaction_isolation']
                        events['role']=(await (await connection.execute('SELECT current_user AS role')).fetchone())['role']
                        started=time.monotonic()
                        try:yield Connection(connection)
                        finally:events['local_elapsed_ms']=(time.monotonic()-started)*1000
            app=create_app(environment=env,drafts=PausedRepository(env['LEAVE_DATABASE_URL']))
            try:
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://leave',headers=headers) as reader:
                    response=await reader.get(path+'/editor')
                assert trace==['first_row_fetched','other_owner_save_committed','summary_read_dispatched'],'interleaving_not_established'
                assert events['role']=='leave_runtime' and events['local_elapsed_ms']<2000,'restricted_bounded_read_not_proven'
                fresh=await read();assert fresh['revision']==events['committed_revision'] and int(fresh['revision'])>int(before['revision']),'fresh_read_did_not_see_commit'
                if repeatable:
                    assert response.status_code==200,'repeatable_read_open_failed'
                    opened=response.json();assert opened['draft']['revision']==before['revision'] and opened['draft']['input']==original,'draft_snapshot_changed'
                    assert opened['context']['active_draft']=={'draft_id':f['draft'],'revision':before['revision']},'summary_snapshot_torn'
                    assert events['isolation']=='repeatable read','production_isolation_missing'
                    name='actual-restricted-repeatable-read-draft-summary-coherent-across-other-owner-HTTP-save'
                else:
                    assert response.status_code==503 and response.json()['error_id']=='dependency_unavailable','read-committed-negative-control-not-rejected'
                    assert events['isolation']=='read committed','negative_control_isolation_wrong'
                    name='actual-read-committed-negative-control-concurrent-save-rejects-torn-opening'
                checks.append(name);samples.append(dict(check=name,**events,order=trace,response_status=response.status_code))
            finally:
                current=await read()
                restored=await writer.put(f['writer']+path+'/input',json={'operation_id':str(uuid.uuid4()),'expected_revision':current['revision'],'input':original})
                assert restored.status_code==200,'snapshot_fixture_restore_failed'
                assert (await read())['input']==original,'snapshot_fixture_input_not_restored'
    write_new_private_json(Path(f['result']),dict(status='passed',checks=checks,samples=samples,response_payloads_logged=False,scope='actual repository/route with a test-only cursor scheduling boundary; real other-owner HTTP writer; no schema changes'))
    print(json.dumps(dict(status='passed',checks=len(checks),owner=f['owner'],result=f['result'])))
asyncio.run(run())
