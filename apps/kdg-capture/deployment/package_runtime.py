"""Create an isolated offline KDG build context using the selected frozen tools."""
import argparse
from contextlib import suppress
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_runtime import INPUTS, PYTHON_VERSION, SOURCES, UV_VERSION, inventory, source_digests, verify_context

STDLIB = Path('lib/python3.15')
PYTHON = Path('bin/python3.15')


def normalize_permissions(root):
    for path in root.rglob('*'):
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() or path.stat().st_mode & 0o111 else 0o644)


def publish_context(context, output):
    # Reserve the destination without replacing an existing empty directory.
    output.mkdir(mode=0o700)
    try:
        context.rename(output)
    except OSError:
        with suppress(OSError):
            output.rmdir()
        raise
    # The staging directory is empty after publication.
    with suppress(OSError):
        context.parent.rmdir()


def package(root, python, uv, cache, output):
    root = root.resolve()
    output = output.absolute()
    if output.exists() or output.is_symlink():
        raise ValueError('kdg_package_output_exists')
    if (not all(path.is_absolute() for path in (python, uv, cache))
            or not python.is_file() or not uv.is_file() or not cache.is_dir()
            or output.parent.resolve() != output.parent):
        raise ValueError('kdg_package_inputs_invalid')
    before = source_digests(root)
    clean = {
        'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'UV_CACHE_DIR': str(cache),
        'UV_PYTHON_DOWNLOADS': 'never', 'UV_OFFLINE': '1', 'PYTHONDONTWRITEBYTECODE': '1',
    }

    def run(args, *, environment=clean):
        result = subprocess.run(args, cwd=root, env=environment, capture_output=True, text=True, timeout=180)
        if result.returncode:
            raise ValueError('kdg_package_tool_failed')
        return result.stdout.strip()

    selected = json.loads(run([python, '-I', '-B', '-c',
        'import json,platform,sys; print(json.dumps([platform.python_version(), sys.platform,'
        ' platform.machine(), sys.implementation.name, sys.base_prefix]))']))
    version, platform, architecture, implementation, prefix = selected
    prefix = Path(prefix)
    if ((version, platform, architecture, implementation) != (PYTHON_VERSION, 'linux', 'x86_64', 'cpython')
            or python.resolve() != (prefix / PYTHON).resolve()
            or run([uv, '--version']).split()[:2] != ['uv', UV_VERSION]):
        raise ValueError('kdg_package_tool_version_invalid')

    output.parent.mkdir(parents=True, exist_ok=True)
    # Retain failed work for diagnosis. Only the verified context is published.
    work = Path(tempfile.mkdtemp(prefix='.kdg-package-', dir=output.parent))
    context = work / 'context'
    binding = context / 'binding'
    bundle = context / 'runtime-bundle'
    for name in INPUTS:
        path = binding / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, path)
    if source_digests(binding) != before:
        raise ValueError('kdg_package_source_changed')

    run([uv, '--no-config', 'lock', '--check', '--offline', '--python', python,
         '--project', binding / 'api'])
    environment = work / 'environment'
    run([uv, '--no-config', 'sync', '--frozen', '--no-dev', '--offline', '--no-build',
         '--no-install-project', '--link-mode', 'copy', '--python', python, '--project', binding / 'api'],
        environment={**clean, 'UV_PROJECT_ENVIRONMENT': str(environment)})

    executable = bundle / 'python' / PYTHON
    executable.parent.mkdir(parents=True)
    shutil.copy2(prefix / PYTHON, executable)
    shutil.copytree(prefix / STDLIB, bundle / 'python' / STDLIB, symlinks=True, ignore=shutil.ignore_patterns(
        'site-packages', 'dist-packages', '__pycache__', '*.pyc', 'ensurepip', 'venv',
        'config-*', 'idlelib', 'turtledemo', 'test', 'tests'))
    shutil.copytree(environment / STDLIB / 'site-packages', bundle / 'site-packages', symlinks=True,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for name in SOURCES:
        path = bundle / 'owner-code' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(binding / name, path)
    normalize_permissions(context)

    manifest = {
        'schema_version': 1, 'python_version': PYTHON_VERSION, 'uv_version': UV_VERSION,
        'inputs': before, 'files': inventory(bundle),
    }
    provenance = bundle / 'provenance.json'
    provenance.write_text(json.dumps(manifest, sort_keys=True, indent=2) + '\n')
    provenance.chmod(0o644)
    verify_context(root, context)
    shutil.rmtree(environment)
    publish_context(context, output)
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--python', type=Path, required=True)
    parser.add_argument('--uv', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        package(Path(__file__).resolve().parents[1], args.python, args.uv, args.cache, args.output)
    except Exception:
        raise SystemExit('kdg_runtime_packaging_failed') from None
    print('kdg_runtime_packaged')


if __name__ == '__main__':
    main()
