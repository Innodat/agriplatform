"""Render the first restricted KDG upstream deployment without starting it."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_preflight import NETWORK as OWNERS, OWNER_CA, POSTGRES_CA, STAGE


INGRESS = 'kdg-production-ingress'
PROJECT = 'kdg-production'
INVALID = 'kdg_upstream_binding_invalid'
FIELDS = {'schema_version', 'api_image', 'web_image', 'owner_install', 'database_stage', 'questionnaire_id'}


def require(condition):
    if not condition:
        raise ValueError(INVALID)


def unique_object(pairs):
    document = dict(pairs)
    require(len(document) == len(pairs))
    return document


def ca_mount(source, destination):
    return {'type': 'bind', 'source': str(source), 'target': destination, 'read_only': True,
            'bind': {'create_host_path': False}}


def service(image, alias, memory, processes):
    return {
        'image': image, 'pull_policy': 'never', 'user': '65532:65532', 'init': True,
        'read_only': True, 'cap_drop': ['ALL'], 'security_opt': ['no-new-privileges:true'],
        'restart': 'unless-stopped', 'stop_grace_period': '30s',
        'mem_limit': memory, 'pids_limit': processes, 'cpus': 1.0,
        'logging': {'driver': 'json-file', 'options': {'max-size': '10m', 'max-file': '3'}},
        'networks': {'ingress': {'aliases': [alias]}},
    }


def compose_upstreams(binding, *, stage_root=STAGE):
    require(isinstance(binding, dict) and binding.keys() == FIELDS
            and type(binding['schema_version']) is int and binding['schema_version'] == 1)
    api_image, web_image = binding['api_image'], binding['web_image']
    require(api_image != web_image and all(isinstance(value, str) and re.fullmatch('sha256:[a-f0-9]{64}', value)
                                          for value in (api_image, web_image)))
    for field in ('owner_install', 'database_stage', 'questionnaire_id'):
        value = binding[field]
        require(isinstance(value, str))
        identity = UUID(value)
        require(identity.int != 0 and str(identity) == value)

    owner = stage_root / ('https-' + binding['owner_install'])
    database = stage_root / binding['database_stage']
    api = service(api_image, 'kdg-api', '192m', 64)
    api['networks']['owners'] = {}
    api['env_file'] = [
        {'path': str(owner / 'kdg-owner-client.env'), 'format': 'raw'},
        {'path': str(database / 'runtime-database.env'), 'format': 'raw'},
    ]
    api['environment'] = {
        'KDG_RUNTIME_PROFILE': 'production', 'KDG_QUESTIONNAIRE_ID': binding['questionnaire_id'],
    }
    api['volumes'] = [ca_mount(owner / 'tls/owner-ca.pem', OWNER_CA),
                      ca_mount(database / 'postgres-ca.pem', POSTGRES_CA)]
    web = service(web_image, 'kdg-web', '96m', 48)
    web['tmpfs'] = ['/tmp:rw,noexec,nosuid,nodev,size=8m,mode=1777']
    return {
        'name': PROJECT, 'services': {'api': api, 'web': web},
        'networks': {'ingress': {'external': True, 'name': INGRESS},
                     'owners': {'external': True, 'name': OWNERS}},
    }


def prepare(binding_path, output):
    with binding_path.open('rb') as source:
        payload = source.read(8193)
    require(0 < len(payload) <= 8192)
    binding = json.loads(payload, object_pairs_hook=unique_object)
    document = compose_upstreams(binding)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=output.parent, delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(json.dumps(document, indent=2) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
            os.link(pending, output)
        finally:
            pending.unlink()
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    options = parser.parse_args()
    try:
        prepare(options.binding, options.output)
    except FileExistsError:
        raise SystemExit('kdg_upstream_output_exists') from None
    except (OSError, TypeError, ValueError):
        raise SystemExit(INVALID) from None
