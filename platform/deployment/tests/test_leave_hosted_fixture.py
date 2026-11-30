"""Local fixture refusal and cleanup controls; no Docker invocation."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT/'platform/builder-cli/scripts/leave_hosted_profile_fixture.py'


class HostedFixture(unittest.TestCase):
    def module(self):
        spec = importlib.util.spec_from_file_location('tested_leave_hosted_fixture', FIXTURE)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        return module

    def test_optimized_interpreter_refuses_before_output_allocation(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/'must-not-exist'
            result = subprocess.run([sys.executable, '-O', str(FIXTURE), '--output', str(output)], capture_output=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'optimized_execution_refused', result.stderr)
            self.assertNotIn(b'"status": "passed"', result.stdout)
            self.assertFalse(output.exists())

    def test_auth_stop_or_inspection_failure_still_cleans_database_and_saves_evidence(self):
        fixture = self.module()
        for failure in ('stop', 'inspect'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                calls = []; output = Path(directory)
                process = Mock(pid=123, returncode=0); log = Mock()
                provider = Mock(); thread = Mock(); thread.is_alive.return_value = False
                def command(argv, label):
                    calls.append(('stop', argv[-1]))
                    if failure=='stop' and argv[-1]=='owned-auth': raise RuntimeError('must-not-log-this-payload')
                def inspect(selected, label):
                    calls.append(('inspect', selected))
                    if failure=='inspect' and selected=='owned-auth': raise RuntimeError('must-not-log-this-payload')
                    return {'State': {'Running': False, 'ExitCode': 0, 'OOMKilled': False}}
                complete = fixture.cleanup_owned([(process, log)], provider, thread,
                    [('owned-auth', 'auth'), ('owned-db', 'native')], command, inspect, output)
                self.assertFalse(complete)
                self.assertIn(('stop', 'owned-db'), calls)
                self.assertIn(('inspect', 'owned-db'), calls)
                process.terminate.assert_called_once(); process.wait.assert_called_once(); log.close.assert_called_once()
                provider.shutdown.assert_called_once(); provider.server_close.assert_called_once(); thread.join.assert_called_once()
                raw = (output/'shutdown.json').read_text(); records = json.loads(raw)
                self.assertTrue(any(row['status']=='failed' for row in records))
                self.assertNotIn('must-not-log-this-payload', raw)


if __name__ == '__main__':
    unittest.main()
