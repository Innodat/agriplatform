"""Root-inspected isolated fixture driver. Nothing runs on import.

Input mode0600 JSON: {roles:{content_migrator:password,content_runtime:password,
content_operator:password}}. Root stages only those restricted cluster roles beforehand.
Admin input is an explicit mode0600 JSON {admin_url:URL}; never logged. All evidence is exclusive
mode0600 files. Run --prepare for new databases, --sql for permission qualification,
--adopt with root supplied provider env after physical legacy fixture bytes are seeded.
"""
import argparse,json,os,re,sys,secrets,subprocess,hashlib,stat
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit,urlunsplit,quote
import psycopg
from psycopg import sql
from sqlalchemy import create_engine,text
ROOT=Path(__file__).resolve().parents[3]
OWNER=ROOT/'services/content-service'
sys.path[:0]=[str(Path(__file__).resolve().parent),str(OWNER),str(ROOT/'services/access/tests')]
from identity_native_guard import guard
from native_evidence import Evidence
ACTOR=uuid4();ORG=uuid4();CONTENT=uuid4()


def read_private(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    with os.fdopen(fd) as source:
        info=os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_mode&0o777!=0o600 or info.st_uid!=os.getuid():raise ValueError('private_input_required')
        raw=source.read(1024*1024+1)
        if len(raw.encode())>1024*1024:raise ValueError('private_input_too_large')
        return json.loads(raw)


def write_private(path,value):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w') as output:json.dump(value,output,indent=2);output.write('\n')


def url_for(admin,database,role,password):
    parts=urlsplit(admin.replace('postgresql+psycopg:','postgresql:'))
    if parts.scheme!='postgresql' or parts.hostname!='127.0.0.1' or parts.port!=55582 or parts.query or parts.fragment:raise ValueError('native_admin_binding_invalid')
    return urlunsplit(('postgresql',quote(role)+':'+quote(password,safe='')+'@127.0.0.1:55582','/'+database,'',''))


def migrate(url,revision='head'):
    env=dict(os.environ,CONTENT_MIGRATION_DATABASE_URL=url.replace('postgresql:','postgresql+psycopg:'))
    result=subprocess.run([sys.executable,'-m','alembic','-c',str(OWNER/'alembic.ini'),'upgrade',revision],cwd=OWNER,env=env,capture_output=True)
    return result.returncode


def prepare(config,path,admin_file):
    if path.exists() or path.is_symlink() or Path(str(path)+".journal").exists():raise ValueError("fixture_output_occupied")
    guard()
    admin=read_private(admin_file)['admin_url']
    admin=admin.replace('postgresql+psycopg:','postgresql:')
    # Validate the exact admin target before connecting or creating any output.
    url_for(admin,'postgres','content_migrator','binding-check')
    cases={}
    evidence=Evidence(path,{'run':'88a737dd-ad7b-429a-a83c-5d103716d659'})
    journal=evidence.record
    try:
        with psycopg.connect(admin,autocommit=True) as connection:
            for role in ('content_migrator','content_runtime','content_operator'):
                row=connection.execute('SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname=%s',(role,)).fetchone()
                if row is None or any(row):raise ValueError('restricted_role_required')
            for case in ('clean','previous','native','failure'):
                guard();database='crr_88a737ddad7b_'+secrets.token_hex(4)
                # Exact run prefix checked before any mutable operation.
                if not re.fullmatch('crr_88a737ddad7b_[0-9a-f]{8}',database):raise ValueError('fixture_name_invalid')
                journal({'event':'database_planned','case':case,'database':database})
                connection.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(database)))
                urls={role:url_for(admin,database,role,password) for role,password in config['roles'].items()}
                admin_parts=urlsplit(admin)
                target_admin=urlunsplit(admin_parts._replace(path='/'+database))
                with psycopg.connect(target_admin,autocommit=True) as target:
                    target.execute('CREATE SCHEMA content AUTHORIZATION content_migrator')
                    target.execute('GRANT USAGE ON SCHEMA content TO content_runtime,content_operator')
                prior=case!='clean'
                if migrate(urls['content_migrator'],'content_0004' if prior else 'head'):raise ValueError('controlled_migration_failed')
                if prior:
                    with psycopg.connect(urls['content_migrator']) as owner:
                        owner.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id','legacy:fixture',true)",(str(ORG),))
                        owner.execute("INSERT INTO content.objects(org_id,id,sha256,size,media_type,state) VALUES(%s,%s,%s,8,'application/pdf','ready')",(ORG,str(CONTENT),hashlib.sha256(b'%PDF-1.7').hexdigest()))
                        owner.execute("INSERT INTO content.events(org_id,id,content_id,operation) VALUES(%s,%s,%s,'fixture-original')",(ORG,uuid4(),str(CONTENT)))
                    if case=='failure':
                        # Existing conflicting table gives concrete transactional DDL failure.
                        with psycopg.connect(target_admin,autocommit=True) as target:target.execute('CREATE TABLE content.owned_objects(fixture_conflict boolean)')
                        if migrate(urls['content_migrator'])==0:raise ValueError('migration_failure_not_observed')
                        with psycopg.connect(target_admin,autocommit=True) as target:
                            version=target.execute('SELECT version_num FROM content.alembic_version').fetchone()[0]
                            if version!='content_0004':raise ValueError('failed_migration_ledger_changed')
                            target.execute('DROP TABLE content.owned_objects')
                    if migrate(urls['content_migrator']):raise ValueError('controlled_upgrade_failed')
                if migrate(urls['content_migrator']):raise ValueError('repeat_upgrade_failed')
                journal({'event':'case_prepared','case':case,'database':database,'previous':prior})
                cases[case]={'database':database,'urls':urls,'source_org':str(ORG),'source_content':str(CONTENT),'actor':str(ACTOR),'previous':prior}
        evidence.finish({'cases':cases})
    finally:evidence.close()


