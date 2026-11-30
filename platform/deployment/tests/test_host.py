import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).parents[1]))
spec=importlib.util.spec_from_file_location('host',Path(__file__).parents[1]/'host-release.py');host=importlib.util.module_from_spec(spec);spec.loader.exec_module(host)
import content_policy_fixture
# Native UID custody is external; retain all actual descriptor/schema checks in unit fixtures.
host.validate_content_policy=content_policy_fixture.validate
class Host(unittest.TestCase):
 def setup_target(self,root):
  env=root/'env';env.mkdir();manifests=host.load_manifests();project='https://stage.supabase.co';site='https://stage.test'
  # Synthetic complete account/file inputs exercise later release guards.
  next(m for m in manifests if m['id']=='pts')['content_read_contract']='owned-private-stream-v2'
  self.release_manifests=manifests
  for m in manifests:
   values=m['smoke_env'].copy()
   for field,role in m.get('database_roles',{}).items():values[field]=f'postgresql+psycopg://{role}:literal$dollar@db.stage.supabase.co/postgres?sslmode=require'
   if 'SUPABASE_URL' in values:values['SUPABASE_URL']=project
   if 'CONTENT_S3_ENDPOINT' in values:values['CONTENT_S3_ENDPOINT']=project+'/storage/v1/s3'
   if 'CORS_ORIGINS' in values:values['CORS_ORIGINS']=json.dumps([site])
   if 'PTS_CORS_ORIGINS' in values:values['PTS_CORS_ORIGINS']=site
   if m['id']=='pts':values.update(PTS_FILE_ORIGIN='https://files.pts.stage.test',PTS_FILE_FRONTEND_ORIGIN=site,PTS_CURRENT_SESSION_SERVICE_KEY='fixture-current-session-key-00000001')
   if m['id']=='access':
    values.update(PTS_CURRENT_SESSION_SERVICE_KEY='fixture-current-session-key-00000001',IDENTITY_CURRENT_SESSION_AUTH_URL=project+'/auth/v1',IDENTITY_CURRENT_SESSION_ISSUER=project+'/auth/v1',IDENTITY_CURRENT_SESSION_AUDIENCE='authenticated',IDENTITY_CURRENT_SESSION_POLICY='supabase-auth-2.197.0-default',IDENTITY_CURRENT_SESSION_DATABASE_URL='postgresql+psycopg://identity_current_session_runtime:fixture@db.stage.supabase.co/postgres?sslmode=require')
   path=env/m['env_file'];path.write_text(''.join(k+'='+v+'\n' for k,v in values.items()));path.chmod(0o600)
  content_policy_fixture.prepare(env)
  registry=json.loads((host.ROOT/'platform/deployment/registry.json').read_text())
  migrations={m['migration']['owner']:m['migration'] for m in manifests if 'migration' in m}
  for group in registry['migration_groups']:
   values={'SUPABASE_URL':project}
   for owner in group['owners']:
    migration=migrations[owner];values[migration['url_env']]=f"postgresql+psycopg://{migration['role']}:fixture@db.stage.supabase.co/postgres?sslmode=require"
   path=env/group['env_file'];path.write_text(''.join(k+'='+v+'\n' for k,v in values.items()));path.chmod(0o600)
  bootstrap={'environment':'staging','supabase_url':project,'schema_fingerprint':host.fingerprint(),'migration_compatibility_fingerprint':host.migration_fingerprint(),**{key:True for key in ['initial_schema_verified','previous_version_compatible','recovery_verified','auth_storage_verified']},'approval_reference':'approved test evidence'}
  (root/'bootstrap.json').write_text(json.dumps(bootstrap));config={'environment':'staging','state_dir':str(root/'state'),'env_dir':str(env),'site':site,'api':'https://api.stage.test','supabase_url':project,'bootstrap_evidence':str(root/'bootstrap.json'),'cert':'fixture','key':'fixture','file_origins':{'pts':{'origin':'https://files.pts.stage.test','frontend_origin':site,'cert':'/external/files.pem','key':'/external/files.key'}}}
  (root/'config.json').write_text(json.dumps(config));public={**{key:config[key] for key in ['environment','site','api','supabase_url']},'pts_file_origin':config['file_origins']['pts']['origin']};(root/'public.json').write_text(json.dumps(public))
  (root/'images.json').write_text(json.dumps({'sha':'a'*40,'images':{id:'fixture@sha256:'+'0'*64 for id in [m['id'] for m in manifests]+[g['id'] for g in registry['migration_groups']]}}))
  return config,public,manifests
 def test_versioned_production_bootstrap_keeps_existing_evidence_checks(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   config,public,manifests=self.setup_target(root)
   config['environment']=public['environment']='production'
   evidence=Path(config.pop('bootstrap_evidence'))
   record=json.loads(evidence.read_text())
   record['environment']='production'
   evidence.write_text(json.dumps(record))
   config['shared_release_protocol']={'version':'kdg-gateway-v1','bootstrap_evidence':str(evidence)}
   host.preflight(config,'production',manifests,public)
   record['previous_version_compatible']=False
   evidence.write_text(json.dumps(record))
   with self.assertRaisesRegex(ValueError,'bootstrap/compatibility evidence missing or stale'):
    host.preflight(config,'production',manifests,public)

 def test_shared_release_protocol_rejects_ambiguous_or_invalid_layouts(self):
  valid={'version':'kdg-gateway-v1','bootstrap_evidence':'/external/bootstrap.json'}
  for environment,config in (
      ('production',{'bootstrap_evidence':'/external/legacy.json','shared_release_protocol':valid}),
      ('staging',{'shared_release_protocol':valid}),
      ('production',{'shared_release_protocol':{**valid,'version':'unknown'}}),
      ('production',{'shared_release_protocol':{**valid,'bootstrap_evidence':'relative.json'}}),
      ('production',{'shared_release_protocol':None}),
  ):
   with self.subTest(config=config,environment=environment):
    with self.assertRaisesRegex(ValueError,'shared_release_protocol_invalid'):
     host.release_bootstrap_path(config,environment)

 def test_active_kdg_requires_versioned_layout_before_deployment_effects(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   config,_,_=self.setup_target(root)
   config['environment']='production'
   (root/'config.json').write_text(json.dumps(config))
   state=Path(config['state_dir'])
   state.mkdir()
   (state/'current.json').write_text(json.dumps({'kdg_frontend':[]}))
   with (patch.object(host,'preflight'),patch.object(host,'require_compose'),
         patch.object(host,'execute') as execute):
    with self.assertRaisesRegex(ValueError,'kdg_shared_release_protocol_required'):
     host.deploy('production','a'*40,root/'images.json',root/'config.json',root/'attempt',root/'public.json')
    execute.assert_not_called()
   self.assertFalse((root/'attempt').exists())

 def test_release_config_change_while_waiting_for_lock_blocks_deployment(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   config,_,_=self.setup_target(root)
   def change_config(*args):
    (root/'config.json').write_text(json.dumps({**config,'cert':'replacement fixture'}))
   with (patch.object(host,'preflight'),patch.object(host,'require_compose'),
         patch.object(host.fcntl,'flock',side_effect=change_config),patch.object(host,'execute') as execute):
    with self.assertRaisesRegex(ValueError,'release_target_changed'):
     self.deploy(root)
    execute.assert_not_called()
   self.assertFalse((root/'attempt').exists())

 def test_shared_release_respects_pending_host_maintenance(self):
  for marker in ('maintenance-pending.json','maintenance-forward-pending.json','forward-pending.json'):
   with self.subTest(marker=marker),tempfile.TemporaryDirectory() as directory:
    root=Path(directory)
    config,_,_=self.setup_target(root)
    state=Path(config['state_dir'])
    state.mkdir()
    (state/marker).write_text('{}')
    with (patch.object(host,'preflight'),patch.object(host,'require_compose'),
          patch.object(host,'execute') as execute):
     with self.assertRaisesRegex(ValueError,'shared_release_maintenance_pending'):
      self.deploy(root)
     execute.assert_not_called()
    self.assertFalse((root/'attempt').exists())

 def test_directory_discovery_accepts_matching_dedicated_keys(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);config,public,manifests=self.setup_target(root)
   for name in ('access','directory'):
    path=root/'env'/(name+'.env');values=host.env_values(path)
    values['DIRECTORY_SERVICE_KEY']='synthetic-directory-pair'
    path.write_text(''.join(k+'='+v+'\n' for k,v in values.items()))
   host.preflight(config,'staging',manifests,public)
 def test_directory_discovery_refuses_missing_mismatched_or_reused_keys(self):
  for change in ('missing_access','missing_directory','mismatch','blank','reused'):
   with self.subTest(change=change),tempfile.TemporaryDirectory() as d:
    root=Path(d);config,public,manifests=self.setup_target(root)
    access=host.env_values(root/'env/access.env');directory=host.env_values(root/'env/directory.env')
    access['DIRECTORY_SERVICE_KEY']=directory['DIRECTORY_SERVICE_KEY']='synthetic-directory-pair'
    if change=='missing_access':access.pop('DIRECTORY_SERVICE_KEY')
    elif change=='missing_directory':directory.pop('DIRECTORY_SERVICE_KEY')
    elif change=='mismatch':access['DIRECTORY_SERVICE_KEY']='different-private-key'
    elif change=='blank':access['DIRECTORY_SERVICE_KEY']=directory['DIRECTORY_SERVICE_KEY']='  '
    else:access['DIRECTORY_SERVICE_KEY']=directory['DIRECTORY_SERVICE_KEY']=access['PTS_SERVICE_KEY']
    for name,values in (('access',access),('directory',directory)):
     (root/'env'/(name+'.env')).write_text(''.join(k+'='+v+'\n' for k,v in values.items()))
    with patch.object(host,'execute') as execute,patch.object(host,'render') as render,patch.object(host,'require_compose') as compose:
     with self.assertRaises(ValueError):host.preflight(config,'staging',manifests,public)
     execute.assert_not_called();render.assert_not_called();compose.assert_not_called()
 def studies_target(self,root):
  config,public,manifests=self.setup_target(root)
  access=next(m for m in manifests if m['id']=='access')
  path=host.ROOT/'services/access/studies_readiness.py'
  spec=importlib.util.spec_from_file_location('host_studies_readiness_test',path)
  module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  artifact={'schema_version':2,'release_id':'synthetic-host-release','identity_revision':'identity_0026','access_revision':'access_0019','service_actor_id':'11111111-1111-4111-8111-111111111111','runtime_sources':module.runtime_hashes(),'qualification_sha256':'a'*64,'profile_hook_qualified':True,'live_provider_qualified':True}
  values=host.env_values(root/'env/access.env')
  values.update(SCRIBESWELL_SERVICE_KEY='synthetic-studies',STUDIES_READINESS_JSON=json.dumps(artifact))
  for field,role in access['studies_enrollment']['database_roles'].items():values[field]=f'postgresql+psycopg://{role}:fixture@db.stage.supabase.co/postgres?sslmode=require'
  return config,public,manifests,values
 def test_studies_enabled_actual_preflight_accepts_prepared_inputs(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);config,public,manifests,values=self.studies_target(root)
   (root/'env/access.env').write_text(''.join(k+'='+v+'\n' for k,v in values.items()))
   host.preflight(config,'staging',manifests,public)
 def test_studies_preflight_refuses_before_release_effects(self):
  fields=('STUDIES_ACCESS_DATABASE_URL','STUDIES_IDENTITY_DATABASE_URL','STUDIES_IDENTITY_SETUP_DATABASE_URL')
  changes=[('missing',name) for name in (*fields,'SCRIBESWELL_SERVICE_KEY','STUDIES_READINESS_JSON')]+[('role',name) for name in fields]+[('project',name) for name in fields]+[('stale','STUDIES_READINESS_JSON')]
  for change,name in changes:
   with self.subTest(change=change,name=name),tempfile.TemporaryDirectory() as d:
    root=Path(d);config,public,manifests,values=self.studies_target(root)
    if change=='missing':values.pop(name)
    elif change=='role':values[name]=values[name].replace(values[name].split('//')[1].split(':')[0],'wrong_runtime')
    elif change=='project':values[name]=values[name].replace('db.stage.supabase.co','db.other.supabase.co')
    else:
     artifact=json.loads(values[name]);artifact['runtime_sources']={};values[name]=json.dumps(artifact)
    (root/'env/access.env').write_text(''.join(k+'='+v+'\n' for k,v in values.items()))
    with patch.object(host,'execute') as execute,patch.object(host,'render') as render,patch.object(host,'require_compose') as compose:
     with self.assertRaises(ValueError):self.deploy(root)
     execute.assert_not_called();render.assert_not_called();compose.assert_not_called()
 def migration_report(self,command,report):
  evidence=Path(command[command.index('-v')+1].removesuffix(':/evidence'))
  (evidence/'migrations.json').write_text(report if isinstance(report,str) else json.dumps(report))
 def deploy(self,root):
  original_execute=host.execute;self.identity_checks=[]
  def execute(command,**kwargs):
   if '/srv/file_cleanup_preflight.py' in command:
    self.identity_checks.append(command)
    inputs=host.env_values(Path(command[command.index('--env-file')+1]))
    self.assertEqual(set(inputs),{'IDENTITY_CURRENT_SESSION_DATABASE_URL'})
    if getattr(self,'fail_identity_cleanup',False):raise RuntimeError('identity_file_cleanup_prerequisite_failed')
    return
   return original_execute(command,**kwargs)
  with patch.object(host,'load_manifests',return_value=self.release_manifests),patch.object(host,'execute',side_effect=execute):
   return host.deploy('staging','a'*40,root/'images.json',root/'config.json',root/'attempt',root/'public.json')
 def test_missing_identity_cleanup_prerequisite_blocks_before_migrations_and_activation(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);self.fail_identity_cleanup=True;calls=[]
   with patch.object(host,'require_compose'),patch.object(host,'render') as render,patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=lambda command,**kwargs:calls.append(command)),patch.object(host.subprocess,'check_output',return_value=''):
    with self.assertRaisesRegex(RuntimeError,'identity_file_cleanup_prerequisite_failed'):self.deploy(root)
   self.assertEqual(len(self.identity_checks),1);command=self.identity_checks[0]
   self.assertIn('--read-only',command);self.assertIn('no-new-privileges:true',command)
   self.assertNotIn('-v',command);self.assertFalse(any(c[:2]==['docker','run'] for c in calls));render.assert_not_called()
   report=json.loads((root/'attempt/evidence.json').read_text());self.assertFalse(report['activated'])
   self.assertTrue(all(item['status']=='not_attempted' for item in report['migrations'].values()))
 def success_report(self,command):
  if Path(command[command.index('--env-file')+1]).name!='scribeswell-migrations.env':return {'complete':True,'owners':{}}
  contract=host.scribeswell_contract();expected=contract.from_environ(host.env_values(Path(command[command.index('--env-file')+1])))
  proof=contract.evidence(expected)
  return {'complete':True,'owners':{'scribeswell':{'status':'succeeded','before':'scribeswell_0003','after':'scribeswell_0003','requested_validation':proof,'validation':proof}}}
 def test_scribeswell_revision_only_success_blocks_activation(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);calls=[]
   def execute(command,**kwargs):
    if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
    calls.append(command)
    if command[:2]==['docker','run']:
     self.migration_report(command,{'complete':True,'owners':{'scribeswell':{'status':'succeeded','before':'scribeswell_0003','after':'scribeswell_0003'}}})
   def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
   with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value=''),patch.object(host,'supervisor_events',return_value={}):
    with self.assertRaisesRegex(ValueError,'migration failed'):self.deploy(root)
   report=json.loads((root/'attempt/evidence.json').read_text())
   self.assertFalse(report['activated'])
   self.assertEqual(report['migrations']['pts-owned']['status'],'succeeded')
   self.assertEqual(report['migrations']['scribeswell-owned']['status'],'failed')
   self.assertFalse(any(c[:2]==['docker','compose'] for c in calls))
 def test_private_migration_evidence_is_validated_before_activation(self):
  valid={'complete':True,'owner':'scribeswell_studies','before':'scribeswell_studies_0008','after':'scribeswell_studies_0009','recovery':'forward-only'}
  cases=[('actual',json.dumps(valid)),('repeat',json.dumps(valid|{'before':'scribeswell_studies_0009'})),('fresh',json.dumps(valid|{'before':None})),
   ('missing',None),('old',json.dumps({key:value for key,value in (valid|{'after':'scribeswell_studies_0001'}).items() if key!='before'})),
   ('wrong-target',json.dumps(valid|{'after':'scribeswell_studies_0008'})),('foreign',json.dumps(valid|{'owner':'foreign'})),
   ('unknown-before',json.dumps(valid|{'before':'unknown'})),('missing-before',json.dumps({key:value for key,value in valid.items() if key!='before'})),
   ('duplicate',json.dumps(valid)[:-1]+',"after":"scribeswell_studies_0009"}'),('malformed','not-json'),('oversized',' '*4097+json.dumps(valid)),
   ('unsafe',json.dumps(valid|{'unsafe':'secret-child-payload'})),('failed',json.dumps({'complete':False,'code':'scribeswell_studies_migration_failed'}))]
  for name,payload in cases:
   with self.subTest(report=name),tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);calls=[]
    path=root/'env/scribeswell-migrations.env'
    path.write_text(path.read_text()+'SCRIBESWELL_STUDIES_MIGRATION_ENABLED=true\nSCRIBESWELL_STUDIES_MIGRATION_DATABASE_URL=postgresql+psycopg://scribeswell_studies_migrator:fixture@db.stage.supabase.co/postgres?sslmode=require\n')
    def execute(command,**kwargs):
     if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
     calls.append(command)
     if command[:2]==['docker','run']:
      self.migration_report(command,self.success_report(command))
      if Path(command[command.index('--env-file')+1]).name=='scribeswell-migrations.env' and payload is not None:
       evidence=Path(command[command.index('-v')+1].removesuffix(':/evidence'))
       (evidence/'studies-migrations.json').write_text(payload)
     if command[:2]==['docker','compose']:
      observed=json.loads((root/'attempt/evidence.json').read_text())
      self.assertEqual(observed['migrations']['scribeswell-owned']['private_detail'],json.loads(payload))
    def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
    success=name in ('actual','repeat','fresh')
    with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value=''),patch.object(host,'supervisor_events',return_value={}):
     if success:self.deploy(root)
     else:
      with self.assertRaisesRegex(ValueError,'migration failed'):self.deploy(root)
    report=json.loads((root/'attempt/evidence.json').read_text())
    self.assertEqual(report['activated'],success)
    self.assertEqual(any(command[:2]==['docker','compose'] for command in calls),success)
    self.assertEqual(report['migrations']['scribeswell-owned']['private_detail'],json.loads(payload) if success else None)
    self.assertNotIn('secret-child-payload',json.dumps(report))
    if not success:self.assertFalse((root/'state/release-pending.json').exists())
 def test_catalogue_reference_enters_migration_compatibility_fingerprint(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);app=root/'app';app.mkdir();(app/'alembic.ini').write_text('[alembic]')
   migrations=app/'migrations';migrations.mkdir();(migrations/'env.py').write_text('guard = True')
   reference=migrations/'reference.json';reference.write_text('{"schema":"original"}')
   registry=root/'platform/deployment/registry.json';registry.parent.mkdir(parents=True);registry.write_text('{"migration_groups":[]}')
   with patch.object(host,'ROOT',root),patch.object(host,'load_manifests',return_value=[{'migration':{'config':'app/alembic.ini'}}]):
    before=host.migration_fingerprint();reference.write_text('{"schema":"changed"}')
    self.assertNotEqual(before,host.migration_fingerprint())
 def test_migration_image_inputs_enter_compatibility_fingerprint(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);deployment=root/'platform/deployment';deployment.mkdir(parents=True)
   paths=['app/Migrations.Dockerfile','app/migrate.py','app/database.py','app/requirements.txt','platform/deployment/target_contract.py']
   for name in paths:
    source=root/name;source.parent.mkdir(parents=True,exist_ok=True);source.write_text('original')
   (deployment/'registry.json').write_text(json.dumps({'migration_groups':[{'dockerfile':paths[0],'compatibility_inputs':paths[1:]}]}))
   with patch.object(host,'ROOT',root),patch.object(host,'load_manifests',return_value=[]):
    before=host.migration_fingerprint()
    for name in paths:
     with self.subTest(source=name):
      source=root/name;source.write_text('changed')
      self.assertNotEqual(before,host.migration_fingerprint());source.write_text('original')
    (root/paths[-1]).unlink()
    with self.assertRaises(FileNotFoundError):host.migration_fingerprint()
 def test_real_preflight_accepts_direct_and_ref_qualified_pooler(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);config,public,manifests=self.setup_target(root);host.preflight(config,'staging',manifests,public)
   file=root/'env/pts.env';file.write_text(file.read_text().replace('pts_account_runtime:','pts_account_runtime.stage:').replace('db.stage.supabase.co','aws-1-eu-west-1.pooler.supabase.com'));host.preflight(config,'staging',manifests,public)
 def test_preflight_accepts_absent_legacy_jwt_without_dropping_other_inputs(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);config,public,manifests=self.setup_target(root)
   for name in ('directory.env','scribeswell.env'):
    file=root/'env'/name
    file.write_text(''.join(line+'\n' for line in file.read_text().splitlines() if not line.startswith('SUPABASE_JWT_SECRET=')))
   host.preflight(config,'staging',manifests,public)
   file=root/'env/directory.env'
   file.write_text(''.join(line+'\n' for line in file.read_text().splitlines() if not line.startswith('SUPABASE_ANON_KEY=')))
   with self.assertRaisesRegex(ValueError,'missing runtime inputs'):
    host.preflight(config,'staging',manifests,public)
 def test_mixed_projects_roles_missing_migration_and_flags_stop_before_effects(self):
  changes=[('pts.env','db.stage.supabase.co','db.production.supabase.co'),('pts.env','pts_account_runtime:','postgres:'),('pts.env','db.stage.supabase.co','aws-1-eu-west-1.pooler.supabase.com'),('content.env','https://stage.supabase.co/storage','https://production.supabase.co/storage'),('pts-migrations.env','content_migrator:','postgres:'),('pts-migrations.env','PTS_MIGRATION_DATABASE_URL=','WRONG_KEY='),('scribeswell-migrations.env','scribeswell_migrator:','postgres:'),('scribeswell-migrations.env','db.stage.supabase.co','db.production.supabase.co'),('scribeswell-migrations.env','SCRIBESWELL_MIGRATION_DATABASE_URL=','WRONG_KEY=')]
  for filename,old,new in changes:
   with self.subTest(filename=filename,change=new),tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);file=root/'env'/filename;file.write_text(file.read_text().replace(old,new))
    with patch.object(host,'execute') as docker,patch.object(host,'require_compose') as compose:
     with self.assertRaises(ValueError):self.deploy(root)
     docker.assert_not_called();compose.assert_not_called();self.assertFalse((root/'state').exists())
  for key,value in [('previous_version_compatible','true'),('approval_reference',' ')]:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);p=root/'bootstrap.json';data=json.loads(p.read_text());data[key]=value;p.write_text(json.dumps(data))
    with self.assertRaises(ValueError):self.deploy(root)
    self.assertFalse((root/'state').exists())
 def test_scribeswell_wrong_role_and_obsolete_service_key_block_activation(self):
  for value in ['SUPABASE_SECRET_KEY=old-secret\n','SUPABASE_SERVICE_ROLE_KEY=old-secret\n']:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);file=root/'env/scribeswell.env';file.write_text(file.read_text()+value)
    with patch.object(host,'execute') as execute:
     with self.assertRaisesRegex(ValueError,'obsolete runtime authority'):self.deploy(root)
     execute.assert_not_called()
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);file=root/'env/scribeswell.env';file.write_text(file.read_text().replace('scribeswell_runtime:', 'scribeswell_import:'))
   with patch.object(host,'execute') as execute:
    with self.assertRaisesRegex(ValueError,'database project/role mismatch'):self.deploy(root)
    execute.assert_not_called()
 def test_ci_public_configuration_mismatch_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);p=root/'public.json';data=json.loads(p.read_text());data['site']='https://wrong.test';p.write_text(json.dumps(data))
   with self.assertRaises(ValueError):self.deploy(root)
   self.assertFalse((root/'state').exists())
 def test_real_coordinator_migration_failure_preserves_report_and_blocks_compose(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);calls=[]
   def execute(command,**kwargs):
    if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
    calls.append(command)
    if command[:2]==['docker','run']:
     (root/'attempt/pts-owned/migrations.json').write_text(json.dumps({'complete':False,'owners':{'access':{'status':'succeeded','before':[],'after':['0001']},'content':{'status':'failed'},'pts':{'status':'not_attempted'}}}));raise RuntimeError('secret-db-password')
   def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
   with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute):
    with self.assertRaises(RuntimeError):self.deploy(root)
   report=json.loads((root/'attempt/evidence.json').read_text());self.assertFalse(report['activated']);self.assertEqual(report['migrations']['pts-owned']['status'],'failed');self.assertEqual(calls[0],['docker','pull',host.APISIX]);self.assertFalse(any(cmd[:2]==['docker','compose'] for cmd in calls));self.assertNotIn('secret-db-password',json.dumps(report))
 def test_supervisor_keeps_forced_termination_warning(self):
  events=json.dumps({'Action':'kill','Actor':{'ID':'old','Attributes':{'signal':'9'}}})+'\n'+json.dumps({'Action':'die','Actor':{'ID':'old','Attributes':{'exitCode':'137'}}})
  with patch.object(host.subprocess,'check_output',side_effect=[events,'new\n']):result=host.supervisor_events('staging',1,['old'])
  self.assertTrue(any(x['code']=='forced_termination' for x in result['warnings']));self.assertEqual(result['events'][1]['exit_code'],'137')
 def test_scribeswell_failure_retains_prior_group_success_and_blocks_activation(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);calls=[]
   prior={'complete':True,'owners':{owner:{'status':'succeeded','before':[],'after':['0001']} for owner in ('access','content','pts')}}
   failed={'complete':False,'code':'scribeswell_migration_failed','owners':{'scribeswell':{'status':'failed','before':None,'outcome_requires_reconciliation':True}}}
   def execute(command,**kwargs):
    if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
    calls.append(command)
    if command[:2]==['docker','run']:
     new_group=Path(command[command.index('--env-file')+1]).name=='scribeswell-migrations.env'
     self.migration_report(command,failed if new_group else prior)
     if new_group:raise RuntimeError('secret-db-password')
   def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
   with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute):
    with self.assertRaises(RuntimeError):self.deploy(root)
   report=json.loads((root/'attempt/evidence.json').read_text())
   self.assertFalse(report['activated'])
   self.assertEqual(report['migrations']['pts-owned']['status'],'succeeded')
   self.assertEqual(report['migrations']['pts-owned']['detail'],prior)
   self.assertEqual(report['migrations']['scribeswell-owned']['status'],'failed')
   self.assertEqual(report['migrations']['scribeswell-owned']['detail'],failed)
   self.assertFalse(any(cmd[:2]==['docker','compose'] for cmd in calls))
   self.assertNotIn('secret-db-password',json.dumps(report))
 def test_activation_failure_preserves_supervisor_forced_stop_evidence(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root)
   def execute(command,**kwargs):
    if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
    if command[:2]==['docker','run']:self.migration_report(command,self.success_report(command))
    if command[:2]==['docker','compose']:raise RuntimeError('health failure')
   def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
   observed={'events':[{'container_id':'old','action':'kill','signal':'9'}],'warnings':[{'code':'forced_termination','container_id':'old'}]}
   with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value='old\n'),patch.object(host,'supervisor_events',return_value=observed):
    with self.assertRaises(RuntimeError):self.deploy(root)
   report=json.loads((root/'attempt/evidence.json').read_text());self.assertFalse(report['activated']);self.assertEqual(report['supervisor'],observed)
   pending=json.loads((root/'state/release-pending.json').read_text());self.assertEqual(pending['candidate']['sha'],'a'*40)
 def test_pending_tls_recovery_blocks_all_release_effects(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root);state=root/'state';state.mkdir();(state/'tls-pending.json').write_text('{}')
   with patch.object(host,'require_compose'),patch.object(host,'execute') as execute,patch.object(host,'render') as render:
    with self.assertRaisesRegex(ValueError,'TLS recovery pending'):self.deploy(root)
   execute.assert_not_called();render.assert_not_called();self.assertFalse((root/'attempt').exists())

 def test_success_durably_records_current_then_clears_activation_intent(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.setup_target(root)
   def execute(command,**kwargs):
    if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
    if command[:2]==['docker','run']:self.migration_report(command,self.success_report(command))
    if command[:2]==['docker','compose']:self.assertTrue((root/'state/release-pending.json').exists())
   def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
   with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value='old\n'),patch.object(host,'supervisor_events',return_value={}):
    self.deploy(root)
   self.assertFalse((root/'state/release-pending.json').exists());self.assertEqual(json.loads((root/'state/current.json').read_text())['sha'],'a'*40)

 def test_incorrect_anonymous_200_body_never_records_activation(self):
  for payload in (b'[{"id":"pts"}]',b'{"apps":[{"id":"pts"}],"protected_access_status":"sign_in_required"}',b'{"apps":[],"protected_access_status":"unavailable"}',b'not-json'):
   with self.subTest(payload=payload),tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);state=root/'state';state.mkdir();previous={'sha':'b'*40,'images':{},'compose':'prior-compose','evidence':'prior'};(state/'current.json').write_text(json.dumps(previous));calls=[]
    def execute(command,**kwargs):
     calls.append(command)
     if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=payload)
     if command[:2]==['docker','run']:self.migration_report(command,self.success_report(command))
    def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
    with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value='old\n'),patch.object(host,'supervisor_events',return_value={}):
     with self.assertRaisesRegex(ValueError,'directory_probe_invalid'):self.deploy(root)
    report=json.loads((root/'attempt/evidence.json').read_text());self.assertFalse(report['activated']);self.assertEqual(report['code'],'release_failed_reconcile_before_retry');self.assertTrue(all(entry['status']=='succeeded' for entry in report['migrations'].values()))
    self.assertEqual(json.loads((state/'current.json').read_text()),previous);self.assertTrue((state/'release-pending.json').exists());self.assertTrue(any(command[0]=='curl' for command in calls))

 def test_partial_kdg_predecessor_refuses_before_shared_deploy_effects(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);config,_,_=self.setup_target(root)
   config['environment']='production'
   config['shared_release_protocol']={'version':'kdg-gateway-v1','bootstrap_evidence':config.pop('bootstrap_evidence')}
   (root/'config.json').write_text(json.dumps(config))
   state=Path(config['state_dir']);state.mkdir()
   previous={'sha':'b'*40,'images':{},'compose':str(root/'lost-compose.json'),'kdg_frontend':[]}
   (state/'current.json').write_text(json.dumps(previous))
   def preflight(config, environment, manifests, public, *, migration_inputs):
    for group in host.load_registry()['migration_groups']:
     migration_inputs[group['id']]=host.env_values(root/'env'/group['env_file'])
    return root/'env'
   with (patch.object(host,'preflight',side_effect=preflight),patch.object(host,'require_compose'),
         patch.object(host,'execute',side_effect=AssertionError('deployment effects started')) as execute):
    with self.assertRaisesRegex(ValueError,'kdg_gateway_predecessor_invalid'):
     host.deploy('production','a'*40,root/'images.json',root/'config.json',root/'attempt',root/'public.json')
    execute.assert_not_called()
   self.assertFalse((root/'attempt').exists())
   self.assertEqual(json.loads((state/'current.json').read_text()),previous)

 def test_shared_activation_retains_kdg_identity_and_checks_it_before_promotion(self):
  from types import SimpleNamespace
  for successful in (True,False):
   with self.subTest(successful=successful),tempfile.TemporaryDirectory() as directory:
    root=Path(directory);config,_,_=self.setup_target(root)
    config['environment']='production'
    config['shared_release_protocol']={'version':'kdg-gateway-v1','bootstrap_evidence':config.pop('bootstrap_evidence')}
    (root/'config.json').write_text(json.dumps(config))
    state=Path(config['state_dir']);state.mkdir()
    frontend_inventory=[{'path':'index.html','bytes':1,'sha256':'c'*64}]
    previous={'sha':'b'*40,'images':{},'compose':str(root/'existing-compose.json'),'kdg_frontend':frontend_inventory}
    (state/'current.json').write_text(json.dumps(previous))
    certificate={'id':'kdg'}
    def preflight(config, environment, manifests, public, *, migration_inputs):
     for group in host.load_registry()['migration_groups']:
      migration_inputs[group['id']]=host.env_values(root/'env'/group['env_file'])
     return root/'env'
    def render(output,*args,**kwargs):
     self.assertEqual(kwargs['kdg_certificate'],certificate)
     output.mkdir();(output/'apisix.yaml').touch()
    def execute(command,**kwargs):
     if command[0]=='curl':
      return SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
     if command[:2]==['docker','run'] and '-v' in command:
      self.migration_report(command,self.success_report(command))
    def verify(fingerprint, frontend):
     pending=json.loads((state/'release-pending.json').read_text())
     self.assertEqual((fingerprint,frontend),('d'*64,frontend_inventory))
     self.assertEqual(pending['candidate']['kdg_frontend'],frontend)
     self.assertEqual(json.loads((state/'current.json').read_text()),previous)
     if not successful:
      raise ValueError('kdg_frontend_probe_invalid')
    with (
     patch.object(host,'preflight',side_effect=preflight),patch.object(host,'require_compose'),
     patch.object(host,'retained_kdg_certificate',return_value=certificate),
     patch.object(host,'preflight_kdg_gateway',return_value='d'*64) as kdg_before,
     patch.object(host,'verify_kdg_gateway',side_effect=verify) as kdg_after,
     patch.object(host,'render',side_effect=render),
     patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),
     patch.object(host.subprocess,'check_output',return_value=''),
     patch.object(host,'supervisor_events',return_value={}),
    ):
     args=('production','a'*40,root/'images.json',root/'config.json',root/'attempt',root/'public.json')
     if successful:
      host.deploy(*args)
     else:
      with self.assertRaisesRegex(ValueError,'kdg_frontend_probe_invalid'):
       host.deploy(*args)
     kdg_before.assert_called_once_with(config,certificate,frontend_inventory)
     kdg_after.assert_called_once()
    current=json.loads((state/'current.json').read_text())
    self.assertEqual(current['kdg_frontend'],frontend_inventory)
    self.assertEqual(current['sha'],'a'*40 if successful else 'b'*40)
    self.assertEqual((state/'release-pending.json').exists(),not successful)


 def test_migration_network_lifecycle_and_failure_gates(self):
  for failure in (None,'create','create_timeout','run','timeout','stop','cleanup','cleanup_timeout','absent','detail'):
   with self.subTest(failure=failure),tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);calls=[]
    def execute(command,**kwargs):
     if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
     calls.append(command)
     if command[:3]==['docker','network','create']:
      self.assertIn('--ipv6',command);self.assertLessEqual(kwargs['timeout'],30)
      if failure=='create':raise RuntimeError('secret-db-password')
      if failure=='create_timeout':raise host.subprocess.TimeoutExpired(command,30)
     if command[:2]==['docker','run']:
      self.assertTrue(any(c[:3]==['docker','network','create'] for c in calls))
      self.assertEqual(command[command.index('--network')+1],next(c[-1] for c in reversed(calls) if c[:3]==['docker','network','create']))
      if failure!='absent':self.migration_report(command,'invalid' if failure=='detail' else self.success_report(command))
      if failure=='run':raise RuntimeError('secret-db-password')
      if failure in ('timeout','stop'):raise host.subprocess.TimeoutExpired(command,1500)
     if command[:2]==['docker','stop']:
      self.assertLessEqual(kwargs['timeout'],30)
      if failure=='stop':raise RuntimeError('secret-db-password')
     if command[:3]==['docker','network','rm']:
      self.assertLessEqual(kwargs['timeout'],30)
      if failure=='cleanup':raise RuntimeError('secret-db-password')
      if failure=='cleanup_timeout':raise host.subprocess.TimeoutExpired(command,30)
    def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
    with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value=''),patch.object(host,'supervisor_events',return_value={}):
     if failure:
      with self.assertRaises(Exception):self.deploy(root)
     else:self.deploy(root)
    report=json.loads((root/'attempt/evidence.json').read_text());entry=report['migrations']['pts-owned']
    creates=[c for c in calls if c[:3]==['docker','network','create']];removes=[c for c in calls if c[:3]==['docker','network','rm']]
    self.assertEqual(len(creates),len(json.loads((host.ROOT/'platform/deployment/registry.json').read_text())['migration_groups']) if failure is None else 1)
    self.assertNotEqual(creates[0][-1],'bridge')
    self.assertEqual(len(removes),0 if failure in ('create','create_timeout') else len(creates))
    if removes:self.assertEqual([c[-1] for c in removes],[c[-1] for c in creates])
    self.assertEqual(report['activated'],failure is None)
    self.assertEqual(entry['status'],'succeeded' if failure is None else 'failed')
    self.assertEqual(entry['network']['cleanup'],'not_owned' if failure in ('create','create_timeout') else 'failed_or_uncertain' if failure in ('cleanup','cleanup_timeout') else 'removed')
    if failure:self.assertFalse(any(c[:2]==['docker','compose'] for c in calls))
    self.assertNotIn('secret-db-password',json.dumps(report))
    if failure=='absent':self.assertIsNone(entry['detail'])
    if failure in ('timeout','stop'):
     self.assertEqual(entry['supervisor_warning'],'migration_timeout_outcome_requires_reconciliation')
     self.assertEqual(entry['stop_command'],'failed_or_uncertain' if failure=='stop' else 'succeeded')
     self.assertLess(next(i for i,c in enumerate(calls) if c[:2]==['docker','stop']),next(i for i,c in enumerate(calls) if c[:3]==['docker','network','rm']))

    if failure=='create_timeout':
     self.assertEqual(entry['supervisor_warning'],'network_creation_timeout_requires_reconciliation')
     self.assertFalse(any(c[:2] in (['docker','run'],['docker','stop']) for c in calls))

 def test_cleanup_removes_owned_network_when_evidence_save_fails(self):
  for stage in ('cleanup','timeout'):
   with self.subTest(stage=stage),tempfile.TemporaryDirectory() as d:
    root=Path(d);self.setup_target(root);calls=[];failed=[]
    write_text=Path.write_text
    def save_failure(path,text,*args,**kwargs):
     if path==root/'attempt/evidence.tmp' and not failed:
      entry=json.loads(text).get('migrations',{}).get('pts-owned',{})
      if (stage=='cleanup' and entry.get('network',{}).get('cleanup')=='failed_or_uncertain') or (stage=='timeout' and entry.get('supervisor_warning')):
       failed.append(True);raise OSError('evidence persistence failed')
     return write_text(path,text,*args,**kwargs)
    def execute(command,**kwargs):
     if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
     calls.append(command)
     if command[:2]==['docker','run']:
      self.migration_report(command,{'complete':True})
      if stage=='timeout':raise host.subprocess.TimeoutExpired(command,1500)
     if command[:2]==['docker','stop']:self.assertLessEqual(kwargs['timeout'],30)
    def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fake');return {}
    with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(Path,'write_text',save_failure):
     with self.assertRaisesRegex(OSError,'evidence persistence failed'):self.deploy(root)
    self.assertEqual(failed,[True])
    created=next(c[-1] for c in reversed(calls) if c[:3]==['docker','network','create'])
    self.assertIn(['docker','network','rm',created],calls)
    self.assertFalse(any(c[:2]==['docker','compose'] for c in calls))
    report=json.loads((root/'attempt/evidence.json').read_text())
    self.assertFalse(report['activated']);self.assertEqual(report['code'],'release_failed_reconcile_before_retry')
    if stage=='timeout':
     self.assertLess(next(i for i,c in enumerate(calls) if c[:2]==['docker','stop']),next(i for i,c in enumerate(calls) if c[:3]==['docker','network','rm']))


