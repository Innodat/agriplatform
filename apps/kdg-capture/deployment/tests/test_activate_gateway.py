import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import activate_gateway as gateway
from prepare_gateway_cutover import preview_projection


class GatewayActivationTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = self.root / 'state'
        self.state.mkdir()
        self.private = self.root / 'private'
        self.private.mkdir()
        self.prior = self.root / 'prior'
        self.prior.mkdir()
        self.operation = '11111111-1111-4111-8111-111111111111'
        self.destination = self.private / ('gateway-' + self.operation)
        self.request_hash = 'a' * 64
        self.pending = self.state / gateway.PENDING
        self.current = self.state / 'current.json'
        self.prior_pointer = (
            json.dumps({'sha': '1' * 40, 'compose': str(self.prior / 'compose.json'), 'images': {}},
                       separators=(',', ':')) + '\n').encode()
        self.current.write_bytes(self.prior_pointer)
        self.receipt = gateway.stage.json_bytes({
            'status': 'kdg_upstreams_staged_privately', 'packet_sha256': '6' * 64,
            'baseline': {'pointer_sha256': gateway.digest(self.prior_pointer)},
            'ingress_id': '2' * 64, 'containers': {'api': 'a1', 'web': 'b1'},
        })
        (self.private / gateway.stage.VERIFIED).write_bytes(self.receipt)
        services = {name: {'image': 'fixture'} for name in gateway.SHARED_SERVICES}
        services['gateway'] = {'image': 'fixture-edge', 'volumes': [
            str(self.prior / name) + ':/usr/local/apisix/conf/' + name + ':ro'
            for name in ('config.yaml', 'apisix.yaml')]}
        documents = {
            'compose.json': gateway.stage.json_bytes({'name':gateway.PROJECT, 'services':services, 'networks':{}}),
            'apisix.yaml': gateway.stage.json_bytes({'routes': [], 'ssls': []}) + b'#END\n',
            'config.yaml': b'{}\n',
        }
        for name, data in documents.items():
            (self.prior / name).write_bytes(data)
        base = {gateway.BASELINE_FIELDS[name]: gateway.digest(data) for name, data in documents.items()}
        preview = preview_projection(self.prior, self.destination, base)
        self.bindings = {'9443/tcp': [{'HostIp': '', 'HostPort': '443'}]}
        self.request = {
            'schema_version': 1, 'operation': self.operation, 'frontend': [
                {'path': name, 'bytes': 1, 'sha256': 'c' * 64}
                for name in ('index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg', 'assets/app.js')
            ],
            'compatibility': {name: 'd' * 64 for name in gateway.FINGERPRINTS},
            'owner_network_id': 'e' * 64, 'shared_network_id': '8' * 64, 'shared_tls_sha256': 'f' * 64,
            'frontend_manifest_sha256': 'e' * 64,
            'kdg_probe_sha256': '7' * 64,
            **{key: preview[key] for key in ('projected_compose_sha256', 'projected_apisix_structure_sha256')},
            'baseline': {**base, 'pointer_sha256': gateway.digest(self.prior_pointer), 'shared_release': '1' * 40,
                         'gateway_source_directory': str(self.prior), 'ingress_id': '2' * 64,
                         'private_stage_receipt_sha256': gateway.digest(self.receipt),
                         'private_stage_request_sha256': '6' * 64,
                         'gateway': {'id': '3' * 64, 'image_id': '4' * 64, 'compose_image': 'fixture-edge',
                                     'started_at': 'old', 'ports': self.bindings},
                         'shared_services': {name: {} for name in gateway.SHARED_SERVICES},
                         'upstreams': {'api': {'id': 'a1'}, 'web': {'id': 'b1'}}},
        }
        self.location = self.prior
        self.prior_mounts = self.prior
        self.edge = '3' * 64
        self.actions = []
        self.running = True
        self.install_patch(gateway.BASE, 'STATE', self.state)
        self.install_patch(gateway.BASE, 'STAGE', self.private)
        self.install_patch(gateway, 'protected_directory')
        self.install_patch(gateway.tls, 'protect_gateway')
        self.install_patch(gateway, 'read_config', return_value=({}, '9' * 64))
        self.install_patch(gateway, 'load_shared_verifier', return_value=None)
        self.install_patch(gateway, 'verify_staged_frontend_image')
        self.install_patch(gateway, 'approved_certificate', return_value=(
            {'id': 'kdg', 'snis': [gateway.HOST], 'cert': 'synthetic', 'key': 'synthetic'}, '7' * 64))
        self.install_patch(gateway, 'gateway_observation', side_effect=self.gateway_observation)
        self.install_patch(gateway, 'observe_retained', return_value='8' * 64)
        self.shared = self.install_patch(gateway, 'verify_shared')
        self.kdg = Mock()
        self.probe_loader = self.install_patch(gateway, 'load_kdg_verifier', return_value=self.kdg)
        self.compose = self.install_patch(gateway, 'compose_gateway', side_effect=self.replace)

    def install_patch(self, owner, attribute, *args, **kwargs):
        scoped = patch.object(owner, attribute, *args, **kwargs)
        self.addCleanup(scoped.stop)
        return scoped.start()

    def gateway_observation(self, *_args, **_kwargs):
        if self.location is None:
            return None, None
        return {'Id':self.edge, 'State.StartedAt':'old' if not self.actions else 'new',
                'State.Running':self.running, 'State.OOMKilled':False, 'HostConfig.PortBindings':self.bindings,
                'NetworkSettings.Networks':{gateway.PROJECT + '_default': {}}}, self.location

    def replace(self, compose, prior):
        journal = gateway.stage.read_record(self.pending, maximum=gateway.MAX_JOURNAL_BYTES)
        self.assertEqual(prior, self.prior)
        self.assertEqual(journal['kdg_gateway']['phase'], 'restoring' if compose.parent == prior else 'replacing')
        self.location = self.prior_mounts if compose.parent == prior else compose.parent
        self.running = True
        self.actions.append(compose.parent)
        self.edge = str(len(self.actions) + 4) * 64

    def run_operation(self, action, **options):
        return gateway.run_locked(action, self.request, self.request_hash, **options)

    def test_activation_then_withdrawal_restores_exact_pointer_and_stage(self):
        result = self.run_operation('activate')
        self.assertEqual(result['status'], 'kdg_gateway_activated')
        self.assertEqual(json.loads(self.current.read_bytes())['kdg_frontend'], self.request['frontend'])
        self.assertFalse(self.pending.exists())
        self.assertEqual(self.run_operation('withdraw')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.actions, [self.destination, self.prior])
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        self.assertEqual((self.private / gateway.stage.VERIFIED).read_bytes(), self.receipt)
        self.assertFalse(self.pending.exists())
        self.assertEqual(self.shared.call_count, 3)
        self.kdg.assert_called_once()

    def test_probe_failure_keeps_existing_pointer_and_recovers_candidate(self):
        self.kdg.side_effect = ValueError('synthetic_probe_failure')
        with self.assertRaisesRegex(ValueError, 'synthetic_probe_failure'):
            self.run_operation('activate')
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        self.assertEqual(gateway.stage.read_record(self.pending)['kdg_gateway']['phase'], 'probing')
        self.assertEqual(self.run_operation('recover')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.actions, [self.destination, self.prior])

    def test_uncertainty_requires_settlement_and_preserves_healthy_prior_gateway(self):
        self.compose.side_effect = subprocess.TimeoutExpired('compose', 72)
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_operation('activate')
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_daemon_settlement_required'):
            self.run_operation('recover')
        self.assertEqual(self.compose.call_count, 1)
        self.assertEqual(self.run_operation('recover', daemon_settled=True)['status'], 'kdg_gateway_restored')
        self.assertEqual(self.compose.call_count, 1)

    def test_recovery_after_pointer_promotion_refuses_unrelated_release(self):
        self.run_operation('activate')
        promoted = self.current.read_bytes()
        gateway.stage.save(self.pending, (self.destination / 'activation.json').read_bytes())
        self.current.write_text('{"sha":"foreign"}')
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_release_changed'):
            self.run_operation('recover')
        self.assertEqual(self.actions, [self.destination])
        self.current.write_bytes(promoted)
        self.assertEqual(self.run_operation('recover')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)

    def test_restore_refuses_to_overwrite_new_pointer_during_probe(self):
        self.run_operation('activate')
        self.shared.side_effect = lambda *_args: self.current.write_bytes(b'{"sha":"foreign"}')
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_recovery_unverified'):
            self.run_operation('withdraw')
        self.assertEqual(self.current.read_bytes(), b'{"sha":"foreign"}')
        self.assertTrue(self.pending.is_file())

    def test_changed_projection_declines_before_effects(self):
        self.request['projected_apisix_structure_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_projection_changed'):
            self.run_operation('activate')
        self.compose.assert_not_called()
        self.assertFalse(self.pending.exists())

    def test_unavailable_probe_refuses_before_gateway_replacement(self):
        self.probe_loader.side_effect = ValueError('kdg_gateway_probe_unavailable')
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_probe_unavailable'):
            self.run_operation('activate')
        self.compose.assert_not_called()
        self.assertFalse(self.pending.exists())

    def test_offline_request_exact_digest(self):
        path = self.root / 'request.json'
        payload = gateway.stage.json_bytes(self.request)
        path.write_bytes(payload)
        self.assertEqual(gateway.load_request(path, gateway.digest(payload)), self.request)
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_bound_file_changed'):
            gateway.load_request(path, '0' * 64)
        self.compose.assert_not_called()

    def test_hosted_current_request_requires_the_bound_drain(self):
        self.use_current_request()
        for action in ('activate', 'recover', 'withdraw'):
            with self.subTest(action=action), self.assertRaisesRegex(ValueError, 'kdg_gateway_drain_required'):
                gateway.require_hosted_drain(action, self.request)
        gateway.require_hosted_drain('check', self.request)

    def use_current_request(self):
        self.request['schema_version'] = 2
        baseline = self.request['baseline']
        baseline['gateway_mount_directory'] = str(self.prior)
        baseline['private_stage_pointer_sha256'] = baseline['pointer_sha256']
        for role in ('people', 'leave'):
            baseline['shared_services'][role] = {}
        compose_path = self.prior / 'compose.json'
        compose = json.loads(compose_path.read_bytes())
        for role in ('people', 'leave'):
            compose['services'][role] = {'image': role}
        compose_path.write_bytes(gateway.stage.json_bytes(compose))
        baseline['compose_sha256'] = gateway.digest(compose_path.read_bytes())
        projection = preview_projection(self.prior, self.destination, baseline)
        for name in ('projected_compose_sha256', 'projected_apisix_structure_sha256'):
            self.request[name] = projection[name]

    def test_drain_request_is_bound_and_accepted(self):
        self.use_current_request()
        self.request['schema_version'] = 3
        self.request['drain_addresses'] = [
            {'interface': 'eth0', 'family': 4, 'address': '138.199.217.158'},
            {'interface': 'eth0', 'family': 6, 'address': '2001:4860::1234'},
        ]
        path = self.root / 'drain-request.json'
        contents = gateway.stage.json_bytes(self.request)
        path.write_bytes(contents)
        bound = gateway.load_request(path, gateway.digest(contents))
        gateway.require_hosted_drain('activate', bound)

    def prepare_guarded_fixture(self):
        self.use_current_request()
        self.request['schema_version'] = 3
        self.request['drain_addresses'] = [
            {'interface': 'eth0', 'family': 4, 'address': '138.199.217.158'},
            {'interface': 'eth0', 'family': 6, 'address': '2001:4860::1234'},
        ]
        self.handles = None
        self.fence_events = []
        runtime = Mock()
        runtime.identity.side_effect = lambda _deadline: self.handles

        def marker():
            return gateway.stage.read_record(self.pending, maximum=gateway.MAX_JOURNAL_BYTES)['kdg_gateway']

        def close(_deadline):
            self.assertEqual(marker()['fence'], {'state': 'installing', 'handles': None})
            self.fence_events.append('close')
            self.handles = [1, 2, 3, 4]
            return self.handles

        def open_fence(handles, _deadline):
            self.assertEqual(handles, self.handles)
            self.assertEqual(marker()['fence'], {'state': 'opening', 'handles': handles})
            self.fence_events.append('open')
            self.handles = None

        def stop(_gateway, fence, deadline):
            self.assertIn(marker()['phase'], ('replacing', 'restoring'))
            fence.require_closed(deadline)
            self.fence_events.append('stop')
            self.running = False

        runtime.install.side_effect = close
        runtime.remove.side_effect = open_fence
        self.install_patch(gateway.drain.network, 'IngressFence', return_value=runtime)
        self.selected_addresses = self.install_patch(gateway.drain.network, 'selected_addresses')
        self.install_patch(gateway.drain, 'gateway_listener_census')
        self.stop = self.install_patch(gateway.drain, 'graceful_stop', side_effect=stop)
        self.accepted = self.install_patch(gateway.drain, 'accepted_work_empty', return_value=True)
        self.wait = self.install_patch(gateway.drain.network, 'wait_for_zero',
                                       side_effect=lambda observe, deadline: observe(deadline))

    def test_guarded_activation_and_withdrawal_drain_before_compose_and_open_after_probes(self):
        self.prepare_guarded_fixture()
        original = self.replace
        def replace(compose, prior):
            self.assertIsNotNone(self.handles)
            self.assertFalse(self.running)
            original(compose, prior)
        self.compose.side_effect = replace
        self.kdg.side_effect = lambda *_args: self.assertIsNotNone(self.handles)
        self.assertEqual(self.run_operation('activate')['status'], 'kdg_gateway_activated')
        self.assertEqual(self.run_operation('withdraw')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.fence_events, ['close', 'stop', 'open', 'close', 'stop', 'open'])
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        self.assertEqual(self.accepted.call_count, 2)

    def test_guarded_drain_timeout_reopens_intact_predecessor_without_signaling(self):
        self.prepare_guarded_fixture()
        self.wait.side_effect = gateway.drain.network.Refusal('accepted_work_not_settled')
        with self.assertRaisesRegex(ValueError, 'accepted_work_not_settled'):
            self.run_operation('activate')
        self.assertEqual(self.fence_events, ['close', 'open'])
        self.stop.assert_not_called()
        self.compose.assert_not_called()
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        self.assertEqual(self.run_operation('recover')['status'], 'kdg_gateway_restored')
        self.assertFalse(self.pending.exists())

    def test_guarded_probe_failure_keeps_ingress_closed_until_restored(self):
        self.prepare_guarded_fixture()
        self.kdg.side_effect = ValueError('synthetic_kdg_probe_failure')
        with self.assertRaisesRegex(ValueError, 'synthetic_kdg_probe_failure'):
            self.run_operation('activate')
        self.assertEqual(self.fence_events, ['close', 'stop'])
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        wait = self.wait.side_effect
        self.wait.side_effect = gateway.drain.network.Refusal('accepted_work_not_settled')
        with self.assertRaisesRegex(ValueError, 'accepted_work_not_settled'):
            self.run_operation('recover')
        self.assertEqual(self.fence_events, ['close', 'stop'])
        self.wait.side_effect = wait
        self.assertEqual(self.run_operation('recover')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.fence_events, ['close', 'stop', 'stop', 'open'])

    def test_uncertain_graceful_signal_keeps_fence_until_daemon_settlement(self):
        self.prepare_guarded_fixture()
        self.stop.side_effect = subprocess.TimeoutExpired('docker', 1)
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_operation('activate')
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_daemon_settlement_required'):
            self.run_operation('recover')
        self.assertEqual(self.fence_events, ['close'])
        self.compose.assert_not_called()
        self.assertEqual(self.run_operation('recover', daemon_settled=True)['status'], 'kdg_gateway_restored')
        self.assertEqual(self.fence_events, ['close', 'open'])

    def test_changed_ingress_addresses_after_candidate_probe_prevent_promotion(self):
        self.prepare_guarded_fixture()
        def drift(*_args):
            self.selected_addresses.side_effect = gateway.drain.network.Refusal('maintenance_ingress_changed')
        self.kdg.side_effect = drift
        with self.assertRaisesRegex(ValueError, 'maintenance_ingress_changed'):
            self.run_operation('activate')
        self.assertEqual(self.fence_events, ['close', 'stop'])
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        self.assertTrue(self.pending.exists())

    def test_current_shared_layout_uses_exact_separate_mounts_and_old_stage_pointer(self):
        mounted = self.root / 'mounted'
        mounted.mkdir()
        for name in ('config.yaml', 'apisix.yaml'):
            (self.prior / name).rename(mounted / name)
        compose = json.loads((self.prior / 'compose.json').read_bytes())
        for role in ('people', 'leave'):
            compose['services'][role] = {'image': role}
            self.request['baseline']['shared_services'][role] = {}
        gateway_spec = compose['services']['gateway']
        gateway_spec['volumes'] = [item.replace(str(self.prior), str(mounted)) for item in gateway_spec['volumes']]
        compose_bytes = gateway.stage.json_bytes(compose)
        (self.prior / 'compose.json').write_bytes(compose_bytes)
        old_pointer = self.request['baseline']['pointer_sha256']
        self.prior_pointer = self.prior_pointer + b'\n'
        self.current.write_bytes(self.prior_pointer)
        self.request['schema_version'] = 2
        self.request['baseline'].update(
            gateway_mount_directory=str(mounted), private_stage_pointer_sha256=old_pointer,
            pointer_sha256=gateway.digest(self.prior_pointer), compose_sha256=gateway.digest(compose_bytes))
        preview = preview_projection(self.prior, self.destination, self.request['baseline'], mount_directory=mounted)
        for field in ('projected_compose_sha256', 'projected_apisix_structure_sha256'):
            self.request[field] = preview[field]
        request_path = self.root / 'current-request.json'
        for invalid in ({**self.request, 'schema_version': 1}, {**self.request, 'baseline': {
                **self.request['baseline'], 'gateway_mount_directory': 'relative-path'}}):
            payload = gateway.stage.json_bytes(invalid)
            request_path.write_bytes(payload)
            with self.assertRaisesRegex(ValueError, 'kdg_gateway_request_invalid'):
                gateway.load_request(request_path, gateway.digest(payload))
        payload = gateway.stage.json_bytes(self.request)
        request_path.write_bytes(payload)
        self.assertEqual(gateway.load_request(request_path, gateway.digest(payload)), self.request)
        self.location = self.prior_mounts = mounted
        self.request['baseline']['private_stage_pointer_sha256'] = self.request['baseline']['pointer_sha256']
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_private_stage_changed'):
            self.run_operation('activate')
        self.compose.assert_not_called()
        self.request['baseline']['private_stage_pointer_sha256'] = old_pointer
        self.assertEqual(self.run_operation('activate')['status'], 'kdg_gateway_activated')
        self.assertEqual(self.run_operation('withdraw')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.actions, [self.destination, self.prior])
        self.assertEqual(self.current.read_bytes(), self.prior_pointer)
        self.assertEqual((mounted / 'config.yaml').read_bytes(), b'{}\n')
        self.assertEqual([call.args[2] for call in self.shared.call_args_list], [True, True, True])

    def test_full_frontend_manifest_required_for_preview_and_activation(self):
        path = self.root / 'frontend.json'
        inventory = [*self.request['frontend'], {'path': 'assets/theme.css', 'bytes': 1, 'sha256': 'e' * 64}]
        body = gateway.stage.json_bytes({'artifacts': inventory})
        path.write_bytes(body)
        self.request['frontend_manifest_sha256'] = gateway.digest(body)
        with self.assertRaisesRegex(ValueError, 'kdg_gateway_frontend_manifest_changed'):
            gateway.check_frontend(path, self.request)
        self.request['frontend'] = inventory
        gateway.check_frontend(path, self.request)

    def test_valid_large_frontend_journal_can_be_withdrawn(self):
        self.request['frontend'].extend({'path': f'assets/page-{number}.js', 'bytes': 1, 'sha256': 'e' * 64}
                                        for number in range(140))
        self.run_operation('activate')
        self.assertGreater((self.destination / 'activation.json').stat().st_size, 16384)
        self.assertEqual(self.run_operation('withdraw')['status'], 'kdg_gateway_restored')

    def test_completed_operation_can_withdraw_stopped_gateway(self):
        self.run_operation('activate')
        self.running = False
        self.assertEqual(self.run_operation('withdraw')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.actions, [self.destination, self.prior])

    def test_completed_operation_can_withdraw_missing_gateway(self):
        self.run_operation('activate')
        self.location = None
        self.assertEqual(self.run_operation('withdraw')['status'], 'kdg_gateway_restored')
        self.assertEqual(self.actions, [self.destination, self.prior])


