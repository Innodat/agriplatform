"""Publish the assembled static artifact outside monorepo project discovery."""
import argparse
import importlib.util
import json
import re
import os
import signal
from pathlib import Path
import shutil
import subprocess
import tempfile


def run_publisher(command, work, output, timeout=600):
    process = subprocess.Popen(command, cwd=work, stdout=output, start_new_session=True)
    try:
        result = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        # npx starts children; end the entire publication group before cleanup.
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
        raise
    if result:
        raise subprocess.CalledProcessError(result, command)


def publication_artifact(root, environment):
    publication = environment.get('PUBLICATION', 'shared')
    if publication not in ('shared', 'leave'):
        raise ValueError('Invalid frontend publication')
    if publication == 'leave' and environment.get('RELEASE_PROFILE') != 'leave-pilot':
        raise ValueError('Leave publication requires its release profile')
    relative = Path('platform/deployment/public-release' + ('-leave' if publication == 'leave' else ''))
    artifact = root / relative
    if not (artifact / 'release-identity.json').is_file():
        raise ValueError('Missing verified frontend artifact')
    try:
        # Reuse the established identity/fingerprint contract before any publication.
        source = Path(__file__).with_name('record-production.py')
        spec = importlib.util.spec_from_file_location('publication_identity_contract', source)
        record = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(record)
        revision = environment['RELEASE_SHA']
        attempt = environment['GITHUB_RUN_ID'] + '-' + environment['GITHUB_RUN_ATTEMPT']
        if not re.fullmatch('[a-f0-9]{40}', revision) or not re.fullmatch('[0-9]+-[0-9]+', attempt):
            raise ValueError()
        expected = {**record.configuration(environment), 'sha': revision, 'release_attempt': attempt}
        if json.loads((artifact / 'release-identity.json').read_text()) != expected:
            raise ValueError()
    except Exception:
        raise ValueError('Frontend publication identity mismatch') from None
    return artifact, relative


def publish(root=Path.cwd(), output_name='netlify-deploy.json'):
    root = root.resolve()
    artifact, relative = publication_artifact(root, os.environ)
    # Preserve the original config and relative publish path, without workspace
    # manifests that make Netlify select one silo instead of the assembled site.
    with tempfile.TemporaryDirectory(prefix='boabab-publication-', dir='/tmp') as directory:
        work = Path(directory)
        shutil.copytree(artifact, work / relative)
        shutil.copyfile(root / 'netlify.toml', work / 'netlify.toml')
        with (root / output_name).open('xb') as output:
            run_publisher(
                ['npx', '--yes', 'netlify-cli@23.6.0', 'deploy',
                 '--dir=' + relative.as_posix(), '--prod', '--no-build', '--json'],
                work, output,
            )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='netlify-deploy.json')
    publish(output_name=parser.parse_args().output)
