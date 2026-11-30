import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'codex_usage.py'
spec = importlib.util.spec_from_file_location('codex_usage', SOURCE)
usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usage)

ROOT = '00000000-0000-4000-8000-000000000001'
CHILD = '00000000-0000-4000-8000-000000000002'
OTHER = '00000000-0000-4000-8000-000000000003'
TURN = '00000000-0000-4000-8000-000000000004'


class UsageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / 'repo'
        self.repo.mkdir()

    def rollout(self, thread=ROOT, parent=None, records=None, cwd=None):
        source = {'subagent': {'thread_spawn': {'parent_thread_id': parent}}} if parent else 'vscode'
        rows = [
            {'type': 'session_meta', 'payload': {'id': thread, 'cwd': str(cwd or self.repo), 'source': source}},
            {'type': 'turn_context', 'payload': {'model': 'gpt-6.1-sol', 'effort': 'high'}},
            {'type': 'response_item', 'payload': {'content': 'PRIVATE-SENTINEL'}},
        ] + (records or [])
        path = Path(self.temp.name) / f'rollout-{thread}.jsonl'
        path.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        return path

    def request(self, response='response-one', thread=ROOT, model=None):
        return {'timestamp': '2026-10-29T08:00:00Z', 'type': 'token_usage_record', 'payload': {
            'thread_id': thread, 'turn_id': TURN, 'response_id': response,
            'usage': {'input_tokens': 100, 'cached_input_tokens': 80, 'cache_write_input_tokens': 0,
                      'output_tokens': 10, 'reasoning_output_tokens': 3, 'total_tokens': 110},
            'thread_token_usage': {'input_tokens': 900000},
        }}

    def test_counts_requests_once_without_cumulative_or_reasoning_double_count(self):
        request = self.request()
        path = self.rollout(records=[request, request, {'type': 'event_msg', 'payload': {
            'type': 'token_count', 'info': {'total_token_usage': {'input_tokens': 999999}}}}])
        result = usage.aggregate([usage.read_session(path, self.repo)])
        self.assertEqual(result['totals']['input_tokens'], 100)
        self.assertEqual(result['totals']['output_tokens'], 10)
        self.assertEqual(result['totals']['uncached_input_tokens'], 20)
        self.assertEqual(result['request_count'], 1)
        self.assertNotIn('PRIVATE-SENTINEL', json.dumps(result))
        self.assertIsNone(result['billed_cost'])
        self.assertIsNone(result['repair_count'])

    def test_descendants_are_included_and_unrelated_threads_excluded(self):
        sessions = [usage.read_session(self.rollout(records=[self.request()]), self.repo),
                    usage.read_session(self.rollout(CHILD, ROOT, [self.request('child', CHILD)]), self.repo),
                    usage.read_session(self.rollout(OTHER, records=[self.request('other', OTHER)]), self.repo)]
        result = usage.aggregate(sessions, ROOT)
        self.assertEqual(result['session_count'], 2)
        self.assertEqual(result['request_count'], 2)
        self.assertEqual(result['totals']['input_tokens'], 200)

    def test_forked_history_does_not_become_new_child_usage(self):
        path = self.rollout(CHILD, ROOT, [self.request('inherited', ROOT), self.request('child', CHILD)])
        result = usage.aggregate([usage.read_session(path, self.repo)])
        self.assertEqual(result['totals']['input_tokens'], 100)

    def test_other_repository_is_not_read_as_this_repository(self):
        self.assertIsNone(usage.read_session(self.rollout(cwd=Path(self.temp.name) / 'elsewhere'), self.repo))

    def test_bad_usage_and_partial_lines_are_reported_not_silently_counted(self):
        request = self.request()
        request['payload']['usage']['cached_input_tokens'] = 101
        path = self.rollout(records=[request])
        with path.open('a') as stream:
            stream.write('{"partial":')
        result = usage.aggregate([usage.read_session(path, self.repo)])
        self.assertEqual(result['request_count'], 0)
        self.assertGreater(result['ignored_records'], 0)
        self.assertFalse(result['usage_available'])

    def test_missing_counters_remain_unknown_instead_of_measured_zero(self):
        request = self.request()
        request['payload']['usage'] = {}
        result = usage.aggregate([usage.read_session(self.rollout(records=[request]), self.repo)])
        self.assertFalse(result['usage_available'])
        self.assertEqual(result['request_count'], 0)
        self.assertEqual(result['ignored_records'], 1)

    def test_unlinked_subagents_remain_visible_as_window_coverage_limit(self):
        root = usage.read_session(self.rollout(records=[self.request()]), self.repo)
        child = usage.read_session(self.rollout(CHILD, records=[self.request('child', CHILD)]), self.repo)
        child['is_subagent'] = True
        result = usage.aggregate([root, child], ROOT)
        self.assertEqual(result['session_count'], 1)
        self.assertEqual(result['unlinked_subagent_sessions_in_window'], 1)

    def test_configured_model_changes_are_separate_and_turn_duration_is_labelled(self):
        complete = {'type': 'event_msg', 'payload': {'type': 'task_complete', 'turn_id': TURN, 'duration_ms': 1200,
                                                   'last_agent_message': 'PRIVATE-SENTINEL'}}
        path = self.rollout(records=[self.request(), {'type': 'turn_context', 'payload': {
            'model': 'gpt-6.1-terra', 'effort': 'medium'}}, self.request('second'), complete])
        result = usage.aggregate([usage.read_session(path, self.repo)])
        self.assertEqual(len(result['by_configured_model']), 2)
        self.assertEqual(result['completed_turn_ms_sum'], 1200)
        self.assertNotIn('PRIVATE-SENTINEL', json.dumps(result))

    def test_notification_is_idempotent_and_ignores_message_content(self):
        home = Path(self.temp.name) / 'codex'
        sessions = home / 'sessions' / '2026' / '10' / '29'
        sessions.mkdir(parents=True)
        self.rollout(records=[self.request()]).rename(sessions / f'rollout-{ROOT}.jsonl')
        payload = {'type': 'agent-turn-complete', 'thread-id': ROOT, 'cwd': str(self.repo),
                   'last-assistant-message': 'PRIVATE-SENTINEL', 'input-messages': ['PRIVATE-SENTINEL']}
        usage.notify(payload, self.repo, home)
        usage.notify(payload, self.repo, home)
        files = list((self.repo / '.local' / 'factory-usage' / 'threads').glob('*.json'))
        self.assertEqual(len(files), 1)
        text = files[0].read_text()
        self.assertEqual(json.loads(text)['request_count'], 1)
        self.assertNotIn('PRIVATE-SENTINEL', text)
        self.assertEqual(files[0].stat().st_mode & 0o777, 0o600)
        payload['cwd'] = str(Path(self.temp.name) / 'another-repo')
        usage.notify(payload, self.repo, home)
        self.assertEqual(len(list((self.repo / '.local' / 'factory-usage' / 'threads').glob('*.json'))), 1)

    def test_spec_start_excludes_previous_work_on_same_thread_and_is_not_reset(self):
        home = Path(self.temp.name) / 'codex'
        sessions = home / 'sessions' / '2026' / '10' / '29'
        sessions.mkdir(parents=True)
        old, current = self.request('old'), self.request('current')
        current['timestamp'] = '2026-10-29T10:00:00Z'
        target = sessions / f'rollout-{ROOT}.jsonl'
        self.rollout(records=[old, current]).rename(target)
        latest = usage.observed_time(current['timestamp'])
        os.utime(target, (latest, latest))
        spec_path = self.repo / 'spec.md'
        spec_path.write_text('---\nstatus: in-progress\n---\nPRIVATE-SENTINEL\n')
        marker, _ = usage.binding(self.repo, spec_path, ROOT)
        usage.write_json(marker, {'root_thread_id': ROOT, 'spec': 'spec.md', 'started_at': '2026-10-29T09:00:00Z'})
        result = usage.report(self.repo, home, '2026-10-27', ROOT, spec_path)
        self.assertEqual(result['request_count'], 1)
        self.assertEqual(result['attribution'], 'spec_start_marker')
        self.assertEqual(result['observed_spec_status'], 'in-progress')
        self.assertEqual(usage.begin(self.repo, spec_path, ROOT)['started_at'], '2026-10-29T09:00:00Z')
        self.assertNotIn('PRIVATE-SENTINEL', json.dumps(result))

    def test_missing_start_marker_never_claims_task_attribution(self):
        home = Path(self.temp.name) / 'codex'
        spec_path = self.repo / 'spec.md'
        spec_path.write_text('---\nstatus: done\n---\n')
        result = usage.report(self.repo, home, '2026-10-27', ROOT, spec_path)
        self.assertEqual(result['attribution'], 'thread_window_only')
        self.assertFalse(result['usage_available'])


if __name__ == '__main__':
    unittest.main()
