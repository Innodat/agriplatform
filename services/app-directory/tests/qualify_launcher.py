"""Guarded fresh launcher qualification: packaged Directory -> real Access -> Auth/PG.

No owner migrations or retained fixture updates. Private receipts remain mode0600.
"""
import importlib.util
import argparse,hashlib,json,os,secrets,socket,subprocess,sys,time,uuid
from dataclasses import asdict
from pathlib import Path
import httpx,psycopg
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'services/access/tests'),str(ROOT/'services/access'),str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard,RUN
from private_json import read_private_json,write_new_private_json

def raw(url):return url.replace('postgresql+psycopg://','postgresql://',1)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main(args):
    guard()
    out=Path(args.output).resolve();bundle=Path(args.bundle).resolve()
    assert out.is_relative_to(ROOT/'platform/deployment/.local/e1-launcher') and not out.exists(),'output_invalid'
    spec=importlib.util.spec_from_file_location('directory_bundle_verify',ROOT/'services/app-directory/deployment/verify_runtime.py');verifier=importlib.util.module_from_spec(spec);spec.loader.exec_module(verifier);verifier.verify(ROOT/'services/app-directory',bundle)
    bound_paths=[Path(__file__),ROOT/'services/access/tests/identity_native_guard.py',ROOT/'platform/deployment/environments/leave-local.json',*sorted((ROOT/'services/access').glob('*.py'))]
    before_sources={str(path.relative_to(ROOT)):digest(path) for path in bound_paths}
    out.mkdir(parents=True,mode=0o700);private=out/'private';private.mkdir(mode=0o700)
    source=ROOT/'.local/e1-people-20261027/positive-people-private/fixture.json'
    fixture=read_private_json(source);base=fixture['urls'];admin=make_url(base['admin'])
    assert fixture['database']=='pep_88a737ddad7b_637fdaa0','source_invalid'
    assert (admin.username,admin.host,admin.port,admin.database)==('supabase_admin','127.0.0.1',55582,fixture['database']) and not admin.query,'source_invalid'
    name='lnc_88a737ddad7b_'+uuid.uuid4().hex[:8]
    urls={label:make_url(value).set(database=name).render_as_string(hide_password=False) for label,value in base.items()}
    write_new_private_json(private/'fixture.json',{'database':name,'template':fixture['database'],'urls':urls})
    guard()
    with psycopg.connect(raw(base['admin']),autocommit=True) as c:
        assert c.execute('SELECT count(*) FROM access.applications').fetchone()[0]<=128,'positive_source_required'
        c.execute(sql.SQL('CREATE DATABASE {} WITH TEMPLATE {} OWNER postgres').format(sql.Identifier(name),sql.Identifier(fixture['database'])))
    auth=read_private_json(ROOT/'.local/leave-discovery-20261027/qualified-v3/review-v1-positive/auth-private-current.json')
    cohort=read_private_json(ROOT/'.local/leave-discovery-20261027/qualified-v3/review-v1-positive/discovery-cohort-private.json')
    account=auth['subjects']['account']['id'];individual=auth['subjects']['same_person']['id'];orgs=cohort['org_ids']
    checks=[];receipts=[];processes=[];logs=[]
    def check(label,condition):
        assert condition,label
        checks.append(label)
    with psycopg.connect(raw(urls['admin'])) as c:
        check('account-only-no-membership',c.execute('SELECT count(*) FROM identity.org_member WHERE user_id=%s AND deleted_at IS NULL',(individual,)).fetchone()[0]==0)
        check('two-organizations-source',len(orgs)==2)
        check('for-profit-organization',c.execute("SELECT count(*) FROM identity.org WHERE id=ANY(%s::uuid[]) AND settings->>'fixture_type'='for_profit'",(orgs,)).fetchone()[0]>=1)
        executor=c.execute("SELECT executor_actor_id FROM access.operator_principals WHERE database_login='access_operator'").fetchone()[0]
    with psycopg.connect(raw(urls['access'])) as c:
        # Explicit fixture-only authority, scoped to two apps/accounts in this fresh clone.
        for command,app,target,organization in [('application.set_enabled','pts',None,None),('permission.register','pts',None,None),('entry_permission.register','pts',None,None)]+[(command,'pts',target,None) for target in (account,individual) for command in ('account_grant.assign','account_grant.revoke')]+[(command,app,target,org) for org in orgs for app in ('pts','leave') for target in (account,) for command in ('grant.assign','grant.revoke')]+[('organization_application.configure',app,None,org) for org in orgs for app in ('pts','leave')]:
            scope='organization' if organization else 'platform'
            found=c.execute("SELECT enabled FROM access.operator_authorities WHERE database_login='access_operator' AND command=%s AND scope_kind=%s AND org_id IS NOT DISTINCT FROM %s AND application_id=%s AND target_account_id IS NOT DISTINCT FROM %s",(command,scope,organization,app,target)).fetchall()
            if found:assert all(row[0] for row in found),'fixture_authority_disabled'
            else:c.execute("INSERT INTO access.operator_authorities(id,database_login,command,scope_kind,org_id,application_id,target_account_id,enabled,created_by,updated_by) VALUES(%s,'access_operator',%s,%s,%s,%s,%s,true,%s,%s)",(uuid.uuid4(),command,scope,organization,app,target,executor,executor))
    import access_operator
    def provision(command,payload,org=None):
        guard()
        envelope={'schema_version':1,'operation_id':str(uuid.uuid4()),'command':command,'scope':{'kind':'organization','org_id':org} if org else {'kind':'platform'},'payload':payload,'reason_code':'synthetic_fixture','evidence_ref':'fixture:e1-launcher'}
        engine=create_engine(urls['access_operator'],hide_parameters=True)
        try:
            with engine.connect() as connection:result=access_operator.execute(connection,json.dumps(envelope).encode())
        finally:engine.dispose()
        receipts.append({'input':envelope,'receipt':json.loads(json.dumps(asdict(result),default=str))})
        write_new_private_json(private/('receipt-'+str(len(receipts))+'.json'),receipts[-1])
        return result
    def app_enabled(enabled):
        with psycopg.connect(raw(urls['admin'])) as c:revision=c.execute("SELECT revision FROM access.applications WHERE app_id='pts'").fetchone()[0]
        provision('application.set_enabled',{'app_id':'pts','enabled':enabled,'expected_revision':str(revision)})
    def account_grant(target,assign=True):
        with psycopg.connect(raw(urls['admin'])) as c:row=c.execute("SELECT id,revision FROM access.account_grants WHERE account_id=%s AND permission='pts.poetry.read'",(target,)).fetchone()
        payload={'account_id':target,'permission':'pts.poetry.read'}
        payload.update({'grant_id':str(row[0]),'expected_revision':str(row[1])} if row else {'expected_absent':True})
        return provision('account_grant.assign' if assign else 'account_grant.revoke',payload)
    app_enabled(True);account_grant(individual)
    tokens={}
    with httpx.Client(timeout=10,trust_env=False) as client:
        for label in ('account','same_person','missing_person'):
            subject=auth['subjects'][label];assert subject['email'].endswith('@example.invalid'),'synthetic_subject_required'
            response=client.post('http://127.0.0.1:55581/auth/v1/token?grant_type=password',headers={'apikey':auth['anon_key']},json={'email':subject['email'],'password':subject['password']})
            assert response.status_code==200 and response.json()['user']['id']==subject['id'],'provider_signin_failed'
            tokens[label]=response.json()['access_token']
    def start(path,python,environment,label):
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        log=open(out/(label+'.log'),'xb');logs.append(log)
        process=subprocess.Popen([str(python),'-B','-m','uvicorn','main:app','--host','127.0.0.1','--port',str(port),'--no-access-log','--log-level','critical'],cwd=path,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8',**environment},stdout=log,stderr=log);processes.append(process)
        origin='http://127.0.0.1:'+str(port)
        with httpx.Client(timeout=1,trust_env=False) as client:
            for _ in range(120):
                assert process.poll() is None,'runtime_start_failed'
                try:
                    if client.get(origin+'/health').status_code==200:return origin
                except httpx.ConnectError:time.sleep(.05)
        raise AssertionError('runtime_health_timeout')
    key=secrets.token_urlsafe(32);other_key=secrets.token_urlsafe(32)
    try:
        access=start(ROOT/'services/access',sys.executable,{'ACCESS_DATABASE_URL':urls['runtime'],'CAPABILITY_ACCESS_DATABASE_URL':urls['runtime'],'DIRECTORY_SERVICE_KEY':key,'REFERENCE_SERVICE_KEY':other_key,'SUPABASE_URL':'http://127.0.0.1:55581','SUPABASE_ANON_KEY':auth['anon_key']},'access')
        python=bundle/'python/bin/python3.15'
        environment={'PYTHONPATH':str(bundle/'site-packages'),'ACCESS_URL':access,'DIRECTORY_SERVICE_KEY':key,'APP_URL_PTS':'http://localhost:5179','APP_URL_SCRIBESWELL':'http://localhost:5174','APP_URL_LEAVE':'http://localhost:5180','APP_PUBLISH_LEAVE':'true'}
        directory=start(bundle/'owner-code',python,environment,'packaged-directory')
        hidden=start(bundle/'owner-code',python,{**environment,'APP_PUBLISH_LEAVE':'false'},'unpublished-directory')
        wrong=start(bundle/'owner-code',python,{**environment,'DIRECTORY_SERVICE_KEY':other_key},'wrong-caller-directory')
        with httpx.Client(timeout=10,trust_env=False) as client:
            def listing(label='same_person',origin=directory):
                response=client.get(origin+'/api/v2/me/apps',headers={'Authorization':'Bearer '+tokens[label]})
                check('private-no-store-'+str(len(checks)),response.headers.get('cache-control')=='private, no-store')
                assert response.status_code==200,'discovery_status_failed'
                return response.json()
            check('anonymous',client.get(directory+'/api/v2/me/apps').json()=={'apps':[],'protected_access_status':'sign_in_required'})
            check('account-only-pts-and-scribeswell',[a['id'] for a in listing()['apps']]==['pts','scribeswell'])
            denied_account=client.get(directory+'/api/v2/me/apps',headers={'Authorization':'Bearer '+tokens['missing_person']})
            check('account-denial-403',denied_account.status_code==403 and denied_account.json()['error_id']=='access_denied')
            current=listing('account');check('organization-leave',any(app['id']=='leave' for app in current['apps']))
            check('publication-filters-leave',all(app['id']!='leave' for app in listing('account',hidden)['apps']))
            response=client.get(directory+'/api/v2/me/apps',headers={'Authorization':'Bearer invalid'})
            check('invalid-token-401',response.status_code==401 and response.json()['error_id']=='authentication_required')
            check('service-isolation-unavailable',listing(origin=wrong)=={'apps':[],'protected_access_status':'unavailable'})
            denied=client.post(access+'/v2/check',headers={'Authorization':'Bearer '+tokens['account'],'X-Service-Key':key},json={'permission':'reference.record.read','authorization_scope':{'kind':'organization','org_id':orgs[0]}})
            check('directory-cannot-check-actions',denied.status_code==403 and denied.json()['error_id']=='service_access_denied')
            legacy=client.get(directory+'/api/me/apps',headers={'Authorization':'Bearer '+tokens['same_person']})
            check('v1-current-filter-shape',set(legacy.json())=={'apps','context'} and [a['id'] for a in legacy.json()['apps']]==['pts','scribeswell'])
            account_grant(individual,False)
            check('revoked-clears-next-check',listing()=={'apps':[],'protected_access_status':'complete'})
            app_enabled(False);app_enabled(True)
            check('reenable-does-not-resurrect-revoked',listing()=={'apps':[],'protected_access_status':'complete'})
            account_grant(individual)
            app_enabled(False);check('global-disable',listing()=={'apps':[],'protected_access_status':'complete'})
            app_enabled(True);check('global-reenable-valid-grant',[a['id'] for a in listing()['apps']]==['pts','scribeswell'])
            # Two scoped PtS entries aggregate to one and only the account variant adds Scribeswell.
            provision('permission.register',{'app_id':'pts','permission':'pts.launcher_fixture.read','scope_kind':'organization','expected_absent':True})
            provision('entry_permission.register',{'app_id':'pts','permission':'pts.launcher_fixture.read','expected_absent':True})
            for org in orgs:
                with psycopg.connect(raw(urls['admin'])) as c:
                    member=c.execute('SELECT id FROM identity.org_member WHERE org_id=%s AND user_id=%s AND deleted_at IS NULL',(org,account)).fetchone()[0]
                    admission=c.execute("SELECT revision FROM access.organization_applications WHERE org_id=%s AND app_id='pts'",(org,)).fetchone()
                provision('organization_application.configure',{'app_id':'pts','enabled':True,**({'expected_revision':str(admission[0])} if admission else {'expected_absent':True})},org)
                provision('grant.assign',{'account_id':account,'membership_id':str(member),'permission':'pts.launcher_fixture.read','expected_absent':True},org)
            organization_apps=listing('account')['apps']
            check('organization-pts-does-not-add-scribeswell','pts' in [a['id'] for a in organization_apps] and 'scribeswell' not in [a['id'] for a in organization_apps])
            account_grant(account)
            mixed=client.get(access+'/v2/applications',headers={'Authorization':'Bearer '+tokens['account'],'X-Service-Key':key}).json()
            check('mixed-canonical-scopes',next(row['eligible_scope_kinds'] for row in mixed['applications'] if row['app_id']=='pts')==['account','organization'])
            check('mixed-deduplicated',len([a for a in listing('account')['apps'] if a['id']=='pts'])==1)
            processes[0].terminate();processes[0].wait(timeout=8)
            started=time.monotonic();check('access-outage',listing()=={'apps':[],'protected_access_status':'unavailable'});check('dependency-budget',time.monotonic()-started<3.5)
            check('catalogue-not-http-exposed',client.get(directory+'/api/apps').status_code==404)
        guard();verifier.verify(ROOT/'services/app-directory',bundle)
        assert before_sources=={str(path.relative_to(ROOT)):digest(path) for path in bound_paths},'native_sources_changed'
        paths=[ROOT/'services/app-directory'/name for name in ('main.py','catalog.py','discovery.py','discovery_config.py','routers/apps.py','schemas/app_schemas.py','pyproject.toml','uv.lock')]
        result={'status':'passed','run_id':RUN,'database':name,'source_fixture_sha256':digest(source),'packaged_provenance_sha256':digest(bundle/'provenance.json'),'checks':checks,'sources':{**before_sources,**{str(path.relative_to(ROOT)):digest(path) for path in paths}},'qualification':'local-synthetic-real-Auth-PostgreSQL-HTTP-only'}
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')

    finally:
        cleanup=[]
        for process in processes:
            forced=False
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=8)
                except subprocess.TimeoutExpired:forced=True;process.kill();process.wait(timeout=3)
            cleanup.append({"exit_code":process.returncode,"forced":forced})
        for log in logs:log.close()
        (out/"cleanup.json").write_text(json.dumps(cleanup,indent=2)+"\n")
        assert all(not item["forced"] for item in cleanup),"forced_runtime_shutdown"
    print(json.dumps({"status":"passed","checks":len(checks),"evidence":str(out/"result.json")}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--bundle',required=True);arguments=parser.parse_args()
    try:main(arguments)
    except Exception as error:
        import traceback
        frames=traceback.extract_tb(error.__traceback__)
        print(json.dumps({'failure_type':type(error).__name__,'source_frames':[{'file':Path(frame.filename).name,'line':frame.lineno} for frame in frames],'code':str(error) if isinstance(error,AssertionError) else getattr(error,'code','native_failure')}))
        raise SystemExit('launcher_native_qualification_failed') from None
