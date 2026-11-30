import fcntl
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import host_preflight
from host_preflight import (
    ACCESS_URL, CLIENT_FIELDS, DATABASE_FIELDS, OWNER_CA, TARGET, PreflightFailure,
    parse_fragment, verify_runtime_bindings,
)


ORG = '33333333-3333-4333-8333-333333333333'
DSN = (f'postgresql+psycopg://kdg_capture_runtime:synthetic@{TARGET}:5432/postgres'
       '?sslmode=verify-full&hostaddr=2001:4860:4860::8888&sslrootcert=/run/kdg/postgres-ca.pem')


class HostRuntimeBindings(unittest.TestCase):
    def setUp(self):
        self.database = dict.fromkeys(DATABASE_FIELDS, DSN)
        self.client = {
            'KDG_ORG_ID': ORG,
            'KDG_SERVICE_KEY': 'synthetic-access-owner-' + 'a' * 16,
            'KDG_ACTOR_DISPLAY_SERVICE_KEY': 'synthetic-identity-owner-' + 'b' * 16,
            'KDG_ACCESS_URL': ACCESS_URL,
            'KDG_IDENTITY_URL': ACCESS_URL,
            'KDG_ACCESS_TLS_CA_FILE': OWNER_CA,
            'KDG_IDENTITY_TLS_CA_FILE': OWNER_CA,
        }

    def test_accepts_only_the_bound_restricted_runtime(self):
        verify_runtime_bindings(self.client, self.database, ORG)

    def test_fragment_contract_refuses_duplicates_and_unknown_fields(self):
        text = ''.join(key + '=' + value + '\n' for key, value in self.client.items())
        self.assertEqual(parse_fragment(text, CLIENT_FIELDS), self.client)
        for extra in ('KDG_ORG_ID=' + ORG, 'KDG_MIGRATION_DATABASE_URL=excluded'):
            with self.subTest(extra=extra), self.assertRaises(PreflightFailure):
                parse_fragment(text + extra + '\n', CLIENT_FIELDS)
        with self.assertRaises(PreflightFailure):
            parse_fragment(text.replace('\n', '\v'), CLIENT_FIELDS)

    def test_refuses_owner_key_mixups_and_untrusted_origins(self):
        for name, value in (
            ('KDG_ACTOR_DISPLAY_SERVICE_KEY', self.client['KDG_SERVICE_KEY']),
            ('KDG_ACCESS_URL', 'http://kdg-owner.internal:8443'),
            ('KDG_IDENTITY_TLS_CA_FILE', '/run/kdg/other-ca.pem'),
            ('KDG_ORG_ID', '44444444-4444-4444-8444-444444444444'),
        ):
            with self.subTest(name=name), self.assertRaises(PreflightFailure):
                verify_runtime_bindings({**self.client, name: value}, self.database, ORG)

    def test_refuses_privileged_role_foreign_database_and_weak_trust(self):
        for url in (
            DSN.replace('kdg_capture_runtime', 'kdg_capture_migrator'),
            DSN.replace(TARGET, 'foreign.example'),
            DSN.replace('verify-full', 'require'),
            DSN + '&hostaddr=127.0.0.1',
            DSN.replace('2001:4860:4860::8888', '127.0.0.1'),
            DSN.replace('2001:4860:4860::8888', 'ff02::1'),
        ):
            with self.subTest(url=url), self.assertRaises(PreflightFailure):
                verify_runtime_bindings(self.client, dict.fromkeys(DATABASE_FIELDS, url), ORG)
        with self.assertRaises(PreflightFailure):
            verify_runtime_bindings(self.client, {**self.database, 'KDG_ADMIN_READ_DATABASE_URL': DSN + '#mixed'}, ORG)


class HostReleaseCoordination(unittest.TestCase):
    def test_check_server_purpose_and_expiry_use_the_exact_captured_bytes(self):
        def command(*args, pass_fds):
            if args[1] == 'verify':
                self.assertEqual(tuple(Path(f'/proc/self/fd/{fd}').read_bytes() for fd in pass_fds),
                                 (b'bound-ca', b'bound-leaf'))
                self.assertEqual(args[args.index('-purpose') + 1], 'sslserver')
            else:
                self.assertEqual(tuple(Path(f'/proc/self/fd/{fd}').read_bytes() for fd in pass_fds), (b'bound-leaf',))
                self.assertIn('-checkend', args)
        with patch.object(host_preflight, 'read_command', side_effect=command) as checks:
            host_preflight.verify_server_certificate(b'bound-ca', b'bound-leaf')
        self.assertEqual(checks.call_count, 2)

    def test_refuses_an_exclusive_lock_and_a_pending_forward_recovery(self):
        with TemporaryDirectory() as directory:
            state = Path(directory)
            lock = state / 'release.lock'
            lock.write_bytes(b'retained')
            config = state / 'config.json'
            config.write_text(json.dumps({'environment': 'production', 'supabase_url': host_preflight.PROJECT,
                                          'state_dir': str(state)}))
            with patch.multiple(host_preflight, STATE=state, STAGE=state, HOST_CONFIG=config):
                with lock.open('rb') as other:
                    fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    with self.assertRaises(BlockingIOError), host_preflight.release_lock():
                        self.fail('shared lock acquired while a release was running')
                (state / 'maintenance-forward-pending.json').touch()
                with self.assertRaisesRegex(PreflightFailure, '^kdg_production_change_pending$'):
                    host_preflight.host_preflight(SimpleNamespace(owner_install=ORG, database_stage=ORG))
            self.assertEqual(lock.read_bytes(), b'retained')


if __name__ == '__main__':
    unittest.main()
