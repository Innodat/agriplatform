import importlib.util
from pathlib import Path
import tempfile
import tomllib
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'install_codex_factory.py'
spec = importlib.util.spec_from_file_location('install_codex_factory', SOURCE)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_installer_owned_model_revisions_upgrade_to_sol_62_high(self):
        for prior in (installer.FIRST_PROJECT_CONFIG, installer.PREVIOUS_PROJECT_CONFIG):
            with self.subTest(prior=prior), tempfile.TemporaryDirectory() as temporary:
                base = Path(temporary)
                home, repo = base / 'codex', base / 'repo'
                home.mkdir()
                (repo / '.codex').mkdir(parents=True)
                project = repo / '.codex/config.toml'
                project.write_text(prior)
                # The repository change must preserve unrelated global model selection.
                original = 'model="custom-global"\nmodel_reasoning_effort="xhigh"\n'
                (home / 'config.toml').write_text(original)
                installer.install(home, repo, installer.digest(original))
                configured = tomllib.loads(project.read_text())
                self.assertEqual(configured['model'], 'gpt-6.2-sol')
                self.assertEqual(configured['model_reasoning_effort'], 'high')
                self.assertEqual(configured['agents']['default_subagent_model'], 'gpt-6.2-sol')
                self.assertEqual(configured['agents']['default_subagent_reasoning_effort'], 'high')
                global_config = tomllib.loads((home / 'config.toml').read_text())
                self.assertEqual(global_config['model'], 'custom-global')
                self.assertEqual(global_config['model_reasoning_effort'], 'xhigh')

    def test_capacity_allows_retained_implementer_and_four_auto_reviewers(self):
        self.assertGreaterEqual(tomllib.loads(installer.PROJECT_CONFIG)['agents']['max_concurrent_threads_per_session'], 5)

    def test_only_ineffective_sections_removed_and_existing_settings_preserved(self):
        before = 'model="gpt-6.1-sol"\n[workers]\ncoder="gpt-6.1-sol"\n[factory_controls]\ncompaction_threshold=0.5\n[projects."/a"]\ntrust_level="trusted"\n[mcp_servers.example]\nurl="https://example.test/mcp"\n'
        after = installer.updated_user_config(before, Path('/repo'))
        parsed = tomllib.loads(after)
        self.assertNotIn('workers', parsed)
        self.assertNotIn('factory_controls', parsed)
        self.assertEqual(parsed['model'], 'gpt-6.1-sol')
        self.assertEqual(parsed['projects']['/a']['trust_level'], 'trusted')
        self.assertEqual(parsed['mcp_servers']['example']['url'], 'https://example.test/mcp')
        self.assertEqual(parsed['notify'], ['python3', '/repo/tools/codex_usage.py', 'notify'])
        self.assertEqual(installer.updated_user_config(after, Path('/repo')), after)

    def test_existing_notification_is_never_overwritten(self):
        with self.assertRaisesRegex(ValueError, 'existing_notify'):
            installer.updated_user_config('notify=["another-command"]\n', Path('/repo'))

    def test_apply_checks_preimage_and_preserves_backup(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            home, repo = base / 'codex', base / 'repo'
            home.mkdir()
            repo.mkdir()
            config = home / 'config.toml'
            original = 'model="gpt-6.1-sol"\n[workers]\ncoder="ignored"\n'
            config.write_text(original)
            expected = installer.digest(original)
            with self.assertRaisesRegex(ValueError, 'config_changed'):
                installer.install(home, repo, 'bad')
            result = installer.install(home, repo, expected)
            self.assertEqual(Path(result['backup']).read_text(), original)
            self.assertEqual(tomllib.loads((repo / '.codex/config.toml').read_text())['agents']['max_concurrent_threads_per_session'], 5)
            self.assertNotIn('workers', tomllib.loads(config.read_text()))

    def test_foreign_project_config_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            home, repo = base / 'codex', base / 'repo'
            home.mkdir()
            (repo / '.codex').mkdir(parents=True)
            (repo / '.codex/config.toml').write_text('model="custom"\n')
            original = 'model="gpt-6.1-sol"\n'
            (home / 'config.toml').write_text(original)
            with self.assertRaisesRegex(ValueError, 'project_config_conflict'):
                installer.install(home, repo, installer.digest(original))
            self.assertEqual((home / 'config.toml').read_text(), original)


if __name__ == '__main__':
    unittest.main()
