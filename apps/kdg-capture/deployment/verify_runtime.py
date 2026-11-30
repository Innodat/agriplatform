"""Verify the frozen KDG release carrier against an explicit owner source binding."""
import argparse
from email.parser import BytesHeaderParser
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import stat
import tomllib

PYTHON_VERSION = '3.15.0'
UV_VERSION = '0.13.1'
SOURCES = (
    'api/admin_runtime.py',
    'api/capture_commands.py',
    'api/context.py',
    'api/main.py',
    'api/own_runtime.py',
    'api/questionnaire.py',
    'api/questionnaire_version.py',
    'api/release_entry.py',
    'api/release_transport.py',
    'api/runtime.py',
    'api/runtime_database.py',
    'api/safe_errors.py',
    'write-tools/transaction_context.py',
    'write-candidate/admin_http.py',
    'write-candidate/admin_openapi.py',
    'write-candidate/admin_read.py',
    'write-candidate/audit_display.py',
    'write-candidate/audit_display_http.py',
    'write-candidate/audit_display_openapi.py',
    'write-candidate/audit_http.py',
    'write-candidate/audit_openapi.py',
    'write-candidate/audit_read.py',
    'write-candidate/capture_create.py',
    'write-candidate/capture_create_handler.py',
    'write-candidate/capture_edit.py',
    'write-candidate/capture_edit_handler.py',
    'write-candidate/capture_history.py',
    'write-candidate/capture_read.py',
    'write-candidate/create_http.py',
    'write-candidate/create_openapi.py',
    'write-candidate/edit_context.py',
    'write-candidate/edit_context_http.py',
    'write-candidate/edit_context_openapi.py',
    'write-candidate/edit_http.py',
    'write-candidate/edit_openapi.py',
    'write-candidate/history_http.py',
    'write-candidate/history_openapi.py',
    'write-candidate/identity_actor_display.py',
    'write-candidate/operation_outcomes.py',
    'write-candidate/operation_recovery.py',
    'write-candidate/own_observation_openapi.py',
    'write-candidate/provision.py',
    'write-candidate/provision_http.py',
    'write-candidate/provision_openapi.py',
    'write-candidate/read_http.py',
    'write-candidate/read_openapi.py',
    'write-candidate/recovery_http.py',
    'write-candidate/recovery_openapi.py',
)
INPUTS = (
    *SOURCES, 'api/pyproject.toml', 'api/uv.lock',
    'deployment/Dockerfile', 'deployment/package_runtime.py', 'deployment/verify_runtime.py',
)
RUNTIME_TREES = {'python', 'site-packages'}
# These are the only conditional runtime edges in the locked Linux CPython graph.
LOCK_MARKERS = {None: True, "sys_platform == 'win32'": False, "implementation_name != 'pypy'": True}


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def source_digests(root):
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError('kdg_package_source_invalid')
    values = {}
    for name in INPUTS:
        relative = Path(name)
        if (not all(stat.S_ISDIR((root / parent).lstat().st_mode) for parent in relative.parents)
                or not stat.S_ISREG((root / relative).lstat().st_mode)):
            raise ValueError('kdg_package_source_invalid')
        values[name] = digest(root / relative)
    return values


def inventory(root, *, expected=None, omit_provenance=True):
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError('kdg_bundle_layout_invalid')
    root = root.resolve()

    def walk_error(error):
        raise error

    result = {}
    for folder, directories, files in os.walk(root, followlinks=False, onerror=walk_error):
        for name in sorted(directories + files):
            path = Path(folder) / name
            relative = path.relative_to(root)
            if omit_provenance and relative == Path('provenance.json'):
                continue
            if expected is not None and relative.as_posix() not in expected:
                raise ValueError('kdg_bundle_input_mismatch')
            mode = path.lstat().st_mode
            entry = {'mode': stat.S_IMODE(mode)}
            if stat.S_ISLNK(mode):
                target = Path(os.readlink(path))
                lane = relative.parts[0]
                if target.is_absolute() or lane not in RUNTIME_TREES or len(relative.parts) < 2:
                    raise ValueError('kdg_bundle_link_invalid')
                boundary = root / lane
                resolved = path.parent
                try:
                    for part in target.parts:
                        if part == '..' and resolved == boundary:
                            raise ValueError('kdg_bundle_link_invalid')
                        resolved = (resolved / part).resolve(strict=True)
                        if not resolved.is_relative_to(boundary):
                            raise ValueError('kdg_bundle_link_invalid')
                except (OSError, RuntimeError):
                    raise ValueError('kdg_bundle_link_invalid') from None
                entry['link'] = os.readlink(path)
            elif stat.S_ISREG(mode):
                entry['sha256'] = digest(path)
            elif not stat.S_ISDIR(mode):
                raise ValueError('kdg_bundle_file_invalid')
            result[relative.as_posix()] = entry
    return result


