import fcntl
import hashlib
import http.server
import importlib.util
import json
import os
from pathlib import Path
import signal
import ssl
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

PATH=Path(__file__).resolve().parents[1]/'tls/renew.py'
spec=importlib.util.spec_from_file_location('renewal',PATH)
renewal=importlib.util.module_from_spec(spec);spec.loader.exec_module(renewal)

class KdgSchedulingTests(unittest.TestCase):
    def test_deploy_hook_starts_only_the_kdg_service_for_the_exact_lineage(self):
        hook = PATH.with_name('kdg-deploy-hook.sh')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            command = root / 'systemctl'
            command.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            command.chmod(0o700)
            cases = {
                None: '',
                '/etc/letsencrypt/live/api.scribeswell.com': '',
                '/etc/letsencrypt/live/files.pts.scribeswell.com': '',
                '/etc/letsencrypt/live/kdg.machon.io-0001': '',
                '/etc/letsencrypt/live/kdg.machon.io': 'start\nagriplatform-kdg-tls.service\n',
            }
            for lineage, expected in cases.items():
                with self.subTest(lineage=lineage):
                    environment = {'PATH': str(root)}
                    if lineage is not None:
                        environment['RENEWED_LINEAGE'] = lineage
                    call = subprocess.run(['/bin/sh', str(hook)], env=environment, check=True,
                                          capture_output=True, text=True, timeout=3)
                    self.assertEqual(call.stdout, expected)

class AdoptionTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name);self.state=self.root/'state';self.state.mkdir()
  self.cert=self.root/'cert';self.cert.write_text('new cert');self.key=self.root/'key';self.key.write_text('new key')
  self.config={'environment':'production','api':'https://api.example.test','state_dir':str(self.state),'cert':str(self.root/'installed/cert'),'key':str(self.root/'installed/key')}
  for name in ['validate','leaf_fingerprint','protect_gateway','verify_retry','activate']:
   mocked=patch.object(renewal,name,return_value='fingerprint');setattr(self,name,mocked.start());self.addCleanup(mocked.stop)
 def active(self,certificate='old cert'):
  old=self.root/'old';old.mkdir();(old/'config.yaml').write_text('{}')
  (old/'apisix.yaml').write_text(json.dumps({'routes':[{'id':'preserve'}],'ssls':[{'id':'api','cert':certificate,'key':'old key'}]})+'\n#END\n')
  (old/'apisix.yaml').chmod(0o640)
  compose={'name':'agriplatform-production','services':{'api':{'image':'unchanged'},'gateway':{'image':'same','volumes':[str(old/'config.yaml')+':/usr/local/apisix/conf/config.yaml:ro',str(old/'apisix.yaml')+':/usr/local/apisix/conf/apisix.yaml:ro']}}}
  (old/'compose.json').write_text(json.dumps(compose))
  current={'sha':'a'*40,'images':{'api':'digest'},'compose':str(old/'compose.json'),'evidence':'prior'}
  (self.state/'current.json').write_text(json.dumps(current));return current,compose
 def evidence(self):return json.loads(sorted(self.state.glob('tls-[0-9]*.json'))[-1].read_text())
 def test_pre_activation_only_installs_verified_copies(self):
  self.assertEqual(renewal.install(self.config,self.cert,self.key)['outcome'],'pending_gateway_activation')
  self.activate.assert_not_called();self.assertEqual(Path(self.config['key']).read_text(),'new key')
 def test_active_preserves_services_routes_and_release_identity(self):
  old,compose=self.active();renewal.install(self.config,self.cert,self.key)
  current=json.loads((self.state/'current.json').read_text());new=json.loads(Path(current['compose']).read_text())
  self.assertEqual(current['sha'],old['sha']);self.assertEqual(current['images'],old['images']);self.assertEqual(new['services']['api'],compose['services']['api'])
  doc=json.loads((Path(current['compose']).parent/'apisix.yaml').read_text().removesuffix('\n#END\n'))
  self.assertEqual(doc['routes'],[{'id':'preserve'}]);self.verify_retry.assert_called_once()
 def split_active(self):
  current,compose=self.active();previous=Path(current['compose']);mounts=self.root/'retained-gateway';mounts.mkdir()
  for name in ('config.yaml','apisix.yaml'):(previous.parent/name).rename(mounts/name)
  gateway=compose['services']['gateway'];gateway['volumes']=[item.replace(str(previous.parent),str(mounts)) for item in gateway['volumes']]
  gateway['volumes'].append('./extensions:/usr/local/apisix/extensions:ro')
  gateway['volumes'].append({'type':'bind','source':'../shared-cache','target':'/shared-cache','read_only':True})
  gateway['volumes'].append({'type':'bind','source':'~/home-cache','target':'/home-cache','read_only':True})
  gateway['volumes'].append('/retained-cache')
  previous.write_text(json.dumps(compose));return current,compose,mounts
 def test_split_mounts_adopt_from_the_bound_apisix_files_and_restore_exact_predecessor(self):
  previous,compose,mounts=self.split_active();self.verify_retry.side_effect=[renewal.Failure('served_mismatch'),None]
  with self.assertRaisesRegex(renewal.Failure,'served_mismatch'):renewal.install(self.config,self.cert,self.key)
  self.assertEqual(self.activate.call_args_list[-1].args[0],Path(previous['compose']))
  self.assertEqual(json.loads((self.state/'current.json').read_text()),previous)
  self.assertEqual(self.evidence()['recovery'],'verified')
  self.verify_retry.side_effect=None
  self.assertEqual(renewal.install(self.config,self.cert,self.key)['outcome'],'activated')
  candidate=Path(json.loads((self.state/'current.json').read_text())['compose'])
  updated=json.loads(candidate.read_text())
  self.assertEqual(updated['services']['api'],compose['services']['api'])
  self.assertEqual(updated['services']['gateway']['volumes'],[
   item.replace(str(mounts),str(candidate.parent)) for item in compose['services']['gateway']['volumes'][:2]]+[
    str(Path(previous['compose']).parent/'extensions')+':/usr/local/apisix/extensions:ro',
    {'type':'bind','source':str(self.root/'shared-cache'),'target':'/shared-cache','read_only':True},
    {'type':'bind','source':'~/home-cache','target':'/home-cache','read_only':True},'/retained-cache'])
  self.assertEqual((candidate.parent/'config.yaml').read_bytes(),(mounts/'config.yaml').read_bytes())
  self.assertIn('new cert',(candidate.parent/'apisix.yaml').read_text())
 def test_shadowed_managed_mount_fails_before_gateway_effect(self):
  previous,compose,_=self.split_active()
  volumes=compose['services']['gateway']['volumes']
  for shadow in ('/shadow:/usr/local/apisix/conf:ro','/shadow://usr/local/apisix/conf/apisix.yaml:ro',
                 {'type':'bind','source':'/shadow','target':'/usr/local/apisix/conf/apisix.yaml','read_only':True}):
   with self.subTest(shadow=shadow):
    volumes.append(shadow);Path(previous['compose']).write_text(json.dumps(compose))
    with self.assertRaisesRegex(renewal.Failure,'unsupported_gateway_mount'):renewal.install(self.config,self.cert,self.key)
    volumes.pop()
  self.activate.assert_not_called()
 def test_split_mount_rejects_other_readable_private_key_material(self):
  _,_,mounts=self.split_active()
  mounts.chmod(0o755);(mounts/'apisix.yaml').chmod(0o644)
  with self.assertRaisesRegex(renewal.Failure,'unsupported_gateway_mount'):renewal.install(self.config,self.cert,self.key)
  self.activate.assert_not_called()
 def test_same_leaf_changed_chain_still_activates(self):
  self.active();renewal.install(self.config,self.cert,self.key)
  self.activate.assert_called_once() # mocked old/new leaf identity is deliberately equal
 def test_api_renewal_selects_explicit_id_and_preserves_file_certificate_when_first(self):
  old,_=self.active();source=Path(old['compose']).parent/'apisix.yaml'
  document=json.loads(source.read_text().removesuffix('\n#END\n'))
  file={'id':'pts-files','snis':['files.pts.example.test'],'cert':'file cert','key':'file key'}
  document['ssls'][0]['snis']=['api.example.test'];document['ssls'].insert(0,file)
  source.write_text(json.dumps(document)+'\n#END\n')
  observed=[]
  self.leaf_fingerprint.side_effect=lambda path,budget:(observed.append(path.read_text()) or 'fingerprint')
  self.assertEqual(renewal.install(self.config,self.cert,self.key)['outcome'],'activated')
  current=json.loads((self.state/'current.json').read_text());updated=json.loads((Path(current['compose']).parent/'apisix.yaml').read_text().removesuffix('\n#END\n'))
  self.assertEqual(updated['ssls'][0],file);self.assertEqual(updated['ssls'][1]['cert'],'new cert')
  self.assertEqual(observed,['old cert'])
  self.assertEqual(renewal.install(self.config,self.cert,self.key)['outcome'],'already_active')
 def test_ambiguous_api_certificate_or_shared_sni_never_activates(self):
  old,_=self.active();source=Path(old['compose']).parent/'apisix.yaml'
  document=json.loads(source.read_text().removesuffix('\n#END\n'));document['ssls'][0]['snis']=['api.example.test']
  for extra in ({'id':'api','snis':['files.example.test'],'cert':'other','key':'other'}, {'id':'files','snis':['api.example.test'],'cert':'other','key':'other'}):
   source.write_text(json.dumps({**document,'ssls':[document['ssls'][0],extra]})+'\n#END\n')
   with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
   self.activate.assert_not_called()
 def test_failure_restores_exact_prior_gateway_and_pointer(self):
  old,_=self.active();self.verify_retry.side_effect=[renewal.Failure('served_mismatch'),None]
  with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.assertEqual(json.loads((self.state/'current.json').read_text()),old)
  self.assertEqual(self.activate.call_args_list[-1].args[0],Path(old['compose']))
  self.assertEqual(self.evidence()['recovery'],'verified');self.assertEqual(self.evidence()['code'],'served_mismatch')
 def test_incorrect_anonymous_200_body_never_records_tls_activation(self):
  base=self.root;fingerprint=hashlib.sha256(b'synthetic-cert').hexdigest();self.validate.return_value=self.leaf_fingerprint.return_value=fingerprint
  self.verify_retry.side_effect=lambda api,expected,budget:renewal.verify_served(api,expected,budget)
  with patch.object(renewal.ssl,'create_default_context') as context,patch.object(renewal.socket,'create_connection'),patch.object(renewal.http.client,'HTTPResponse') as response:
   context.return_value.wrap_socket.return_value.__enter__.return_value.getpeercert.return_value=b'synthetic-cert';response.return_value.status=200
   response.return_value.length=None
   for number,body in enumerate((b'[{"id":"pts"}]',b'{"apps":[{"id":"pts"}],"protected_access_status":"sign_in_required"}',b'{"apps":[],"protected_access_status":"unavailable"}',b'not-json',
                                 b'{"apps":[{"id":"pts"}],"protected_access_status":"sign_in_required","apps":[]}')):
    with self.subTest(body=body):
     self.root=base/str(number);self.root.mkdir();self.state=self.root/'state';self.state.mkdir();self.config={**self.config,'state_dir':str(self.state),'cert':str(self.root/'installed/cert'),'key':str(self.root/'installed/key')};old,_=self.active();response.return_value.read.return_value=body
     with self.assertRaises(renewal.Failure) as error:renewal.install(self.config,self.cert,self.key)
     self.assertEqual(error.exception.code,'api_route_health');self.assertEqual(json.loads((self.state/'current.json').read_text()),old);self.assertEqual(self.evidence()['outcome'],'failed');self.assertEqual(self.evidence()['code'],'api_route_health');self.assertTrue((self.state/'tls-pending.json').exists())
 def test_second_installed_copy_failure_restores_previous_pair(self):
  for field in ['cert','key']:
   path=Path(self.config[field]);path.parent.mkdir(exist_ok=True);path.write_text('previous '+field)
  original=renewal.atomic
  def fail_second(path,content,*args,**kwargs):
   if path==Path(self.config['key']) and content==b'new key':raise OSError('sensitive external diagnostic')
   return original(path,content,*args,**kwargs)
  with patch.object(renewal,'atomic',side_effect=fail_second):
   with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  for field in ['cert','key']:self.assertEqual(Path(self.config[field]).read_text(),'previous '+field)
  self.assertNotIn('sensitive',json.dumps(self.evidence()))
  self.assertFalse((self.state/'tls-pending.json').exists())
 def test_interruption_after_gateway_mutation_recovers_and_has_prior_intent(self):
  old,_=self.active();control=renewal.Control()
  def activation(path,budget):
   self.assertTrue((self.state/'tls-pending.json').exists())
   if path!=Path(old['compose']):os.kill(os.getpid(),signal.SIGTERM)
  self.activate.side_effect=activation
  previous_handler=signal.signal(signal.SIGTERM,control.stop)
  try:
   with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key,control)
  finally:signal.signal(signal.SIGTERM,previous_handler)
  self.assertEqual(self.activate.call_args_list[-1].args[0],Path(old['compose']))
  self.assertEqual(json.loads((self.state/'current.json').read_text()),old)
  self.assertTrue(self.evidence()['interrupted']);self.assertEqual(self.evidence()['recovery'],'verified')
 def test_failed_recovery_is_reconciled_before_retrying_adoption(self):
  old,_=self.active();self.verify_retry.side_effect=[renewal.Failure('api_route_health'),renewal.Failure('served_connection')]
  with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.assertTrue((self.state/'tls-pending.json').exists());self.assertEqual(self.evidence()['recovery'],'failed')
  self.verify_retry.side_effect=None;self.validate.reset_mock()
  report=renewal.install(self.config,self.cert,self.key)
  self.assertEqual(report['outcome'],'recovered_retry_required');self.validate.assert_not_called()
  self.assertEqual(self.activate.call_args_list[-1].args[0],Path(old['compose']))
  self.assertFalse((self.state/'tls-pending.json').exists())
  self.assertEqual(renewal.install(self.config,self.cert,self.key)['outcome'],'activated')
 def test_busy_lock_does_not_replace_copies(self):
  with (self.state/'release.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
   with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.validate.assert_not_called();self.assertEqual(self.evidence()['code'],'release_busy')
 def test_invalid_certificate_does_not_replace_copies(self):
  self.validate.side_effect=renewal.Failure('certificate_trust')
  with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.assertFalse(Path(self.config['key']).exists());self.assertEqual(self.evidence()['code'],'certificate_trust')

class ProductionVerificationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  from tls_fixture import certificates
  cls.temp=tempfile.TemporaryDirectory();cls.root=Path(cls.temp.name)
  cls.ca,cls.key,cls.leaf,cls.chain,cls.short=certificates(cls.root)
 @classmethod
 def tearDownClass(cls):cls.temp.cleanup()
 def test_unpadded_leaf_fingerprint_excludes_remaining_chain(self):
  leaf=ssl.PEM_cert_to_DER_cert(self.leaf.read_text())
  self.assertEqual(len(leaf)%3,0)
  self.assertEqual(renewal.leaf_fingerprint(self.chain),hashlib.sha256(leaf).hexdigest())
 def test_real_validation_has_safe_error_categories(self):
  with patch.dict(os.environ,{'SSL_CERT_FILE':str(self.ca)}):
   self.assertEqual(renewal.validate(self.chain,self.key,'api.example.test'),renewal.leaf_fingerprint(self.leaf))
   for args,code in [((self.chain,self.key,'wrong.test'),'certificate_hostname'),((self.chain,self.root/'ca.key','api.example.test'),'certificate_key_mismatch'),((self.short,self.key,'api.example.test'),'certificate_expiry')]:
    with self.assertRaises(renewal.Failure) as raised:renewal.validate(*args)
    self.assertEqual(raised.exception.code,code)
  with patch.dict(os.environ,{'SSL_CERT_FILE':'/nonexistent-test-ca'}):
   with self.assertRaises(renewal.Failure) as raised:renewal.validate(self.chain,self.key,'api.example.test')
   self.assertEqual(raised.exception.code,'certificate_trust')
 def test_production_verifier_accepts_real_tls_and_rejects_mismatch_bad_route_and_untrusted(self):
  received=[];status=[200]
  class Handler(http.server.BaseHTTPRequestHandler):
   def do_GET(self):
    received.append(self.path);self.send_response(status[0]);self.end_headers();self.wfile.write(b'{"apps":[],"protected_access_status":"sign_in_required"}')
   def log_message(self,*args):pass
  server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
  context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(self.chain,self.key)
  server.socket=context.wrap_socket(server.socket,server_side=True)
  thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   api='https://api.example.test:'+str(server.server_port);fingerprint=renewal.leaf_fingerprint(self.chain)
   with patch.dict(os.environ,{'SSL_CERT_FILE':str(self.ca)}):
    renewal.verify_served(api,fingerprint)
    self.assertEqual(received,['/directory/api/v2/me/apps'])
    with self.assertRaises(renewal.Failure) as raised:renewal.verify_served(api,'0'*64)
    self.assertEqual(raised.exception.code,'served_fingerprint')
    status[0]=503
    with self.assertRaises(renewal.Failure) as raised:renewal.verify_served(api,fingerprint)
    self.assertEqual(raised.exception.code,'api_route_health')
   with patch.dict(os.environ,{'SSL_CERT_FILE':'/nonexistent-test-ca'}):
    with self.assertRaises(renewal.Failure) as raised:renewal.verify_served(api,fingerprint)
    self.assertEqual(raised.exception.code,'served_trust')
  finally:
   server.shutdown();server.server_close();thread.join(timeout=2)

class ReviewRegressions(unittest.TestCase):
 setUp=AdoptionTests.setUp
 active=AdoptionTests.active
 evidence=AdoptionTests.evidence
 def test_diagnostic_write_failure_never_skips_recovery(self):
  old,_=self.active();real_save=renewal.save
  self.verify_retry.side_effect=[renewal.Failure('api_route_health'),None]
  def failing_diagnostic(path,document):
   if document.get('recovery')=='failed':raise OSError('private disk detail')
   return real_save(path,document)
  with patch.object(renewal,'save',side_effect=failing_diagnostic):
   with self.assertRaises(renewal.Failure) as error:renewal.install(self.config,self.cert,self.key)
  self.assertEqual(error.exception.code,'api_route_health')
  self.assertEqual(self.activate.call_args_list[-1].args[0],Path(old['compose']))
  self.assertFalse((self.state/'tls-pending.json').exists())
 def test_unchanged_pre_activation_and_active_create_no_backups(self):
  renewal.install(self.config,self.cert,self.key)
  self.assertEqual(list(self.state.glob('tls-backup-*')),[])
  with patch.object(renewal,'install_pair') as pair:
   renewal.install(self.config,self.cert,self.key);pair.assert_not_called()
  self.active();renewal.install(self.config,self.cert,self.key)
  self.assertEqual(list(self.state.glob('tls-backup-*')),[])
  self.activate.reset_mock()
  with patch.object(renewal,'install_pair') as pair:
   renewal.install(self.config,self.cert,self.key);pair.assert_not_called()
  self.activate.assert_not_called()
 def test_failed_recovery_preserves_safe_error_codes(self):
  self.active();self.verify_retry.side_effect=[renewal.Failure('api_route_health'),renewal.Failure('served_trust')]
  with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.assertEqual(self.evidence()['code'],'api_route_health');self.assertEqual(self.evidence()['recovery_code'],'served_trust')
  self.verify_retry.side_effect=renewal.Failure('served_fingerprint')
  with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.assertEqual(self.evidence()['prior_recovery_code'],'served_fingerprint')
 def test_uncertain_release_blocks_tls_before_effects(self):
  (self.state/'release-pending.json').write_text('{}')
  with self.assertRaises(renewal.Failure) as error:renewal.install(self.config,self.cert,self.key)
  self.assertEqual(error.exception.code,'release_activation_pending');self.validate.assert_not_called();self.activate.assert_not_called()
 def test_routine_evidence_is_bounded_but_recovery_references_survive(self):
  protected=self.state/'tls-1.json';protected.write_text(json.dumps({'outcome':'already_active'}))
  (self.state/'current.json').write_text(json.dumps({'tls_evidence':str(protected)}))
  failed=self.state/'tls-2.json';failed.write_text(json.dumps({'outcome':'failed','recovery':'failed'}))
  for number in range(3,110):(self.state/f'tls-{number}.json').write_text(json.dumps({'outcome':'already_active'}))
  renewal.prune_evidence(self.state)
  self.assertTrue(protected.exists());self.assertTrue(failed.exists());self.assertLessEqual(len(list(self.state.glob('tls-*.json'))),98)

 def test_docker_timeout_retains_intent_even_after_recovery_probe_succeeds(self):
  self.active();self.activate.side_effect=[renewal.Failure('command_timeout'),None]
  with self.assertRaises(renewal.Failure):renewal.install(self.config,self.cert,self.key)
  self.assertTrue(json.loads((self.state/'tls-pending.json').read_text())['docker_state_uncertain'])
  self.assertEqual(self.evidence()['code'],'command_timeout');self.assertEqual(self.evidence()['recovery_code'],'docker_state_uncertain')


class KdgAdoptionTests(unittest.TestCase):
    setUp = AdoptionTests.setUp
    active = AdoptionTests.active

    def test_kdg_job_leaves_the_installed_shared_coordinator_journal_to_its_owner(self):
        self.active_with_kdg()
        pending = self.state / 'tls-pending.json'
        data = json.dumps({'schema_version': 2, 'selection': {'owner': 'api'}})
        pending.write_text(data)
        with self.assertRaises(renewal.Failure) as caught:
            renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
        self.assertEqual(caught.exception.code, 'shared_tls_recovery_pending')
        self.assertEqual(pending.read_text(), data)
        self.activate.assert_not_called()
        self.validate.assert_not_called()

    def test_kdg_job_respects_pending_maintenance(self):
        for marker in ('maintenance-pending.json', 'maintenance-forward-pending.json', 'forward-pending.json'):
            with self.subTest(marker=marker):
                path = self.state / marker
                path.write_text('{}')
                with self.assertRaises(renewal.Failure) as caught:
                    renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
                self.assertEqual(caught.exception.code, 'maintenance_pending')
                path.unlink()
        self.activate.assert_not_called()
        self.validate.assert_not_called()

    def test_kdg_job_rejects_destinations_in_certbot_storage(self):
        self.active_with_kdg()
        archive = self.root / 'letsencrypt' / 'archive' / 'kdg.machon.io'
        archive.mkdir(parents=True)
        alias = self.root / 'archive-alias'
        alias.symlink_to(archive, target_is_directory=True)
        for destination in (archive, alias):
            with self.subTest(destination=destination):
                self.config['kdg_tls']['key'] = str(destination / 'privkey2.pem')
                with self.assertRaises(renewal.Failure) as caught:
                    renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
                self.assertEqual(caught.exception.code, 'invalid_target')
        self.assertEqual(list(archive.iterdir()), [])
        self.validate.assert_not_called()
        self.activate.assert_not_called()

    def active_with_kdg(self):
        old, compose = self.active()
        route_file = Path(old['compose']).parent / 'apisix.yaml'
        document = {
            'routes': [{'id': 'shared'}, {'id': 'kdg-api', 'host': 'kdg.machon.io'}],
            'ssls': [
                {'id': 'kdg', 'snis': ['kdg.machon.io'], 'cert': 'old kdg cert', 'key': 'old kdg key'},
                {'id': 'api', 'snis': ['api.example.test'], 'cert': 'old api cert', 'key': 'old api key'},
                {'id': 'pts-files', 'snis': ['files.example.test'], 'cert': 'file cert', 'key': 'file key'},
            ],
        }
        route_file.write_text(json.dumps(document) + '\n#END\n')
        self.config['kdg_tls'] = {name: str(self.root / 'kdg-installed' / name) for name in ('cert', 'key')}
        self.leaf_fingerprint.side_effect = lambda path, budget: path.read_text()
        return old, compose, document

    def test_kdg_updates_only_its_certificate_and_checks_both_routes(self):
        old, compose, routes = self.active_with_kdg()
        report = renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
        self.assertEqual(report['outcome'], 'activated')
        current = json.loads((self.state / 'current.json').read_text())
        published = Path(current['compose'])
        updated = json.loads((published.parent / 'apisix.yaml').read_text().removesuffix('\n#END\n'))
        self.assertEqual(updated['routes'], routes['routes'])
        self.assertEqual(updated['ssls'], [{**routes['ssls'][0], 'cert': 'new cert', 'key': 'new key'},
                                          *routes['ssls'][1:]])
        self.assertEqual(current['sha'], old['sha'])
        self.assertEqual(json.loads(published.read_text())['services']['api'], compose['services']['api'])
        self.assertEqual(Path(self.config['kdg_tls']['cert']).read_text(), 'new cert')
        self.assertFalse(Path(self.config['cert']).exists())
        self.assertEqual([(call.args[0], call.args[1]) for call in self.verify_retry.call_args_list], [
            ('https://kdg.machon.io', 'fingerprint'), (self.config['api'], 'old api cert'),
        ])

    def test_shared_job_recovers_pending_kdg_copies_and_gateway(self):
        old, _, _ = self.active_with_kdg()
        installed = Path(self.config['kdg_tls']['cert']).parent
        for name in ('cert', 'key'):
            destination = Path(self.config['kdg_tls'][name])
            destination.parent.mkdir(exist_ok=True)
            destination.write_text('installed kdg ' + name)
        alias = self.root / 'kdg-destination-link'
        alias.symlink_to(installed, target_is_directory=True)
        self.config['kdg_tls'] = {name: str(alias / name) for name in ('cert', 'key')}
        original = renewal.install_pair

        def interrupted(*args):
            original(*args)
            raise renewal.Failure('interrupted')

        self.verify_retry.side_effect = [None, None, renewal.Failure('served_trust')]
        with patch.object(renewal, 'install_pair', side_effect=interrupted), self.assertRaises(renewal.Failure):
            renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
        self.assertEqual(Path(self.config['kdg_tls']['cert']).read_text(), 'new cert')
        pending = json.loads((self.state / 'tls-pending.json').read_text())
        self.assertEqual(pending['certificate_paths']['cert'], str(installed / 'cert'))
        self.verify_retry.reset_mock(side_effect=True)
        self.validate.reset_mock()
        self.activate.reset_mock()
        replacement = self.root / 'different-kdg-destination'
        replacement.mkdir()
        alias.unlink()
        alias.symlink_to(replacement, target_is_directory=True)
        with self.assertRaises(renewal.Failure) as raised:
            renewal.install(self.config, self.cert, self.key)
        self.assertEqual(raised.exception.code, 'prior_recovery_failed')
        self.activate.assert_not_called()
        self.assertEqual(list(replacement.iterdir()), [])
        alias.unlink()
        alias.symlink_to(installed, target_is_directory=True)
        report = renewal.install(self.config, self.cert, self.key)
        self.assertEqual(report['outcome'], 'recovered_retry_required')
        self.validate.assert_not_called()
        self.assertEqual(json.loads((self.state / 'current.json').read_text()), old)
        self.assertEqual(Path(self.config['kdg_tls']['cert']).read_text(), 'installed kdg cert')
        self.assertEqual(Path(self.config['kdg_tls']['key']).read_text(), 'installed kdg key')
        self.assertFalse(Path(self.config['cert']).exists())
        self.assertFalse((self.state / 'tls-pending.json').exists())
        self.assertEqual([(call.args[0], call.args[1]) for call in self.verify_retry.call_args_list], [
            ('https://kdg.machon.io', 'old kdg cert'), (self.config['api'], 'old api cert'),
        ])

    def test_kdg_job_recovers_legacy_shared_journal(self):
        old, _, _ = self.active_with_kdg()
        self.verify_retry.side_effect = [renewal.Failure('served_trust'), renewal.Failure('served_trust')]
        with self.assertRaises(renewal.Failure):
            renewal.install(self.config, self.cert, self.key)
        self.assertNotIn('certificate_id', json.loads((self.state / 'tls-pending.json').read_text()))
        self.verify_retry.reset_mock(side_effect=True)
        self.validate.reset_mock()
        report = renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
        self.assertEqual(report['outcome'], 'recovered_retry_required')
        self.assertEqual(report['recovered_certificate_id'], 'api')
        self.assertEqual(json.loads((self.state / 'current.json').read_text()), old)
        self.assertEqual(self.verify_retry.call_args.args[:2], (self.config['api'], 'old api cert'))
        self.validate.assert_not_called()
        self.assertFalse((self.state / 'tls-pending.json').exists())

    def test_kdg_rejects_absent_route_certificate_and_overlapping_copies(self):
        old, _, routes = self.active_with_kdg()
        route_file = Path(old['compose']).parent / 'apisix.yaml'
        for entries in (routes['ssls'][1:], [{**routes['ssls'][0], 'snis': []}, *routes['ssls'][1:]],
                        [*routes['ssls'], {'id': 'shadow', 'snis': ['KDG.machon.io']}],
                        [{**routes['ssls'][0], 'snis': ['api.example.test']}, *routes['ssls'][1:]]):
            with self.subTest(entries=entries):
                route_file.write_text(json.dumps({**routes, 'ssls': entries}) + '\n#END\n')
                with self.assertRaises(renewal.Failure) as raised:
                    renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
                self.assertEqual(raised.exception.code, 'unsupported_tls_configuration')
        route_file.write_text(json.dumps(routes) + '\n#END\n')
        file_pair = {name: str(self.root / 'file-tls' / name) for name in ('cert', 'key')}
        self.config['file_origins'] = {'pts': file_pair}
        for overlap in (self.config['cert'], file_pair['cert'], str(self.cert)):
            with self.subTest(overlap=overlap):
                self.config['kdg_tls']['key'] = overlap
                with self.assertRaises(renewal.Failure) as raised:
                    renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
                self.assertEqual(raised.exception.code, 'invalid_target')
        self.activate.assert_not_called()
        self.assertFalse((self.state / 'tls-pending.json').exists())

    def test_kdg_cannot_stage_before_gateway_activation(self):
        self.config['kdg_tls'] = {name: str(self.root / 'kdg-installed' / name) for name in ('cert', 'key')}
        with self.assertRaises(renewal.Failure) as raised:
            renewal.install(self.config, self.cert, self.key, certificate_id='kdg')
        self.assertEqual(raised.exception.code, 'kdg_gateway_not_active')
        self.validate.assert_not_called()
        self.activate.assert_not_called()


class KdgServedVerificationTests(unittest.TestCase):
    def test_http_parser_checks_the_deadline_between_raw_reads(self):
        connection = Mock()
        budget = Mock()
        partial = b'HTTP/1.1 401 Unauthorized\r\nContent-Length: 8\r\n\r\nabc'

        def first_read(buffer):
            buffer[:len(partial)] = partial
            return len(partial)

        connection.recv_into.side_effect = first_read
        budget.timeout.side_effect = [5, renewal.Failure('operation_timeout')]
        response = http.client.HTTPResponse(renewal.ProbeReader(connection, budget))
        response.begin()
        with self.assertRaises(renewal.Failure) as raised:
            response.read(65537)
        self.assertEqual(raised.exception.code, 'operation_timeout')
        connection.recv_into.assert_called_once()

    def test_trusted_kdg_sni_requires_the_private_anonymous_context_response(self):
        from tls_fixture import certificates

        requests = []
        valid_body = b'{"error_id":"authentication_required","error":"The request could not be completed."}'
        response = [401, 'private, no-store', valid_body, len(valid_body), 'Bearer']

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append((self.path, self.headers['Host']))
                self.send_response(response[0])
                self.send_header('Cache-Control', response[1])
                self.send_header('Content-Length', str(response[3]))
                if response[4]:
                    self.send_header('WWW-Authenticate', response[4])
                self.end_headers()
                self.wfile.write(response[2])

            def log_message(self, *args):
                pass

        with tempfile.TemporaryDirectory() as directory:
            ca, key, _, chain, _ = certificates(Path(directory), 'kdg.machon.io')
            with http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain(chain, key)
                server.socket = context.wrap_socket(server.socket, server_side=True)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    target = f'https://kdg.machon.io:{server.server_port}'
                    fingerprint = renewal.leaf_fingerprint(chain)
                    with patch.dict(os.environ, {'SSL_CERT_FILE': str(ca)}):
                        renewal.verify_served(target, fingerprint)
                        self.assertEqual(requests, [('/api/v1/context', f'kdg.machon.io:{server.server_port}')])
                        wrong_code = b'{"error_id":"access_denied","error":"Denied."}'
                        incomplete = b'{"error_id":"authentication_required"}'
                        too_large = valid_body + b' ' * 65537
                        for changed in ([200, *response[1:]], [401, 'public', valid_body, len(valid_body), 'Bearer'],
                                        [401, response[1], wrong_code, len(wrong_code), 'Bearer'],
                                        [401, response[1], incomplete, len(incomplete), 'Bearer'],
                                        [401, response[1], valid_body, len(valid_body), None],
                                        [401, response[1], valid_body, len(valid_body) + 5, 'Bearer'],
                                        [401, response[1], too_large, len(too_large), 'Bearer']):
                            with self.subTest(changed=changed):
                                response[:] = changed
                                with self.assertRaises(renewal.Failure) as raised:
                                    renewal.verify_served(target, fingerprint)
                                self.assertEqual(raised.exception.code, 'kdg_route_health')
                finally:
                    server.shutdown()
                    thread.join(timeout=2)