def validate_case(case):
    database=case['database']
    if not re.fullmatch('crr_88a737ddad7b_[0-9a-f]{8}',database):raise ValueError('fixture_name_invalid')
    if set(case['urls'])!={'content_runtime','content_migrator','content_operator'}:raise ValueError('fixture_roles_invalid')
    for role,url in case['urls'].items():
        parsed=urlsplit(url)
        if parsed.scheme!='postgresql' or parsed.hostname!='127.0.0.1' or parsed.port!=55582 or parsed.path!='/'+database or parsed.username!=role or parsed.query or parsed.fragment:
            raise ValueError('fixture_database_binding_invalid')


def validate_fixture(fixture):
    guard()
    if set(fixture) not in ({'cases'},{'cases','complete'}) or fixture.get('complete',True) is not True or set(fixture['cases'])!={'clean','previous','native','failure'}:raise ValueError('fixture_binding_invalid')
    for case in fixture['cases'].values():
        database=case['database']
        if not re.fullmatch('crr_88a737ddad7b_[0-9a-f]{8}',database):raise ValueError('fixture_database_invalid')
        if set(case['urls'])!={'content_migrator','content_runtime','content_operator'}:raise ValueError('fixture_roles_invalid')
        for role,url in case['urls'].items():
            parsed=urlsplit(url)
            if parsed.scheme!='postgresql' or parsed.hostname!='127.0.0.1' or parsed.port!=55582 or parsed.path!='/'+database or parsed.username!=role or parsed.query or parsed.fragment:raise ValueError('fixture_url_invalid')


