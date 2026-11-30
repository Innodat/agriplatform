"""Offline admission and evidence controls for the source-native Studies fixture."""
import os
from pathlib import Path
import signal
import tempfile
import unittest
from unittest.mock import Mock, patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import leave_hosted_studies_fixture as fixture
import leave_hosted_studies_fixture_driver as driver


class AdmissionTests(unittest.TestCase):
    def test_studies_bridge_excludes_the_retained_disk_stop_subnet(self):
        self.assertEqual(fixture.guard.NETWORK_SUBNET, '10.250.241.32/28')
        fixture.guard.verify_host_routes([{'dst': '10.250.241.16/28'}])
        with self.assertRaisesRegex(fixture.Refusal, 'overlaps an existing host route'):
            fixture.guard.verify_host_routes([{'dst': '10.250.241.32/28'}])

    def test_refusals_precede_native_effects(self):
        nonce, digest = 'a' * 32, 'b' * 64
        for fault in ('consumed', 'unapproved', 'drift', 'docker-drift'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as directory:
                packet = Path(directory)
                if fault == 'consumed':
                    (packet / 'invocation.json').touch()
                docker = packet / 'docker'
                docker.write_bytes(b'#!/bin/sh\nexit 1\n')
                docker.chmod(0o700)
                approval = Mock(side_effect=fixture.Refusal('authority') if fault == 'unapproved' else None)
                verification = Mock(side_effect=fixture.Refusal('drift') if fault == 'drift' else None)
                manifest = {'inputs': {'Docker': {'sha256': 'irrelevant'}}}
                with (patch.object(fixture, 'load_packet', return_value=(packet, manifest)),
                      patch.object(fixture, 'read_approval', approval),
                      patch.object(fixture, 'verify_packet', verification),
                      patch.object(fixture.guard, 'DOCKER', docker),
                      patch.object(fixture, 'run_claimed') as native):
                    with self.assertRaises(fixture.Refusal):
                        fixture.run(nonce, digest)
                native.assert_not_called()
                if fault in ('consumed', 'unapproved'):
                    verification.assert_not_called()
                self.assertEqual((packet / 'invocation.json').exists(), fault == 'consumed')

    def test_atomic_claim_collision_has_no_native_or_terminal_effect(self):
        nonce, digest = 'a' * 32, 'b' * 64
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            claim = packet / 'invocation.json'
            original = {'already_claimed': True}
            fixture.write_once(claim, original)
            with patch.object(fixture.guard, 'Docker') as docker:
                with self.assertRaisesRegex(fixture.Refusal, 'packet nonce already consumed'):
                    fixture.run_claimed(packet, {'nonce': nonce}, {'packet_sha256': digest}, -1)
            docker.assert_not_called()
            self.assertEqual(fixture.closed_json(fixture.private_read(claim)), original)
            self.assertFalse((packet / 'result.json').exists())
            self.assertFalse((packet / 'completion.json').exists())

    def test_approval_requires_exact_scope_nonce_digest_and_private_mode(self):
        nonce, digest = 'a' * 32, 'b' * 64
        valid = {'scope': fixture.SCOPE, 'nonce': nonce, 'packet_sha256': digest,
                 'authority': fixture.STANDING_AUTHORITY}
        for change in ({'scope': 'another scope'}, {'nonce': 'c' * 32},
                       {'packet_sha256': 'c' * 64}, {'extra': True}, {'authority': 'arbitrary text'}, {}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                packet = Path(directory)
                path = packet / 'approval.json'
                fixture.write_once(path, valid | change)
                if change:
                    with self.assertRaises(fixture.Refusal):
                        fixture.read_approval(packet, nonce, digest)
                else:
                    self.assertEqual(fixture.read_approval(packet, nonce, digest), valid)
                    os.chmod(path, 0o644)
                    with self.assertRaises(fixture.Refusal):
                        fixture.read_approval(packet, nonce, digest)

    def test_candidate_projection_rejects_drift_extra_file_and_wrong_catalogue(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'src').mkdir()
            selected = root / 'src/runtime.py'
            selected.write_bytes(b'original')
            catalogue = root / 'catalogue.json'
            catalogue.write_bytes(b'catalogue')
            migration_config = root / 'studies-alembic.ini'
            migration_config.write_bytes(b'[alembic]\nscript_location=studies-migrations\n')
            sources = {'src/runtime.py': fixture.sha(b'original')}
            auxiliary = {migration_config.name: fixture.sha(migration_config.read_bytes())}
            with (patch.object(fixture, 'SOURCE', root),
                  patch.object(fixture, 'source_record', return_value=sources),
                  patch.object(fixture, 'SOURCE_RECORD', selected),
                  patch.object(fixture, 'SOURCE_COUNT', 1),
                  patch.object(fixture, 'SOURCE_DIGEST', fixture.binding_digest(sources)),
                  patch.object(fixture, 'AUXILIARY_COUNT', 1),
                  patch.object(fixture, 'AUXILIARY_DIGEST', fixture.binding_digest(auxiliary)),
                  patch.object(fixture, 'CATALOGUE_RELATIVE', Path('catalogue.json')),
                  patch.object(fixture, 'CATALOGUE_SHA256', fixture.sha(b'catalogue'))):
                self.assertEqual(fixture.candidate_binding()['source_digest'], fixture.binding_digest(sources))
                for path, replacement in ((selected, b'changed'), (catalogue, b'wrong'),
                                          (migration_config, b'[alembic]\n'),
                                          (root / 'src/shadow.py', b'new import')):
                    old = path.read_bytes() if path.exists() else None
                    path.write_bytes(replacement)
                    with self.assertRaises(fixture.Refusal):
                        fixture.candidate_binding()
                    if old is None:
                        path.unlink()
                    else:
                        path.write_bytes(old)
                selected.unlink()
                selected.symlink_to(catalogue)
                with self.assertRaises(fixture.Refusal):
                    fixture.candidate_binding()

    def test_receipt_depends_on_custody_and_private_credentials_disposal(self):
        nonce, digest = 'a' * 32, 'b' * 64
        approval = {'scope': fixture.SCOPE, 'nonce': nonce, 'packet_sha256': digest,
                    'authority': fixture.STANDING_AUTHORITY}
        for fault in ('unconfirmed-custody', 'credential-cleanup-failed', None):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as directory:
                packet = Path(directory)
                credentials = packet / 'studies-context.json'
                fixture.write_once(credentials, {'private': 'synthetic'})
                resources = Mock()
                resources.finish.return_value = {
                    'confirmed': fault != 'unconfirmed-custody', 'pre_disposal_sha256': 'c' * 64,
                }
                disposal = Mock(side_effect=OSError if fault == 'credential-cleanup-failed' else None)
                with (patch.object(fixture.guard, 'Docker'),
                      patch.object(fixture.guard, 'Resources', return_value=resources),
                      patch.object(fixture.guard, 'dispose_credentials', disposal),
                      patch.object(fixture, 'execute_fixture',
                                   return_value={'source': {'completed_route': True}})):
                    if fault:
                        with self.assertRaises(fixture.Refusal):
                            fixture.run_claimed(packet, {'nonce': nonce}, approval, -1)
                    else:
                        fixture.run_claimed(packet, {'nonce': nonce}, approval, -1)
                self.assertEqual((packet / 'completion.json').exists(), not fault)
                result = fixture.closed_json(fixture.private_read(packet / 'result.json'))
                self.assertEqual(result['status'], 'failed' if fault else 'ready-for-completion')
                self.assertEqual(credentials.exists(), fault == 'unconfirmed-custody')
                if fault == 'unconfirmed-custody':
                    disposal.assert_not_called()

    def test_interrupt_at_cleanup_entry_preserves_resources_and_evidence(self):
        nonce, digest = 'a' * 32, 'b' * 64
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            credentials = packet / 'studies-context.json'
            fixture.write_once(credentials, {'private': 'synthetic'})
            original_mask = signal.pthread_sigmask
            calls = 0

            def interrupt_at_cleanup(how, mask):
                nonlocal calls
                if how == signal.SIG_BLOCK:
                    calls += 1
                    if calls == 2:
                        signal.raise_signal(signal.SIGTERM)
                return original_mask(how, mask)

            resources = Mock()
            resources.finish.return_value = {'confirmed': True, 'removed': []}
            proof = {'source': {'completed_route': True}}
            with (patch.object(signal, 'pthread_sigmask', side_effect=interrupt_at_cleanup),
                  patch.object(fixture.guard, 'Docker'),
                  patch.object(fixture.guard, 'Resources', return_value=resources),
                  patch.object(fixture.guard, 'dispose_credentials') as dispose,
                  patch.object(fixture, 'execute_fixture', return_value=proof)):
                with self.assertRaises(fixture.Refusal):
                    fixture.run_claimed(packet, {'nonce': nonce}, {'packet_sha256': digest}, -1)
            resources.finish.assert_called_once_with(None, digest)
            dispose.assert_not_called()
            self.assertTrue(credentials.exists())
            self.assertFalse((packet / 'completion.json').exists())
            result = fixture.closed_json(fixture.private_read(packet / 'result.json'))
            self.assertEqual(result['status'], 'failed')
            self.assertIn('signal', result['failure'])
            self.assertEqual(result['proof'], proof)

    def test_completion_requires_preceding_durable_terminal_result(self):
        nonce, digest = 'a' * 32, 'b' * 64
        for publication in ('succeeded', 'failed'):
            with self.subTest(publication=publication), tempfile.TemporaryDirectory() as directory:
                packet = Path(directory)
                fixture.write_once(packet / 'studies-context.json', {'private': 'synthetic'})
                resources = Mock()
                resources.finish.return_value = {'confirmed': True, 'pre_disposal_sha256': 'c' * 64}
                original_write = fixture.write_once

                def observe_publication(path, value, **kwargs):
                    if path.name == 'completion.json':
                        terminal = fixture.private_read(packet / 'result.json')
                        self.assertEqual(fixture.closed_json(terminal)['status'], 'ready-for-completion')
                        self.assertEqual(value['terminal_result_sha256'], fixture.sha(terminal))
                        if publication == 'failed':
                            raise OSError('publication failed')
                    original_write(path, value, **kwargs)

                with (patch.object(fixture.guard, 'Docker'),
                      patch.object(fixture.guard, 'Resources', return_value=resources),
                      patch.object(fixture.guard, 'dispose_credentials'),
                      patch.object(fixture, 'execute_fixture',
                                   return_value={'source': {'completed_route': True}}),
                      patch.object(fixture, 'write_once', side_effect=observe_publication)):
                    if publication == 'failed':
                        with self.assertRaisesRegex(OSError, 'publication failed'):
                            fixture.run_claimed(packet, {'nonce': nonce}, {'packet_sha256': digest}, -1)
                    else:
                        returned = fixture.run_claimed(packet, {'nonce': nonce}, {'packet_sha256': digest}, -1)
                        self.assertEqual(returned['status'], 'passed')
                self.assertEqual((packet / 'completion.json').exists(), publication == 'succeeded')


class StageTests(unittest.TestCase):
    def test_stage_requires_every_observation_as_true_boolean(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            proof = driver.StageEvidence(packet, {'schema_version': 5}, {'stage.json': ('a', 'b')})
            for observations in ({'a': True}, {'a':True, 'b': 1},
                                 {'a': True, 'b': True, 'extra': True}, {'a': True, 'b': False}):
                with self.subTest(observations=observations), self.assertRaises(fixture.Refusal):
                    proof.record('stage.json', observations)
                self.assertFalse((packet / 'stage.json').exists())
            with self.assertRaises(fixture.Refusal):
                proof.proof_hashes()
            proof.record('stage.json', {'a': True, 'b': True})
            self.assertEqual(proof.proof_hashes(), {
                'stage.json': fixture.sha((packet / 'stage.json').read_bytes())})
            with self.assertRaises(fixture.Refusal):
                proof.record('stage.json', {'a': True, 'b': True})

    def test_stage_rejects_wrong_order_and_changed_envelope(self):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            proof = driver.StageEvidence(packet, {}, {'one.json': ('a',), 'two.json': ('b',)})
            with self.assertRaises(fixture.Refusal):
                proof.record('two.json', {'b': True})
            proof.record('one.json', {'a': True})
            proof.record('two.json', {'b': True})
            (packet / 'one.json').write_bytes(b'{}')
            with self.assertRaises(fixture.Refusal):
                proof.proof_hashes()

    def test_terminal_reconciliation_rejects_each_changed_evidence_file(self):
        names = ('qualification.json', 'prepared-artifact.json', *fixture.STAGE_FILES)
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory)
            for name in names:
                fixture.write_once(packet / name, {'name': name})
            remembered = {name: fixture.sha(fixture.private_read(packet / name)) for name in names}
            qualification = remembered.pop('qualification.json')
            artifact = remembered.pop('prepared-artifact.json')
            fixture.verify_evidence_files(packet, qualification, artifact, remembered)
            incomplete = {name: remembered[name] for name in fixture.STAGE_FILES[:-1]}
            with self.assertRaisesRegex(fixture.Refusal, 'terminal stage evidence inventory changed'):
                fixture.verify_evidence_files(packet, qualification, artifact, incomplete)
            for name in names:
                with self.subTest(name=name):
                    path = packet / name
                    original = fixture.private_read(path)
                    path.write_bytes(original + b' ')
                    with self.assertRaisesRegex(fixture.Refusal, 'terminal evidence changed: ' + name):
                        fixture.verify_evidence_files(packet, qualification, artifact, remembered)
                    path.write_bytes(original)


if __name__ == '__main__':
    unittest.main()
