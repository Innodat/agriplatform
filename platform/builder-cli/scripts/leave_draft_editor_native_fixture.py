"""D2-B consumer of existing guarded native startup; never replays D1/D2-A suites."""
import argparse,asyncio,json,os,subprocess,sys,uuid,threading,secrets,copy,platform,shutil
from datetime import datetime,timezone
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from types import SimpleNamespace
import httpx,psycopg
from psycopg.types.json import Jsonb
from sqlalchemy import create_engine
from leave_draft_input_native_fixture import main,raw,private,ROOT
from leave_draft_editor_frontend import production_frontends

def consume(context):
    out=context['out'];args=context['args'];fixture=context['fixture'];targets=context['targets'];orgs=context['orgs'];subjects=context['subjects'];urls=context['urls'];leave_urls=context['leave_urls'];executor=context['executor'];command=context['command'];origins=context['origins'];apis=context['apis'];operate=context['operate']
    # Explicit fixture-only operator authority, on the isolated verified database.
    sys.path.insert(0,str(targets[0]/'api'));import leave_operator
    def type_command(kind,payload):
        body=dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope=dict(kind='organization',org_id=orgs[0]),payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:d2-b')
        async def run():
            async with await psycopg.AsyncConnection.connect(raw(leave_urls['leave_operator'])) as connection:return await leave_operator.execute(connection,json.dumps(body).encode())
        return asyncio.run(run())
    with psycopg.connect(raw(urls['admin'])) as c:
        c.execute('INSERT INTO leave.operator_principal(login_name,executor_actor_id) VALUES(%s,%s)',('leave_operator',executor))
        for kind in ('leave_type.create','leave_type.archive'):c.execute('INSERT INTO leave.operator_authority(login_name,command,org_id) VALUES(%s,%s,%s)',('leave_operator',kind,orgs[0]))
    types=[]
    for index in range(4):
        identity=str(uuid.uuid4());types.append(identity)
        type_command('leave_type.create',dict(type_id=identity,version_id=str(uuid.uuid4()),code='editor_'+str(index),name='Editor type '+str(index),permitted_modes=['full_days','half_day','hours'],effective_from='2020-01-01',effective_to=None,expected_absent=True))
    # Additive route consumes real restricted-role storage and current HTTP owners.
    # Use prepared subject1 in both modes; the final full-mode subject is the denied sentinel.
    opening_checks=[];subject=subjects[1];org=orgs[0];headers={'Authorization':'Bearer '+subject['access_token']}
    with httpx.Client(timeout=13,trust_env=False,headers=headers) as client:
        preparation=client.get(apis[0]+f'/v1/organizations/{org}/me/draft-context?draft_context_version=1');assert preparation.status_code==200
        started=client.post(apis[0]+f'/v1/organizations/{org}/me/draft/start',json={'operation_id':str(uuid.uuid4()),'expected_scope_generation':preparation.json()['scope_generation']});assert started.status_code==200
        target=started.json()['result']['draft_id'];path=f'/v1/organizations/{org}/drafts/{target}'
        for api in apis:
            opened=client.get(api+path+'/editor');legacy=client.get(api+path);assert opened.status_code==legacy.status_code==200 and opened.json()['draft']==legacy.json()
            assert opened.json()['context']['active_draft']=={'draft_id':target,'revision':legacy.json()['revision']}
            assert client.get(api+f'/v1/organizations/{org}/me/draft-context').json()['status']=='ready'
            assert client.get(api+path+'/editor?selected_type_id='+types[0]).status_code==422
            assert client.get(api+path+'/editor?x=1&x=1').status_code==422
            other=client.get(api+path+'/editor',headers={'Authorization':'Bearer '+subjects[0]['access_token']});assert other.status_code==404 and set(other.json())=={'error_id','error','details'}
            other=client.get(api+f'/v1/organizations/{orgs[1]}/drafts/{target}/editor');assert other.status_code==404 and 'input' not in other.text
        opening_checks.append('maintained-fresh-restricted-role-opening-previous-read-context-compatible-and-cross-employment-organization-refusal')
        for index,owner in enumerate(targets):
            snapshot_input=out/f'editor-opening-snapshot-{index}-private.json';snapshot_result=out/f'editor-opening-snapshot-{index}-result.json'
            private(snapshot_input,dict(api=str(owner/'api'),environment=context['api_env'],org=org,draft=target,subject=subject,writer=apis[1-index],owner=index,result=str(snapshot_result)))
            command('editor-opening-snapshot-'+str(index),[sys.executable,ROOT/'platform/builder-cli/scripts/leave_draft_editor_opening_snapshot.py',snapshot_input],environment={'PYTHONPATH':str(ROOT/'platform/builder-cli/examples/owner-fixtures')})
            snapshot=json.loads(snapshot_result.read_text());assert snapshot['status']=='passed';opening_checks.extend('owner'+str(index)+'-'+check for check in snapshot['checks'])

        extras=sorted(str(uuid.uuid4()) for _ in range(101))
        for index,identity in enumerate(extras):type_command('leave_type.create',dict(type_id=identity,version_id=str(uuid.uuid4()),code='opening_'+str(index),name='Opening selection '+str(index),permitted_modes=['full_days','hours'],effective_from='2020-01-01',effective_to=None,expected_absent=True))
        current=client.get(apis[0]+path).json();input=current['input'];input.update(leave_type_id=extras[-1],duration_mode='hours',note='preserved independent input')
        saved=client.put(apis[0]+path+'/input',json={'operation_id':str(uuid.uuid4()),'expected_revision':current['revision'],'input':input});assert saved.status_code==200
        for api in apis:
            value=client.get(api+path+'/editor').json();assert len(value['choices']['choices'])==100 and value['choices']['next_cursor'] is not None
            assert all(c['type_id']!=extras[-1] for c in value['choices']['choices']) and value['choices']['selected']['choice']['type_id']==extras[-1]
            assert value['draft']['input']==input
        with psycopg.connect(raw(urls['admin'])) as c:
            grant=c.execute("SELECT revision FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.manage' ORDER BY revision DESC LIMIT 1",(org,subject['account'])).fetchone()
            grant_id=c.execute("SELECT id FROM access.grants WHERE org_id=%s AND user_id=%s AND permission='leave.request.own.manage' ORDER BY revision DESC LIMIT 1",(org,subject['account'])).fetchone()[0]
        operate('access','grant.revoke',dict(grant_id=str(grant_id),account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.manage',expected_revision=str(grant[0])),org)
        for api in apis:
            value=client.get(api+path+'/editor').json();assert value['draft']['editability']=={'status':'read_only','reason':'permission_missing'} and value['draft']['input']==input and 'choices' in value
        with psycopg.connect(raw(urls['admin'])) as c:revision=c.execute("SELECT revision FROM access.grants WHERE id=%s",(grant_id,)).fetchone()[0]
        operate('access','grant.assign',dict(account_id=subject['account'],membership_id=subject['memberships'][org],permission='leave.request.own.manage',expected_revision=str(revision)),org)
        with psycopg.connect(raw(urls['admin'])) as c:
            default=c.execute('SELECT default_profile_id FROM leave.organization_settings WHERE org_id=%s',(org,)).fetchone()[0]
            c.execute("SELECT set_config('app.actor_id',%s,true)",(executor,));c.execute('UPDATE leave.organization_settings SET default_profile_id=NULL WHERE org_id=%s',(org,))
        try:
            for api in apis:
                value=client.get(api+path+'/editor').json();assert value['draft']['setup_notices']==[{'code':'work_timezone_missing'}] and value['draft']['input']==input and value['draft']['editability']['status']=='editable'
        finally:
            with psycopg.connect(raw(urls['admin'])) as c:
                c.execute("SELECT set_config('app.actor_id',%s,true)",(executor,));c.execute('UPDATE leave.organization_settings SET default_profile_id=%s WHERE org_id=%s',(default,org))
        opening_checks.append('maintained-fresh-current-readonly-and-missing-timezone-complete-opening-preserves-input')
        for identity in extras:type_command('leave_type.archive',dict(type_id=identity,expected_revision='1'))
        for api in apis:
            value=client.get(api+path+'/editor').json();assert value['choices']['selected']=={'status':'obsolete'} and value['draft']['input']==input
            assert client.get(api+path).json()['revision']==saved.json()['result']['revision'],'opening_must_not_repair_or_write'
        opening_checks.append('maintained-fresh-selected-outside100-page-independent-resolution-obsolete-no-GET-repair-and-exact-input')
    private(out/'editor-opening-http-evidence.json',dict(status='passed',checks=opening_checks,role='leave_runtime',owner_boundaries='actual Access/People HTTP; no cross-owner application database reads',response_payloads_logged=False));fixture.checks.extend(opening_checks)
    def scope(c,subject=subjects[0]):c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.employment_id',%s,true),set_config('app.mode','own_write',true)",(orgs[0],subject['actor_id'],subject['employments'][orgs[0]]))
    with psycopg.connect(raw(urls['admin'])) as c:postgresql_version=c.execute('SELECT version()').fetchone()[0]
    def action(body):
        kind=body['action'];org=orgs[0];subject=subjects[0]
        if kind=='refresh_type':
            identity=str(uuid.uuid4())
            type_command('leave_type.create',dict(type_id=identity,version_id=str(uuid.uuid4()),code='refresh_'+uuid.uuid4().hex,name='Temporary refresh option',permitted_modes=['full_days','half_day','hours'],effective_from='2020-01-01',effective_to=None,expected_absent=True))
            return dict(ok=True,type_id=identity)
        if kind=='archive':type_command('leave_type.archive',dict(type_id=body['type_id'],expected_revision='1'));return dict(ok=True)
        if kind=='grant':
            permission=body['permission']
            with psycopg.connect(raw(urls['admin'])) as c:row=c.execute('SELECT id,revision,revoked_at FROM access.grants WHERE org_id=%s AND user_id=%s AND permission=%s ORDER BY revision DESC LIMIT 1',(org,subject['account'],permission)).fetchone()
            if body['enabled']:
                operate('access','grant.assign',dict(account_id=subject['account'],membership_id=subject['memberships'][org],permission=permission,expected_revision=str(row[1])),org)
            else:operate('access','grant.revoke',dict(grant_id=str(row[0]),account_id=subject['account'],membership_id=subject['memberships'][org],permission=permission,expected_revision=str(row[1])),org)
            return dict(ok=True)
        if kind=='close':
            # Fixture-only lifecycle transition; D4 owns the employee discard journey.
            with psycopg.connect(raw(leave_urls['leave_runtime'])) as c:
                scope(c);c.execute("UPDATE leave.draft SET state='discarded',input=NULL,revision=revision+1,discarded_by=%s,discarded_at=statement_timestamp() WHERE org_id=%s AND employment_id=%s AND state='active'",(subject['actor_id'],org,subject['employments'][org]));c.execute('UPDATE leave.draft_scope SET generation=generation+1 WHERE org_id=%s AND employment_id=%s',(org,subject['employments'][org]))
            return dict(ok=True)
        if kind=='scale':return seed_scale(body['employees'])
        raise ValueError('fixture_action_invalid')
    seed_phase={'phase':'not_started'}
    def seed_event(phase,**fields):
        seed_phase.clear();seed_phase.update(phase=phase,**fields)
        with (out/'scale-seed-events.jsonl').open('a') as handle:handle.write(json.dumps(seed_phase)+'\n')
    def safe_failure(error):
        value={**seed_phase,'failure_type':type(error).__name__,'sqlstate':getattr(error,'sqlstate',None)}
        code=getattr(error,'code',None)
        if code in ('access_denied','operation_conflict','operation_verification_unavailable','operation_unavailable','command_invalid'):value['error_id']=code
        return value
    def seed_scale(count):
        assert count in (500,1000)
        seed_event('ensure-active-draft',employees=count)
        subject=subjects[0];headers={'Authorization':'Bearer '+subject['access_token']}
        observed=httpx.get(apis[0]+f'/v1/organizations/{orgs[0]}/me/draft-context?draft_context_version=1',headers=headers,timeout=12,trust_env=False);assert observed.status_code==200
        started=httpx.post(apis[0]+f'/v1/organizations/{orgs[0]}/me/draft/start',headers=headers,json={'operation_id':str(uuid.uuid4()),'expected_scope_generation':observed.json()['scope_generation']},timeout=13,trust_env=False);assert started.status_code==200
        with psycopg.connect(raw(urls['admin'])) as c:actual=c.execute('SELECT count(*) FROM people.employment WHERE org_id=%s',(orgs[0],)).fetchone()[0]
        assert actual<=count,'scale_already_exceeded'
        employment_commands=[]
        seed_event('provision-owned-people',employees=count,existing_employees=actual)
        for index in range(count-actual):
            employment,person=str(uuid.uuid4()),str(uuid.uuid4())
            # Existing Identity person authority creates a real accountless person.
            # People then observes it through actual Access HTTP before owned writes.
            operate('identity','person.create',dict(person_id=person,expected_absent=True))
            with psycopg.connect(raw(urls['admin'])) as c:
                for kind in ('employment.create','employment.period_add'):c.execute('INSERT INTO people.operator_authority(id,login_name,command,org_id,person_id) VALUES(%s,%s,%s,%s,%s)',(uuid.uuid4(),'people_operator',kind,orgs[0],person))
            for kind,payload in [('employment.create',dict(employment_id=employment,person_id=person,expected_absent=True)),('employment.period_add',dict(employment_id=employment,period_id=str(uuid.uuid4()),start_date='2020-01-01',end_date=None,expected_revision='1'))]:employment_commands.append(dict(schema_version=1,operation_id=str(uuid.uuid4()),command=kind,scope={'kind':'organization','org_id':orgs[0]},payload=payload,reason_code='synthetic_fixture',evidence_ref='fixture:d2-b-scale'))
            if (index+1)%100==0:seed_event('provision-owned-people',employees=count,prepared_employees=index+1)
        if employment_commands:
            seed_event('execute-owned-people-http',employees=count,commands=len(employment_commands))
            provision_file=out/f'scale-{count}-people-commands-private.json'
            private(provision_file,dict(commands=employment_commands,url=raw(urls['people_operator']),access=context['access'],key=context['setup_key']))
            command('scale-'+str(count)+'-people-provision',[sys.executable,context['provisioning'],provision_file],timeout=600)
        with psycopg.connect(raw(urls['admin'])) as c:
            seed_event('seed-leave-scopes-and-drafts',employees=count)
            c.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true)",(orgs[0],executor))
            c.execute('INSERT INTO leave.draft_scope(org_id,employment_id,generation) SELECT org_id,id,0 FROM people.employment WHERE org_id=%s ON CONFLICT DO NOTHING',(orgs[0],))
            current=c.execute("SELECT input FROM leave.draft WHERE org_id=%s AND state='active' LIMIT 1",(orgs[0],)).fetchone();assert current
            c.execute("INSERT INTO leave.draft(id,org_id,employment_id,revision,state,input) SELECT gen_random_uuid(),s.org_id,s.employment_id,1,'active',%s FROM leave.draft_scope s WHERE s.org_id=%s AND NOT EXISTS(SELECT 1 FROM leave.draft d WHERE d.org_id=s.org_id AND d.employment_id=s.employment_id AND d.state='active')",(Jsonb(current[0]),orgs[0]))
            seed_event('seed-retained-outcomes',employees=count)
            # Synthetic retained history is declared; it is not100,000 HTTP commands.
            base=c.execute('SELECT org_id,actor_id,employment_id,draft_id,command,command_version,fingerprint_algorithm,fingerprint_version,fingerprint,committed_revision,result,observation,created_by,created_at FROM leave.operation_receipt WHERE org_id=%s ORDER BY created_at LIMIT 1',(orgs[0],)).fetchone();assert base
            c.execute("SELECT set_config('app.actor_id',%s,true)",(str(base[1]),))
            missing=max(0,100000-c.execute('SELECT count(*) FROM leave.operation_receipt WHERE org_id=%s',(orgs[0],)).fetchone()[0])
            c.execute('''INSERT INTO leave.operation_receipt(org_id,actor_id,operation_id,employment_id,draft_id,command,command_version,fingerprint_algorithm,fingerprint_version,fingerprint,committed_revision,result,observation,created_by,created_at)
              SELECT %s,%s,gen_random_uuid(),%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s FROM generate_series(1,%s)''',(*base[:10],Jsonb(base[10]),Jsonb(base[11]),*base[12:],missing))
            employees=c.execute('SELECT count(*) FROM people.employment WHERE org_id=%s',(orgs[0],)).fetchone()[0];history=c.execute('SELECT count(*) FROM leave.operation_receipt WHERE org_id=%s',(orgs[0],)).fetchone()[0]
            scopes=c.execute('SELECT count(*) FROM leave.draft_scope WHERE org_id=%s',(orgs[0],)).fetchone()[0];active=c.execute("SELECT count(*) FROM leave.draft WHERE org_id=%s AND state='active'",(orgs[0],)).fetchone()[0]
            assert employees==count and scopes==count and active==count and history>=100000
        seed_event('scale-seed-complete',employees=employees,retained_outcomes=history,scopes=scopes,active_drafts=active)
        return dict(employees=employees,retained_outcomes=history,scopes=scopes,active_drafts=active,people_provisioning='Identity person.create plus People employment.create/period_add with actual Access reference HTTP; production guards retained',history_distribution='synthetic copies of one valid compact observation/result across randomized operation identities; no claim of100000 executed HTTP commands')
    if args.scale_seed_smoke:
        smoke={'status':'incomplete','scope':'actual scale-seed-only; no browser matrix or workload latency qualification','scales':[]}
        try:
            for count in (500,1000):smoke['scales'].append(seed_scale(count))
            smoke['status']='passed';fixture.checks.append('actual-500-1000-employees-scopes-active-drafts-and-100000-retained-outcomes-owner-command-seed')
        except Exception as error:smoke.update(status='failed',failure=safe_failure(error));raise
        finally:(out/'scale-seed-smoke-result.json').write_text(json.dumps(smoke,indent=2)+'\n')
        return
    memory={}
    for line in Path('/proc/meminfo').read_text().splitlines():
        name,value=line.split(':',1)
        if name in ('MemTotal','MemAvailable','SwapTotal','SwapFree'):memory[name+'_bytes']=int(value.strip().split()[0])*1024
    cpu_model=next((line.split(':',1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines() if line.startswith('model name')),None)
    disks={}
    for name,path in [('linux',ROOT),('windows_backing_drive',Path('/mnt/c'))]:
        try:
            value=shutil.disk_usage(path);disks[name]=dict(total_bytes=value.total,free_bytes=value.free)
        except OSError as error:disks[name]=dict(status='unavailable',failure_type=type(error).__name__)
    machine=dict(observed_at=datetime.now(timezone.utc).isoformat(),os=platform.system(),release=platform.release(),architecture=platform.machine(),logical_cpus=os.cpu_count(),affinity_cpus=len(os.sched_getaffinity(0)),cpu_model=cpu_model,memory=memory,load_average=os.getloadavg(),disks=disks)
    private(out/'machine-observation.json',machine)
    provider_resources=json.loads(fixture.docker('inspect','--format','{"nano_cpus":{{.HostConfig.NanoCpus}},"memory_bytes":{{.HostConfig.Memory}},"pids_limit":{{.HostConfig.PidsLimit}},"image_id":{{json .Image}}}',context['frame']['container']))
    from sqlalchemy.engine import make_url
    selected_pg=make_url(urls['admin']);running_ids=fixture.docker('ps','-q').split();running_containers=json.loads(fixture.docker('inspect',*running_ids))if running_ids else[]
    pg_matches=[item for item in running_containers if selected_pg.host in ('127.0.0.1','localhost')and any(binding.get('HostPort')==str(selected_pg.port)for bindings in item['NetworkSettings']['Ports'].values()for binding in(bindings or[]))]
    pg_resources={'status':'unmatched_connection_target','host':selected_pg.host,'port':selected_pg.port}
    if len(pg_matches)==1:
        item=pg_matches[0];pg_resources=dict(status='matched_admin_connection_published_port',container_id=item['Id'],image_id=item['Image'],nano_cpus=item['HostConfig']['NanoCpus'],memory_bytes=item['HostConfig']['Memory'])
    provider_inspection=json.loads(fixture.docker('inspect',context['frame']['container']))[0]
    provider_resources['pool_environment']={name:value for item in provider_inspection['Config']['Env'] for name,_,value in [item.partition('=')] if name in ('GOTRUE_DB_MAX_POOL_SIZE','GOTRUE_DB_MAX_IDLE_POOL_SIZE','GOTRUE_DB_MAX_CONN_PERCENTAGE','GOTRUE_DB_CONN_MAX_LIFETIME','GOTRUE_DB_CONN_MAX_IDLE_TIME')}
    control_key=secrets.token_urlsafe(32)
    class Control(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            if self.headers.get('X-Fixture-Key')!=control_key:self.send_error(403);return
            try:value=action(json.loads(self.rfile.read(int(self.headers['Content-Length']))));data=json.dumps(value).encode();self.send_response(200);self.end_headers();self.wfile.write(data)
            except Exception as error:
                failure=safe_failure(error)
                (out/'fixture-control-failure.json').write_text(json.dumps(failure,indent=2)+'\n')
                data=json.dumps({'error_id':'fixture_action_failed',**failure}).encode();self.send_response(500);self.end_headers();self.wfile.write(data)
    control=ThreadingHTTPServer(('127.0.0.1',0),Control);thread=threading.Thread(target=control.serve_forever,daemon=True);thread.start()
    directory=context['start'](ROOT/'services/app-directory',dict(ACCESS_URL=context['access'],DIRECTORY_SERVICE_KEY=context['directory_key'],APP_PUBLISH_LEAVE='true',APP_URL_LEAVE=(context['production_origins'][0]if context['production_origins']else origins[0])+'/',CORS_ORIGINS=json.dumps(origins+context['production_origins']),SUPABASE_URL=context['auth'],SUPABASE_ANON_KEY=context['access_env']['SUPABASE_ANON_KEY']),'editor-directory')
    try:
        for index,target in enumerate(targets):
            config=out/('editor-vite-'+str(index)+'.mjs');config.write_text('import base from '+json.dumps(str(target/'web/vite.config.ts'))+';import {mergeConfig} from '+json.dumps(str(target/'web/node_modules/vite/dist/node/index.js'))+';export default mergeConfig(await base({command:"serve",mode:"development"}),{root:'+json.dumps(str(target/'web'))+',server:{port:'+origins[index].rsplit(':',1)[1]+',proxy:{"/api":{target:'+json.dumps(apis[index])+',rewrite:path=>path.slice(4)}}}});')
            log=open(out/('editor-vite-'+str(index)+'.log'),'xb');process=subprocess.Popen([args.node,target/'web/node_modules/vite/bin/vite.js','--config',config],cwd=target/'web',env={'PATH':str(Path(args.node).parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':context['auth'],'VITE_LEAVE_AUTH_ANON_KEY':context['access_env']['SUPABASE_ANON_KEY'],'VITE_LEAVE_DIRECTORY_ORIGIN':directory},stdout=log,stderr=log);fixture.processes.append((process,log));fixture.wait(origins[index],'/')
        assets=production_frontends(targets,args.node,out,context['production_origins'],apis,context['auth'],context['access_env']['SUPABASE_ANON_KEY'],directory,lambda process,log:fixture.processes.append((process,log)))if args.performance else[]
        private(out/'editor-browser-private.json',dict(performance_origins=context['production_origins'],production_assets=assets,origins=origins,subjects=subjects[:20],orgs=orgs,auth_url=context['auth'],anon_key=context['access_env']['SUPABASE_ANON_KEY'],types=types,control='http://127.0.0.1:'+str(control.server_port),control_key=control_key,result=str(out/'editor-browser-result.json'),performance=args.performance,workload_probe=args.workload_probe,environment={'machine_current_run':machine,'provider_resources':provider_resources,'diagnostic_reuse_verified_context':args.probe_reuse_ssl_context,'machine_observation':str(ROOT/'.local/e1-d2-b/20261108T101906Z/machine-observation.json'),'postgresql_resources':pg_resources,'postgresql_version':postgresql_version,'api_processes':2,'access_processes':1,'people_processes':1,'directory_processes':1,'auth_proxy_processes':1,'vite_development_processes':2,'production_preview_processes':2 if args.performance else 0,'production_assets':assets,'leave_people_pool':'SQLAlchemy NullPool / fresh Psycopg connections','access_pool':'Measured capability/organization-context and current-session paths use dedicated unpooled Psycopg connections; legacy SQLAlchemy engines do not serve these paths','higher_concurrency_headroom':'not measured; twenty editors is the approved provisional baseline, not a capacity claim'}))
        command('editor-browser',[args.node,ROOT/'platform/builder-cli/scripts/leave-editor-browser.ts',out/'editor-browser-private.json'],timeout=3600)
        fixture.checks.extend(json.loads((out/'editor-browser-result.json').read_text())['checks'])
        private(out/'editor-provisioning-private.json',dict(subjects=subjects,urls=urls,leave_urls=leave_urls,database=context['frame']['database']))
    finally:control.shutdown();control.server_close();thread.join(timeout=5)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('output','first','second','node','uv','cache'):parser.add_argument('--'+name,required=True)
    parser.add_argument('--probe-provider-pool',type=int,choices=(20,),default=None);parser.add_argument('--probe-provider-cpus',type=int,choices=(1,2),default=1);parser.add_argument('--probe-reuse-ssl-context',action='store_true');parser.add_argument('--performance',action='store_true');parser.add_argument('--scale-seed-smoke',action='store_true');parser.add_argument('--workload-probe',action='store_true');args=parser.parse_args();args.provider_pool_size=args.probe_provider_pool if args.probe_provider_pool is not None else 20;args.performance=args.performance or args.workload_probe;args.previous=args.second;args.interruptions_only=False;args.consumer_scope='D2-B actual scale-seed smoke' if args.scale_seed_smoke else 'D2-B browser consumer'
    if (args.probe_reuse_ssl_context or args.probe_provider_cpus!=1 or args.probe_provider_pool is not None) and not args.workload_probe:parser.error('--probe-reuse-ssl-context and --probe-provider-cpus require --workload-probe')
    main(args,consume)
