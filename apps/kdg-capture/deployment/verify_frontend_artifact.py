"""Verify the exact production frontend package before copying it into the web image."""
import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
from uuid import UUID


ORIGIN = 'https://kdg.machon.io'
AUTH = 'https://gjbsnxmbhxsvcblzgfts.supabase.co'
SHELL_FILES = {'index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg'}
ASSET_NAME = re.compile(r'[A-Za-z0-9_-]+\.(?:js|css)')
SHA256 = re.compile('[a-f0-9]{64}')
MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
INVALID = 'kdg_web_artifact_invalid'
SECRET_MARKER = re.compile(rb'sb_secret_[A-Za-z0-9_-]+')


def require(condition):
    if not condition:
        raise ValueError(INVALID)


def unique_object(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs))
    return value


def read_file(path, maximum):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
        info = os.fstat(source.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_size <= maximum)
        data = source.read(maximum + 1)
    require(len(data) == info.st_size)
    return data


def public_key(value):
    if SECRET_MARKER.search(value.encode()):
        return False
    if re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]{10,}', value):
        return True
    parts = value.split('.')
    if len(parts) != 3 or any(not re.fullmatch('[A-Za-z0-9_-]+', part) for part in parts):
        return False
    decoded = [base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)) for part in parts]
    if len(decoded[2]) != 32 or any(
        SECRET_MARKER.search(raw) or base64.urlsafe_b64encode(raw).decode().rstrip('=') != part
        for part, raw in zip(parts, decoded)
    ):
        return False
    header, payload = [json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object)
                       for raw in decoded[:2]]
    return (header['alg'] == 'HS256' and header.get('typ', 'JWT') == 'JWT' and payload['role'] == 'anon'
            and not SECRET_MARKER.search(json.dumps([header, payload], ensure_ascii=False).encode()))


def verify_public_config(index, receipt):
    fields = {'app_origin', 'auth_url', 'org_id'}
    require(set(receipt) == fields | {'sha256'})
    scripts = re.findall(rb'<script id="kdg-local-config" type="application/json">(.*?)</script>', index, re.S)
    require(len(scripts) == 1 and sha256(scripts[0]).hexdigest() == receipt['sha256'])
    public = json.loads(scripts[0], object_pairs_hook=unique_object)
    require(set(public) == fields | {'schema_version', 'environment_kind', 'auth_public_key'})
    require(type(public['schema_version']) is int and public['schema_version'] == 1
            and public['environment_kind'] == 'production' and public['app_origin'] == ORIGIN
            and public['auth_url'] == AUTH and all(public[field] == receipt[field] for field in fields))
    org = UUID(public['org_id'])
    require(org.int != 0 and str(org) == public['org_id'] and public_key(public['auth_public_key']))


def verify(package, manifest_sha256):
    require(SHA256.fullmatch(manifest_sha256) and stat.S_ISDIR(package.lstat().st_mode))
    data = read_file(package / 'artifact.json', 128 * 1024)
    require(sha256(data).hexdigest() == manifest_sha256)
    receipt = json.loads(data, object_pairs_hook=unique_object)
    require(set(receipt) == {'schema_version', 'environment_kind', 'public_config', 'artifacts'}
            and type(receipt['schema_version']) is int and receipt['schema_version'] == 1
            and receipt['environment_kind'] == 'production')

    dist = package / 'dist'
    assets = dist / 'assets'
    require(stat.S_ISDIR(dist.lstat().st_mode) and stat.S_ISDIR(assets.lstat().st_mode))
    require({path.name for path in dist.iterdir()} == SHELL_FILES | {'assets'})
    names = {'assets/' + path.name for path in assets.iterdir()}
    require(names and all(ASSET_NAME.fullmatch(name.removeprefix('assets/')) for name in names)
            and any(name.endswith('.js') for name in names))
    expected = SHELL_FILES | names
    artifacts = receipt['artifacts']
    require(isinstance(artifacts, list) and len(artifacts) == len(expected) <= 256)

    total = 0
    for artifact in artifacts:
        require(set(artifact) == {'path', 'bytes', 'sha256'})
        name, size, digest = (artifact[field] for field in ('path', 'bytes', 'sha256'))
        require(name in expected and type(size) is int and 0 <= size <= MAX_FILE_BYTES)
        expected.remove(name)
        total += size
        require(total <= MAX_TOTAL_BYTES)
        payload = read_file(dist / name, size)
        require(len(payload) == size and sha256(payload).hexdigest() == digest)
        if name == 'index.html':
            verify_public_config(payload, receipt['public_config'])
    require(not expected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('manifest_sha256')
    options = parser.parse_args()
    try:
        verify(options.package, options.manifest_sha256)
    except (AttributeError, KeyError, OSError, TypeError, ValueError):
        raise SystemExit(INVALID) from None
