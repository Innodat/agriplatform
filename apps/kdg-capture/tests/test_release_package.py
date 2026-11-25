"""KDG release packaging custody checks using only isolated synthetic files."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

OWNER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWNER / 'deployment'))


@pytest.mark.parametrize('occupied', ['empty', 'populated', 'symlink'])
def test_occupied_output_is_preserved(tmp_path, occupied):
    from package_runtime import package

    output = tmp_path / 'occupied'
    if occupied == 'symlink':
        output.symlink_to(tmp_path / 'absent')
    else:
        output.mkdir()
        if occupied == 'populated':
            (output / 'retained').write_text('previous artifact')
    with pytest.raises(ValueError, match='^kdg_package_output_exists$'):
        package(OWNER, tmp_path / 'python', tmp_path / 'uv', tmp_path / 'cache', output)
    if occupied == 'symlink':
        assert output.readlink() == tmp_path / 'absent'
    elif occupied == 'empty':
        assert not list(output.iterdir())
    else:
        assert {path.name for path in output.iterdir()} == {'retained'}
        assert (output / 'retained').read_text() == 'previous artifact'


def test_packager_help_in_isolated_python():
    result = subprocess.run(
        [sys.executable, '-I', '-B', OWNER / 'deployment/package_runtime.py', '--help'],
        capture_output=True, text=True, timeout=5,
    )
    assert result.returncode == 0
    assert '--output' in result.stdout


def test_failed_publication_releases_reserved_output(tmp_path, monkeypatch):
    from package_runtime import publish_context

    context = tmp_path / 'work/context'
    context.mkdir(parents=True)
    output = tmp_path / 'output'

    def fail_rename(self, target):
        raise OSError('test rename failure')

    monkeypatch.setattr(Path, 'rename', fail_rename)
    with pytest.raises(OSError, match='test rename failure'):
        publish_context(context, output)
    assert context.is_dir() and not output.exists()


def test_published_context_survives_empty_work_directory_cleanup_failure(tmp_path, monkeypatch):
    from package_runtime import publish_context

    context = tmp_path / 'work/context'
    context.mkdir(parents=True)
    (context / 'artifact').write_text('verified bundle')
    output = tmp_path / 'output'
    original_rmdir = Path.rmdir

    def fail_work_cleanup(self):
        if self == context.parent:
            raise OSError('test cleanup failure')
        original_rmdir(self)

    monkeypatch.setattr(Path, 'rmdir', fail_work_cleanup)
    publish_context(context, output)
    assert (output / 'artifact').read_text() == 'verified bundle'
    assert context.parent.is_dir() and not list(context.parent.iterdir())


@pytest.fixture
def carrier(tmp_path):
    from verify_runtime import INPUTS, SOURCES, inventory, source_digests

    context = tmp_path / 'context'
    binding = context / 'binding'
    for name in INPUTS:
        path = binding / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((OWNER / name).read_bytes())
    bundle = context / 'runtime-bundle'
    for name in SOURCES:
        path = bundle / 'owner-code' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((binding / name).read_bytes())
    executable = bundle / 'python/bin/python3.15'
    executable.parent.mkdir(parents=True)
    executable.write_text('fake interpreter for inventory testing')
    executable.chmod(0o755)
    stdlib = bundle / 'python/lib/python3.15/encodings/__init__.py'
    stdlib.parent.mkdir(parents=True)
    stdlib.touch()

    from verify_runtime import locked_distributions
    for name, version in locked_distributions(binding).items():
        dist_info = bundle / 'site-packages' / f'{name.replace("-", "_")}-{version}.dist-info'
        dist_info.mkdir(parents=True)
        (dist_info / 'METADATA').write_text(f'Name: {name}\nVersion: {version}\n')

    def bind():
        (bundle / 'provenance.json').write_text(json.dumps({
            'schema_version': 1, 'python_version': '3.15.0', 'uv_version': '0.13.1',
            'inputs': source_digests(binding), 'files': inventory(bundle),
        }))

    bind()
    return context, bundle, bind


def test_exact_source_and_dependency_inventory(carrier):
    from verify_runtime import SOURCES, verify_context

    context, bundle, _ = carrier
    verify_context(OWNER, context)
    assert {path.relative_to(bundle / 'owner-code').as_posix()
            for path in (bundle / 'owner-code').rglob('*.py')} == set(SOURCES)


@pytest.mark.parametrize('tampering', ['bytes', 'mode', 'lock', 'extra-context', 'extra-binding', 'manifest-link'])
def test_refuses_changed_artifact(carrier, tampering):
    from verify_runtime import verify_context

    context, bundle, _ = carrier
    path = bundle / 'owner-code/api/release_entry.py'
    if tampering == 'bytes':
        path.write_text('replaced')
    elif tampering == 'mode':
        path.chmod(0o600)
    elif tampering == 'lock':
        (context / 'binding/api/uv.lock').write_text('replaced')
    elif tampering == 'extra-context':
        (context / 'unexpected').touch()
    elif tampering == 'extra-binding':
        (context / 'binding/provenance.json').touch()
    elif tampering == 'manifest-link':
        manifest = bundle / 'provenance.json'
        manifest.unlink()
        manifest.symlink_to(path)
    with pytest.raises(ValueError):
        verify_context(OWNER, context)


@pytest.mark.parametrize('tampering', ['omitted', 'extra-source', 'developer-dependency', 'dependency-version'])
def test_refuses_wrong_inventory_even_with_rewritten_manifest(carrier, tampering):
    from verify_runtime import verify_context

    context, bundle, bind = carrier
    if tampering == 'omitted':
        (bundle / 'owner-code/api/release_entry.py').unlink()
    elif tampering == 'extra-source':
        (bundle / 'owner-code/api/unmounted.py').touch()
    elif tampering == 'developer-dependency':
        distribution = bundle / 'site-packages/pytest-9.1.1.dist-info'
        distribution.mkdir()
        (distribution / 'METADATA').write_text('Name: pytest\nVersion: 9.1.1\n')
    elif tampering == 'dependency-version':
        metadata = next((bundle / 'site-packages').glob('fastapi-*.dist-info/METADATA'))
        metadata.write_text('Name: fastapi\nVersion: 0.0.0\n')
    bind()
    with pytest.raises(ValueError):
        verify_context(OWNER, context)


def test_refuses_changed_owner_bytes_even_with_rewritten_manifest(carrier):
    from verify_runtime import verify_context

    context, bundle, bind = carrier
    (bundle / 'owner-code/api/release_entry.py').write_text('replaced')
    bind()
    with pytest.raises(ValueError, match='^kdg_bundle_owner_source_mismatch$'):
        verify_context(OWNER, context)


@pytest.mark.parametrize(('path', 'mode'), [
    ('owner-code/api', 0o700),
    ('python/lib/python3.15/encodings/__init__.py', 0o600),
])
def test_refuses_private_runtime_modes_even_with_rewritten_manifest(carrier, path, mode):
    from verify_runtime import verify_context

    context, bundle, bind = carrier
    (bundle / path).chmod(mode)
    bind()
    with pytest.raises(ValueError, match='^kdg_bundle_mode_invalid$'):
        verify_context(OWNER, context)


@pytest.mark.parametrize('target', [
    'python3.15', 'missing', '../../../binding/api/uv.lock',
    '../../../runtime-bundle/python/bin/python3.15', '/dev/null',
])
def test_only_relative_links_within_the_same_runtime_tree_are_allowed(carrier, target):
    from verify_runtime import inventory

    _, bundle, _ = carrier
    link = bundle / 'python/bin/python'
    link.symlink_to(target)
    if target == 'python3.15':
        assert inventory(bundle)['python/bin/python']['link'] == target
    else:
        with pytest.raises(ValueError, match='^kdg_bundle_link_invalid$'):
            inventory(bundle)
