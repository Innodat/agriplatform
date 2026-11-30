"""D2-A: actual HTTP owners/PG with injected source/date/cancellation boundaries."""
import asyncio,json,sys,uuid,time,subprocess,socket,os
from pathlib import Path
from datetime import datetime,timezone,timedelta
import httpx,psycopg
from psycopg import sql
from sqlalchemy.engine import make_url
f=json.loads(Path(sys.argv[1]).read_text());sys.path.insert(0,f['api'])
from main import create_app
from work_timezone import ConfigurationRepository
from people_client import PeopleClient
from drafts import DraftRepository
from private_json import write_new_private_json
raw=lambda u:u.replace('postgresql+psycopg:','postgresql:',1)

async def run():
    checks=[];elapsed=None;env=f['environment'];org=f['org'];employee=f['employment'];subject=f['subject'];draft=f['draft'];headers={'Authorization':'Bearer '+subject['access_token']};path=f'/v1/organizations/{org}/drafts/{draft}'
    def stored():
        with psycopg.connect(raw(f['admin'])) as c:return c.execute('SELECT revision,input,updated_at FROM leave.draft WHERE id=%s',(draft,)).fetchone()
    def command():
        rev,value,_=stored();return {'operation_id':str(uuid.uuid4()),'expected_revision':str(rev),'input':{**value,'note':'Synthetic race '+str(uuid.uuid4())}}
    def outcome(operation):
        with psycopg.connect(raw(f['admin'])) as c:return c.execute('SELECT observation FROM leave.operation_receipt WHERE operation_id=%s',(operation,)).fetchone()
    async def send(app,body):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://leave') as client:return await client.put(path+'/input',headers=headers,json=body)
    if not f.get('interruptions_only'):
        class ChangedConfiguration(ConfigurationRepository):
            calls=0
            async def timezone(self,*args):
                observed=await super().timezone(*args);self.calls+=1
                if self.calls==1:
                    with psycopg.connect(raw(f['admin'])) as c:
                        c.execute("SELECT set_config('app.actor_id',%s,true)",(subject['actor_id'],));c.execute('UPDATE leave.work_profile SET display_name=display_name WHERE org_id=%s',(org,))
                return observed
        configuration=ChangedConfiguration(env['LEAVE_DATABASE_URL']);body=command();r=await send(create_app(environment=env,configuration=configuration),body)
        assert r.status_code==200,(r.status_code,r.text)
        assert configuration.calls==2
        with psycopg.connect(raw(f['admin'])) as c:revision=c.execute('SELECT revision FROM leave.work_profile WHERE org_id=%s',(org,)).fetchone()[0]
        assert outcome(body['operation_id'])[0]['timezone']['profile']['revision']==revision
        checks.append('actual-source-edit-rolls-back-reprepares-outside-locks-and-commits-current-evidence')
        # Save-specific statement snapshots remain fresh even under a database default
        # of REPEATABLE READ. A real writer commits after the protected scope/receipt/
        # target queries and before the timezone guard obtains its shared lock.
        database=make_url(f['admin']).database
        with psycopg.connect(raw(f['admin']),autocommit=True) as admin:
            admin.execute(sql.SQL("ALTER DATABASE {} SET default_transaction_isolation TO 'repeatable read'").format(sql.Identifier(database)))
        class ChangedAfterSnapshot(ConfigurationRepository):
            calls=0;isolation=None
            async def guard(self,c,*args):
                self.calls+=1
                self.isolation=(await (await c.execute('SHOW transaction_isolation')).fetchone())['transaction_isolation']
                if self.calls==1:
                    with psycopg.connect(raw(f['admin'])) as writer:
                        writer.execute("SELECT set_config('app.actor_id',%s,true)",(subject['actor_id'],));writer.execute('UPDATE leave.work_profile SET display_name=display_name WHERE org_id=%s',(org,))
                return await super().guard(c,*args)
        try:
            configuration=ChangedAfterSnapshot(env['LEAVE_DATABASE_URL']);body=command();r=await send(create_app(environment=env,configuration=configuration),body)
            assert r.status_code==200 and configuration.calls==2 and configuration.isolation=='read committed',(r.status_code,configuration.calls,configuration.isolation)
            with psycopg.connect(raw(f['admin'])) as c:revision=c.execute('SELECT revision FROM leave.work_profile WHERE org_id=%s',(org,)).fetchone()[0]
            assert outcome(body['operation_id'])[0]['timezone']['profile']['revision']==revision
        finally:
            with psycopg.connect(raw(f['admin']),autocommit=True) as admin:admin.execute(sql.SQL('ALTER DATABASE {} RESET default_transaction_isolation').format(sql.Identifier(database)))
        checks.append('actual-nondefault-isolation-source-commit-after-save-snapshot-fresh-guard-reprepare')
        initial=datetime.now(timezone.utc);calls=0
        def midnight():
            nonlocal calls
            calls+=1;return initial if calls==1 else initial+timedelta(days=1)
        body=command();r=await send(create_app(environment=env,clock=midnight),body)
        assert r.status_code==200,(r.status_code,r.text)
        from zoneinfo import ZoneInfo
        assert calls>=4 and outcome(body['operation_id'])[0]['as_of_date']==(initial+timedelta(days=1)).astimezone(ZoneInfo('Africa/Johannesburg')).date().isoformat()
        checks.append('injected-date-boundary-real-HTTP-fresh-preparation-and-exact-once-current-evidence')
        # A declared next source boundary is crossed by the remaining COMMIT horizon;
        # the ordinary guard must refuse and retain the original budget through recheck.
        profile=None;future=initial+timedelta(seconds=1)
        with psycopg.connect(raw(f['admin'])) as c:
            profile=c.execute('SELECT id FROM leave.work_profile WHERE org_id=%s',(org,)).fetchone()[0]
            c.execute("SELECT set_config('app.actor_id',%s,true)",(subject['actor_id'],))
            c.execute('INSERT INTO leave.employment_settings(id,org_id,employment_id,profile_id,effective_from) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),org,employee,profile,future))
        class SourceBoundary(ConfigurationRepository):
            checks=0
            async def guard(self,*args):
                self.checks+=1
                return await super().guard(*args)
        ticks=0
        def boundary_clock():
            nonlocal ticks
            ticks+=1;return initial if ticks<=5 else initial+timedelta(seconds=2)
        configuration=SourceBoundary(env['LEAVE_DATABASE_URL']);body=command();r=await send(create_app(environment=env,clock=boundary_clock,configuration=configuration),body)
        assert r.status_code==200,(r.status_code,r.text)
        assert configuration.checks>=2 and datetime.fromisoformat(outcome(body['operation_id'])[0]['timezone']['assignment']['effective_from'])==future
        checks.append('actual-next-source-boundary-inside-commit-horizon-reprepares-with-current-version')
        # New calls repeatedly changing date may not restamp or extend the original10s.
        ticks=0
        def never_stable():
            nonlocal ticks
            ticks+=1;return initial+timedelta(days=ticks)
        before=stored();body=command();started=time.monotonic();r=await send(create_app(environment=env,clock=never_stable),body);elapsed=time.monotonic()-started
        assert r.status_code==503 and 9<=elapsed<12 and stored()==before and outcome(body['operation_id']) is None,(r.status_code,elapsed)
        checks.append('repeated-real-reprepare-exhausts-original-ten-second-deadline-without-partial-save')
        # Required unavailable inputs must never reuse observations from a prior save.
        for key in ('LEAVE_PEOPLE_ORIGIN','LEAVE_ACCESS_ORIGIN'):
            bad={**env,key:'http://127.0.0.1:1'};before=stored();body=command();r=await send(create_app(environment=bad),body)
            assert r.status_code==503 and stored()==before and outcome(body['operation_id']) is None
        checks.append('real-HTTP-Access-and-People-unavailability-denied-no-stale-observation-fallback')
        # A supported owner command advances shared employment after its successful
        # effective read. Only the original bounded preservation may use that version.
        class ChangedPeople(PeopleClient):
            changed=False;old_revision=None
            async def read(self,*args,**kwargs):
                value=await super().read(*args,**kwargs)
                if value['status']=='effective' and not self.changed:
                    self.changed=True;self.old_revision=value['revision']
                    body={'schema_version':1,'operation_id':str(uuid.uuid4()),'command':'employment.period_add','scope':{'kind':'organization','org_id':org},'payload':{'employment_id':employee,'period_id':str(uuid.uuid4()),'start_date':'2018-01-01','end_date':'2019-01-01','expected_revision':value['revision']},'reason_code':'synthetic_fixture','evidence_ref':'fixture:d2-a-remote-race'}
                    private=Path(f['result']).with_name('source-change-private.json');write_new_private_json(private,{'commands':[body],'url':f['people_operator_url'],'access':env['LEAVE_ACCESS_ORIGIN'],'key':f['setup_key']})
                    result=subprocess.run([sys.executable,f['provision_script'],str(private)],capture_output=True,timeout=5)
                    assert result.returncode==0,'remote_source_command_failed'
                return value
        people=ChangedPeople(env['LEAVE_PEOPLE_ORIGIN'],env['LEAVE_PEOPLE_SERVICE_KEY']);body=command();r=await send(create_app(environment=env,people=people),body)
        assert r.status_code==200 and outcome(body['operation_id'])[0]['revision']==people.old_revision
        body=command();r=await send(create_app(environment=env),body)
        assert r.status_code==200 and int(outcome(body['operation_id'])[0]['revision'])==int(people.old_revision)+1
        checks.append('actual-People-owner-command-after-observation-bounded-save-old-version-next-execution-fresh')
    # Cancellation after the input update while receipt waits must roll back both.
    def delay(enable):
        with psycopg.connect(raw(f['admin'])) as c:
            if enable:
                c.execute("CREATE FUNCTION leave.fixture_interrupt_receipt() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN IF NEW.command='save' THEN PERFORM pg_sleep(5);END IF;RETURN NEW;END$$")
                c.execute('CREATE TRIGGER fixture_interrupt_receipt BEFORE INSERT ON leave.operation_receipt FOR EACH ROW EXECUTE FUNCTION leave.fixture_interrupt_receipt()')
            else:c.execute('DROP TRIGGER fixture_interrupt_receipt ON leave.operation_receipt');c.execute('DROP FUNCTION leave.fixture_interrupt_receipt()')
    async def clean_task(task):
        if task is None:return
        if not task.done():task.cancel()
        try:await task
        except (asyncio.CancelledError,Exception):pass
    def safe_task_state(task):
        if not task.done():return {'status':'pending'}
        if task.cancelled():return {'status':'cancelled'}
        error=task.exception()
        if error is not None:return {'status':'failed','failure_type':type(error).__name__}
        response=task.result();state={'status':'responded','http_status':response.status_code}
        if response.status_code!=200:
            try:name=response.json().get('error_id')
            except Exception:name=None
            if isinstance(name,str) and len(name)<=96 and all(c in 'abcdefghijklmnopqrstuvwxyz0123456789._' for c in name):state['error_id']=name
        return state
    async def wait_receipt(task,label,stage,started,deadline):
        observed={'phase':'preparing','polls':0,'deadline_scope':'legacy_preparation_inclusive_two_seconds' if f.get('legacy_poll_probe') else 'original_request','receipt_wait_observed':False}
        connection=None
        try:
            connection=await psycopg.AsyncConnection.connect(raw(f['admin']),autocommit=True,connect_timeout=1)
            while time.monotonic()<deadline:
                observed['polls']+=1
                observed['phase']=stage.get('phase','preparing')
                if task.done():raise AssertionError('request_finished_before_receipt_fault')
                count=(await (await connection.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND usename='leave_runtime' AND wait_event='PgSleep' AND query LIKE 'INSERT INTO leave.operation_receipt%' ")).fetchone())[0]
                if count:
                    observed['phase']='receipt_waiting';observed['receipt_wait_observed']=True;return
                await asyncio.sleep(.01)
            raise AssertionError('receipt_never_waited')
        finally:
            observed.update(task=safe_task_state(task),elapsed_seconds=time.monotonic()-started,prepared_request_deadline_remaining=stage['request_deadline']-time.monotonic() if 'request_deadline' in stage else None)
            write_new_private_json(Path(f['result']).with_name(label+'-wait.json'),observed)
            if connection is not None:await connection.close()
    # The first observation begins with request creation, retains that request's
    # original10s budget, and polls asynchronously so it cannot starve preparation.
    stage={'phase':'preparing'}
    class ObservedDrafts(DraftRepository):
        async def save(self,prepared,budget,*args):
            stage.update(phase='save_entered',request_deadline=budget.deadline)
            return await super().save(prepared,budget,*args)
    class DelayedPeople(PeopleClient):
        delayed=False
        async def read(self,*args,**kwargs):
            if not self.delayed:
                self.delayed=True;await asyncio.sleep(f.get('interruption_preparation_delay',0))
            return await super().read(*args,**kwargs)
    before=stored();body=command();delay(True);task=None;cancelled=False
    started=time.monotonic()
    try:
        app=create_app(environment=env,drafts=ObservedDrafts(env['LEAVE_DATABASE_URL']),people=DelayedPeople(env['LEAVE_PEOPLE_ORIGIN'],env['LEAVE_PEOPLE_SERVICE_KEY']))
        task=asyncio.create_task(send(app,body))
        observer_seconds=2 if f.get('legacy_poll_probe') else 10.25
        await wait_receipt(task,'cancellation',stage,started,started+observer_seconds)
        task.cancel()
        try:await task
        except asyncio.CancelledError:cancelled=True
        else:raise AssertionError('cancellation_ignored')
    finally:
        await clean_task(task)
        delay(False)
        write_new_private_json(Path(f['result']).with_name('cancellation-cleanup.json'),{'request_awaited':task is not None and task.done(),'task':safe_task_state(task) if task is not None else {'status':'not_started'},'rollback_verified':stored()==before,'receipt_absent':outcome(body['operation_id']) is None,'original_budget_seconds':10})
    assert cancelled and stored()==before and outcome(body['operation_id']) is None
    assert (await send(create_app(environment=env),body)).status_code==200
    checks.append('actual-post-update-task-cancellation-rolls-back-and-identical-retry-remains-safe')
    # Explicitly kill an isolated new API process after UPDATE and before receipt
    # commit. Preserve forced-termination evidence separately from ordinary cleanup.
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    log_path=Path(f['result']).with_name('interrupted-api.log');log=log_path.open('xb')
    interruption={'signal':'SIGKILL','forced':False,'rollback_verified':False,'original_retry_committed':False,'purpose':'explicit post-update pre-receipt fault injection'}
    process=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(port),'--no-access-log','--log-level','warning'],cwd=f['api'],env={'PATH':'/usr/bin:/bin',**env},stdout=log,stderr=log)
    origin='http://127.0.0.1:'+str(port)
    try:
        async with httpx.AsyncClient(trust_env=False,timeout=1) as client:
            for _ in range(100):
                try:
                    if (await client.get(origin+'/health')).status_code==200:break
                except httpx.TransportError:pass
                await asyncio.sleep(.05)
            else:raise AssertionError('interrupt_service_not_ready')
        before=stored();body=command();delay(True)
        try:
            async with httpx.AsyncClient(trust_env=False,timeout=13) as client:
                task=None;started=time.monotonic()
                try:
                    task=asyncio.create_task(client.put(origin+path+'/input',headers=headers,json=body))
                    await wait_receipt(task,'process-interruption',{},started,started+10.25)
                    process.kill();interruption['forced']=True;process.wait(timeout=3)
                    try:await task
                    except httpx.TransportError:pass
                    else:raise AssertionError('killed_request_returned')
                finally:await clean_task(task)
        finally:delay(False)
        assert process.returncode==-9 and stored()==before and outcome(body['operation_id']) is None
        interruption['rollback_verified']=True
        assert (await send(create_app(environment=env),body)).status_code==200
        interruption['original_retry_committed']=outcome(body['operation_id']) is not None
    finally:
        if process.poll() is None:process.kill();process.wait(timeout=3)
        log.close()
        write_new_private_json(Path(f['result']).with_name('intentional-interruption.json'),{**interruption,'returncode':process.returncode})
    checks.append('actual-SIGKILL-after-update-before-receipt-rollback-and-original-operation-retry')
    write_new_private_json(Path(f['result']),{'status':'passed','checks':checks,'scope':'real HTTP owners and restricted PG; explicit clock/source/cancellation/process fault injections','original_deadline_elapsed_seconds':elapsed})
asyncio.run(run())
