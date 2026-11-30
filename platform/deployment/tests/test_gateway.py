import json
import importlib.util
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).parents[1]))
spec=importlib.util.spec_from_file_location('gateway',Path(__file__).parents[1]/'render_gateway.py')
gateway=importlib.util.module_from_spec(spec);spec.loader.exec_module(gateway)
class Routing(unittest.TestCase):
 def test_routes_are_host_and_tls_scoped(self):
  routes=gateway.routes()
  self.assertEqual(len(routes),3)
  for route in routes:
   self.assertEqual(route['host'],'api.scribeswell.com')
   self.assertIn(['scheme','==','https'],route['vars'])
   self.assertEqual(route['methods'],['GET','OPTIONS'])
   self.assertEqual(route['plugins']['cors']['allow_origins'],'https://scribeswell.com')
  self.assertEqual(next(r for r in routes if r['id']=='directory')['uris'],['/directory/api/v2/me/apps','/directory/api/me/apps','/directory/api/me/context'])
if __name__=='__main__':unittest.main()

class ComposeContract(unittest.TestCase):
 def test_compose_raw_environment_version_gate(self):
  from unittest.mock import patch
  with patch.object(gateway.subprocess,'check_output',return_value='2.29.9'):
   with self.assertRaises(ValueError):gateway.require_compose()
  with patch.object(gateway.subprocess,'check_output',return_value='v2.30.0'):self.assertEqual(gateway.require_compose(),'2.30.0')
 def test_methods_follow_manifest_and_healthcheck_uses_declared_path(self):
  manifests=gateway.load_manifests();m=next(x for x in manifests if 'public' in x);m['public']['methods']=['POST','OPTIONS']
  route=gateway.routes(manifests=[m])[0];self.assertEqual(route['methods'],['POST','OPTIONS']);self.assertEqual(route['plugins']['cors']['allow_methods'],'POST,OPTIONS')
 def test_rendered_services_have_declared_health_and_raw_env_files(self):
  import tempfile
  from unittest.mock import patch
  manifests=gateway.load_manifests();manifests[0]['health_path']='/custom-health'
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);env=root/'env';env.mkdir();cert=root/'cert';cert.write_text('fixture');key=root/'key';key.write_text('fixture')
   for m in manifests:(env/m['env_file']).write_text('PASSWORD=literal$dollar${VALUE}$$\n')
   import content_policy_fixture
   content_policy_fixture.prepare(env)
   with patch.object(gateway,'validate_policy',side_effect=content_policy_fixture.validate),patch.object(gateway,'load_manifests',return_value=manifests),patch.object(gateway.subprocess,'run') as run,patch.object(gateway.subprocess,'check_output',return_value=b'publickey') as capture:
    services=gateway.render(root/'out',env,{m['id']:'fixture@sha256:'+'0'*64 for m in manifests},'https://stage.test','https://api.stage.test',cert,key,'staging',file_origins={'pts':{'origin':'https://files.pts.stage.test','frontend_origin':'https://stage.test','cert':str(cert),'key':str(key)}})
   self.assertEqual(len(run.call_args_list)+len(capture.call_args_list),8)
   for call in [*run.call_args_list,*capture.call_args_list]:self.assertEqual(call.kwargs['timeout'],10)
   self.assertIn('/custom-health',services[manifests[0]['id']]['healthcheck']['test'][-1]);self.assertEqual(services[manifests[0]['id']]['env_file'][0]['format'],'raw')

   content=services['content']
   self.assertEqual(content['volumes'],[{'type':'bind','source':str(env/'content-service-policy.json'),'target':'/run/secrets/content-service-policy.json','read_only':True,'bind':{'create_host_path':False}}])
   compose=json.loads((root/'out/compose.json').read_text())
   self.assertEqual(compose['networks'],{'default':{'enable_ipv6':True}})
   self.assertEqual({name for name,service in services.items() if service.get('ports')},{'gateway'})
   self.assertFalse(any(service.get('network_mode') for service in services.values()))