class RetainedNetworkTests(unittest.TestCase):
    def test_gateway_census_counts_reuseport_listeners_without_confusing_address_families(self):
        listener = ('00000000:24E3', '00000000:0000', '0A', (0, 0))
        with (patch.object(gateway.drain.network, 'proc_file'),
              patch.object(gateway.drain.network, 'tcp_rows', return_value=[listener, listener])):
            result = gateway.drain.network.port_census(Path('/unused'), 9443)
        self.assertEqual(result, {'listeners': 4, 'listener_families': [4, 6], 'active': 0})

    def test_settled_recovery_rejects_an_unrelated_gateway_network(self):
        request = {
            'baseline': {'shared_services': {'directory': {'id': 'directory'}},
                         'upstreams': {'api': {'id': 'api'}, 'web': {'id': 'web'}},
                         'carrier': {'id': 'carrier'}, 'ingress_id': 'kdg-ingress'},
            'owner_network_id': 'owner',
        }
        networks = [
            {'Id': 'shared', 'Containers': {'directory': {}, 'edge': {}}},
            {'Id': 'kdg-ingress', 'Internal': True, 'Driver': 'bridge', 'Containers': {'api': {}, 'web': {}}},
            {'Id': 'owner', 'Containers': {'carrier': {}, 'api': {}}},
        ]
        attached = {'Id': 'edge', 'State.Running': True,
                    'NetworkSettings.Networks': {gateway.PROJECT + '_default': {}, 'unrelated': {}}}
        with (
            patch.object(gateway, 'snapshot', side_effect=lambda peer, name: {
                'Id': peer['id'], 'HostConfig.PortBindings': {}}),
            patch.object(gateway.stage, 'inspect', side_effect=networks),
        ):
            with self.assertRaisesRegex(ValueError, 'kdg_gateway_foreign_network'):
                gateway.observe_retained(request, attached, 'shared', settling=True)