def locked_distributions(root):
    with (root / 'api/uv.lock').open('rb') as stream:
        lock = tomllib.load(stream)
    packages = {item['name']: item for item in lock['package']}
    if len(packages) != len(lock['package']):
        raise ValueError('kdg_bundle_lock_invalid')
    pending = list(packages['agriplatform-kdg-capture-api']['dependencies'])
    selected = {}
    seen = set()
    while pending:
        dependency = pending.pop()
        if not LOCK_MARKERS[dependency.get('marker')]:
            continue
        name = dependency['name']
        extras = tuple(dependency.get('extra', ()))
        if (name, extras) in seen:
            continue
        seen.add((name, extras))
        pinned = packages[name]
        selected[name] = pinned['version']
        pending.extend(pinned.get('dependencies', ()))
        for extra in extras:
            pending.extend(pinned['optional-dependencies'][extra])
    return selected


def verify_distributions(root, site):
    installed = {}
    for folder in sorted(site.glob('*.dist-info')):
        metadata = folder / 'METADATA'
        if not folder.is_dir() or folder.is_symlink() or not stat.S_ISREG(metadata.lstat().st_mode):
            raise ValueError('kdg_bundle_dependency_invalid')
        with metadata.open('rb') as stream:
            headers = BytesHeaderParser().parse(stream)
        name = re.sub(r'[-_.]+', '-', headers['Name']).lower()
        if name in installed:
            raise ValueError('kdg_bundle_dependency_invalid')
        installed[name] = headers['Version']
    if installed != locked_distributions(root):
        raise ValueError('kdg_bundle_dependency_invalid')


def exact_paths(files):
    return set(files) | {parent.as_posix() for name in files for parent in Path(name).parents
                         if parent != Path('.')}


def verify_context(root, context):
    if (not stat.S_ISDIR(context.lstat().st_mode)
            or {path.name for path in context.iterdir()} != {'binding', 'runtime-bundle'}):
        raise ValueError('kdg_bundle_layout_invalid')
    binding = context / 'binding'
    input_paths = exact_paths(INPUTS)
    bound = inventory(binding, expected=input_paths, omit_provenance=False)
    inputs = source_digests(root)
    if (set(bound) != input_paths
            or any(bound[name].get('sha256') != value for name, value in inputs.items())):
        raise ValueError('kdg_bundle_input_mismatch')

    bundle = context / 'runtime-bundle'
    if (not stat.S_ISDIR(bundle.lstat().st_mode)
            or {path.name for path in bundle.iterdir()} != {'provenance.json', 'owner-code', *RUNTIME_TREES}
            or (bundle / 'provenance.json').lstat().st_mode != (stat.S_IFREG | 0o644)):
        raise ValueError('kdg_bundle_layout_invalid')
    inventory_files = inventory(bundle)
    for entry in inventory_files.values():
        if 'link' in entry:
            continue
        allowed_modes = (0o644, 0o755) if 'sha256' in entry else (0o755,)
        if entry['mode'] not in allowed_modes:
            raise ValueError('kdg_bundle_mode_invalid')
    manifest = json.loads((bundle / 'provenance.json').read_text())
    if manifest != {
        'schema_version': 1, 'python_version': PYTHON_VERSION, 'uv_version': UV_VERSION,
        'inputs': inputs, 'files': inventory_files,
    }:
        raise ValueError('kdg_bundle_provenance_mismatch')

    code = {name.removeprefix('owner-code/'): entry for name, entry in inventory_files.items()
            if name.startswith('owner-code/')}
    if (set(code) != exact_paths(SOURCES)
            or any(code[name] != {'sha256': inputs[name], 'mode': 0o644} for name in SOURCES)):
        raise ValueError('kdg_bundle_owner_source_mismatch')
    executable = inventory_files.get('python/bin/python3.15', {})
    encodings = inventory_files.get('python/lib/python3.15/encodings/__init__.py', {})
    if executable.get('mode') != 0o755 or 'sha256' not in executable or 'sha256' not in encodings:
        raise ValueError('kdg_bundle_layout_invalid')
    verify_distributions(binding, bundle / 'site-packages')
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--context', type=Path, required=True)
    args = parser.parse_args()
    try:
        verify_context(args.root, args.context)
    except Exception:
        raise SystemExit('kdg_runtime_verification_failed') from None
    print('kdg_runtime_verified')


if __name__ == '__main__':
    main()
