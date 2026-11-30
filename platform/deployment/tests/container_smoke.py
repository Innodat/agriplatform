"""Run selected prebuilt images without external networking or production activation."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
sys.path.insert(0, str(Path(__file__).parents[1]))
from release import ROOT, load_manifests


def selected_manifests(root, only):
    manifests = load_manifests(root)
    if only:
        if len(set(only)) != len(only) or not set(only) <= {item['id'] for item in manifests}:
            raise ValueError('manifest_selection_invalid')
        manifests = [item for item in manifests if item['id'] in only]
    return manifests


def retain_failure(root, name, container, stage):
    """Retain selected operational state, never env, logs, payloads or exception text."""
    record = {'manifest': name, 'container': container, 'stage': stage, 'state': None}
    try:
        template = '{"running":{{json .State.Running}},"exit_code":{{json .State.ExitCode}},"oom_killed":{{json .State.OOMKilled}},"health":{{if .State.Health}}{{json .State.Health.Status}}{{else}}null{{end}}}'
        result = subprocess.run(['docker', 'inspect', container, '--format', template],
                                capture_output=True, text=True, timeout=5)
        if result.returncode == 0 and len(result.stdout) <= 2048:
            state = json.loads(result.stdout)
            if (set(state) == {'running', 'exit_code', 'oom_killed', 'health'}
                    and type(state['running']) is bool and type(state['exit_code']) is int
                    and type(state['oom_killed']) is bool
                    and state['health'] in (None, 'starting', 'healthy', 'unhealthy')):
                record['state'] = state
    except Exception:
        pass
    directory = root / 'platform/deployment/.local/container-smoke'
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = directory / (container + '-' + stage + '.json')
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as stream:
        json.dump(record, stream, indent=2)
    print(json.dumps({'diagnostic': str(path.relative_to(root))}))


def smoke_manifest(manifest, images, root=ROOT):
    name = manifest['id']
    container = 'release-smoke-' + name + '-' + uuid.uuid4().hex[:8]
    args = ['docker', 'run', '-d', '--pull=never', '--name', container, '--network', 'none',
            '--read-only', '--tmpfs', '/tmp', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges:true']
    for key, value in manifest['smoke_env'].items():
        args += ['-e', key + '=' + value]
    args += [images.get(name, 'agriplatform-' + name + ':release-check')]
    started = False
    stage = 'run'
    try:
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        started = True
        stage = 'health'
        deadline = time.monotonic() + 45
        healthy = False
        while time.monotonic() < deadline:
            result = subprocess.run(['docker', 'exec', container, 'python', '-c',
                'import urllib.request; urllib.request.urlopen(' + repr('http://127.0.0.1:8000' + manifest['health_path']) + ',timeout=2)'],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            if result.returncode == 0:
                healthy = True
                break
            time.sleep(1)
        if not healthy:
            raise RuntimeError('container_health_failed')
        stage = 'identity'
        uid = subprocess.check_output(['docker', 'exec', container, 'id', '-u'], text=True, timeout=5).strip()
        if uid == '0':
            raise RuntimeError('container_root_user')
        stage = 'artifacts'
        subprocess.run(['docker', 'exec', container, 'python', '-c',
            "from pathlib import Path; assert not any(list(Path(root).rglob('.env*')) for root in ('/app','/srv')); assert not Path('/app/apps/pts/reference').exists()"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        for artifact in manifest.get('smoke_artifacts', []):
            subprocess.run(['docker', 'exec', container, 'python', '-c', 'from pathlib import Path; assert Path(' + repr(artifact) + ').exists()'],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        print(name + ': non-root healthy with no outbound network, required artifacts present, private env/archive absent')
    except BaseException:
        try:
            retain_failure(root, name, container, stage)
        except Exception:
            print(json.dumps({'diagnostic': 'unavailable'}))
        raise
    finally:
        cleanup = subprocess.run(['docker', 'rm', '-f', container], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        if started and cleanup.returncode:
            try:
                retain_failure(root, name, container, 'cleanup')
            except Exception:
                print(json.dumps({'diagnostic': 'unavailable'}))
            raise RuntimeError('container_cleanup_failed')


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--images', type=Path)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--only', action='append')
    inputs = parser.parse_args(argv)
    try:
        manifests = selected_manifests(inputs.root, inputs.only)
        images = json.loads(inputs.images.read_text())['images'] if inputs.images else {}
    except (ValueError, OSError, KeyError, TypeError):
        print(json.dumps({'error': 'manifest_selection_invalid'}))
        return 2
    try:
        for manifest in manifests:
            smoke_manifest(manifest, images, inputs.root)
    except Exception:
        print(json.dumps({'error': 'container_smoke_failed'}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
