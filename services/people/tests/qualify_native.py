"""Real People migrations, protected commands, RLS, concurrency and atomic evidence."""
from pathlib import Path
import sys,os,json,uuid,asyncio,subprocess,hashlib,time,threading
from datetime import date
from concurrent.futures import ThreadPoolExecutor
import psycopg
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from alembic import command
from alembic.config import Config
ROOT=Path(__file__).resolve().parents[3]
OUT=None;FIXTURE=None;COHORT=None
sys.path[:0]=[str(ROOT/'services/access/tests')]
from identity_native_guard import guard
sys.path.insert(0,str(ROOT/'platform/builder-cli/examples/owner-fixtures'))
from private_json import read_private_json as private_json,write_new_private_json as save
sys.path.insert(0,str(ROOT/'services/people'))
from owned_migration import migration_transaction
from migrate import POLICY
from owned_migration import MigrationError
from native_migration_checks import check_native_migrations
from people_operator import parse_command,OperationError,mapped

def source_manifest():
    paths=[Path(__file__),ROOT/'services/people.scaffold.json',ROOT/'platform/builder-cli/examples/owner-fixtures/private_json.py']
    paths.extend((ROOT/'services/people').glob('*.py'));paths.extend((ROOT/'services/people/migrations').rglob('*.py'))
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths)) if '__pycache__' not in p.parts}

def raw(url):return url.replace('postgresql+psycopg://','postgresql://',1)
def migrate(url):
    db=create_engine(url.replace('postgresql://','postgresql+psycopg://',1),hide_parameters=True)
    try:
        config=Config(str(ROOT/'services/people/alembic.ini'))
        with migration_transaction(db,POLICY) as c:
            config.attributes['connection']=c;command.upgrade(config,'head')
    finally:db.dispose()

def migration_failures(urls,template):
    checks=[]
    for label in ('missing-extension','wrong-role'):
        name='peo_88a737ddad7b_'+uuid.uuid4().hex[:8]
        with psycopg.connect(raw(urls['admin']),autocommit=True) as c:c.execute(sql.SQL('CREATE DATABASE {} WITH TEMPLATE {} OWNER postgres').format(sql.Identifier(name),sql.Identifier(template)))
        selected={k:make_url(v).set(database=name).render_as_string(hide_password=False) for k,v in urls.items()}
        save(OUT/'people-private'/('migration-'+label+'-'+name[-8:]+'.json'),{'database':name,'urls':selected})
        with psycopg.connect(raw(selected['admin'])) as c:
            c.execute('CREATE SCHEMA people AUTHORIZATION people_migrator')
            if label=='wrong-role':c.execute('CREATE EXTENSION btree_gist WITH SCHEMA public')
            c.execute('GRANT USAGE ON SCHEMA public TO people_migrator')
        try:migrate(selected['people_operator'] if label=='wrong-role' else selected['people_migrator'])
        except Exception:pass
        else:raise AssertionError('migration_failure_not_refused')
        with psycopg.connect(raw(selected['admin'])) as c:
            assert c.execute("SELECT to_regclass('people.alembic_version'),to_regclass('people.employment')").fetchone()==(None,None)
            if label=='missing-extension':c.execute('CREATE EXTENSION btree_gist WITH SCHEMA public')
        migrate(selected['people_migrator']);migrate(selected['people_migrator'])
        checks.append(label+'-rollback-and-same-target-retry')
    return checks

