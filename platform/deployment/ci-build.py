"""Build silo images or load an exact hosted runtime artifact for CI verification."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess

from release import HOSTED_RETAINING, ROOT, load_registry, load_manifests
from tls.renew import unique_json_object


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sha', required=True)
    parser.add_argument('--repository', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--artifact', type=Path)
    parser.add_argument('--profile', default=os.environ.get('RELEASE_PROFILE', 'default'))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--push', action='store_true')
    mode.add_argument('--reuse', action='store_true')
    args = parser.parse_args()
    if (not re.fullmatch('[0-9a-f]{40}', args.sha)
            or not re.fullmatch('[a-z0-9-]+/[a-z0-9_.-]+', args.repository)):
        raise SystemExit('Invalid immutable build identity')

    if args.reuse != (args.artifact is not None):
        raise SystemExit('Exact runtime artifact path is required for reuse')
    registry = load_registry(profile=args.profile)
    manifests = load_manifests(profile=args.profile)
    prefix = f'ghcr.io/{args.repository}'
    if args.reuse:
        if args.profile != HOSTED_RETAINING:
            raise SystemExit('Exact runtime artifact reuse requires the hosted retaining profile')
        try:
            artifact = args.artifact
            if (artifact.is_symlink() or set(artifact.iterdir()) != {artifact / 'images.json'}
                    or (artifact / 'images.json').is_symlink() or not (artifact / 'images.json').is_file()):
                raise ValueError
            with (artifact / 'images.json').open('rb') as stream:
                raw = stream.read(8193)
            if len(raw) > 8192:
                raise ValueError
            doc = json.loads(raw, object_pairs_hook=unique_json_object)
            images = doc['images']
            if (set(doc) != {'sha', 'images'} or doc['sha'] != args.sha
                    or set(images) != {manifest['id'] for manifest in manifests}
                    or not all(re.fullmatch(re.escape(f'{prefix}/{name}@sha256:') + '[0-9a-f]{64}', image)
                               for name, image in images.items())):
                raise ValueError
        except (OSError, ValueError, TypeError, KeyError):
            raise SystemExit('Invalid exact hosted runtime artifact') from None
        for image in images.values():
            subprocess.run(['docker', 'pull', image], check=True)
        args.output.write_text(json.dumps(doc, indent=2) + '\n')
        return

    try:
        python, uv, cache = (os.environ[name] for name in ('RUNTIME_PYTHON', 'RUNTIME_UV', 'RUNTIME_CACHE'))
    except KeyError:
        raise SystemExit('runtime_bundle_preparation_required') from None
    subprocess.run([python, '-I', '-B', str(ROOT / 'platform/deployment/prepare-runtime-bundles.py'),
                    '--python', python, '--uv', uv, '--cache', cache, '--profile', args.profile, '--verify'],
                   cwd=ROOT, check=True)
    images = {}
    for entry in [*manifests, *registry.get('migration_groups', [])]:
        repository = f"{prefix}/{entry['id']}"
        tag = f'{repository}:{args.sha}'
        subprocess.run(['docker', 'build', '--pull', '-f', entry['dockerfile'], '-t', tag, '.'], cwd=ROOT, check=True)
        if args.push:
            subprocess.run(['docker', 'push', tag], check=True)
            digests = json.loads(subprocess.check_output(
                ['docker', 'image', 'inspect', tag, '--format', '{{json .RepoDigests}}'], text=True))
            images[entry['id']] = next(d for d in digests if d.startswith(repository + '@sha256:'))
        else:
            images[entry['id']] = tag
    args.output.write_text(json.dumps({'sha': args.sha, 'images': images}, indent=2) + '\n')


if __name__ == '__main__':
    main()