class KdgGatewayContract(unittest.TestCase):
    def test_retained_projection_has_only_the_gateway_on_the_kdg_bridge(self):
        import tempfile
        from unittest.mock import patch

        manifests = gateway.load_manifests()
        certificate = {'id': 'kdg', 'snis': ['kdg.machon.io'], 'cert': 'kdg leaf', 'key': 'kdg key'}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = root / 'env'
            env.mkdir()
            cert, key = root / 'shared-cert', root / 'shared-key'
            cert.write_text('shared certificate')
            key.write_text('shared key')
            for manifest in manifests:
                (env / manifest['env_file']).touch()
            site = 'https://scribeswell.com'
            files = {'pts': {'origin': 'https://files.scribeswell.com', 'frontend_origin': site,
                             'cert': str(cert), 'key': str(key)}}
            images = {manifest['id']: 'fixture@sha256:' + '0' * 64 for manifest in manifests}
            with (
                patch.object(gateway, 'validate_policy', return_value={}),
                patch.object(gateway.subprocess, 'run'),
                patch.object(gateway.subprocess, 'check_output', return_value=b'publickey'),
            ):
                gateway.render(root / 'active', env, images, site, 'https://api.scribeswell.com',
                               cert, key, 'production', file_origins=files, kdg_certificate=certificate)
            compose_path = root / 'active/compose.json'
            compose = json.loads(compose_path.read_text())
            self.assertEqual(set(compose['services']), {manifest['id'] for manifest in manifests} | {'gateway'})
            self.assertEqual(compose['services']['gateway']['networks'], ['default', 'kdg_ingress'])
            self.assertEqual(compose['networks']['kdg_ingress'], {'name': 'kdg-production-ingress', 'external': True})
            self.assertFalse(any('networks' in service for name, service in compose['services'].items()
                                 if name != 'gateway'))
            artifacts = [{'path': name, 'bytes': 1, 'sha256': 'a' * 64}
                         for name in ('index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg', 'assets/main.js')]
            pointer = {'compose': str(compose_path), 'kdg_frontend': artifacts}
            self.assertEqual(gateway.retained_kdg_certificate(pointer, 'production'), certificate)
            routes_path = compose_path.with_name('apisix.yaml')
            document = json.loads(routes_path.read_text().removesuffix('\n#END\n'))
            self.assertEqual([entry['id'] for entry in document['ssls']], ['api', 'pts-files', 'kdg'])
            self.assertEqual([route['id'] for route in document['routes'] if route['host'] == 'kdg.machon.io'],
                             ['kdg-api', 'kdg-web'])
            unsafe = {'path': '../private.env', 'bytes': 1, 'sha256': 'a' * 64}
            for invalid in ({'compose': str(compose_path)}, {**pointer, 'kdg_frontend': []},
                            {**pointer, 'kdg_frontend': [*artifacts, unsafe]},
                            {**pointer, 'kdg_frontend': [*artifacts, artifacts[0]]}):
                with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, 'kdg_gateway_predecessor_invalid'):
                    gateway.retained_kdg_certificate(invalid, 'production')
            compose['services']['gateway']['networks'].remove('kdg_ingress')
            compose_path.write_text(json.dumps(compose))
            with self.assertRaisesRegex(ValueError, 'kdg_gateway_predecessor_invalid'):
                gateway.retained_kdg_certificate(pointer, 'production')

    def test_dormant_release_keeps_no_kdg_binding(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            compose_path = Path(directory) / 'compose.json'
            compose_path.write_text(json.dumps({'services': {'gateway': {}}, 'networks': {'default': {}}}))
            compose_path.with_name('apisix.yaml').write_text('{"routes":[],"ssls":[]}\n#END\n')
            self.assertIsNone(gateway.retained_kdg_certificate({'compose': str(compose_path)}, 'production'))
            self.assertIsNone(gateway.retained_kdg_certificate(None, 'production'))
