"""Restricted Leave candidate stays opt-in and preserves every current consumer."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'platform/deployment'))
import release
from render_gateway import routes
spec=importlib.util.spec_from_file_location('hosted_runtime_preparation',ROOT/'platform/deployment/prepare-runtime-bundles.py')
preparation=importlib.util.module_from_spec(spec);spec.loader.exec_module(preparation)

class HostedLeave(unittest.TestCase):
 def test_candidate_is_opt_in_complete_and_owner_packaging_is_resolved(self):
  with patch.dict(os.environ,{'RELEASE_PROFILE':'default'}):
   ordinary=release.load_registry();self.assertNotIn('apps/leave/deployment/manifest.json',ordinary['manifests'])
  with patch.dict(os.environ,{'RELEASE_PROFILE':'leave-pilot'}):
   candidate=release.load_registry();self.assertEqual(candidate['manifests'][:-1],ordinary['manifests'])
   self.assertEqual(candidate['migration_groups'][:-1],ordinary['migration_groups'])
   manifests=release.load_manifests();self.assertEqual(manifests[-1]['id'],'leave')
   self.assertIn('apps/leave/api',preparation.owners(ROOT))
   self.assertEqual(preparation.packaging(ROOT,'apps/leave/api'),('package_production.py','verify_bundle.py'))
  with patch.dict(os.environ,{'RELEASE_PROFILE':'other'}):
   with self.assertRaises(ValueError):release.load_registry()

 def test_leave_routes_are_narrow_root_origin_and_preserve_existing_routes(self):
  with patch.dict(os.environ,{'RELEASE_PROFILE':'default'}):ordinary=routes()
  with patch.dict(os.environ,{'RELEASE_PROFILE':'leave-pilot'}):candidate=routes()
  retained=[item for item in candidate if item['id']!='leave']
  directory=next(item for item in retained if item['id']=='directory')
  self.assertEqual(directory['plugins']['cors']['allow_origins'],'https://scribeswell.com,https://leave.machon.io')
  directory['plugins']['cors']['allow_origins']='https://scribeswell.com'
  self.assertEqual(retained,ordinary)
  leave=next(item for item in candidate if item['id']=='leave')
  self.assertEqual(leave['host'],'api.scribeswell.com')
  self.assertEqual(leave['plugins']['proxy-rewrite']['regex_uri'],['^/leave/api/(.*)','/$1'])
  self.assertEqual(leave['uris'],['/leave/api/v1/me/organizations','/leave/api/v1/me/preferences/language','/leave/api/v1/organizations/*/context/selection','/leave/api/v1/organizations/*/context/operations/*',
      '/leave/api/v1/organizations/*/me/draft-context', '/leave/api/v1/organizations/*/draft-choices',
      '/leave/api/v1/organizations/*/me/draft/start', '/leave/api/v1/organizations/*/drafts/*',
      '/leave/api/v1/organizations/*/operations/*', '/leave/api/v1/organizations/*/drafts/*/input'])
  self.assertNotIn('/api/*',leave['uris'])

 def test_preferences_authority_is_declared_and_partial_input_refuses(self):
  manifest=json.loads((ROOT/'services/access/deployment/manifest.json').read_text())
  values={'IDENTITY_PREFERENCES_DATABASE_URL':'private','IDENTITY_PREFERENCES_SERVICE_KEY':'dedicated'}
  required,roles=release.runtime_contract(manifest,values)
  self.assertEqual(roles['IDENTITY_PREFERENCES_DATABASE_URL'],'identity_preferences_runtime')
  self.assertTrue(set(values)<=required)
  for field in values:
   with self.assertRaisesRegex(ValueError,'partial preferences'):release.runtime_contract(manifest,{field:values[field]})

 def test_leave_key_pairs_are_dedicated_and_missing_pair_blocks_before_effects(self):
  import tempfile
  from test_host import Host,host
  for change in (None,'missing','mismatch','reused','wrong_origin'):
   with self.subTest(change=change),tempfile.TemporaryDirectory() as temporary:
    root=Path(temporary);config,public,manifests=Host().setup_target(root)
    access_path=root/'env/access.env';access=host.env_values(access_path)
    access.update(LEAVE_SERVICE_KEY='leave-admission-pair',LEAVE_CURRENT_SESSION_SERVICE_KEY='synthetic-leave-session-pair-000001',IDENTITY_PREFERENCES_SERVICE_KEY='leave-preference-pair',IDENTITY_PREFERENCES_DATABASE_URL='postgresql+psycopg://identity_preferences_runtime:fixture@db.stage.supabase.co/postgres?sslmode=require')
    leave={'LEAVE_DATABASE_URL':'postgresql+psycopg://leave_runtime:fixture@db.stage.supabase.co/postgres?sslmode=require','LEAVE_ACCESS_ORIGIN':'http://access:8000','LEAVE_PEOPLE_ORIGIN':'http://people:8000','LEAVE_PEOPLE_SERVICE_KEY':'fixture-people-pair','LEAVE_SERVICE_KEY':access['LEAVE_SERVICE_KEY'],'LEAVE_CURRENT_SESSION_SERVICE_KEY':access['LEAVE_CURRENT_SESSION_SERVICE_KEY'],'LEAVE_PREFERENCES_SERVICE_KEY':access['IDENTITY_PREFERENCES_SERVICE_KEY']}
    if change=='missing':access.pop('LEAVE_SERVICE_KEY')
    elif change=='mismatch':leave['LEAVE_CURRENT_SESSION_SERVICE_KEY']='different'
    elif change=='reused':leave['LEAVE_PREFERENCES_SERVICE_KEY']=access['IDENTITY_PREFERENCES_SERVICE_KEY']=leave['LEAVE_SERVICE_KEY']
    elif change=='wrong_origin':leave['LEAVE_ACCESS_ORIGIN']='https://foreign.test'
    for name,values in [('access',access),('leave',leave)]:
     path=root/'env'/(name+'.env');path.write_text(''.join(k+'='+v+'\n' for k,v in values.items()));path.chmod(0o600)
    manifests.append(json.loads((ROOT/'apps/leave/deployment/manifest.json').read_text()))
    directory_path=root/'env/directory.env';directory=host.env_values(directory_path);directory['CORS_ORIGINS']=json.dumps([config['site'],'https://leave.machon.io']);directory_path.write_text(''.join(k+'='+v+'\n' for k,v in directory.items()))
    if change:
     with self.assertRaisesRegex(ValueError,'leave_'):host.preflight(config,'staging',manifests,public)
    else:host.preflight(config,'staging',manifests,public)


 def pilot_target(self,root):
  from test_host import Host,host
  harness=Host()
  with patch.dict(os.environ,{'RELEASE_PROFILE':'default'}):config,public,manifests=harness.setup_target(root)
  def save_environment(name,values):
   path=root/'env'/name;path.write_text(''.join(key+'='+value+'\n' for key,value in values.items()));path.chmod(0o600)
  access=host.env_values(root/'env/access.env')
  access.update(LEAVE_SERVICE_KEY='fixture-pilot-admission-key',LEAVE_CURRENT_SESSION_SERVICE_KEY='fixture-pilot-current-session-key-00001',IDENTITY_PREFERENCES_SERVICE_KEY='fixture-pilot-preferences-key',IDENTITY_PREFERENCES_DATABASE_URL='postgresql+psycopg://identity_preferences_runtime:fixture@db.stage.supabase.co/postgres?sslmode=require')
  save_environment('access.env',access)
  leave=json.loads((ROOT/'apps/leave/deployment/manifest.json').read_text());manifests.append(leave)
  save_environment('leave.env',{'LEAVE_DATABASE_URL':'postgresql+psycopg://leave_runtime:fixture@db.stage.supabase.co/postgres?sslmode=require','LEAVE_ACCESS_ORIGIN':'http://access:8000','LEAVE_PEOPLE_ORIGIN':'http://people:8000','LEAVE_PEOPLE_SERVICE_KEY':'fixture-people-pair','LEAVE_SERVICE_KEY':access['LEAVE_SERVICE_KEY'],'LEAVE_CURRENT_SESSION_SERVICE_KEY':access['LEAVE_CURRENT_SESSION_SERVICE_KEY'],'LEAVE_PREFERENCES_SERVICE_KEY':access['IDENTITY_PREFERENCES_SERVICE_KEY']})
  save_environment('leave-migrations.env',{'SUPABASE_URL':config['supabase_url'],'LEAVE_MIGRATION_DATABASE_URL':'postgresql+psycopg://leave_migrator:fixture@db.stage.supabase.co/postgres?sslmode=require'})
  directory=host.env_values(root/'env/directory.env');directory.update(CORS_ORIGINS=json.dumps([config['site'],'https://leave.machon.io']),APP_PUBLISH_LEAVE='true',APP_URL_LEAVE='https://leave.machon.io');save_environment('directory.env',directory)
  config.update(release_profile='leave-pilot',leave_site='https://leave.machon.io');public.update(release_profile='leave-pilot',leave_site='https://leave.machon.io')
  (root/'config.json').write_text(json.dumps(config));(root/'public.json').write_text(json.dumps(public))
  bootstrap=json.loads((root/'bootstrap.json').read_text());bootstrap.update(migration_compatibility_fingerprint=host.migration_fingerprint(),leave_adoption={'identity_revision':'identity_0030','access_revision':'access_0019','mode':'already-compatible','catalog_observation':'private:catalog','recovery_reference':'private:recovery','pilot_bindings_reference':'private:pilot'})
  (root/'bootstrap.json').write_text(json.dumps(bootstrap))
  images=json.loads((root/'images.json').read_text());images['images'].update({name:'fixture@sha256:'+'0'*64 for name in ('leave','leave-owned')});(root/'images.json').write_text(json.dumps(images))
  return harness,config,public,manifests

 def test_duplicate_gateway_prefix_cannot_be_hidden_by_unused_host_declarations(self):
  import copy
  manifests=release.load_manifests();first=next(item for item in manifests if 'public' in item);duplicate=copy.deepcopy(first);duplicate['id']='other';duplicate['env_file']='other.env';duplicate['public']['host']='other.example.test';first['public']['host']='first.example.test'
  duplicate.pop('frontend',None);first['depends_on']=[];duplicate['depends_on']=[]
  with self.assertRaisesRegex(ValueError,'duplicate public route'):release.validate_manifests([first,duplicate],ROOT)

 def test_complete_pilot_adoption_admits_only_current_receipted_compatible_target(self):
  from test_host import host
  changes=[None,('identity_revision','identity_0017'),('access_revision','access_0018'),('mode','maintenance')]
  changes += [(field,None) for field in ('catalog_observation','recovery_reference','pilot_bindings_reference')]
  for change in changes:
   with self.subTest(change=change),tempfile.TemporaryDirectory() as temporary,patch.dict(os.environ,{'RELEASE_PROFILE':'leave-pilot'}):
    root=Path(temporary);harness,config,public,manifests=self.pilot_target(root)
    if change:
     bootstrap=json.loads((root/'bootstrap.json').read_text());field,value=change
     if value is None:bootstrap['leave_adoption'].pop(field)
     else:bootstrap['leave_adoption'][field]=value
     (root/'bootstrap.json').write_text(json.dumps(bootstrap))
    with patch.object(host,'execute') as execute,patch.object(host,'render') as render,patch.object(host,'require_compose') as compose:
     if change:
      with self.assertRaisesRegex(ValueError,'leave_prerequisites_unqualified'):harness.deploy(root)
     else:self.assertEqual(host.preflight(config,'staging',manifests,public),root/'env')
     execute.assert_not_called();render.assert_not_called();compose.assert_not_called()

 def test_pilot_directory_publication_requires_approved_destination(self):
  from test_host import host
  cases=[('true','https://leave.machon.io',True),('false',None,True),('true',None,False),('true','http://localhost:5180',False),('true','https://foreign.test',False),('TRUE','https://foreign.test',False)]
  for enabled,destination,accepted in cases:
   with self.subTest(enabled=enabled,destination=destination),tempfile.TemporaryDirectory() as temporary,patch.dict(os.environ,{'RELEASE_PROFILE':'leave-pilot'}):
    root=Path(temporary);harness,config,public,manifests=self.pilot_target(root);path=root/'env/directory.env';values=host.env_values(path);values['APP_PUBLISH_LEAVE']=enabled
    if destination is None:values.pop('APP_URL_LEAVE')
    else:values['APP_URL_LEAVE']=destination
    path.write_text(''.join(key+'='+value+'\n' for key,value in values.items()))
    with patch.object(host,'execute') as execute,patch.object(host,'render') as render,patch.object(host,'require_compose') as compose:
     if accepted:host.preflight(config,'staging',manifests,public)
     else:
      with self.assertRaisesRegex(ValueError,'leave_directory_publication_invalid'):harness.deploy(root)
     execute.assert_not_called();render.assert_not_called();compose.assert_not_called()

 def test_pilot_coordinator_qualifies_leave_report_before_activation(self):
  import copy
  from test_host import host
  valid={'complete':True,'owners':{'leave':{'status':'succeeded','before':['0001_baseline'],'revision':'0002_selection'}},'outcome_requires_reconciliation':False}
  cases={'valid':valid,'wrong_revision':copy.deepcopy(valid),'wrong_prior_revision':copy.deepcopy(valid),'incomplete':copy.deepcopy(valid),'reconciliation_required':copy.deepcopy(valid),'malformed':'not-json'}
  cases['wrong_revision']['owners']['leave']['revision']='0001_baseline';cases['wrong_prior_revision']['owners']['leave']['before']=['future_revision'];cases['incomplete']['complete']=False;cases['reconciliation_required']['outcome_requires_reconciliation']=True
  for name,detail in cases.items():
   with self.subTest(case=name),tempfile.TemporaryDirectory() as temporary,patch.dict(os.environ,{'RELEASE_PROFILE':'leave-pilot'}):
    root=Path(temporary);harness,config,public,manifests=self.pilot_target(root);commands=[]
    def execute(command,**kwargs):
     commands.append(command)
     if command[0]=='curl':return __import__('types').SimpleNamespace(stdout=b'{"apps":[],"protected_access_status":"sign_in_required"}')
     if command[:2]==['docker','run']:
      selected=detail if Path(command[command.index('--env-file')+1]).name=='leave-migrations.env' else harness.success_report(command)
      harness.migration_report(command,selected)
    def render(output,*args,**kwargs):output.mkdir();(output/'apisix.yaml').write_text('fixture');return {}
    with patch.object(host,'require_compose'),patch.object(host,'render',side_effect=render),patch.object(host.os,'chown'),patch.object(host,'execute',side_effect=execute),patch.object(host.subprocess,'check_output',return_value='previous-container\n'),patch.object(host,'supervisor_events',return_value={}):
     if name=='valid':harness.deploy(root)
     else:
      with self.assertRaises((ValueError,TypeError)):harness.deploy(root)
    report=json.loads((root/'attempt/evidence.json').read_text());entry=report['migrations']['leave-owned']
    self.assertEqual(entry['status'],'succeeded' if name=='valid' else 'failed');self.assertEqual(report['activated'],name=='valid')
    self.assertEqual(any(command[:2]==['docker','compose'] for command in commands),name=='valid')
    self.assertEqual((root/'state/current.json').exists(),name=='valid')
    if name!='valid':
     self.assertEqual(report['code'],'release_failed_reconcile_before_retry');self.assertTrue((root/'attempt/leave-owned/migrations.json').is_file());self.assertEqual(entry['network']['cleanup'],'removed')