def main():
    guard();prepared=private_json(FIXTURE)
    assert set(prepared)=={'database','template','urls'}
    assert prepared['database'].startswith(('peo_88a737ddad7b_','pep_88a737ddad7b_')) and prepared['template'].startswith('pep_88a737ddad7b_')
    for role in ('people_migrator','people_runtime','people_operator','admin'):
        parsed=make_url(prepared['urls'][role]);assert parsed.drivername in ('postgresql','postgresql+psycopg') and parsed.host=='127.0.0.1' and parsed.port==55582 and parsed.database==prepared['database'] and parsed.username==('supabase_admin' if role=='admin' else role) and not parsed.query
    with psycopg.connect(raw(prepared['urls']['admin'])) as c:assert c.execute('SELECT count(*) FROM access.applications').fetchone()[0]<=128,'positive_catalogue_bound'
    source_before=source_manifest()
    assert not (OUT/'people-native-proof.json').exists()
    name='peo_88a737ddad7b_'+uuid.uuid4().hex[:8]
    with psycopg.connect(raw(prepared['urls']['admin']),autocommit=True) as c:c.execute(sql.SQL('CREATE DATABASE {} WITH TEMPLATE {} OWNER postgres').format(sql.Identifier(name),sql.Identifier(prepared['template'])))
    urls={k:make_url(v).set(database=name).render_as_string(hide_password=False) for k,v in prepared['urls'].items()}
    p={'database':name,'template':prepared['template'],'urls':urls}
    private_ref='people-private/native-attempt-'+name[-8:]+'.json';save(OUT/private_ref,p)
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute('CREATE SCHEMA people AUTHORIZATION people_migrator');c.execute('CREATE EXTENSION btree_gist WITH SCHEMA public');c.execute('GRANT USAGE ON SCHEMA public TO people_migrator')
    checks=[]
    checks+=migration_failures(urls,p['template'])
    migrate(urls['people_migrator']);migrate(urls['people_migrator']);checks+=['controlled-clean-upgrade','repeat-upgrade']
    engines={key:create_engine(urls[role].replace('postgresql://','postgresql+psycopg://',1),hide_parameters=True) for key,role in [('migrator','people_migrator'),('runtime','people_runtime'),('operator','people_operator')]}
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute('CREATE SCHEMA people_foreign_fixture AUTHORIZATION postgres');c.execute('REVOKE ALL ON SCHEMA people_foreign_fixture FROM PUBLIC');c.execute('CREATE TABLE people_foreign_fixture.sentinel(value integer)')
    def controlled_upgrade():
        try:migrate(urls['people_migrator']);return dict(ok=True,safe_failure=False)
        except MigrationError:return dict(ok=False,safe_failure=True)
    try:scaffold_checks=check_native_migrations(engines,POLICY,controlled_upgrade,'people_foreign_fixture','0002_employment')
    finally:
        for engine in engines.values():engine.dispose()
    checks+=scaffold_checks['stages']
    cohort=private_json(COHORT)
    org=cohort['org_ids'][0];other_org=cohort['org_ids'][1];person=cohort['person_id'];executor=cohort['executor_actor_id']
    employment=str(uuid.uuid4());period=str(uuid.uuid4())
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute('INSERT INTO people.operator_principal(login_name,executor_actor_id) VALUES(%s,%s) ON CONFLICT(login_name) DO NOTHING',('people_operator',executor))
        for kind in ('employment.create','employment.period_add'):
            c.execute('INSERT INTO people.operator_authority(id,login_name,command,org_id,person_id) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),'people_operator',kind,org,person))
    def body(kind='employment.create',**payload):
        return dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':org},payload=({'employment_id':employment,'person_id':person,'expected_absent':True} if kind=='employment.create' else {'employment_id':employment,'period_id':str(uuid.uuid4()),'start_date':'2026-01-01','end_date':'2026-03-31','expected_revision':'1'})|payload,reason_code='synthetic_fixture',evidence_ref=None)
    def invoke(value,role='people_operator'):
        parse_command(json.dumps(value).encode())
        with psycopg.connect(raw(urls[role])) as c:
            c.execute("SET LOCAL statement_timeout='5000';SET LOCAL lock_timeout='2000'")
            result=c.execute('SELECT people.execute_command(%s::jsonb)',(json.dumps(value),)).fetchone()[0]
        return result
    def denied(value,code,role='people_operator'):
        try:invoke(value,role)
        except psycopg.Error as e:
            assert mapped(e).code==code,(e.sqlstate,code)
        else:raise AssertionError('expected_refusal')
    def history(receipt):
        with psycopg.connect(raw(urls['admin'])) as c:
            rows=c.execute('SELECT id,actor_id,revision,created_at FROM people.employment_change WHERE org_id=%s AND employment_id=%s AND operation_id=%s',(org,employment,receipt['operation_id'])).fetchall()
        assert len(rows)==1
        assert rows[0][:3]==(uuid.UUID(receipt['result']['event_id']),uuid.UUID(executor),int(receipt['result']['revision']))
        return rows
    def evidence_state():
        with psycopg.connect(raw(urls['admin'])) as c:return c.execute('SELECT (SELECT count(*) FROM people.employment),(SELECT count(*) FROM people.employment_period),(SELECT count(*) FROM people.employment_change),(SELECT count(*) FROM people.operation_outcome)').fetchone()
    empty_state=evidence_state()
    for field in ('expected_absent','schema_version','scope','payload','employment_id','person_id','operation_id','command','reason_code'):
        invalid=body();(invalid['payload'] if field in ('expected_absent','employment_id','person_id') else invalid)[field]=None
        with psycopg.connect(raw(urls['people_operator'])) as c:
            try:c.execute('SELECT people.execute_command(%s::jsonb)',(json.dumps(invalid),))
            except psycopg.Error as error:assert error.sqlstate==('42501' if field=='person_id' else '22023'),(field,error.sqlstate)
            else:raise AssertionError('required_json_null_permitted_'+field)
        assert evidence_state()==empty_state
    checks+=['required-json-null-fields-rejected-without-effects']
    create=body();r=invoke(create);assert r['result']['revision']=='1' and r['result']['target']['person_id']==person
    create_history=history(r)
    assert invoke(create)==r and history(r)==create_history
    checks+=['create','exact-create-retry','create-and-exact-retry-protected-history-actor']
    with psycopg.connect(raw(urls['admin'])) as c:
        retained=c.execute('SELECT fingerprint FROM people.operation_outcome WHERE operation_id=%s',(create['operation_id'],)).fetchone()[0]
        assert retained==hashlib.sha256(json.dumps(create,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).digest()
    checks+=['independent-sha256-jcs-fingerprint']
    for invalid in ({**create,'schema_version':1.0},{**create,'actor_id':str(uuid.uuid4())}):
        with psycopg.connect(raw(urls['people_operator'])) as c:
            try:c.execute('SELECT people.execute_command(%s::jsonb)',(json.dumps(invalid),))
            except psycopg.Error as error:assert error.sqlstate=='22023'
            else:raise AssertionError('raw_sql_invalid_command_permitted')
    checks+=['direct-sql-version-and-actor-spoof-refusal']
    altered=json.loads(json.dumps(create));altered['evidence_ref']='changed';denied(altered,'operation_payload_mismatch');checks+=['changed-operation-input']
    denied(body(),'operation_conflict');denied(body(),'access_denied','people_runtime');checks+=['enduring-relationship-uniqueness','runtime-cannot-provision']
    wrong=body();wrong['scope']['org_id']=other_org;denied(wrong,'access_denied');checks+=['wrong-org-authority']
    absent=body('employment.period_add',employment_id=str(uuid.uuid4()));denied(absent,'access_denied')
    with psycopg.connect(raw(urls['admin'])) as c:c.execute("UPDATE people.operator_authority SET person_id=%s WHERE login_name='people_operator' AND command='employment.period_add'",(uuid.uuid4(),))
    denied(body('employment.period_add'),'access_denied');denied(absent,'access_denied')
    with psycopg.connect(raw(urls['admin'])) as c:c.execute("UPDATE people.operator_authority SET person_id=%s WHERE login_name='people_operator' AND command='employment.period_add'",(person,))
    checks+=['authority-before-absent-or-other-person-target']
    first=body('employment.period_add',period_id=period);r1=invoke(first);assert r1['result']['revision']=='2'
    period_history=history(r1)
    assert invoke(first)==r1 and history(r1)==period_history
    checks+=['period-add-and-exact-retry-protected-history-actor']
    overlap=body('employment.period_add',expected_revision='2',start_date='2026-03-31',end_date='2026-04-02');denied(overlap,'period_overlap')
    adjacent=body('employment.period_add',expected_revision='2',start_date='2026-04-01',end_date='2026-04-01');r2=invoke(adjacent);assert r2['result']['revision']=='3'
    checks+=['stable-period-retry','inclusive-overlap-rejected','adjacent-one-day-period']
    earliest=body('employment.period_add',expected_revision='3',start_date='0001-01-01',end_date='0001-01-01');assert invoke(earliest)['result']['revision']=='4'
    latest=body('employment.period_add',expected_revision='4',start_date='9999-12-31',end_date='9999-12-31');assert invoke(latest)['result']['revision']=='5'
    checks+=['finite-database-one-day-minimum-maximum']
    def state():
        with psycopg.connect(raw(urls['admin'])) as c:return c.execute('SELECT revision,(SELECT count(*) FROM people.employment_period),(SELECT count(*) FROM people.employment_change),(SELECT count(*) FROM people.operation_outcome) FROM people.employment WHERE id=%s',(employment,)).fetchone()
    before=state()
    # Concrete missing required history and outcome prove rollback of period/revision.
    for table in ('employment_change','operation_outcome'):
        with psycopg.connect(raw(urls['admin'])) as c:
            c.execute(sql.SQL('ALTER TABLE people.{} ADD CONSTRAINT proof_reject CHECK(false) NOT VALID').format(sql.Identifier(table)))
        attempt=body('employment.period_add',expected_revision='5',start_date='2026-06-01',end_date='2026-06-30')
        denied(attempt,'command_invalid');assert state()==before
        with psycopg.connect(raw(urls['admin'])) as c:c.execute(sql.SQL('ALTER TABLE people.{} DROP CONSTRAINT proof_reject').format(sql.Identifier(table)))
        checks.append(table+'-failure-rolls-back-all')
    a=body('employment.period_add',expected_revision='5',start_date='2026-06-01',end_date='2026-06-30')
    b=body('employment.period_add',expected_revision='5',start_date='2026-06-15',end_date='2026-07-01')
    def race(v):
        try:return ('ok',invoke(v))
        except psycopg.Error as e:return ('error',mapped(e).code)
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(race,[a,b]))
    assert sum(k=='ok' for k,v in results)==1 and any(k=='error' and v=='operation_conflict' for k,v in results)
    checks+=['concurrent-overlap-one-commit']
    current=state()[0];same=body('employment.period_add',expected_revision=str(current),start_date='2026-09-01',end_date='2026-09-30')
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(invoke,[same,same]))
    assert results[0]==results[1];checks+=['concurrent-identical-one-effect']
    # A fixture-only migrator binding permits alternate writes under the same
    # restricted command-owner role. Production operator/runtime cannot SET ROLE.
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute('INSERT INTO people.operator_principal(login_name,executor_actor_id) VALUES(%s,%s)',('people_migrator',executor))
        for selected in (org,other_org):c.execute('INSERT INTO people.operator_authority(id,login_name,command,org_id,person_id) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),'people_migrator','employment.period_add',selected,person))
    def alternate(start,end,selected_org=org):
        with psycopg.connect(raw(urls['people_migrator'])) as c:
            c.execute('SET LOCAL ROLE people_command_owner')
            c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.people_command','employment.period_add',true),set_config('app.people_person',%s,true)",(selected_org,person))
            c.execute('INSERT INTO people.employment_period(id,org_id,employment_id,start_date,end_date,created_by,updated_by) VALUES(%s,%s,%s,%s,%s,%s,%s)',(uuid.uuid4(),selected_org,employment,start,end,executor,executor))
    for start,end,selected,state_expected in [('2026-01-01','2026-01-02',other_org,'23503'),('2026-03-31','2026-04-01',org,'23P01'),('infinity',None,org,'23514'),('-infinity',None,org,'23514'),('0001-01-01','10000-01-01',org,'23514'),('2026-12-02','2026-12-01',org,'23514')]:
        try:alternate(start,end,selected)
        except psycopg.Error as e:assert e.sqlstate==state_expected,(e.sqlstate,state_expected)
        else:raise AssertionError('alternate_constraint_write_permitted')
    checks+=['cross-org-parent-fk','alternate-inclusive-overlap','finite-database-dates','end-before-start-database-check']
    first_writer=psycopg.connect(raw(urls['people_operator']))
    pending=body('employment.period_add',expected_revision=str(state()[0]),start_date='2026-11-01',end_date='2026-11-30')
    first_writer.execute('SELECT people.execute_command(%s::jsonb)',(json.dumps(pending),)).fetchone()
    signal=threading.Event()
    def overlapping_alternate():
        with psycopg.connect(raw(urls['people_migrator']),application_name='people_exclusion_alternate') as c:
            c.execute("SET LOCAL lock_timeout='4000';SET LOCAL statement_timeout='5000';SET LOCAL ROLE people_command_owner")
            c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.people_command','employment.period_add',true),set_config('app.people_person',%s,true)",(org,person));signal.set()
            try:c.execute('INSERT INTO people.employment_period(id,org_id,employment_id,start_date,end_date,created_by,updated_by) VALUES(%s,%s,%s,%s,%s,%s,%s)',(uuid.uuid4(),org,employment,'2026-11-15','2026-12-01',executor,executor))
            except psycopg.Error as e:return e.sqlstate
            return 'unexpected_commit'
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending_insert=pool.submit(overlapping_alternate);assert signal.wait(2)
        blocked=False
        for _ in range(30):
            with psycopg.connect(raw(urls['admin'])) as c:blocked=c.execute("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE datname=current_database() AND application_name='people_exclusion_alternate' AND wait_event_type='Lock')").fetchone()[0]
            if blocked:break
            time.sleep(.02)
        assert blocked;first_writer.commit();first_writer.close();assert pending_insert.result(timeout=5)=='23P01'
    checks+=['concurrent-exclusion-without-revision-guard']
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute("DELETE FROM people.operator_authority WHERE login_name='people_migrator'");c.execute("DELETE FROM people.operator_principal WHERE login_name='people_migrator'")
    with psycopg.connect(raw(urls['admin'])) as c:
        for table in ('employment','employment_period','employment_change','operation_outcome'):
            for action in ('UPDATE','DELETE'):
                try:
                    with c.transaction():c.execute(sql.SQL('{} people.{} {}').format(sql.SQL('DELETE FROM' if action=='DELETE' else action),sql.Identifier(table),sql.SQL('SET org_id=org_id' if action=='UPDATE' else '')))
                except psycopg.errors.InsufficientPrivilege:pass
                else:raise AssertionError('history_write_permitted')
    checks+=['ordinary-owner-history-immutable']
    with psycopg.connect(raw(urls['people_runtime'])) as c:
        assert c.execute('SELECT count(*) FROM people.employment').fetchone()==(0,)
        c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.person_id',%s,true)",(org,person))
        assert c.execute('SELECT id FROM people.employment').fetchone()==(uuid.UUID(employment),)
        assert c.execute('SELECT count(*) FROM people.employment_period').fetchone()[0]>0
        c.commit();assert c.execute('SELECT count(*) FROM people.employment').fetchone()==(0,)
        for table in ('employment_change','operation_outcome','operator_principal','operator_authority'):
            try:
                with c.transaction():c.execute(sql.SQL('SELECT * FROM people.{}').format(sql.Identifier(table)))
            except psycopg.errors.InsufficientPrivilege:pass
            else:raise AssertionError('private_read_permitted')
    checks+=['runtime-own-person-org-rls','connection-context-cleared','private-evidence-denied']
    with psycopg.connect(raw(urls['admin'])) as c:c.execute("UPDATE people.operator_principal SET revoked_at=now() WHERE login_name='people_operator'")
    with psycopg.connect(raw(urls['people_operator'])) as c:
        try:c.execute('SELECT people.command_outcome(%s,%s,%s,%s,%s)',('employment.create',org,employment,person,create['operation_id']))
        except psycopg.errors.InsufficientPrivilege:pass
        else:raise AssertionError('revoked_outcome_permitted')
    denied(body(),'access_denied');checks+=['revoked-executor-no-command-or-outcome']
    with psycopg.connect(raw(urls['admin'])) as c:c.execute("UPDATE people.operator_principal SET revoked_at=NULL WHERE login_name='people_operator'")
    assert source_manifest()==source_before
    save(OUT/'people-native-proof.json',dict(source_sha256=source_before,scaffold_migrations=scaffold_checks,status='passed',database=p['database'],native_private_ref=private_ref,checks=checks,final_state=list(state()),employment_id=employment,person_id=person,org_id=org))
    print('people_native_checks_passed:'+str(len(checks)))
if __name__=='__main__':
    try:
        import argparse
        class Parser(argparse.ArgumentParser):
            def error(self,message):raise ValueError('qualification_arguments_invalid')
        parser=Parser(allow_abbrev=False);parser.add_argument('--fixture',type=Path,required=True);parser.add_argument('--cohort',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
        args=parser.parse_args();FIXTURE=args.fixture.absolute();COHORT=args.cohort.absolute();OUT=args.output.absolute()
        assert not OUT.exists() and not OUT.is_symlink()
        OUT.mkdir(mode=0o700);(OUT/'people-private').mkdir(mode=0o700)
        main()
    except Exception as e:
        import traceback
        chain=[];seen=set();current=e
        while current is not None and id(current) not in seen:
            seen.add(id(current));original=getattr(current,'orig',current);d=getattr(original,'diag',None);message=getattr(d,'message_primary',None)
            chain.append({'class':type(current).__name__,'sqlstate':getattr(original,'sqlstate',None),'position':getattr(d,'statement_position',None),'structural_message':message if message and (message.startswith('permission denied for ') or message.startswith('column reference ') or message.startswith('syntax error at or near ') or message.startswith('operator class ') or message.startswith('function ') or message.startswith('record ') or message.startswith('role ')) else None})
            current=current.__context__
        print(json.dumps({'safe_exception_chain':chain}))
        orig=getattr(e,'orig',e);diag=getattr(orig,'diag',None);primary=getattr(diag,'message_primary',None)
        print(json.dumps(dict(status='failed',exception=type(e).__name__,sqlstate=getattr(orig,'sqlstate',None),position=getattr(diag,'statement_position',None),safe_guard=str(e) if type(e).__name__ in ('AssertionError','ValueError','MigrationError') else None,safe_permission=primary if primary and primary.startswith('permission denied for ') else None,locations=[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(e.__traceback__)])))
        raise SystemExit(1)
