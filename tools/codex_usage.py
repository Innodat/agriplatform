#!/usr/bin/env python3
"""Local, content-free observations of Codex rollouts; never calls a model or network."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from uuid import UUID

REPO = Path(__file__).resolve().parents[1]
FIELDS = ('input_tokens', 'cached_input_tokens', 'cache_write_input_tokens',
          'output_tokens', 'reasoning_output_tokens')
EFFORTS = {'none', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max', 'ultra'}


def identifier(value):
    try:
        return str(UUID(value)) if isinstance(value, str) else None
    except ValueError:
        return None


def within(value, repo):
    return isinstance(value, str) and Path(value).resolve().is_relative_to(repo.resolve())


def observed_time(value):
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return (parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)).timestamp()
    except (ValueError, AttributeError):
        return None


def read_session(path, repo, since=None):
    """Read an observed local format. Unknown content is never copied to the result."""
    session = None
    model, effort = 'unknown', 'unknown'
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError()
                payload = row.get('payload', {})
                if not isinstance(payload, dict):
                    raise ValueError()
            except (ValueError, UnicodeError):
                if session:
                    session['ignored_records'] += 1
                continue
            kind = row.get('type')
            if kind == 'session_meta':
                thread = identifier(payload.get('id'))
                if not thread or not within(payload.get('cwd'), repo):
                    return None
                source = payload.get('source')
                subagent = source.get('subagent', {}) if isinstance(source, dict) else {}
                spawn = subagent.get('thread_spawn', {}) if isinstance(subagent, dict) else {}
                parent = identifier(spawn.get('parent_thread_id')) if isinstance(spawn, dict) else None
                session = {'thread_id': thread, 'parent_thread_id': parent, 'is_subagent': bool(subagent), 'ignored_records': 0,
                           '_requests': {}, '_turns': {}}
            if session is None:
                continue
            if kind == 'turn_context':
                value = payload.get('model')
                model = value if isinstance(value, str) and re.fullmatch(r'[a-zA-Z0-9._-]{1,80}', value) else 'unknown'
                value = payload.get('effort')
                effort = value if isinstance(value, str) and value in EFFORTS else 'unknown'
            if since:
                timestamp = observed_time(row.get('timestamp'))
                if timestamp is None or timestamp < observed_time(since):
                    continue
            if kind == 'token_usage_record':
                if identifier(payload.get('thread_id')) != session['thread_id']:
                    continue  # Fork history belongs to its original thread.
                raw = payload.get('usage')
                response = payload.get('response_id')
                turn = identifier(payload.get('turn_id'))
                valid = (isinstance(raw, dict) and isinstance(response, str) and
                         re.fullmatch(r'[a-zA-Z0-9_-]{1,160}', response) and turn and
                         all(type(raw.get(k)) is int and raw[k] >= 0 for k in FIELDS))
                if not valid or raw.get('cached_input_tokens', 0) > raw.get('input_tokens', 0) or raw.get('reasoning_output_tokens', 0) > raw.get('output_tokens', 0):
                    session['ignored_records'] += 1
                    continue
                values = {k: raw.get(k, 0) for k in FIELDS}
                session['_requests'][response] = {'model': model, 'effort': effort, 'turn': turn, **values}
            elif kind == 'event_msg' and payload.get('type') == 'task_complete':
                duration, turn = payload.get('duration_ms'), identifier(payload.get('turn_id'))
                if turn and type(duration) is int and duration >= 0:
                    session['_turns'][turn] = duration
    return session


def aggregate(sessions, root_thread=None):
    sessions = [s for s in sessions if s is not None]
    unlinked_in_window = sum(s['is_subagent'] and not s['parent_thread_id'] for s in sessions)
    if root_thread:
        wanted = {root_thread}
        while True:
            expanded = wanted | {s['thread_id'] for s in sessions if s['parent_thread_id'] in wanted}
            if expanded == wanted:
                break
            wanted = expanded
        sessions = [s for s in sessions if s['thread_id'] in wanted]
    totals = dict.fromkeys(FIELDS, 0)
    groups, requests, turns, roles = {}, {}, {}, {}
    for session in sessions:
        for response, request in session['_requests'].items():
            if response in requests:
                continue
            requests[response] = request
            key = request['model'] + '/' + request['effort']
            group = groups.setdefault(key, {'request_count': 0, **dict.fromkeys(FIELDS, 0)})
            role = roles.setdefault('subagent' if session['is_subagent'] else 'coordinator',
                                    {'request_count': 0, **dict.fromkeys(FIELDS, 0)})
            group['request_count'] += 1
            role['request_count'] += 1
            for field in FIELDS:
                totals[field] += request[field]
                group[field] += request[field]
                role[field] += request[field]
        owned_turns = {r['turn'] for r in session['_requests'].values()}
        turns.update({t: ms for t, ms in session['_turns'].items() if t in owned_turns})
    totals['uncached_input_tokens'] = totals['input_tokens'] - totals['cached_input_tokens']
    return {'schema_version': 1, 'observed_at': datetime.now(timezone.utc).isoformat(),
            'usage_available': bool(requests), 'session_count': len(sessions), 'request_count': len(requests),
            'sessions_with_usage': sum(bool(s['_requests']) for s in sessions),
            'ignored_records': sum(s['ignored_records'] for s in sessions),
            'totals': totals, 'by_configured_model': groups, 'by_agent_kind': roles,
            'unlinked_subagent_sessions': sum(s['is_subagent'] and not s['parent_thread_id'] for s in sessions),
            'unlinked_subagent_sessions_in_window': unlinked_in_window,
            'completed_turn_count': len(turns), 'completed_turn_ms_sum': sum(turns.values()),
            'billed_cost': None, 'repair_count': None, 'human_effort': None,
            'coverage': 'Observed local per-response records only; cumulative/legacy counters excluded. '
                        'Configured models are not verified routing. Completed durations include tools and '
                        'can overlap across agents; not elapsed wall time or model compute. '
                        'Unlinked subagents in the observation window cannot be assigned to a root/spec. '
                        'No independent acceptance, repair, or billing evidence is inferred.'}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.usage-')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(value, stream, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def notify(payload, repo=REPO, home=None):
    if not isinstance(payload, dict) or payload.get('type') != 'agent-turn-complete' or not within(payload.get('cwd'), repo):
        return
    thread = identifier(payload.get('thread-id'))
    if not thread:
        return
    home = home or Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
    matches = list((home / 'sessions').glob(f'*/*/*/*{thread}.jsonl'))
    if len(matches) != 1:
        return
    session = read_session(matches[0], repo)
    if session:
        result = aggregate([session])
        result['thread_id'] = thread
        write_json(repo / '.local/factory-usage/threads' / (thread + '.json'), result)


def binding(repo, spec_path, thread):
    spec_path = spec_path.resolve()
    if not spec_path.is_relative_to(repo.resolve()):
        raise ValueError('spec_outside_repository')
    relative = str(spec_path.relative_to(repo.resolve()))
    key = hashlib.sha256((relative + ':' + thread).encode()).hexdigest()[:24]
    return repo / '.local/factory-usage/bindings' / (key + '.json'), relative


def begin(repo, spec_path, thread):
    path, relative = binding(repo, spec_path, thread)
    if path.exists():
        result = json.loads(path.read_text())
        if result.get('root_thread_id') != thread or result.get('spec') != relative or observed_time(result.get('started_at')) is None:
            raise ValueError('binding_invalid')
        return result
    spec_path.read_text()  # Refuse binding a missing spec; content is never retained.
    result = {'root_thread_id': thread, 'spec': relative,
              'started_at': datetime.now(timezone.utc).isoformat()}
    write_json(path, result)
    return result


def report(repo, home, since, thread=None, spec_path=None):
    sessions = []
    unreadable = 0
    attribution = 'repository_window' if not thread else 'thread_window_only'
    if spec_path:
        marker, _ = binding(repo, spec_path, thread)
        if marker.exists():
            since = begin(repo, spec_path, thread)['started_at']
            attribution = 'spec_start_marker'
    cutoff = observed_time(since)
    for path in (home / 'sessions').glob('*/*/*/*.jsonl'):
        try:
            if path.stat().st_mtime < cutoff:
                continue
            session = read_session(path, repo, since)
            if session:
                sessions.append(session)
        except (OSError, UnicodeError):
            unreadable += 1
    result = aggregate(sessions, thread)
    result.update({'since': since, 'unreadable_files': unreadable, 'root_thread_id': thread,
                   'attribution': attribution})
    if spec_path:
        spec_path = spec_path.resolve()
        if not spec_path.is_relative_to(repo.resolve()):
            raise ValueError('spec_outside_repository')
        # Observe status only; do not copy the spec body or claim its assertions were verified.
        frontmatter = spec_path.read_text().split('---', 2)
        found = re.search(r"(?m)^status:\s*['\"]?([a-z-]+)", frontmatter[1]) if len(frontmatter) == 3 else None
        status = found.group(1) if found and found.group(1) in {'draft', 'ready-for-dev', 'in-progress', 'in-review', 'done', 'blocked'} else 'unknown'
        result.update({'spec': str(spec_path.relative_to(repo)), 'observed_spec_status': status})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    callback = commands.add_parser('notify', help='Quiet Codex user-level notification callback')
    callback.add_argument('payload')
    start = commands.add_parser('begin', help='Mark a spec start on this root thread; repeated calls preserve the start')
    start.add_argument('--spec', type=Path, required=True)
    summary = commands.add_parser('report', help='Backfill local observations; never an invoice or quality score')
    summary.add_argument('--since', default=(date.today() - timedelta(days=7)).isoformat())
    summary.add_argument('--thread-id', default=None)
    summary.add_argument('--spec', type=Path)
    summary.add_argument('--write', action='store_true', help='Save a private local snapshot')
    summary.add_argument('--quiet', action='store_true', help='Print one short observation line for workflow completion')
    args = parser.parse_args()
    try:
        if args.command == 'notify':
            notify(json.loads(args.payload))
            return 0
        if args.command == 'begin':
            thread = identifier(os.environ.get('CODEX_THREAD_ID'))
            if not thread:
                raise ValueError('thread_identity_required')
            print(json.dumps(begin(REPO, args.spec, thread)))
            return 0
        date.fromisoformat(args.since)
        thread = identifier(args.thread_id or os.environ.get('CODEX_THREAD_ID')) if args.spec or args.thread_id else None
        if (args.spec or args.thread_id) and not thread:
            raise ValueError('thread_identity_required')
        home = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
        result = report(REPO, home, args.since, thread, args.spec)
        if args.write:
            key = hashlib.sha256((str(args.spec or 'baseline') + ':' + str(thread or 'all')).encode()).hexdigest()[:24]
            write_json(REPO / '.local/factory-usage/reports' / (key + '.json'), result)
        if args.quiet:
            print(json.dumps({k: result[k] for k in ('usage_available', 'request_count', 'attribution',
                                                    'unlinked_subagent_sessions_in_window')}))
        else:
            print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, TypeError):
        if args.command != 'notify':
            print(json.dumps({'error': 'factory_usage_unavailable'}), file=sys.stderr)
            return 1
        return 0  # Observations never block the user's delivery or expose payloads.


if __name__ == '__main__':
    raise SystemExit(main())