class KdgHostBinding(unittest.TestCase):
    def test_frontend_probe_requires_exact_success_and_artifact_bytes(self):
        from hashlib import sha256
        from types import SimpleNamespace

        body = b'<html>staged application</html>'
        worker = b'self.skipWaiting();'
        expected = [
            {'path': name, 'bytes': len(payload), 'sha256': sha256(payload).hexdigest()}
            for name, payload in (('index.html', body), ('sw.js', worker))
        ]
        for data in (worker + b'\n200', worker + b'\n302', b'parse error app!\n200'):
            with (
                self.subTest(data=data),
                patch.object(host.tls, 'verify_retry') as tls,
                patch.object(host, 'execute', side_effect=[
                    SimpleNamespace(stdout=output) for output in (body + b'\n200', body + b'\n200', data)
                ]) as curl,
            ):
                if data == worker + b'\n200':
                    host.verify_kdg_gateway('f' * 64, expected)
                else:
                    with self.assertRaisesRegex(ValueError, 'kdg_frontend_probe_invalid'):
                        host.verify_kdg_gateway('f' * 64, expected)
                self.assertEqual(tls.call_args.args[:2], ('https://kdg.machon.io', 'f' * 64))
                self.assertIn('kdg.machon.io:443:127.0.0.1', curl.call_args.args[0])
                self.assertEqual([call.args[0][-1] for call in curl.call_args_list],
                                 ['https://kdg.machon.io/', 'https://kdg.machon.io/admin', 'https://kdg.machon.io/sw.js'])

    def test_missing_or_changed_installed_pair_blocks_gateway_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cert, key = root / 'kdg.pem', root / 'kdg.key'
            config = {'environment': 'production', 'api': 'https://api.scribeswell.com',
                      'cert': str(root / 'shared.pem'), 'key': str(root / 'shared.key'),
                      'kdg_tls': {'cert': str(cert), 'key': str(key)}}
            active = {'cert': 'active leaf', 'key': 'active key'}
            with patch.object(host, 'validate_kdg_ingress') as ingress:
                with self.assertRaises(FileNotFoundError):
                    host.preflight_kdg_gateway(config, active, [])
                cert.write_text('different leaf')
                key.write_text('active key')
                with self.assertRaisesRegex(ValueError, 'kdg_installed_certificate_mismatch'):
                    host.preflight_kdg_gateway(config, active, [])
                ingress.assert_not_called()

    def test_ingress_requires_separate_private_upstream_ownership(self):
        from types import SimpleNamespace

        name = 'kdg-production-ingress'
        def peer(project, service, networks, ports=None):
            labels = {'com.docker.compose.project': project, 'com.docker.compose.service': service}
            return [labels, {network: {'Aliases': ['kdg-' + service]} for network in networks}, ports, True]
        members = [
            peer('agriplatform-production', 'gateway', {name, 'agriplatform-production_default'}),
            peer('kdg-production', 'api', {name, 'kdg-production-owners'}, {'8000/tcp': None}),
            peer('kdg-production', 'web', {name}),
        ]
        network = [{'Name': name, 'Id': 'network-id', 'Driver': 'bridge', 'Internal': True,
                    'Containers': dict.fromkeys('123', {})}]

        def check(payload):
            return patch.object(host, 'execute', side_effect=[
                SimpleNamespace(stdout=json.dumps(entry)) for entry in (network, *payload)
            ])
        with check(members):
            self.assertEqual(host.validate_kdg_ingress(),
                             {'network': 'network-id', 'gateway': '1', 'api': '2', 'web': '3'})
        for invalid in (
            peer('agriplatform-production', 'web', {name}),
            peer('kdg-production', 'web', {name, 'agriplatform-production_default'}),
            peer('kdg-production', 'web', {name}, {'8000/tcp': [{'HostPort': '8000'}]}),
        ):
            with self.subTest(invalid=invalid), check([*members[:2], invalid]):
                with self.assertRaisesRegex(ValueError, 'kdg_ingress_invalid'):
                    host.validate_kdg_ingress()
