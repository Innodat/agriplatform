"""Project the first KDG gateway from the exact prior configuration."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

DEPLOYMENT = Path(__file__).resolve().parent
sys.path[:0] = [str(DEPLOYMENT), str(DEPLOYMENT.parents[2] / 'platform/deployment')]
from gateway_routes import HOST
from prepare_upstreams import unique_object
from render_gateway import add_kdg_gateway

BASELINE_FIELDS = {
    'compose.json': 'compose_sha256',
    'apisix.yaml': 'apisix_sha256',
    'config.yaml': 'gateway_config_sha256',
}
GATEWAY_CONF = Path('/usr/local/apisix/conf')
MAX_DOCUMENT_BYTES = 4 * 1024 * 1024


def project_gateway(compose, apisix, source, destination, certificate):
    if (not source.is_absolute() or not destination.is_absolute() or source == destination
            or any('..' in directory.parts or ':' in str(directory) for directory in (source, destination))):
        raise ValueError('kdg_gateway_paths_invalid')
    compose, apisix = deepcopy((compose, apisix))
    gateway = compose['services']['gateway']
    mounts = gateway['volumes']
    names = ('config.yaml', 'apisix.yaml')
    managed = {GATEWAY_CONF / name: name for name in names}
    seen = set()
    for index, mount in enumerate(mounts):
        if not isinstance(mount, str):
            raise ValueError('kdg_gateway_mounts_invalid')
        parts = mount.split(':')
        if len(parts) not in (2, 3) or not Path(parts[1]).is_absolute() or '..' in Path(parts[1]).parts:
            raise ValueError('kdg_gateway_mounts_invalid')
        target = Path(parts[1])
        if target in managed:
            name = managed[target]
            if name in seen or parts != [str(source / name), str(target), 'ro']:
                raise ValueError('kdg_gateway_mounts_invalid')
            mounts[index] = ':'.join((str(destination / name), str(target), 'ro'))
            seen.add(name)
        elif any(target in file.parents or file in target.parents for file in managed):
            raise ValueError('kdg_gateway_mounts_invalid')
    if seen != set(names):
        raise ValueError('kdg_gateway_mounts_invalid')
    add_kdg_gateway(apisix, compose, deepcopy(certificate))
    return compose, apisix


def preview_projection(source, destination, expected, *, mount_directory=None):
    if mount_directory is None:
        mount_directory = source
    files = {}
    for filename, field in BASELINE_FIELDS.items():
        directory = source if filename == 'compose.json' else mount_directory
        with (directory / filename).open('rb') as stream:
            payload = stream.read(MAX_DOCUMENT_BYTES + 1)
        if len(payload) > MAX_DOCUMENT_BYTES or sha256(payload).hexdigest() != expected[field]:
            raise ValueError('kdg_gateway_baseline_changed')
        files[filename] = payload
    routes = files['apisix.yaml'].decode()
    if not routes.endswith('\n#END\n'):
        raise ValueError('kdg_gateway_previous_routes_invalid')
    compose = json.loads(files['compose.json'], object_pairs_hook=unique_object)
    apisix = json.loads(routes.removesuffix('\n#END\n'), object_pairs_hook=unique_object)
    placeholder = {'id': 'kdg', 'snis': [HOST], 'cert': 'preview only', 'key': 'preview only'}
    projected, gateway = project_gateway(compose, apisix, mount_directory, destination, placeholder)
    certificate_structure = [
        {name: value for name, value in entry.items() if name not in ('cert', 'key')}
        for entry in gateway['ssls']
    ]
    routing_structure = {**gateway, 'ssls': certificate_structure}
    return {
        'status': 'kdg_gateway_projection_preview',
        'gateway_config_sha256': expected['gateway_config_sha256'],
        'projected_compose_sha256': sha256((json.dumps(projected, indent=2) + '\n').encode()).hexdigest(),
        'projected_apisix_structure_sha256': sha256(json.dumps(routing_structure, sort_keys=True).encode()).hexdigest(),
        'retained_services': sorted(compose['services'].keys() - {'gateway'}),
        'retained_route_count': len(apisix['routes']),
        'added_route_ids': [item['id'] for item in gateway['routes'][len(apisix['routes']):]],
        'certificate_issuance_required': True,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--gateway-mount-directory', type=Path)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, required=True)
    arguments = parser.parse_args()
    try:
        binding = json.loads(arguments.baseline.read_bytes(), object_pairs_hook=unique_object)
        print(json.dumps(preview_projection(arguments.source, arguments.destination, binding,
                                            mount_directory=arguments.gateway_mount_directory), sort_keys=True))
    except (OSError, AttributeError, KeyError, ValueError, TypeError) as error:
        if type(error) is ValueError and str(error) in {
            'kdg_gateway_paths_invalid', 'kdg_gateway_mounts_invalid',
            'kdg_gateway_baseline_changed', 'kdg_gateway_previous_routes_invalid',
            'kdg_gateway_projection_invalid',
        }:
            raise SystemExit(str(error)) from None
        raise SystemExit('kdg_gateway_projection_blocked') from None