def qualify_sql(fixture):
    validate_fixture(fixture)
    from contracts import Owner,CreateContent
    from service_policy import Caller
    from repository import Repository
    results=[]
    for name,case in fixture['cases'].items():
        validate_case(case)
        db=create_engine(case['urls']['content_runtime'].replace('postgresql:','postgresql+psycopg:'),pool_size=1,max_overflow=0,hide_parameters=True)
        repo=Repository(db);actor=uuid4();caller=Caller('pts',actor,frozenset(),frozenset())
        app=Owner(application_id='pts',kind='application')
        account=Owner(application_id='pts',kind='account',account_id=uuid4())
        org=Owner(application_id='pts',kind='organization',org_id=uuid4())
        rows=[]
        for owner in (app,account,org):
            row=repo.create(CreateContent(owner=owner,sha256='b'*64,size=8,media_type='application/pdf'),caller,uuid4())
            rows.append(row)
        assert len({row['id'] for row in rows})==3
        for owner,row in zip((app,account,org),rows):
            assert repo.get(owner,caller,row['id'])['id']==row['id']
        with repo.scope(account,caller) as c:
            assert c.execute(text('SELECT id FROM content.owned_objects WHERE id=:id'),{'id':rows[0]['id']}).all()==[]
        with db.begin() as c:
            assert c.execute(text('SELECT id FROM content.owned_objects')).all()==[]
        def deny(statement,params=None,states=('42501','23503','P0001')):
            try:
                with repo.scope(app,caller) as c:c.execute(text(statement),params or {})
            except Exception as error:
                state=getattr(getattr(error,'orig',error),'sqlstate',None)
                if state not in states:raise AssertionError('unexpected_database_denial') from None
                return
            raise AssertionError('restricted_write_unexpectedly_allowed')
        deny('CREATE TABLE content.runtime_forbidden(id int)')
        deny('SELECT * FROM content.alembic_version')
        deny('SELECT * FROM content.legacy_adoptions')
        deny('SELECT * FROM content.events')
        deny('UPDATE content.owned_objects SET application_id=\'leave\' WHERE id=:id',{'id':rows[0]['id']})
        deny("INSERT INTO content.owned_objects(id,application_id,scope_kind,sha256,size,media_type) VALUES(:id,'pts','organization',:sha,8,'application/pdf')",{'id':str(uuid4()),'sha':'c'*64},states=('42501',))
        deny("INSERT INTO content.owned_objects(id,application_id,scope_kind,org_id,sha256,size,media_type) VALUES(:id,'pts','application',:org,:sha,8,'application/pdf')",{'id':str(uuid4()),'org':uuid4(),'sha':'c'*64},states=('23514','42501'))
        deny("INSERT INTO content.owned_objects(id,application_id,scope_kind,sha256,size,media_type,state,provider_bucket,provider_key,provider_etag) VALUES(:id,'pts','application',:sha,8,'application/pdf','ready','forged','forged','forged')",{'id':str(uuid4()),'sha':'c'*64},states=('P0001',))
        deny("INSERT INTO content.owned_events(id,content_id,event_type,operation_id) VALUES(:id,:content,'read_started',:operation)",{'id':uuid4(),'content':rows[1]['id'],'operation':uuid4()},states=('42501',))

        deny("INSERT INTO content.owned_events(id,content_id,event_type,operation_id) VALUES(:id,'unknown','read_started',:op)",{'id':uuid4(),'op':uuid4()})
        # Match the raw session owner variant but violate its required organization ID;
        # this distinguishes structural CHECK enforcement from an earlier RLS denial.
        try:
            with repo.scope(app,caller) as c:
                c.execute(text("SELECT set_config('app.content_kind','organization',true)"))
                c.execute(text("INSERT INTO content.owned_objects(id,application_id,scope_kind,sha256,size,media_type) VALUES(:id,'pts','organization',:sha,8,'application/pdf')"),{'id':str(uuid4()),'sha':'c'*64})
        except Exception as error:
            assert getattr(getattr(error,'orig',error),'sqlstate',None)=='23514'
        else:raise AssertionError('invalid_owner_variant_inserted')
        with repo.scope(app,caller) as c:
            assert c.execute(text('SELECT count(*) FROM content.owned_objects')).scalar()==1
        claim_row,claim=repo.claim(app,caller,rows[0]['id'],uuid4())
        locator={'bucket':'fixture','key':str(uuid4()),'etag':'"fixture"','version_id':None}
        repo.publish(app,caller,rows[0]['id'],claim,locator,uuid4())
        deny("UPDATE content.owned_objects SET provider_key='replacement' WHERE id=:id",{'id':rows[0]['id']})
        deny("UPDATE content.owned_objects SET state='pending' WHERE id=:id",{'id':rows[0]['id']})
        migration_db=create_engine(case['urls']['content_migrator'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
        from fastapi import HTTPException
        try:Repository(migration_db).get(account,caller,rows[0]['id'])
        except HTTPException as error:assert error.status_code==404
        else:raise AssertionError('migration_recovery_wrong_owner_resolved')
        migration_db.dispose()
        if case['previous']:
            with psycopg.connect(case['urls']['content_migrator']) as c:
                assert c.execute('SELECT created_by FROM content.events WHERE content_id=%s',(case['source_content'],)).fetchone()[0]=='legacy:fixture'
        results.append({'case':name,'owner_variants':3,'foreign_digest_distinct':True,'pool_reset':True,'restricted_denials':True,'immutable_publication':True,'legacy_preserved':case['previous']})
        db.dispose()
    return results


def storage_environment(path):
    env=read_private(path)['env']
    os.environ.update(CONTENT_BUCKET='content-read-private',CONTENT_S3_ENDPOINT='http://127.0.0.1:55685/s3',CONTENT_S3_REGION='local',CONTENT_S3_ACCESS_KEY=env['S3_PROTOCOL_ACCESS_KEY_ID'],CONTENT_S3_SECRET_KEY=env['S3_PROTOCOL_ACCESS_KEY_SECRET'])


def qualify_adoption(fixture):
    validate_fixture(fixture)
    from adoption import AdoptionManifest,AdoptionInventory,adopt
    from provider import Storage
    results=[];storage=Storage();data=b'%PDF-1.7'
    for name in ('previous','native'):
        case=fixture['cases'][name]
        validate_case(case)
        # Exact supported source path only, never a fixture-selected URL.
        storage.client.put_object(Bucket=storage.bucket,Key=case['source_org']+'/sealed/'+case['source_content'],Body=data,ContentType='application/pdf')
        document={'version':1,'objects':[{'source_org_id':case['source_org'],'source_content_id':case['source_content'],
            'sha256':hashlib.sha256(data).hexdigest(),'size':len(data),'media_type':'application/pdf',
            'owner':{'application_id':'pts','kind':'application'},'associations':['pts:document:fixture-original']}]}
        manifest=AdoptionManifest.model_validate(document)
        inventory=AdoptionInventory(version=1,sources=[{key:value for key,value in document['objects'][0].items() if key in ('source_org_id','source_content_id','owner','associations')}])
        db=create_engine(case['urls']['content_migrator'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
        first=adopt(db,storage,manifest,case['actor'],inventory);assert adopt(db,storage,manifest,case['actor'],inventory)==first
        changed=json.loads(json.dumps(document));changed['objects'][0]['associations']=['pts:document:changed']
        try:adopt(db,storage,AdoptionManifest.model_validate(changed),case['actor'],inventory)
        except ValueError as error:assert str(error)=='adoption_association_inventory_mismatch'
        else:raise AssertionError('changed_manifest_accepted')
        mismatch=json.loads(json.dumps(document));mismatch['objects'][0]['sha256']='f'*64
        try:adopt(db,storage,AdoptionManifest.model_validate(mismatch),case['actor'],inventory)
        except ValueError as error:assert str(error)=='adoption_byte_identity_mismatch'
        else:raise AssertionError('mismatch_adopted')
        with psycopg.connect(case['urls']['content_migrator']) as c:
            original=c.execute('SELECT created_by,operation FROM content.events WHERE content_id=%s',(case['source_content'],)).fetchall()
            assert original==[('legacy:fixture','fixture-original')]
            assert c.execute('SELECT content_id FROM content.legacy_adoptions').fetchone()[0]==case['source_content']
        results.append({'case':name,'identity_preserved':True,'original_event_scope_actor_retained':True,'repeat_idempotent':True,'changed_manifest_denied':True,'byte_mismatch_denied':True})
        db.dispose()
    return results


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--prepare');parser.add_argument('--admin-file');parser.add_argument('--fixture',required=True);parser.add_argument('--evidence');parser.add_argument('--sql',action='store_true');parser.add_argument('--adopt',action='store_true');parser.add_argument('--storage-file')
    args=parser.parse_args()
    try:
        if args.evidence and (Path(args.evidence).exists() or Path(args.evidence).is_symlink()):raise ValueError("evidence_output_occupied")
        if args.prepare:
            if not args.admin_file:raise ValueError('explicit_admin_input_required')
            prepare(read_private(args.prepare),Path(args.fixture),args.admin_file)
        if args.adopt and args.sql:raise ValueError('one_proof_per_output')
        if args.adopt:
            if not args.storage_file:raise ValueError('bound_storage_input_required')
            storage_environment(args.storage_file)
            if not args.evidence:raise ValueError('exclusive_evidence_required')
            fixture=read_private(args.fixture);validate_fixture(fixture)
            evidence=Evidence(args.evidence,{'databases':[case['database'] for case in fixture['cases'].values()]})
            try:evidence.finish({'qualification':qualify_adoption(fixture)})
            finally:evidence.close()
        if args.sql:
            if not args.evidence:raise ValueError('exclusive_evidence_required')
            fixture=read_private(args.fixture);validate_fixture(fixture)
            evidence=Evidence(args.evidence,{'databases':[case['database'] for case in fixture['cases'].values()]})
            try:evidence.finish({'qualification':qualify_sql(fixture)})
            finally:evidence.close()
    except Exception as failure:
        import traceback
        frames=traceback.extract_tb(failure.__traceback__)
        local=[frame.lineno for frame in frames if frame.filename==__file__]
        print(json.dumps({'code':'content_fixture_failed','line':local[-1] if local else None}))
        raise SystemExit('content_fixture_failed_requires_reconciliation') from None
    print('content_fixture_completed')


if __name__=='__main__':main()
