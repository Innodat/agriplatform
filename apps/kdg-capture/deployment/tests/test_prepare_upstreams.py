import json
from pathlib import Path
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prepare_upstreams import compose_upstreams, prepare


class UpstreamPreparation(unittest.TestCase):
    def setUp(self):
        self.binding = {
            'schema_version': 1,
            'api_image': 'sha256:' + 'a' * 64,
            'web_image': 'sha256:' + 'b' * 64,
            'owner_install': '11111111-1111-4111-8111-111111111111',
            'database_stage': '22222222-2222-4222-8222-222222222222',
            'questionnaire_id': '33333333-3333-4333-8333-333333333333',
        }

    def test_production_projects_only_the_two_restricted_upstreams(self):
        composition = compose_upstreams(self.binding)
        self.assertEqual(composition['name'], 'kdg-production')
        self.assertEqual(composition['networks'], {
            'ingress': {'external': True, 'name': 'kdg-production-ingress'},
            'owners': {'external': True, 'name': 'kdg-production-owners'},
        })
        self.assertEqual(set(composition['services']), {'api', 'web'})
        api, web = (composition['services'][name] for name in ('api', 'web'))
        for name, service in (('api', api), ('web', web)):
            self.assertEqual(service['image'], self.binding[name + '_image'])
            self.assertEqual(service['pull_policy'], 'never')
            self.assertEqual(service['user'], '65532:65532')
            self.assertTrue(service['read_only'])
            self.assertEqual(service['cap_drop'], ['ALL'])
            self.assertEqual(service['security_opt'], ['no-new-privileges:true'])
            self.assertNotIn('ports', service)
        self.assertEqual(api['networks'], {'ingress': {'aliases': ['kdg-api']}, 'owners': {}})
        self.assertEqual(web['networks'], {'ingress': {'aliases': ['kdg-web']}})
        self.assertNotIn('env_file', web)
        self.assertNotIn('volumes', web)
        self.assertEqual(api['environment'], {
            'KDG_RUNTIME_PROFILE': 'production', 'KDG_QUESTIONNAIRE_ID': self.binding['questionnaire_id'],
        })
        stage = Path('/srv/agriplatform/private/kdg-capture')
        owner = stage / ('https-' + self.binding['owner_install'])
        database = stage / self.binding['database_stage']
        self.assertEqual(api['env_file'], [
            {'path': str(owner / 'kdg-owner-client.env'), 'format': 'raw'},
            {'path': str(database / 'runtime-database.env'), 'format': 'raw'},
        ])
        self.assertEqual(api['volumes'], [
            {'type': 'bind', 'source': str(owner / 'tls/owner-ca.pem'), 'target': '/run/kdg/owner-ca.pem',
             'read_only': True, 'bind': {'create_host_path': False}},
            {'type': 'bind', 'source': str(database / 'postgres-ca.pem'), 'target': '/run/kdg/postgres-ca.pem',
             'read_only': True, 'bind': {'create_host_path': False}},
        ])

    def test_rejects_unbound_overrides_and_nonimmutable_images(self):
        for changed in (
            {'api_image': 'kdg-capture-api:latest'},
            {'api_image': self.binding['web_image']},
            {'schema_version': True},
            {'api_image': None},
            {'owner_install': '/etc'},
            {'questionnaire_id': '00000000-0000-0000-0000-000000000000'},
            {'KDG_SERVICE_KEY': 'synthetic override'},
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                compose_upstreams(self.binding | changed)

    def test_output_creation_is_private_and_exclusive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binding = root / 'binding.json'
            binding.write_text(json.dumps(self.binding))
            output = root / 'compose.json'
            prepare(binding, output)
            before = output.read_bytes()
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            self.assertEqual(json.loads(before), compose_upstreams(self.binding))
            with self.assertRaises(FileExistsError):
                prepare(binding, output)
            self.assertEqual(output.read_bytes(), before)
            self.assertEqual(set(root.iterdir()), {binding, output})

    def test_duplicate_json_binding_refuses_before_writing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binding = root / 'binding.json'
            binding.write_text(json.dumps(self.binding)[:-1] + ', "schema_version": 1}')
            output = root / 'compose.json'
            with self.assertRaises(ValueError):
                prepare(binding, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
