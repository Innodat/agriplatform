"""Offline refusal and custody controls for the packaged Studies packet."""

import http.client
import os
from pathlib import Path
import signal
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, call, patch

import leave_packaged_studies_fixture as fixture


class PackagedStudiesTests(unittest.TestCase):
    def setUp(self):
        self.nonce = 'a' * 32
        self.digest = 'b' * 64
        self.manifest = {'nonce': self.nonce}
        self.approval = {'scope': fixture.SCOPE, 'nonce': self.nonce, 'packet_sha256': self.digest,
                         'authority': fixture.source.STANDING_AUTHORITY}

    def test_envelope_rejects_reference_and_target_substitution(self):
        qualification = fixture.closed_json(
            fixture.private_read(fixture.QUALIFIED / 'qualification.json'))
        retained = fixture.closed_json(
            fixture.private_read(fixture.QUALIFIED / 'prepared-artifact.json'))
        account = '823f2d4c-d23a-47bd-9b35-cb3c2702b14b'
        actor = '1356ac85-de1f-43f7-aec8-c469a132fdcb'
        fresh = retained | {'account_id': account, 'service_actor_id': actor}
        fixture.verify_artifact(fresh, qualification, account, actor)
        mutations = (retained, fresh | {'qualified_account_id': account},
                     fresh | {'qualification_sha256': '0' * 64},
                     fresh | {'proof_sha256': {}}, fresh | {'extra': True})
        for mutated in mutations:
            with self.subTest(mutated=mutated), self.assertRaises(fixture.Refusal):
                fixture.verify_artifact(mutated, qualification, account, actor)

    def test_manifest_rechecks_targets_artifacts_and_tools(self):
        nonce = 'f' * 32
        packet = fixture.PACKETS / nonce
        manifest = fixture.packet_manifest(nonce, packet)
        fixture.verify_packet(packet, manifest)
        for section, name in (('target', 'network_subnet'), ('inputs', 'retained_source'),
                              ('inputs', 'openssl'), ('inputs', 'Docker')):
            changed = manifest | {section: manifest[section] | {name: 'different'}}
            with self.subTest(name=name), self.assertRaises(fixture.Refusal):
                fixture.verify_packet(packet, changed)

    def test_image_custody_hash_covers_exact_bytes_parsed(self):
        read = fixture.private_read
        custody = fixture.closed_json(read(fixture.CUSTODY))
        replaced = fixture.canonical(custody | {'published_image': 'substituted-image-digest'})

        def read_with_race(path, **kwargs):
            return replaced if path == fixture.CUSTODY else read(path, **kwargs)

        with patch.object(fixture, 'private_read', side_effect=read_with_race):
            with self.assertRaisesRegex(fixture.Refusal, 'reviewed custody'):
                fixture.packet_manifest(self.nonce, fixture.PACKETS / self.nonce)

    def test_sealed_source_driver_import_does_not_replace_standalone_entry(self):
        import leave_hosted_studies_fixture as standalone

        self.assertEqual(standalone.guard.NETWORK_SUBNET, '10.250.241.32/28')
        nonce = 'f' * 32
        fixture.packet_manifest(nonce, fixture.PACKETS / nonce)
        self.assertIs(fixture.load_driver().fixture, fixture.source)
        import leave_hosted_studies_fixture as subsequent

        self.assertIs(subsequent, standalone)
        self.assertIsNot(subsequent.guard, fixture.guard)
        self.assertEqual(subsequent.guard.NETWORK_SUBNET, '10.250.241.32/28')

    def test_plaintext_requires_a_role_specific_server_refusal(self):
        role = fixture.PUBLIC_ROLE
        error = f'pg_hba.conf rejects connection for host "127.0.0.1", user "{role}", database "postgres", no encryption'
        fixture.verify_plaintext_refusal(role, error)
        for invalid in ('connection refused', error.replace(role, 'access_runtime'),
                        error.replace('no encryption', 'SSL encryption'),
                        error.replace('rejects connection', 'no entry')):
            with self.subTest(invalid=invalid), self.assertRaises(fixture.Refusal):
                fixture.verify_plaintext_refusal(role, invalid)

    def test_default_runtime_requires_private_namespace_and_loopback_publishing(self):
        guard = fixture.guard
        target = guard.Target('a' * 64, 'b' * 32, 20001, 20002, 'c' * 64)
        role = 'scribeswell-private'
        state = {'id': 'd' * 64, 'image': fixture.SCRIBE_IMAGE, 'user': fixture.SCRIBE_USER,
                 'running': True, 'mounts': [], 'path': fixture.SCRIBE_COMMAND[0],
                 'args': list(fixture.SCRIBE_COMMAND[1:]),
                 'labels': guard.labels(target.nonce, role) | {'inherited-label': 'present'},
                 'network': target.network_name, 'networks': {target.network_name: {
                     'NetworkID': target.network, 'IPAddress': '10.250.241.67'}},
                 'ports': {'8000/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '20003'}]}}

        def check(observed):
            return fixture.checked_runtime(observed, target, role, fixture.SCRIBE_IMAGE,
                                           fixture.SCRIBE_USER, fixture.SCRIBE_COMMAND)

        self.assertEqual(check(state), ('10.250.241.67', 20003))
        for mutation in ({'network': 'host'}, {'mounts': ['unexpected']}, {'args': []},
                         {'ports': {'8000/tcp': [{'HostIp': '0.0.0.0', 'HostPort': '20003'}]}}):
            with self.subTest(mutation=mutation), self.assertRaises(fixture.Refusal):
                check(state | mutation)

    def test_packaged_tls_log_evidence_binds_each_role_to_app_address(self):
        ip = '10.250.241.51'
        template = ('le1-pg [{pid}] LOG:  connection received: host={ip} port=44000\n'
                    'le1-pg [{pid}] LOG:  connection authorized: user={role} database=postgres '
                    'SSL enabled (protocol=TLSv1.3, cipher=TLS_AES_256_GCM_SHA384, bits=256)\n')
        raw = ''.join(template.format(pid=10+i, ip=ip, role=role)
                      for i, role in enumerate(fixture.TLS_ROLES)).encode()
        self.assertEqual(set(fixture.packaged_tls_sessions(raw, ip)), set(fixture.TLS_ROLES))
        public, private = fixture.TLS_ROLES
        private_tail = '\n'.join(raw.decode().splitlines()[-2:]).encode()
        self.assertEqual(set(fixture.packaged_tls_sessions(private_tail, ip, (private,))), {private})
        with self.assertRaises(fixture.Refusal):
            fixture.packaged_tls_sessions(private_tail, ip, (public,))
        with self.assertRaises(fixture.Refusal):
            fixture.packaged_tls_sessions(raw, '10.250.241.52')
        plaintext = raw.replace(b'SSL enabled', b'SSL disabled')
        with self.assertRaises(fixture.Refusal):
            fixture.packaged_tls_sessions(plaintext, ip)

    def test_recovery_tls_witness_requires_logs_since_recovery(self):
        ip = '10.250.241.67'
        recovery_started = '2026-11-25T20:00:00.123456+00:00'
        target = SimpleNamespace(container='a' * 64)
        prior = (f'le1-pg [501] LOG:  connection received: host={ip} port=44999\n'
                 f'le1-pg [501] LOG:  connection authorized: user={fixture.PUBLIC_ROLE} database=postgres '
                 'SSL enabled (protocol=TLSv1.3, cipher=TLS_AES_256_GCM_SHA384, bits=256)\n').encode()
        docker = Mock()
        docker.call.side_effect = lambda *args: SimpleNamespace(
            stdout=b'' if '--since' in args else prior, stderr=b'')
        self.assertEqual(fixture.read_packaged_tls(docker, target, ip, fixture.PUBLIC_ROLE)
                         [fixture.PUBLIC_ROLE]['backend_pid'], 501)
        with self.assertRaisesRegex(fixture.Refusal, 'TLS login was not observed'):
            fixture.read_packaged_tls(docker, target, ip, fixture.PUBLIC_ROLE, since=recovery_started)
        docker.call.assert_called_with('container', 'logs', '--tail', '120', '--since',
                                       recovery_started, target.container)

    def test_relay_can_exit_normally_when_stopped_as_pid_one(self):
        server = MagicMock()
        with (patch('http.server.HTTPServer', return_value=server) as listener,
              patch('signal.signal') as register):
            exec(fixture.PROVIDER_RELAY, {})
        self.assertEqual(listener.call_args.args[0], ('127.0.0.1', fixture.PROVIDER_PORT))
        sig, handler = register.call_args.args
        self.assertEqual(sig, signal.SIGTERM)
        with self.assertRaises(SystemExit) as exit:
            handler(sig, None)
        self.assertEqual(exit.exception.code, 0)

    def test_failed_fixture_stops_and_retains_credentials(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            resources = Mock()
            resources.finish.return_value = {'confirmed': True, 'removed': []}
            secret = packet / 'postgres.env'
            secret.touch()
            state = {'status': 'failed', 'nonce': 'a' * 32, 'packet_sha256': 'b' * 64}
            with patch.object(fixture.guard, 'dispose_credentials') as dispose:
                fixture.finish_run(packet, resources, state)
            resources.finish.assert_called_once_with(None, state['packet_sha256'])
            dispose.assert_not_called()
            self.assertTrue(secret.is_file())
            self.assertEqual(state['custody']['removed'], [])
            self.assertEqual(state['status'], 'failed')

    def test_fixture_owners_must_both_stop_with_exit_zero_and_no_oom(self):
        postgres = SimpleNamespace(role='postgres', id='f' * 64)
        gotrue = SimpleNamespace(role='gotrue', id='e' * 64)
        target = SimpleNamespace(nonce=self.nonce, container=postgres.id)
        for postgres_exit, oom in ((0, False), (139, False), (0, True)):
            with self.subTest(postgres_exit=postgres_exit, oom=oom):
                resources = Mock()
                resources.items = {fixture.guard.name_for(self.nonce, item.role): item
                                   for item in (postgres, gotrue)}
                resources.exit.side_effect = [{'exit_code': 0, 'oom_killed': False},
                                              {'exit_code': postgres_exit, 'oom_killed': oom}]
                with (patch.object(fixture.guard, 'verify_target'),
                      patch.object(fixture.guard, 'expect_namespace')):
                    if postgres_exit or oom:
                        with self.assertRaisesRegex(fixture.Refusal, 'postgres fixture service did not exit cleanly'):
                            fixture.stop_fixture_owners(resources, target)
                    else:
                        fixture.stop_fixture_owners(resources, target)
                self.assertEqual(resources.exit.call_args_list, [call(gotrue), call(postgres)])
                self.assertEqual([item.args[-1] for item in resources.docker.call.call_args_list],
                                 [gotrue.id, postgres.id])

    def test_approved_drift_is_refused_before_opening_docker(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            manifest = fixture.packet_manifest(self.nonce, fixture.PACKETS / self.nonce)
            fixture.write_once(packet / 'approval.json', self.approval)
            with (patch.object(fixture, 'load_packet', return_value=(packet, manifest)),
                  patch.object(fixture, 'packet_path', return_value=packet),
                  patch.object(fixture, 'NETWORK_SUBNET', '10.250.242.0/28'),
                  patch.object(fixture.guard, 'Docker') as open_docker,
                  patch.object(fixture, 'run_claimed') as native):
                with self.assertRaisesRegex(fixture.Refusal, 'bound packet inputs'):
                    fixture.run(self.nonce, self.digest)
            open_docker.assert_not_called()
            native.assert_not_called()
            self.assertFalse((packet / 'invocation.json').exists())

    def test_competing_claim_preserves_first_receipt(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            original = self.approval | {'launcher_pid': 9999}
            fixture.write_once(packet / 'invocation.json', original)
            with patch.object(fixture.guard, 'Docker') as docker:
                with self.assertRaisesRegex(fixture.Refusal, 'nonce already consumed'):
                    fixture.run_claimed(packet, self.manifest, self.approval, -1)
            docker.assert_not_called()
            self.assertEqual(fixture.closed_json(fixture.private_read(packet / 'invocation.json')), original)
            self.assertFalse((packet / 'result.json').exists())

    def test_owned_claim_durability_failure_still_publishes_failed_result(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            fsync = os.fsync
            calls = 0

            def fail_first(fd):
                nonlocal calls
                calls += 1
                if calls == 1:
                    raise OSError('synthetic claim fsync failure')
                return fsync(fd)

            with (patch.object(fixture.os, 'fsync', side_effect=fail_first),
                  patch.object(fixture.guard, 'Docker') as docker):
                with self.assertRaisesRegex(fixture.Refusal, 'OSError'):
                    fixture.run_claimed(packet, self.manifest, self.approval, -1)
            docker.assert_not_called()
            self.assertTrue((packet / 'invocation.json').is_file())
            result = fixture.closed_json(fixture.private_read(packet / 'result.json'))
            self.assertEqual((result['status'], result['failure']), ('failed', 'OSError'))
            self.assertFalse((packet / 'completion.json').exists())

    def test_unconfirmed_disposal_retains_credentials_and_prevents_completion(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            proof = {'observed': True}
            (packet / 'postgres.env').touch()
            with (patch.object(fixture.guard, 'Docker'), patch.object(fixture.guard, 'Resources') as resources,
                  patch.object(fixture, 'execute', return_value=proof),
                  patch.object(fixture.guard, 'dispose_credentials') as dispose):
                resources.return_value.finish.return_value = {'confirmed': False, 'removed': []}
                with self.assertRaisesRegex(fixture.Refusal, 'custody requires reconciliation'):
                    fixture.run_claimed(packet, self.manifest, self.approval, -1)
            resources.return_value.finish.assert_called_once_with(proof, self.digest)
            dispose.assert_not_called()
            self.assertTrue((packet / 'postgres.env').is_file())
            self.assertFalse((packet / 'completion.json').exists())
            self.assertEqual(fixture.closed_json(fixture.private_read(packet / 'result.json'))['status'], 'failed')

    def test_signal_delivered_on_cleanup_entry_retains_failed_fixture(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)
            mask = signal.pthread_sigmask
            blocks = 0

            def interrupt_before_block(how, signals):
                nonlocal blocks
                if how == signal.SIG_BLOCK:
                    blocks += 1
                    if blocks == 2:
                        signal.raise_signal(signal.SIGTERM)
                return mask(how, signals)

            with (patch.object(fixture.guard, 'Docker'), patch.object(fixture.guard, 'Resources') as resources,
                  patch.object(fixture, 'execute', return_value={'observed': True}),
                  patch.object(fixture.signal, 'pthread_sigmask', side_effect=interrupt_before_block)):
                resources.return_value.finish.return_value = {'confirmed': True, 'removed': []}
                with self.assertRaisesRegex(fixture.Refusal, 'interrupted by signal'):
                    fixture.run_claimed(packet, self.manifest, self.approval, -1)
            resources.return_value.finish.assert_called_once_with(None, self.digest)
            self.assertFalse((packet / 'completion.json').exists())
            self.assertEqual(fixture.closed_json(fixture.private_read(packet / 'result.json'))['status'], 'failed')

    def test_absolute_deadline_interrupts_in_process_owner_work_inside_readiness_timer(self):
        with TemporaryDirectory() as directory:
            packet = Path(directory)

            def owner_work(_resources, _manifest):
                fixture.guard.wait_ready(lambda budget: time.sleep(.5) or True,
                                         time.monotonic() + 1, OSError, 'readiness expired')
                return {'observed': True}

            with (patch.object(fixture.guard, 'Docker'), patch.object(fixture.guard, 'Resources') as resources,
                  patch.object(fixture, 'execute', side_effect=owner_work),
                  patch.dict(fixture.guard.BOUNDS, run_seconds=.15)):
                resources.return_value.finish.return_value = {'confirmed': True, 'removed': []}
                with self.assertRaisesRegex(fixture.Refusal, 'deadline exceeded'):
                    fixture.run_claimed(packet, self.manifest, self.approval, -1)
            resources.return_value.finish.assert_called_once_with(None, self.digest)
            result = fixture.closed_json(fixture.private_read(packet / 'result.json'))
            self.assertEqual(result['status'], 'failed')
            self.assertLess(result['elapsed_seconds'], .5)

    def test_http_response_after_workload_cutoff_is_refused(self):
        pair = object.__new__(fixture.RuntimePair)
        pair.address = '10.250.241.66'
        pair.docker = SimpleNamespace(deadline=900)
        response = Mock(status_code=200)
        pair.client = Mock()
        pair.client.request.return_value = response
        with patch.object(fixture.time, 'monotonic', side_effect=(899.9, 900.1)):
            with self.assertRaisesRegex(fixture.Refusal, 'deadline exceeded'):
                pair.response('GET', 'http://127.0.0.1:12345', '/health', 200)
        pair.client.request.assert_called_once()
        response.json.assert_not_called()

    def test_truncated_relay_upstream_returns_502(self):
        server = MagicMock()
        module = {}
        with patch('http.server.HTTPServer', return_value=server), patch('signal.signal'):
            exec(fixture.PROVIDER_RELAY, module)
        relay = object.__new__(module['ProviderRelay'])
        relay.path, relay.headers, relay.send_error = '/auth/v1/user', {}, Mock()
        connection = Mock()
        connection.getresponse.return_value.read.side_effect = http.client.IncompleteRead(b'{}')
        with patch.dict(module, HTTPConnection=Mock(return_value=connection)):
            relay.do_GET()
        relay.send_error.assert_called_once_with(502)
        connection.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
