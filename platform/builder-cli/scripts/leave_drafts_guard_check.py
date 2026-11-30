"""Focused actual-runtime D1 timezone guard regression; no provider qualification.

Clone an explicit retained synthetic Choices fixture, apply current D1 and exercise
configuration read/commit through the actual runtime repository. Authority inputs are
controlled fixture observations, not a substitute for the separate genuine HTTP proof.
"""
import argparse,asyncio,hashlib,importlib.util,json,os,sys,time,uuid
from pathlib import Path
from datetime import datetime,timezone,timedelta
import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb
from sqlalchemy import create_engine,text
from sqlalchemy.engine import make_url
from alembic.migration import MigrationContext
from alembic.operations import Operations
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'services/access/tests'),str(ROOT/'platform/builder-cli/examples/owner-fixtures'),str(ROOT/'apps/leave/api')]
from identity_native_guard import guard
from private_json import read_private_json,write_new_private_json
from drafts import DraftRepository,Start,DraftFailure
from draft_context import Prepared,Ready,Editable
from access_client import OwnContext,OwnDecision
from work_timezone import ConfigurationRepository
from transaction_context import Budget

def raw(value):return value.replace('postgresql+psycopg:','postgresql:',1)
def main(args):
    os.umask(0o077);guard();out=Path(args.output).resolve();assert out.is_relative_to(ROOT/'.local/e1-d1') and not out.exists();out.mkdir(mode=0o700)
    baseline=read_private_json(Path(args.baseline));admin=make_url(baseline['urls']['admin']);name='idb_88a737ddad7b_d1guard_'+uuid.uuid4().hex[:8]
    result={'status':'incomplete','originating_failure':'platform/deployment/.local/e1-d1/proof-M18PBG/proof.json','baseline':baseline['database'],'clone_dropped':False,'observations':{},'sources':{}}
    for path in ('apps/leave/api/drafts.py','apps/leave/api/work_timezone.py','apps/leave/api/migrations/versions/0005_drafts.py',str(Path(__file__).relative_to(ROOT))):result['sources'][path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    created=False
    try:
        with psycopg.connect(raw(admin.render_as_string(hide_password=False)),autocommit=True) as c:c.execute(sql.SQL('CREATE DATABASE {} TEMPLATE {}').format(sql.Identifier(name),sql.Identifier(baseline['database'])));created=True
        target=admin.set(database=name).render_as_string(hide_password=False);runtime=make_url(baseline['leave_urls']['leave_runtime']).set(database=name).render_as_string(hide_password=False);migration=make_url(baseline['leave_urls']['leave_migrator']).set(database=name)
        if args.preexisting_d1:
            with psycopg.connect(raw(target)) as c:
                assert c.execute('SELECT version_num FROM leave.alembic_version').fetchone()==('0005_drafts',)
                # Explicitly isolate counters in this new disposable clone only.
                c.execute('TRUNCATE leave.operation_receipt,leave.draft,leave.draft_scope')
            result['isolated_disposable_D1_tables']=True
        else:
            source=ROOT/'apps/leave/api/migrations/versions/0005_drafts.py';spec=importlib.util.spec_from_file_location('d1_focused_migration',source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);engine=create_engine(migration,hide_parameters=True)
            try:
                with engine.begin() as c:
                    c.execute(text('SET LOCAL ROLE leave_owner'))
                    with Operations.context(MigrationContext.configure(c)):m.upgrade()
            finally:engine.dispose()
        with psycopg.connect(raw(target)) as c:
            org,employment,person,revision=c.execute('SELECT e.org_id,e.id,e.person_id,e.revision FROM people.employment e JOIN leave.organization_settings s ON s.org_id=e.org_id WHERE s.default_profile_id IS NOT NULL ORDER BY e.org_id,e.id LIMIT 1').fetchone()
            org,employment,person=map(str,(org,employment,person))
        # Controlled fixture observations isolate the local owner/RLS contract.
        account,actor,decision=[str(uuid.uuid4()) for _ in range(3)];now=datetime.now(timezone.utc)
        own=OwnContext(OwnDecision(account_id=account,actor_id=actor,person_id=person,permission='leave.request.own.read',authorization_scope={'kind':'organization','org_id':org},resource_scope={'kind':'own','person_id':person},membership_id='1',decision_id=decision,checked_at=now.isoformat()),True)
        with psycopg.connect(raw(target)) as c:
            c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,))
            c.execute("INSERT INTO leave.employment_settings(id,org_id,employment_id,effective_from) VALUES(%s,%s,%s,'2020-01-01T00:00:00Z')",(uuid.uuid4(),org,employment))
        async def check():
            budget=Budget();configuration=ConfigurationRepository(runtime)
            observed=await configuration.timezone(own,employment,budget,now);assert observed.zone is not None
            public=Ready(status='ready',org_id=org,employment_id=employment,editability=Editable(status='editable'),setup_notices=[])
            from zoneinfo import ZoneInfo
            prepared=Prepared(public,own,{'status':'effective','org_id':org,'person_id':person,'employment_id':employment,'revision':str(revision),'observed_at':now.isoformat(),'as_of_date':now.astimezone(ZoneInfo(observed.zone)).date().isoformat(),'employment_state':'current','period':{'period_id':str(uuid.uuid4()),'start_date':'2020-01-01','end_date':None}},observed,time.monotonic())
            repository=DraftRepository(runtime)
            # This is exactly the mode and scoped selectors used by D1's local
            # transaction, as opposed to the preceding own_read configuration read.
            async with repository.connection(prepared,budget,True) as c:
                counts={}
                for table in ('organization_settings','employment_settings','work_profile','work_profile_version'):
                    counts[table]=(await (await c.execute('SELECT count(*) total FROM leave.'+table)).fetchone())['total']
                result['observations']['write_mode_visible_configuration']=counts
                result['observations']['prepared_timezone_present']=observed.zone is not None
                assert counts=={'organization_settings':1,'employment_settings':1,'work_profile':1,'work_profile_version':1}
                try:await configuration.guard(c,prepared,budget,lambda:now,time.monotonic()+2)
                except Exception as e:
                    result['observations']['guard_failure']=getattr(e,'error_id',type(e).__name__);raise
            # Two independent actual runtime callers must create one identity after
            # the source guard succeeds, retaining two compact atomic outcomes.
            async def start():
                local_budget=Budget();local=Prepared(public,own,prepared.observation,observed,time.monotonic())
                return await repository.start(local,local_budget,Start(operation_id=str(uuid.uuid4()),expected_scope_generation='0'),configuration,lambda:now)
            receipts=await asyncio.gather(start(),start())
            assert len({r.result.draft_id for r in receipts})==1
            assert {r.result.disposition for r in receipts}=={'created','resumed'}
            result['observations']['concurrent_dispositions']=sorted(r.result.disposition for r in receipts)
            result['observations']['same_draft']=True
            read_budget=Budget();read_prepared=Prepared(public,own,prepared.observation,observed,time.monotonic())
            async with repository.connection(read_prepared,read_budget) as c:
                row=await (await c.execute('SELECT (SELECT count(*) FROM leave.draft_scope) scopes,(SELECT count(*) FROM leave.draft) drafts,(SELECT count(*) FROM leave.operation_receipt) receipts')).fetchone()
                assert row=={'scopes':1,'drafts':1,'receipts':2};result['observations']['committed_counts']=row
            isolation=[]
            for label,scope_org,scope_employment in [('missing-org',None,employment),('wrong-org',str(uuid.uuid4()),employment),('wrong-employment',org,str(uuid.uuid4())),('missing-employment',org,None)]:
                with psycopg.connect(raw(runtime)) as c:
                    c.execute("SELECT set_config('app.mode','own_write',true),set_config('app.org_id',%s,true),set_config('app.employment_id',%s,true)",(scope_org or '',scope_employment or ''))
                    selected={table:c.execute('SELECT count(*) FROM leave.'+table).fetchone()[0] for table in ('organization_settings','employment_settings','work_profile','work_profile_version')}
                    if scope_org!=org:assert all(v==0 for v in selected.values())
                    else:assert selected=={'organization_settings':1,'employment_settings':0,'work_profile':1,'work_profile_version':1}
                    isolation.append(label)
            with psycopg.connect(raw(runtime)) as c:
                c.execute("SELECT set_config('app.mode','own_write',true),set_config('app.org_id',%s,true),set_config('app.employment_id',%s,true)",(org,employment))
                try:c.execute('UPDATE leave.organization_settings SET default_profile_id=default_profile_id')
                except psycopg.Error as error:assert error.sqlstate=='42501'
                else:raise AssertionError('configuration-write-granted')
            result['observations']['isolation_denials']=isolation
            result['observations']['configuration_write_denied']=True

            if args.isolation_case:
                with psycopg.connect(raw(target),autocommit=True) as c:c.execute(sql.SQL("ALTER DATABASE {} SET default_transaction_isolation='repeatable read'").format(sql.Identifier(name)))
                class ChangedBeforeGuard(ConfigurationRepository):
                    async def guard(self,c,prepared,budget,clock,deadline):
                        result['observations']['nondefault_runtime_isolation']=(await (await c.execute('SHOW transaction_isolation')).fetchone())['transaction_isolation']
                        with psycopg.connect(raw(target)) as writer:
                            writer.execute("SELECT set_config('app.actor_id',%s,true)",(actor,));writer.execute('UPDATE leave.work_profile SET display_name=display_name WHERE org_id=%s',(org,))
                        return await super().guard(c,prepared,budget,clock,deadline)
                try:
                    b=Budget();config=ChangedBeforeGuard(runtime);prior=await config.timezone(own,employment,b,now)
                    shared={**prepared.observation};local=Prepared(public,own,shared,prior,time.monotonic());operation=str(uuid.uuid4());accepted=False;failure=None
                    try:await repository.start(local,b,Start(operation_id=operation,expected_scope_generation='0'),config,lambda:now);accepted=True
                    except DraftFailure as e:failure=e.error_id
                    with psycopg.connect(raw(target)) as c:
                        stored=c.execute('SELECT observation FROM leave.operation_receipt WHERE operation_id=%s',(operation,)).fetchone()
                        current=c.execute('SELECT revision FROM leave.work_profile WHERE org_id=%s',(org,)).fetchone()[0]
                    result['observations']['nondefault_isolation_case']={'accepted':accepted,'failure':failure,'receipt_absent':stored is None,'current_profile_revision':current,'prepared_profile_revision':prior.evidence['profile']['revision'],'stored_profile_revision':stored[0]['timezone']['profile']['revision'] if stored else None}
                    assert not accepted and failure=='leave.draft_preparation_changed' and stored is None,'stale configuration snapshot committed'
                finally:
                    with psycopg.connect(raw(target),autocommit=True) as c:c.execute(sql.SQL('ALTER DATABASE {} RESET default_transaction_isolation').format(sql.Identifier(name)))

            if args.review_cases:
                cases=[];failures=[]
                # Use real PostgreSQL contention and write waits; only the server
                # clock is injected to place the boundary inside this short test.
                with psycopg.connect(raw(target)) as c:
                    c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,))
                    c.execute('DELETE FROM leave.employment_settings WHERE org_id=%s AND employment_id=%s',(org,employment))
                for kind in ('midnight-lock-wait','applicability-lock-wait','midnight-commit-window','applicability-commit-window'):
                    midnight=kind.startswith('midnight');waiting=kind.endswith('lock-wait')
                    base=datetime(2026,11,8,21,59,59,850000,tzinfo=timezone.utc) if midnight else datetime(2026,11,8,11,59,59,850000,tzinfo=timezone.utc)
                    boundary=base+timedelta(milliseconds=150);assignment=str(uuid.uuid4());operation=str(uuid.uuid4())
                    if not midnight:
                        with psycopg.connect(raw(target)) as c:
                            c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,))
                            c.execute('INSERT INTO leave.employment_settings(id,org_id,employment_id,effective_from,timezone_override) VALUES(%s,%s,%s,%s,%s)',(assignment,org,employment,boundary,'Pacific/Honolulu'))
                    local_budget=Budget();prior=await configuration.timezone(own,employment,local_budget,base)
                    observed_shared={**prepared.observation,'as_of_date':base.astimezone(ZoneInfo(prior.zone)).date().isoformat()}
                    local=Prepared(public,own,observed_shared,prior,time.monotonic());before_count=None
                    with psycopg.connect(raw(target)) as c:before_count=c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()[0]
                    clock_value=[base];started=time.monotonic();clock=(lambda:clock_value[0]) if waiting else lambda:base+timedelta(seconds=time.monotonic()-started)
                    locker=None;accepted=False;failure=None;lock_observed=False
                    try:
                        if waiting:
                            locker=await psycopg.AsyncConnection.connect(raw(target));await locker.execute("SELECT pg_advisory_xact_lock(hashtextextended('leave.timezone.configuration',0))")
                            task=asyncio.create_task(repository.start(local,local_budget,Start(operation_id=operation,expected_scope_generation='0'),configuration,clock))
                            for _ in range(70):
                                with psycopg.connect(raw(target)) as c:blocked=c.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND wait_event='advisory' AND query LIKE 'SELECT pg_advisory_xact_lock_shared%%'").fetchone()[0]
                                if blocked:lock_observed=True;break
                                await asyncio.sleep(.005)
                            assert lock_observed,'actual guard-lock wait not observed'
                            clock_value[0]=boundary+timedelta(milliseconds=100)
                            await locker.rollback();await locker.close();locker=None
                            await task
                        else:
                            with psycopg.connect(raw(target)) as c:
                                c.execute("CREATE FUNCTION leave.fixture_boundary_wait() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN PERFORM pg_sleep(0.25);RETURN NEW;END$$")
                                c.execute('CREATE TRIGGER fixture_boundary_wait BEFORE INSERT ON leave.operation_receipt FOR EACH ROW EXECUTE FUNCTION leave.fixture_boundary_wait()')
                            await repository.start(local,local_budget,Start(operation_id=operation,expected_scope_generation='0'),configuration,clock)
                        accepted=True
                    except DraftFailure as e:failure=e.error_id
                    finally:
                        if locker is not None:await locker.rollback();await locker.close()
                        if not waiting:
                            with psycopg.connect(raw(target)) as c:c.execute('DROP TRIGGER fixture_boundary_wait ON leave.operation_receipt');c.execute('DROP FUNCTION leave.fixture_boundary_wait()')
                        if not midnight:
                            with psycopg.connect(raw(target)) as c:c.execute('DELETE FROM leave.employment_settings WHERE id=%s',(assignment,))
                    with psycopg.connect(raw(target)) as c:after_count=c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()[0]
                    case={'case':kind,'accepted':accepted,'failure':failure,'actual_lock_wait_observed':lock_observed,'receipt_count_unchanged':before_count==after_count,'clock_after':clock().isoformat()}
                    cases.append(case)
                    if accepted or failure!='leave.draft_preparation_changed' or before_count!=after_count:failures.append(kind)
                result['observations']['boundary_cases']=cases
                # A structurally numeric revision must never be retained when the
                # replay DTO requires a decimal string.
                with psycopg.connect(raw(target),row_factory=psycopg.rows.dict_row) as c:original=c.execute('SELECT * FROM leave.operation_receipt LIMIT 1').fetchone()
                numeric={**original['result'],'revision':original['committed_revision']};numeric_accepted=False
                with psycopg.connect(raw(target)) as c:before_count=c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()[0]
                try:
                    with psycopg.connect(raw(runtime)) as c:
                        c.execute("SELECT set_config('app.mode','own_write',true),set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.employment_id',%s,true)",(org,actor,employment))
                        c.execute("INSERT INTO leave.operation_receipt(org_id,actor_id,operation_id,employment_id,draft_id,command,command_version,fingerprint_algorithm,fingerprint_version,fingerprint,committed_revision,result,observation) VALUES(%s,%s,%s,%s,%s,'start',1,'sha256-jcs-v1',1,%s,%s,%s,%s)",(org,actor,str(uuid.uuid4()),employment,original['draft_id'],b'n'*32,original['committed_revision'],Jsonb(numeric),Jsonb(original['observation'])))
                    numeric_accepted=True
                except psycopg.Error as e:assert e.sqlstate=='23514'
                with psycopg.connect(raw(target)) as c:after_count=c.execute('SELECT count(*) FROM leave.operation_receipt').fetchone()[0]
                result['observations']['numeric_revision']={'accepted':numeric_accepted,'receipt_count_unchanged':before_count==after_count}
                if numeric_accepted or before_count!=after_count:failures.append('numeric-revision')
                assert not failures,'review boundaries failed'

        asyncio.run(check());result['status']='passed'
    except Exception as e:result['status']='failed';result['failure']=getattr(e,'error_id',type(e).__name__)
    finally:
        if created:
            with psycopg.connect(raw(admin.render_as_string(hide_password=False)),autocommit=True) as c:c.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(name)))
            result['clone_dropped']=True
        write_new_private_json(out/'result.json',result)
    print(json.dumps({'status':result['status'],'evidence':str(out/'result.json'),'observations':result['observations'],'clone_dropped':result['clone_dropped']}))
    return 0 if result['status']=='passed' else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--baseline',required=True);p.add_argument('--output',required=True);p.add_argument('--review-cases',action='store_true');p.add_argument('--isolation-case',action='store_true');p.add_argument('--preexisting-d1',action='store_true');sys.exit(main(p.parse_args()))
