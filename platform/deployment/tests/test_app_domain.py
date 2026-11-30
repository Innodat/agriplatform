import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


DEPLOYMENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('app_domain', DEPLOYMENT / 'app_domain.py')
domain = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(domain)


class SubdomainTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.registry = domain.load_registry(DEPLOYMENT / 'app-domains.json')
        self.zone = self.registry['zone']
        self.kdg = self.registry['apps']['kdg-capture']
        self.leave = self.registry['apps']['leave']
        self.dns_secret = 'synthetic-dns-token-for-testing'
        self.workers_secret = 'synthetic-workers-token-for-testing'
        self.records = []
        self.effects = []
        self.permissions = ['#dns_records:read', '#dns_records:edit']
        self.lose_create_response = False
        self.skip_effect = False
        self.competitor = None
        self.created_id = 'a' * 32
        self.provider_account = self.zone['account_id']
        self.process = patch.object(domain.subprocess, 'run', side_effect=self.provider)
        self.process.start()
        self.addCleanup(self.process.stop)
        keeper = patch.dict(os.environ, {'CLOUDFLARE_API_TOKEN': 'ambient-wrong-profile'}, clear=True)
        keeper.start()
        self.addCleanup(keeper.stop)
        credentials = self.root / '.local' / 'credentials'
        credentials.mkdir(parents=True)
        for role, secret in [('dns', self.dns_secret), ('workers', self.workers_secret)]:
            file = credentials / domain.CREDENTIALS[role][1]
            file.write_text(secret)
            file.chmod(0o600)
        self.provider_client = domain.Cloudflare(self.root, self.zone, self.root)

    def provider(self, argv, **options):
        env, args = options['env'], argv[1:]
        self.assertEqual(argv[0], 'cf')
        self.assertEqual(env['CLOUDFLARE_ACCOUNT_ID'], self.zone['account_id'])
        self.assertEqual(env['CLOUDFLARE_ZONE_ID'], self.zone['id'])
        expected = self.workers_secret if args[0] == 'workers' else self.dns_secret
        self.assertEqual(env['CLOUDFLARE_API_TOKEN'], expected)
        self.assertNotIn(expected, ' '.join(argv))
        if args[:2] == ['zones', 'list']:
            data = [{'id': self.zone['id'], 'name': self.zone['name'], 'status': 'active',
                     'account': {'id': self.provider_account}, 'permissions': self.permissions}]
        elif args[:3] == ['dns', 'records', 'list']:
            data = self.records
        elif args[:3] == ['dns', 'records', 'create']:
            data = json.loads(args[args.index('--body') + 1])
            self.assertRegex(data['comment'], r'^Machon app domain operation [a-f0-9]{32}$')
            self.effects.append({key: value for key, value in data.items() if key != 'comment'})
            if self.competitor is not None:
                self.records.append(self.competitor)
            data = {**data, 'id': self.created_id}
            if not self.skip_effect:
                self.records.append(data)
            if self.lose_create_response:
                raise subprocess.TimeoutExpired(argv, 45)
        elif args[:3] == ['dns', 'records', 'delete']:
            self.assertEqual(args, ['dns', 'records', 'delete', self.created_id, '--zone', self.zone['id'], '--force'])
            self.effects.append('withdraw-created')
            self.records = [record for record in self.records if record['id'] != self.created_id]
            data = {'id': self.created_id}
        elif args[:2] == ['workers', 'get']:
            data = {'name': self.leave['worker']}
        else:
            self.fail(f'unexpected provider command: {args}')
        return SimpleNamespace(returncode=0, stdout=json.dumps(data).encode())

    def run_domain(self, route=None, mode='apply'):
        return domain.reconcile(self.provider_client, route or self.kdg, mode)

    def package(self, domains=None):
        path = self.root / 'worker-package'
        output = path / '.cloudflare' / 'output' / 'v0'
        worker = output / 'workers' / 'default'
        worker.mkdir(parents=True)
        (output / 'config.json').write_text(json.dumps({'accountId': self.zone['account_id'],
                                                       'buildContext': {'isPreview': False}}))
        (worker / 'worker.config.json').write_text(json.dumps({
            'name': self.leave['worker'], 'domains': domains or [self.leave['hostname']],
            'previewUrls': False, 'workersDev': False}))
        return path

    def test_dns_create_verified_and_second_apply_has_no_write(self):
        self.assertEqual(self.run_domain(mode='inspect')['state'], 'available')
        self.assertEqual(self.effects, [])
        self.assertEqual(self.run_domain(), {'changed': True, 'state': 'dns_record_verified'})
        self.assertFalse(self.run_domain()['changed'])
        self.assertEqual(self.effects, [domain.dns_body(self.kdg)])

    def test_lost_create_response_reconciles_without_another_write(self):
        self.lose_create_response = True
        self.assertEqual(self.run_domain(), {'changed': None, 'reconciled': True, 'state': 'dns_record_verified'})
        self.assertEqual(len(self.effects), 1)

    def test_successful_provider_response_without_record_fails_verification(self):
        self.skip_effect = True
        with patch.object(domain.time, 'sleep'):
            with self.assertRaisesRegex(domain.DomainError, 'app_domain_publication_unverified'):
                self.run_domain()
        self.assertEqual(len(self.effects), 1)

    def test_refuses_foreign_zone_record_and_read_only_token(self):
        self.provider_account = 'a' * 32
        with self.assertRaisesRegex(domain.DomainError, 'app_domain_zone_mismatch'):
            self.run_domain()
        self.provider_account = self.zone['account_id']
        self.records = [{**domain.dns_body(self.kdg), 'content': '9.9.9.9'}]
        with self.assertRaisesRegex(domain.DomainError, 'app_domain_hostname_conflict'):
            self.run_domain()
        self.records = []
        self.permissions.remove('#dns_records:edit')
        self.assertFalse(self.run_domain(mode='inspect')['dns_write_available'])
        with self.assertRaisesRegex(domain.DomainError, 'app_domain_dns_write_required'):
            self.run_domain()
        self.assertEqual(self.effects, [])

    def test_concurrent_dns_conflict_withdraws_only_the_record_it_created(self):
        for lose_response in (False, True):
            with self.subTest(lose_response=lose_response):
                self.records, self.effects = [], []
                self.lose_create_response = lose_response
                self.competitor = {**domain.dns_body(self.kdg), 'content': '9.9.9.9', 'id': 'b' * 32}
                with self.assertRaisesRegex(domain.DomainError, 'app_domain_concurrent_dns_conflict_recovered'):
                    self.run_domain()
                self.assertEqual(self.effects, [domain.dns_body(self.kdg), 'withdraw-created'])
                self.assertEqual(self.records, [self.competitor])

    def test_worker_dns_signal_uses_release_token_for_identity_and_never_applies_triggers(self):
        self.records = [{'type': 'AAAA', 'name': self.leave['hostname'], 'content': '100::', 'proxied': True}]
        result = self.run_domain(self.leave, mode='inspect')
        self.assertEqual(result['state'], 'worker_edge_dns_present')
        with self.assertRaisesRegex(domain.DomainError, 'app_domain_worker_uses_release_publication'):
            self.run_domain(self.leave)
        self.assertEqual(self.effects, [])

    def test_exact_worker_package_can_be_checked(self):
        domain.worker_package(self.package(), self.leave, self.zone)

    def test_worker_package_with_another_domain_refuses_before_effect(self):
        package = self.package([self.leave['hostname'], self.kdg['hostname']])
        with self.assertRaisesRegex(domain.DomainError, 'app_domain_worker_package_mismatch'):
            domain.worker_package(package, self.leave, self.zone)
        self.assertEqual(self.effects, [])

    def test_credential_source_is_explicit_and_fail_closed(self):
        secret = self.root / '.local' / 'credentials' / domain.CREDENTIALS['dns'][1]
        secret.chmod(0o644)
        with self.assertRaisesRegex(domain.DomainError, 'app_domain_dns_credential_custody_invalid'):
            self.run_domain(mode='inspect')
        with patch.dict(os.environ, {domain.CREDENTIALS['dns'][0]: self.dns_secret}):
            self.assertEqual(self.run_domain(mode='inspect')['state'], 'available')


class DomainEntryPointTests(unittest.TestCase):
    def test_factory_release_entrypoint_plans_both_existing_apps_without_access(self):
        for app, expected in [('kdg-capture', 'kdg.machon.io'), ('leave', 'leave.machon.io')]:
            with self.subTest(app=app):
                result = subprocess.run([sys.executable, '-I', '-B', str(DEPLOYMENT / 'release.py'),
                                         'app-domain', app, 'plan'], capture_output=True, check=True, env={'PATH': ''})
                self.assertEqual(json.loads(result.stdout)['hostname'], expected)


if __name__ == '__main__':
    unittest.main()
