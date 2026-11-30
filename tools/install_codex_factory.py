#!/usr/bin/env python3
"""Review/install supported local Codex controls; never edits auth or runs a model."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import tomllib

REPO = Path(__file__).resolve().parents[1]
PROJECT_CONFIG = '''# Supported project defaults; BMAD selects bounded Terra tasks explicitly.
model = "gpt-6.2-sol"
model_reasoning_effort = "high"
model_verbosity = "low"

[agents]
default_subagent_model = "gpt-6.2-sol"
default_subagent_reasoning_effort = "high"
max_concurrent_threads_per_session = 5
'''
# Recognize exact installer-owned revisions, never arbitrary owner edits.
PREVIOUS_PROJECT_CONFIG = PROJECT_CONFIG.replace('gpt-6.2-sol', 'gpt-6.1-sol')
FIRST_PROJECT_CONFIG = PREVIOUS_PROJECT_CONFIG.replace('max_concurrent_threads_per_session = 5',
                                                'max_concurrent_threads_per_session = 3')


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def updated_user_config(text, repo):
    before = tomllib.loads(text)
    command = ['python3', str(repo / 'tools/codex_usage.py'), 'notify']
    if 'notify' in before and before['notify'] != command:
        raise ValueError('existing_notify')
    lines, drop = [], False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith('['):
            section = re.match(r'\s*\[([^]]+)\]', line)
            name = section.group(1).strip() if section else ''
            drop = name.split('.')[0] in {'workers', 'factory_controls'}
        if not drop:
            lines.append(line)
    result = ''.join(lines)
    if 'notify' not in before:
        result = 'notify = ' + json.dumps(command) + '\n' + result
    after = tomllib.loads(result)
    retained = {k: v for k, v in before.items() if k not in {'workers', 'factory_controls', 'notify'}}
    if {k: v for k, v in after.items() if k != 'notify'} != retained:
        raise ValueError('config_preservation_failed')
    return result


def atomic_text(path, text):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.factory-config-')
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def install(home, repo, expected):
    config, project = home / 'config.toml', repo / '.codex/config.toml'
    if config.is_symlink() or project.is_symlink() or project.parent.is_symlink():
        raise ValueError('config_symlink')
    original = config.read_text()
    if digest(original) != expected:
        raise ValueError('config_changed')
    updated = updated_user_config(original, repo)
    if project.exists() and project.read_text() not in {PROJECT_CONFIG, PREVIOUS_PROJECT_CONFIG, FIRST_PROJECT_CONFIG}:
        raise ValueError('project_config_conflict')
    backup = home / ('config.toml.factory-' + expected[:16] + '.bak')
    if backup.exists():
        if backup.read_text() != original:
            raise ValueError('backup_conflict')
    else:
        fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as stream:
            stream.write(original)
    project.parent.mkdir(exist_ok=True)
    atomic_text(project, PROJECT_CONFIG)
    # Recheck after preparing the other file; do not overwrite concurrent client edits.
    if config.read_text() != original:
        raise ValueError('config_changed')
    atomic_text(config, updated)
    return {'installed': True, 'backup': str(backup), 'project': str(project),
            'global_config_sha256': digest(updated)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--expected-sha256')
    args = parser.parse_args()
    home = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
    try:
        original = (home / 'config.toml').read_text()
        updated_user_config(original, REPO)
        if args.apply:
            if not args.expected_sha256:
                raise ValueError('expected_preimage_required')
            result = install(home, REPO, args.expected_sha256)
        else:
            result = {'mode': 'read-only-plan', 'expected_sha256': digest(original),
                      'remove_only': ['workers', 'factory_controls'],
                      'preserve': 'all other global settings, providers, authentication, permissions and trust',
                      'notify': ['python3', str(REPO / 'tools/codex_usage.py'), 'notify'],
                      'project_config': PROJECT_CONFIG}
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError) as error:
        # Config parse errors and paths can contain private values; expose only fixed identifiers.
        safe = str(error) if isinstance(error, ValueError) and re.fullmatch('[a-z_]+', str(error)) else 'config_install_unavailable'
        print(json.dumps({'error': safe}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
