import importlib.util
import json
import os
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

PATH=Path(__file__).resolve().parents[1]/'publish-frontend.py'
spec=importlib.util.spec_from_file_location('publish_frontend',PATH)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
record_spec=importlib.util.spec_from_file_location('publication_record_fixture',PATH.with_name('record-production.py'))
record=importlib.util.module_from_spec(record_spec);record_spec.loader.exec_module(record)

class FrontendPublication(unittest.TestCase):
 def setUp(self):
  self.environment={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'DEPLOY_ENV':'production','PUBLIC_SITE_ORIGIN':'https://scribeswell.com','PUBLIC_API_ORIGIN':'https://api.scribeswell.com','VITE_SUPABASE_URL':'https://gjbsnxmbhxsvcblzgfts.supabase.co','VITE_SUPABASE_ANON_KEY':'sb_publishable_fixture','PUBLIC_PTS_FILE_ORIGIN':'https://files.pts.scribeswell.com','RELEASE_SHA':'a'*40,'GITHUB_RUN_ID':'42','GITHUB_RUN_ATTEMPT':'1'}
  environment=patch.dict(os.environ,self.environment,clear=True);environment.start();self.addCleanup(environment.stop)
 def artifact(self,root,publication='shared'):
  artifact=root/('platform/deployment/public-release'+('-leave' if publication=='leave' else ''));artifact.mkdir(parents=True)
  identity={**record.configuration(os.environ),'sha':os.environ['RELEASE_SHA'],'release_attempt':'42-1'}
  (artifact/'release-identity.json').write_text(json.dumps(identity));(artifact/'index.html').write_text(publication);(artifact/'_redirects').write_text('/* /index.html 200\n')
  return artifact
 def leave_environment(self):
  return {'PUBLICATION':'leave','RELEASE_PROFILE':'leave-pilot','PUBLIC_SITE_ORIGIN':'https://leave.machon.io','VITE_LEAVE_AUTH_URL':self.environment['VITE_SUPABASE_URL'],'VITE_LEAVE_AUTH_ANON_KEY':self.environment['VITE_SUPABASE_ANON_KEY'],'VITE_LEAVE_DIRECTORY_ORIGIN':'https://api.scribeswell.com/directory'}

 def test_assembled_artifact_is_published_outside_workspace(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);artifact=self.artifact(root)
   (root/'package.json').write_text('{"workspaces":["apps/*/web"]}')
   (root/'netlify.toml').write_text('[build]\npublish="platform/deployment/public-release"\n')
   (artifact/'scribeswell').mkdir();(artifact/'scribeswell/index.html').write_text('reader')
   def run(command,work,output):
    work=Path(work);self.assertNotEqual(work,root);self.assertNotIn(root,work.parents)
    self.assertFalse((work/'package.json').exists())
    self.assertEqual((work/'netlify.toml').read_bytes(),(root/'netlify.toml').read_bytes())
    copied=work/'platform/deployment/public-release'
    self.assertEqual((copied/'scribeswell/index.html').read_text(),'reader')
    self.assertEqual((copied/'_redirects').read_bytes(),(artifact/'_redirects').read_bytes())
    self.assertIn('--prod',command);self.assertIn('--no-build',command)
    output.write(b'{"deploy_id":"fixture"}')
   with patch.object(module,'run_publisher',side_effect=run):module.publish(root)
   self.assertEqual(json.loads((root/'netlify-deploy.json').read_text())['deploy_id'],'fixture')
 def test_missing_identity_prevents_publication(self):
  with tempfile.TemporaryDirectory() as directory,patch.object(module,'run_publisher') as run:
   with self.assertRaises(ValueError):module.publish(Path(directory))
   run.assert_not_called()
 def test_ci_uses_isolated_publisher_after_backend_activation(self):
  workflow=(PATH.parents[2]/'.github/workflows/production.yml').read_text()
  self.assertIn('python3 platform/deployment/publish-frontend.py',workflow)
  self.assertLess(workflow.index('ci-deploy.sh'),workflow.index('publish-frontend.py'))

 def test_timeout_kills_group_and_drains_before_cleanup(self):
  from unittest.mock import Mock
  child=Mock(pid=123,wait=Mock(side_effect=[subprocess.TimeoutExpired('npx',1),0]))
  with patch.object(module.subprocess,'Popen',return_value=child) as spawn,patch.object(module.os,'killpg') as kill:
   with self.assertRaises(subprocess.TimeoutExpired):module.run_publisher(['npx'],Path('/tmp'),None,1)
   self.assertTrue(spawn.call_args.kwargs['start_new_session'])
   kill.assert_called_once_with(123,module.signal.SIGKILL)
   self.assertEqual(child.wait.call_count,2)
 def test_failure_preserves_existing_evidence_and_cleans_directory(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);artifact=self.artifact(root)
   (root/'netlify.toml').write_text('')
   original=root/'netlify-deploy.json';original.write_text('original evidence')
   with patch.object(module,'run_publisher') as run:
    with self.assertRaises(FileExistsError):module.publish(root)
    run.assert_not_called()
   self.assertEqual(original.read_text(),'original evidence')
   workspaces=[]
   def failure(command,work,output):
    workspaces.append(work);raise subprocess.CalledProcessError(1,command)
   with patch.object(module,'run_publisher',side_effect=failure):
    with self.assertRaises(subprocess.CalledProcessError):module.publish(root,'netlify-retry.json')
   self.assertFalse(workspaces[0].exists());self.assertEqual(original.read_text(),'original evidence')


 def test_leave_selects_only_existing_separate_artifact_and_identity(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);self.artifact(root);(root/'netlify.toml').write_text('[build]\npublish="platform/deployment/public-release"\n')
   with patch.dict(os.environ,self.leave_environment()):
    self.artifact(root,'leave')
    def run(command,work,output):
     self.assertIn('--dir=platform/deployment/public-release-leave',command)
     self.assertEqual((work/'platform/deployment/public-release-leave/index.html').read_text(),'leave')
     self.assertFalse((work/'platform/deployment/public-release').exists());output.write(b'{}')
    with patch.object(module,'run_publisher',side_effect=run) as publish:module.publish(root)
    publish.assert_called_once()

 def test_leave_missing_swapped_stale_or_wrong_target_identity_refuses_before_publish(self):
  for change in ('missing','shared_identity','stale_sha','fingerprint','site','profile','unknown_publication'):
   with self.subTest(change=change),tempfile.TemporaryDirectory() as directory:
    root=Path(directory);shared=self.artifact(root);(root/'netlify.toml').write_text('')
    with patch.dict(os.environ,self.leave_environment()):
     if change!='missing':
      artifact=self.artifact(root,'leave');identity=json.loads((artifact/'release-identity.json').read_text())
      if change=='shared_identity':identity=json.loads((shared/'release-identity.json').read_text())
      if change=='stale_sha':identity['sha']='b'*40
      if change=='fingerprint':identity['public_build_fingerprint']='0'*64
      if change=='site':identity['site']='https://foreign.test'
      (artifact/'release-identity.json').write_text(json.dumps(identity))
     if change=='profile':os.environ['RELEASE_PROFILE']='default'
     if change=='unknown_publication':os.environ['PUBLICATION']='other'
     with patch.object(module,'run_publisher') as publish:
      with self.assertRaises(ValueError):module.publish(root)
      publish.assert_not_called();self.assertFalse((root/'netlify-deploy.json').exists())