class HostPrerequisiteTests(unittest.TestCase):
    def test_compatibility_mismatch_stops_before_reading_the_lineage(self):
        config = {'shared_release_protocol': {'version': 'kdg-gateway-v1', 'bootstrap_evidence': '/private/approval'},
                  'supabase_url': 'https://fixture.invalid'}
        request = {'compatibility': {key: 'a' * 64 for key in gateway.FINGERPRINTS}}
        evidence = {'environment': 'production', 'supabase_url': config['supabase_url'],
                    **{key: 'b' * 64 for key in gateway.FINGERPRINTS},
                    **dict.fromkeys(('initial_schema_verified', 'previous_version_compatible',
                                     'recovery_verified', 'auth_storage_verified'), True),
                    'approval_reference': 'synthetic'}
        body = gateway.stage.json_bytes(evidence)
        inputs = {'host_config_sha256': 'c' * 64, 'approval_sha256': gateway.digest(body),
                  'certificate_sha256': 'd' * 64}
        with (
            patch.object(gateway.BASE, 'checked_file', return_value=body),
            patch.object(gateway.tls, 'certificate_settings') as certificate,
        ):
            with self.assertRaisesRegex(ValueError, 'kdg_gateway_compatibility_unapproved'):
                gateway.approved_certificate(config, 'c' * 64, request, inputs)
            certificate.assert_not_called()

    def test_gateway_command_targets_the_one_service_with_no_dependencies(self):
        previous = Path('/protected/previous/gateway')
        candidate = Path('/protected/first-kdg/compose.json')
        with patch.object(gateway.stage, 'docker') as docker:
            gateway.compose_gateway(candidate, previous)
            docker.assert_called_once_with(
                'compose', '--env-file', '/dev/null', '--project-directory', previous,
                '-p', 'agriplatform-production', '-f', candidate, 'up', '-d',
                '--no-deps', '--force-recreate', '--pull', 'never', '--no-build', 'gateway', timeout=72)


if __name__ == '__main__':
    unittest.main()
