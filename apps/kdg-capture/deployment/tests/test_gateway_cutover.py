from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prepare_gateway_cutover as cutover


class GatewayCutoverTests(unittest.TestCase):
    def setUp(self):
        self.source = Path('/previous/gateway')
        self.destination = Path('/cutover/gateway')
        self.shared = {'image': 'shared fixture', 'env_file': ['/protected/app.env']}
        self.compose = {
            'name': 'agriplatform-production',
            'services': {'directory': self.shared, 'gateway': {
                'ports': ['443:9443'], 'image': 'gateway fixture', 'volumes': [
                    str(self.source / name) + ':/usr/local/apisix/conf/' + name + ':ro'
                    for name in ('config.yaml', 'apisix.yaml')
                ],
            }},
            'networks': {'default': {'enable_ipv6': True}},
        }
        self.apisix = {
            'routes': [{'id': 'shared', 'host': 'api.example.test'}, {'id': 'files', 'host': 'files.example.test'}],
            'ssls': [{'id': 'api', 'snis': ['api.example.test'], 'cert': 'prior cert', 'key': 'prior key'},
                     {'id': 'pts-files', 'snis': ['files.example.test'], 'cert': 'files cert', 'key': 'files key'}],
        }
        self.certificate = {'id': 'kdg', 'snis': ['kdg.machon.io'], 'cert': 'new cert', 'key': 'new key'}

    def test_projection_preserves_shared_gateway_and_application_configuration(self):
        original = deepcopy((self.compose, self.apisix))
        compose, apisix = cutover.project_gateway(
            self.compose, self.apisix, self.source, self.destination, self.certificate)
        self.assertEqual((self.compose, self.apisix), original)
        self.assertEqual(compose['services']['directory'], self.shared)
        self.assertEqual(compose['networks']['default'], {'enable_ipv6': True})
        self.assertEqual(compose['services']['gateway'], {
            **self.compose['services']['gateway'],
            'networks': ['default', 'kdg_ingress'],
            'volumes': [line.replace(str(self.source), str(self.destination))
                        for line in self.compose['services']['gateway']['volumes']],
        })
        self.assertEqual(apisix['routes'][:2], self.apisix['routes'])
        self.assertEqual([item['id'] for item in apisix['routes'][2:]], ['kdg-api', 'kdg-web'])
        self.assertEqual(apisix['ssls'], [*self.apisix['ssls'], self.certificate])
        self.certificate['cert'] = 'changed'
        self.assertEqual(apisix['ssls'][-1]['cert'], 'new cert')

    def test_gateway_rejects_shadowed_writable_or_shared_ancestor_mounts(self):
        for volume in ('/shadow/apisix.yaml:/usr/local/apisix/conf/apisix.yaml:ro',
                       '/shadow:/usr/local/apisix/conf:ro',
                       '/shadow/apisix.yaml:/usr/local/apisix/conf/apisix.yaml:rw'):
            with self.subTest(volume=volume):
                compose = deepcopy(self.compose)
                compose['services']['gateway']['volumes'].append(volume)
                with self.assertRaisesRegex(ValueError, 'kdg_gateway_mounts_invalid'):
                    cutover.project_gateway(compose, self.apisix, self.source, self.destination, self.certificate)

    def test_preview_binds_all_three_prior_files_and_emits_only_metadata(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'gateway'
            source.mkdir()
            for index, mount in enumerate(self.compose['services']['gateway']['volumes']):
                self.compose['services']['gateway']['volumes'][index] = mount.replace(str(self.source), str(source))
            payloads = {
                'compose.json': json.dumps(self.compose).encode(),
                'apisix.yaml': (json.dumps(self.apisix) + '\n#END\n').encode(),
                'config.yaml': b'{"fixture": true}\n',
            }
            files = {cutover.BASELINE_FIELDS[name]: sha256(body).hexdigest() for name, body in payloads.items()}
            for name, body in payloads.items():
                (source / name).write_bytes(body)
            preview = cutover.preview_projection(source, root / 'candidate', files)
            self.assertEqual(preview['gateway_config_sha256'], files['gateway_config_sha256'])
            self.assertEqual(preview['status'], 'kdg_gateway_projection_preview')
            self.assertNotIn('prior key', json.dumps(preview))
            self.assertFalse((root / 'candidate').exists())
            add_routes = cutover.add_kdg_gateway

            def change_route(apisix, compose, certificate):
                add_routes(apisix, compose, certificate)
                apisix['routes'][-1]['upstream']['timeout']['read'] += 1

            with patch.object(cutover, 'add_kdg_gateway', side_effect=change_route):
                altered = cutover.preview_projection(source, root / 'candidate', files)
            self.assertEqual(altered['added_route_ids'], preview['added_route_ids'])
            self.assertEqual(altered['projected_compose_sha256'], preview['projected_compose_sha256'])
            self.assertNotEqual(altered['projected_apisix_structure_sha256'],
                                preview['projected_apisix_structure_sha256'])
            for name, body in payloads.items():
                with self.subTest(name=name):
                    (source / name).write_bytes(body + b' ')
                    with self.assertRaisesRegex(ValueError, 'kdg_gateway_baseline_changed'):
                        cutover.preview_projection(source, root / 'candidate', files)
                    (source / name).write_bytes(body)


if __name__ == '__main__':
    unittest.main()
