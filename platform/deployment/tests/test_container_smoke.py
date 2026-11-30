"""Isolated manifest selection must never start the production registry."""
import json
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).with_name('container_smoke.py')


class ContainerSelection(unittest.TestCase):
    def test_unknown_isolated_selection_refuses_before_any_docker_command(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            deployment = root / 'platform/deployment'
            deployment.mkdir(parents=True)
            (root / 'Dockerfile').write_text('FROM synthetic\n')
            (root / 'manifest.json').write_text(json.dumps({'id': 'generated-test', 'dockerfile': 'Dockerfile', 'health_path': '/health', 'depends_on': []}))
            (deployment / 'registry.json').write_text(json.dumps({'manifests': ['manifest.json'], 'bootstrap_paths': [], 'migration_groups': []}))
            result = subprocess.run([sys.executable, str(SCRIPT), '--root', str(root), '--only', 'missing'], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stderr, '')
            self.assertEqual(json.loads(result.stdout), {'error': 'manifest_selection_invalid'})


    def test_explicit_root_selection_never_reads_the_production_registry(self):
        spec = importlib.util.spec_from_file_location('isolated_container_smoke', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        docs = [{'id': 'first'}, {'id': 'generated-service'}]
        selected_root = Path('/tmp/synthetic-service-proof')
        with patch.object(module, 'load_manifests', return_value=docs) as load:
            self.assertEqual(module.selected_manifests(selected_root, ['generated-service']), [docs[1]])
            load.assert_called_once_with(selected_root)
        with patch.object(module, 'load_manifests', return_value=docs):
            for ids in [['missing'], ['first', 'first']]:
                with self.assertRaises(ValueError):
                    module.selected_manifests(selected_root, ids)



    def test_failure_retains_only_selected_safe_state_before_cleanup(self):
        spec = importlib.util.spec_from_file_location('failure_container_smoke', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        calls = []
        def run(command, **kwargs):
            calls.append(command[1])
            if command[1] == 'run':
                raise subprocess.CalledProcessError(1, command, stderr='SENSITIVE_PAYLOAD')
            if command[1] == 'inspect':
                return subprocess.CompletedProcess(command, 0, json.dumps({'running':False,'exit_code':17,'oom_killed':False,'health':None}), '')
            return subprocess.CompletedProcess(command, 0)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(module.subprocess, 'run', side_effect=run):
                with self.assertRaises(subprocess.CalledProcessError):
                    module.smoke_manifest({'id':'generated-service','smoke_env':{},'health_path':'/health'}, {}, root)
            files = list((root/'platform/deployment/.local/container-smoke').glob('*.json'))
            self.assertEqual(len(files), 1)
            data = files[0].read_text()
            self.assertNotIn('SENSITIVE_PAYLOAD', data)
            record = json.loads(data)
            self.assertEqual(record['stage'], 'run')
            self.assertEqual(record['state']['exit_code'], 17)
            self.assertEqual(files[0].stat().st_mode & 0o777, 0o600)
            self.assertEqual(calls, ['run','inspect','rm'])


if __name__ == '__main__':
    unittest.main()
