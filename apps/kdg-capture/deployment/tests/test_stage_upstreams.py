import json
from hashlib import sha256
from pathlib import Path
import ssl
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage_upstreams as stage
from prepare_upstreams import compose_upstreams


def request():
    binding = {
        'schema_version': 1, 'api_image': 'sha256:' + 'a' * 64, 'web_image': 'sha256:' + 'b' * 64,
        'owner_install': '11111111-1111-4111-8111-111111111111',
        'database_stage': '22222222-2222-4222-8222-222222222222',
        'questionnaire_id': '33333333-3333-4333-8333-333333333333',
    }
    return {
        'schema_version': 1, 'operation': '44444444-4444-4444-8444-444444444444', 'binding': binding,
        'compose_sha256': sha256(stage.json_bytes(compose_upstreams(binding))).hexdigest(),
        'org': '55555555-5555-4555-8555-555555555555', 'carrier': 'c' * 64, 'network': 'd' * 64,
        'shared_release': 'a' * 40, 'owner_ca_sha256': 'e' * 64, 'postgres_ca_sha256': 'f' * 64,
        'api_bundle_sha256': '1' * 64, 'frontend_manifest_sha256': '2' * 64, 'frontend_index_sha256': '3' * 64,
    }


class PrivateStaging(unittest.TestCase):
    def test_offline_check_binds_exact_request_and_renderer(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'request.json'
            document = request()
            path.write_text(json.dumps(document))
            digest = sha256(path.read_bytes()).hexdigest()
            with patch.object(stage, 'docker') as docker:
                self.assertEqual(stage.load_request(path, digest), document)
                path.write_text(json.dumps({**document, 'compose_sha256': '0' * 64}))
                with self.assertRaises(ValueError):
                    stage.load_request(path, digest)
                with self.assertRaises(ValueError):
                    stage.load_request(path, sha256(path.read_bytes()).hexdigest())
                docker.assert_not_called()

    def test_daemon_timeout_retains_intent_and_blocks_automatic_removal(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            value = request()
            with (
                patch.object(stage, 'baseline', return_value={'carrier_started_at': 'kept'}),
                patch.object(stage, 'host_preflight_locked'),
                patch.object(stage, 'check_images'),
                patch.object(stage, 'inventory', return_value=(None, {})),
                patch.object(stage, 'docker', side_effect=subprocess.TimeoutExpired('docker', 10)) as docker,
            ):
                with self.assertRaises(subprocess.TimeoutExpired):
                    stage.run_locked('stage', value, 'a' * 64, root)
                marker = json.loads((root / stage.PENDING).read_text())
                self.assertEqual(marker['phase'], 'creating_ingress')
                self.assertFalse((root / 'upstreams-verified.json').exists())
                with self.assertRaisesRegex(ValueError, 'kdg_upstream_daemon_settlement_required'):
                    stage.run_locked('recover', value, 'a' * 64, root)
                self.assertEqual(docker.call_count, 1)

    def test_unknown_ingress_member_cannot_be_removed_by_recovery(self):
        value = request()
        network = {'Id': 'e' * 64, 'Internal': True, 'Driver': 'bridge',
                   'Labels': {stage.OP_LABEL: value['operation']}, 'Containers': {'foreign': {}}}
        with patch.object(stage, 'docker') as docker:
            with self.assertRaisesRegex(ValueError, 'kdg_upstream_foreign_member'):
                stage.require_owned(value, network, {})
            docker.assert_not_called()

    def test_recover_finalizes_an_interrupted_verified_stage_without_removal(self):
        value = request()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            digest = 'a' * 64
            original = {'carrier_started_at': 'kept'}
            ingress = 'e' * 64
            observed = {'api': {'Id': '1' * 64}, 'web': {'Id': '2' * 64}}
            result = {'status': 'kdg_upstreams_staged_privately', 'packet_sha256': digest,
                      'ingress_id': ingress, 'baseline': original,
                      'containers': {role: item['Id'] for role, item in observed.items()}}
            stage.save(root / stage.VERIFIED, stage.json_bytes(result))
            stage.save(root / stage.PENDING, stage.json_bytes({
                'schema_version': 1, 'operation': value['operation'], 'packet_sha256': digest,
                'baseline': original, 'phase': 'probing', 'ingress_id': ingress,
            }))
            with (
                patch.object(stage, 'baseline', return_value=original),
                patch.object(stage, 'inventory', return_value=({'Id': ingress}, observed)),
                patch.object(stage, 'verify_running') as verify,
                patch.object(stage, 'docker') as docker,
            ):
                self.assertEqual(stage.run_locked('recover', value, digest, root), result)
                verify.assert_called_once()
                docker.assert_not_called()
            self.assertFalse((root / stage.PENDING).exists())
            self.assertTrue((root / stage.VERIFIED).exists())

    def test_explicit_recovery_can_withdraw_an_interrupted_verified_stage(self):
        value = request()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            digest = 'a' * 64
            original = {'carrier_started_at': 'kept'}
            ingress = 'e' * 64
            stage.save(root / stage.VERIFIED, stage.json_bytes({
                'status': 'kdg_upstreams_staged_privately', 'packet_sha256': digest,
                'ingress_id': ingress, 'baseline': original,
            }))
            stage.save(root / stage.PENDING, stage.json_bytes({
                'schema_version': 1, 'operation': value['operation'], 'packet_sha256': digest,
                'baseline': original, 'phase': 'probing', 'ingress_id': ingress,
            }))
            withdrawn = {'status': 'kdg_upstreams_recovered'}
            with (
                patch.object(stage, 'baseline', return_value=original),
                patch.object(stage, 'verify_running') as verify,
                patch.object(stage, 'recover', return_value=withdrawn) as recover,
            ):
                self.assertEqual(stage.run_locked('recover', value, digest, root, withdraw_incomplete=True),
                                 withdrawn)
                verify.assert_not_called()
                recover.assert_called_once()
            self.assertFalse((root / stage.PENDING).exists())
            self.assertFalse((root / stage.VERIFIED).exists())
            self.assertEqual(stage.read_record(root / ('upstreams-' + value['operation']) / 'recovery.json'),
                             withdrawn)

    def test_mounted_ca_mismatch_fails_before_the_probe_connects(self):
        with (
            patch.object(sys, 'argv', ['probe', 'a' * 64, 'b' * 64]),
            patch.object(Path, 'read_bytes', return_value=b'modified CA'),
            patch('socket.create_connection') as connect,
        ):
            with self.assertRaisesRegex(RuntimeError, 'kdg_upstream_mounted_ca_mismatch'):
                exec(compile(stage.API_TLS, 'hosted_tls_probe', 'exec'), {})
            connect.assert_not_called()

    def test_postgres_probe_uses_pinned_trust_with_hostname_verification(self):
        owner_ca = b'owner trust'
        postgres_ca = b'postgres trust'
        contexts = [ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT) for _ in range(2)]
        for context in contexts:
            context.verify_flags |= ssl.VERIFY_X509_STRICT
        args = ['probe', sha256(owner_ca).hexdigest(), sha256(postgres_ca).hexdigest()]
        env = {'KDG_OWN_DATABASE_URL': 'postgresql://db.example.test/db?hostaddr=192.0.2.1'}
        with (
            patch.object(sys, 'argv', args),
            patch.dict('os.environ', env, clear=True),
            patch.object(Path, 'read_bytes', side_effect=(owner_ca, postgres_ca)),
            patch.object(ssl, 'create_default_context', side_effect=contexts) as create_context,
            patch.object(ssl.SSLContext, 'wrap_socket', autospec=True) as wrap_socket,
            patch('socket.create_connection') as connect,
        ):
            connection = connect.return_value.__enter__.return_value
            connection.recv.return_value = b'S'
            exec(compile(stage.API_TLS, 'hosted_tls_probe', 'exec'), {})
            self.assertEqual([call.kwargs['cadata'] for call in create_context.call_args_list],
                             [owner_ca.decode(), postgres_ca.decode()])
            self.assertEqual([call.kwargs['server_hostname'] for call in wrap_socket.call_args_list],
                             ['kdg-owner.internal', 'db.example.test'])
            connection.sendall.assert_called_once_with(b'\x00\x00\x00\x08\x04\xd2\x16\x2f')
        self.assertTrue(contexts[0].verify_flags & ssl.VERIFY_X509_STRICT)
        self.assertFalse(contexts[1].verify_flags & ssl.VERIFY_X509_STRICT)
        for context in contexts:
            self.assertTrue(context.check_hostname)
            self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)

    def test_returned_compose_error_can_recover_under_new_shared_baseline(self):
        value = request()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            old = {'carrier_started_at': 'original', 'pointer_sha256': 'old'}
            current = {'carrier_started_at': 'restarted', 'pointer_sha256': 'renewed'}
            digest, identity = 'a' * 64, 'b' * 64
            with (
                patch.object(stage, 'baseline', side_effect=[old, current, current]),
                patch.object(stage, 'host_preflight_locked'),
                patch.object(stage, 'check_images'),
                patch.object(stage, 'inventory', return_value=(None, {})),
                patch.object(stage, 'inspect', return_value={'Id': value['network'],
                                                             'Containers': {value['carrier']: {}}}),
                patch.object(stage, 'docker', side_effect=[identity, subprocess.CalledProcessError(1, 'docker')]),
            ):
                with self.assertRaises(subprocess.CalledProcessError):
                    stage.run_locked('stage', value, digest, root)
                self.assertEqual(stage.read_record(root / stage.PENDING)['phase'], 'compose_returned_failure')
                self.assertEqual(stage.run_locked('recover', value, digest, root)['status'],
                                 'kdg_upstreams_recovered')
            self.assertFalse((root / stage.PENDING).exists())

    def test_compose_write_failure_keeps_earliest_recovery_intent(self):
        value = request()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            store = stage.save

            def fail_compose(path, payload):
                if path.name == 'compose.json':
                    raise OSError('synthetic write failure')
                store(path, payload)

            with (
                patch.object(stage, 'baseline', return_value={'baseline': 'kept'}),
                patch.object(stage, 'host_preflight_locked'),
                patch.object(stage, 'check_images'),
                patch.object(stage, 'inventory', return_value=(None, {})),
                patch.object(stage, 'save', side_effect=fail_compose),
                patch.object(stage, 'docker') as docker,
            ):
                with self.assertRaises(OSError):
                    stage.run_locked('stage', value, 'a' * 64, root)
                docker.assert_not_called()
            self.assertEqual(stage.read_record(root / stage.PENDING)['phase'], 'prepared')


if __name__ == '__main__':
    unittest.main()
