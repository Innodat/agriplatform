"""Package an isolated, source-bound copy of the maintained Reference owner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'apps/reference'
BASE = ROOT / 'platform/deployment/.local/e1-ref-packaging'


def source_files():
    files = {}
    for directory in ('api', 'deployment'):
        for path in sorted((SOURCE / directory).rglob('*')):
            parts = path.relative_to(SOURCE).parts
            if any(part in {'.venv', '__pycache__', '.pytest_cache', 'runtime-bundle'}
                   or part.startswith('.production-') for part in parts):
                continue
            if path.name.startswith('.env') and not path.name.endswith('.example'):
                continue
            if path.is_symlink():
                raise ValueError('reference_packaging_source_symlink')
            if path.is_file():
                files[path.relative_to(SOURCE).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not {'api/main.py', 'api/reference_entry.py', 'api/uv.lock', 'deployment/Dockerfile',
            'deployment/Migrations.Dockerfile'}.issubset(files):
        raise ValueError('reference_packaging_source_invalid')
    return files


def prove(args):
    output = args.output.resolve()
    if not output.is_relative_to(BASE) or output == BASE or output.exists():
        raise ValueError('reference_packaging_output_invalid')
    for tool in (args.python, args.uv, args.cache):
        if not tool.is_absolute() or not tool.exists():
            raise ValueError('reference_packaging_tools_invalid')
    before = source_files()
    output.mkdir(parents=True, mode=0o700)
    target = output / 'root/apps/reference'
    for relative in before:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / relative, destination)
    api = target / 'api'
    record = {'status': 'incomplete', 'source': 'apps/reference', 'sources': before,
              'checks': [], 'container': None, 'shutdown': None}
    def save():
        (output / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    clean = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'PYTHONDONTWRITEBYTECODE': '1'}
    def run(label, command, expected=0, cwd=api, extra=None):
        started = time.monotonic()
        try:
            result = subprocess.run(list(map(str, command)), cwd=cwd,
                                    env={**clean, **(extra or {})}, capture_output=True,
                                    text=True, timeout=240)
        except subprocess.TimeoutExpired:
            record['checks'].append({'label': label, 'status': 'timeout'})
            save()
            raise ValueError('reference_packaging_step_timeout') from None
        (output / (label + '.log')).write_text(result.stdout + result.stderr)
        record['checks'].append({'label': label, 'command': list(map(str, command)),
                                 'status': result.returncode, 'duration_s': time.monotonic() - started})
        save()
        if result.returncode != expected:
            raise ValueError('reference_packaging_step_failed:' + label)
        return result
    package = [args.python, api / 'package_production.py', '--python', args.python,
               '--uv', args.uv, '--cache', args.cache]
    for owner in args.owner_import:
        package += ['--owner-import', owner]
    container = None
    try:
        run('package', package)
        bundle = api / 'runtime-bundle'
        production = bundle / 'python/bin/python3.15'
        run('verify', [production, api / 'verify_bundle.py', '--root', api, '--bundle', bundle])
        run('imports', [production, '-c', "import importlib.util; assert importlib.util.find_spec('pytest') is None; import main,reference_entry,repository,contracts,access_client; assert '/v1/me/organizations' in main.app.openapi()['paths']; print('reference_entry_production_import_verified')"],
            extra={'PYTHONPATH': str(bundle / 'site-packages')})
        run('existing-bundle-refused', package, 1)
        original = (api / 'main.py').read_bytes()
        try:
            (api / 'main.py').write_bytes(original + b'\n# isolated source mismatch\n')
            run('changed-source-refused', [production, api / 'verify_bundle.py', '--root', api, '--bundle', bundle], 1)
        finally:
            (api / 'main.py').write_bytes(original)
        run('restored-source-verifies', [production, api / 'verify_bundle.py', '--root', api, '--bundle', bundle])
        suffix = str(time.time_ns())
        runtime, migration = 'e1-ref-runtime:' + suffix, 'e1-ref-migrations:' + suffix
        for filename, tag in [('Dockerfile', runtime), ('Migrations.Dockerfile', migration)]:
            run('build-' + filename, ['docker', 'build', '--progress', 'plain', '-f',
                                     'apps/reference/deployment/' + filename, '-t', tag, '.'],
                cwd=output / 'root')
        result = run('runtime-start', ['docker', 'run', '-d', '--network', 'none', '--read-only',
                                      '--tmpfs', '/tmp:rw,noexec,nosuid,size=16m', '--cap-drop', 'ALL',
                                      '--security-opt', 'no-new-privileges', runtime], cwd=ROOT)
        container = result.stdout.strip()
        record['container'] = container
        for _ in range(40):
            health = subprocess.run(['docker', 'exec', container, '/opt/python/bin/python3.15', '-c',
                                     "import urllib.request; assert urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=1).read()==b'{\"status\":\"ok\"}'"],
                                    capture_output=True, timeout=5)
            if health.returncode == 0:
                break
            time.sleep(.1)
        else:
            raise ValueError('reference_packaging_container_health_failed')
        run('runtime-authority', ['docker', 'exec', container, '/opt/python/bin/python3.15', '-c',
                                 "import os,importlib.util,reference_entry; assert os.getuid()==65532; assert importlib.util.find_spec('pytest') is None; print('nonroot_reference_verified')"], cwd=ROOT)
        run('migration-credential-refusal', ['docker', 'run', '--rm', '--network', 'none', '--read-only',
                                           '--tmpfs', '/tmp:rw,noexec,nosuid,size=16m', '--cap-drop', 'ALL',
                                           '--security-opt', 'no-new-privileges', migration], 1, cwd=ROOT)
        if source_files() != before:
            raise ValueError('reference_packaging_source_changed')
        record['bundle_provenance_sha256'] = hashlib.sha256((bundle / 'provenance.json').read_bytes()).hexdigest()
    except Exception:
        record['status'] = 'failed'
        save()
        raise
    finally:
        if container:
            run('runtime-stop', ['docker', 'stop', '--time', '3', container], cwd=ROOT)
            inspected = run('runtime-stopped-state', ['docker', 'inspect', '--format', '{{json .State}}', container], cwd=ROOT)
            state = json.loads(inspected.stdout)
            record['shutdown'] = {'running': state['Running'], 'exit_code': state['ExitCode'],
                                  'oom_killed': state['OOMKilled'], 'forced': state['ExitCode'] == 137}
            save()
        save()
    if record['shutdown']['running'] or record['shutdown']['forced'] or record['shutdown']['oom_killed']:
        record['status'] = 'failed'
        save()
        raise ValueError('reference_packaging_shutdown_unverified')
    record['status'] = 'passed'
    save()
    print(json.dumps({'status': record['status'], 'checks': len(record['checks']),
                      'evidence': str((output / 'result.json').relative_to(ROOT))}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--python', type=Path, required=True)
    parser.add_argument('--uv', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--owner-import', action='append', default=[])
    try:
        prove(parser.parse_args())
    except Exception as error:
        raise SystemExit(str(error) if type(error) is ValueError else 'reference_packaging_failed') from None
