"""Run the KDG gateway candidate using cached images and a disposable local bridge."""
import argparse
from copy import deepcopy
import hashlib
import http.client
from ipaddress import IPv4Network
import json
import mimetypes
from pathlib import Path
import re
import socket
import ssl
import subprocess
import sys
import time
from uuid import uuid4

DEPLOYMENT = Path(__file__).resolve().parents[1]
ROOT = DEPLOYMENT.parents[2]
sys.path[:0] = [str(DEPLOYMENT), str(ROOT / 'platform/deployment')]
from gateway_routes import HOST
from render_gateway import APISIX, KDG_INGRESS, add_kdg_gateway, retained_kdg_certificate, routes as shared_routes

SHARED = 'api.scribeswell.com'
FILES = 'files.pts.scribeswell.com'
BASE = 'python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e'
FIXTURE = '''
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys

assets = json.loads(sys.argv[1])
service = sys.argv[2]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        host = self.headers.get('Host')
        path = self.path.split('?', 1)[0]
        if service == 'web' and host == 'kdg.machon.io':
            name = 'index.html' if path in ('/', '/admin') else path.removeprefix('/')
            if name not in assets:
                self.send_error(404)
                return
            content_type, cache = assets[name]
            body = (Path('/dist') / name).read_bytes()
        elif service != 'web':
            content_type, cache = 'application/json', 'private, no-store'
            body = json.dumps({'path': path, 'host': host, 'service': service}).encode()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', cache)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    do_HEAD = do_GET
    do_POST = do_GET

    def log_message(self, *args):
        pass

ThreadingHTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
'''


def docker(*args, timeout=30, include_stderr=False):
    result = subprocess.run(['docker', *map(str, args)], text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f'docker {args[0]} failed: {result.stderr.strip()}')
    return (result.stdout + (result.stderr if include_stderr else '')).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def assets(package):
    dist = package / 'dist'
    inventory = json.loads((package / 'artifact.json').read_text())['artifacts']
    expected = {item['path']: item for item in inventory}
    actual = {str(path.relative_to(dist)) for path in dist.rglob('*') if path.is_file()}
    assert set(expected) == actual and len(expected) == len(inventory)
    headers = {}
    for name, item in expected.items():
        path = dist / name
        body = path.read_bytes()
        assert not path.is_symlink() and len(body) == item['bytes'] and sha(body) == item['sha256']
        if name.startswith('assets/'):
            cache = 'public, max-age=31536000, immutable'
        elif name in ('index.html', 'sw.js'):
            cache = 'no-store'
        else:
            cache = 'no-cache'
        headers[name] = (mimetypes.guess_type(name)[0], cache)
    return expected, headers


def certificate(directory, name, hosts):
    cert, key = (directory / f'{name}.{suffix}' for suffix in ('crt', 'key'))
    subprocess.run([
        'openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '2',
        '-keyout', key, '-out', cert, '-subj', f'/CN={hosts[0]}',
        '-addext', 'subjectAltName=' + ','.join(f'DNS:{host}' for host in hosts),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
    return {'id': name, 'snis': hosts, 'cert': cert.read_text(), 'key': key.read_text()}


def write_document(path, document):
    path.write_text(json.dumps(document, indent=2) + '\n#END\n')
    path.chmod(0o640)


class GatewayTLS(http.client.HTTPConnection):
    def __init__(self, host, sni, trust):
        super().__init__(host, 9443, timeout=3)
        self.context = ssl.create_default_context(cafile=str(trust))
        self.sni = sni

    def connect(self):
        plain = socket.create_connection((self.host, self.port), timeout=self.timeout)
        try:
            self.sock = self.context.wrap_socket(plain, server_hostname=self.sni)
        except OSError:
            plain.close()
            raise


def poll(check):
    deadline = time.monotonic() + 35
    while True:
        try:
            check()
            return
        except (AssertionError, OSError, http.client.HTTPException):
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.4)


def main(package, context, receipt, subnet, web_image=None, api_image=None):
    if not __debug__:
        raise RuntimeError('gateway_rehearsal_requires_assertions')
    receipt.mkdir(mode=0o700)
    operation = 'kdg-gateway-' + uuid4().hex[:12]
    label = 'agriplatform.kdg-gateway-rehearsal=' + operation
    state = {'operation': operation, 'passed': False, 'checks': [], 'containers': {}, 'images': {}}
    containers = state['containers']
    network = ingress = None
    config = receipt / 'gateway'
    config.mkdir()
    bundle = context / 'runtime-bundle'
    baseline_path = config / 'baseline.yaml'
    candidate_path = config / 'apisix.yaml'
    retained_path = config / 'retained.yaml'
    projection_path = config / 'projection.json'

    def start(service, image, *args, command=(), bridge=None):
        containers[service] = docker('run', '-d', '--pull=never', '--name', operation + '-' + service,
                                     '--label', label, '--network', bridge or network, '--memory', '384m',
                                     '--cpus', '1.0', '--pids-limit', '80', '--init', *args, image, *command)

    def inspect(service):
        # Select state and identity only. Runtime input values are excluded from the receipt.
        return json.loads(docker('inspect', '--format',
                                 '[{{json .Id}},{{json .Image}},{{json .State}},{{json .NetworkSettings.Ports}}]',
                                 containers[service]))

    def activate(document, projection=None):
        # Match the host's gateway-only replacement with individually mounted files.
        compose = config / 'compose.json'
        deployment = {
            'name': operation,
            'services': {'gateway': {
                'container_name': operation + '-edge', 'image': APISIX, 'labels': [label],
                'mem_limit': '384m', 'cpus': 1, 'pids_limit': 80, 'init': True,
                'group_add': [str(config.stat().st_gid)], 'environment': {'APISIX_WORKER_PROCESSES': '1'},
                'volumes': [f'{config / "config.yaml"}:/usr/local/apisix/conf/config.yaml:ro',
                            f'{document}:/usr/local/apisix/conf/apisix.yaml:ro'],
            }},
            'networks': {'default': {'external': True, 'name': operation}},
        }
        if projection is not None:
            deployment['services']['gateway']['networks'] = projection['services']['gateway']['networks']
            deployment['networks'][KDG_INGRESS] = {'external': True, 'name': operation + '-ingress'}
        compose.write_text(json.dumps(deployment))
        command = ('compose', '-f', compose)
        docker(*command, 'up', '-d', '--no-deps', '--force-recreate', '--pull', 'never', 'gateway', timeout=50)
        containers['edge'] = docker(*command, 'ps', '-q', '--no-trunc', 'gateway')
        assert not any((inspect('edge')[3] or {}).values())
        attached = json.loads(docker('inspect', '--format', '{{json .NetworkSettings.Networks}}', containers['edge']))
        assert set(attached) == ({operation, operation + '-ingress'} if projection else {operation})
        return attached[operation]['IPAddress']

    def project(baseline, certificate, path):
        gateway = {'volumes': [f'{path}:/usr/local/apisix/conf/apisix.yaml:ro']}
        compose = {'name': 'agriplatform-production', 'services': {'gateway': gateway},
                   'networks': {'default': {'enable_ipv6': True}}}
        document = deepcopy(baseline)
        add_kdg_gateway(document, compose, certificate)
        write_document(path, document)
        return compose

    restrict = ('--user', '65532:65532', '--read-only', '--cap-drop', 'ALL',
                '--security-opt', 'no-new-privileges:true')
    try:
        expected, headers = assets(package)
        state['frontend_manifest_sha256'] = sha((package / 'artifact.json').read_bytes())
        state['api_provenance_sha256'] = sha((bundle / 'provenance.json').read_bytes())
        state['source_sha256'] = {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in (
            Path(__file__).resolve(), DEPLOYMENT / 'gateway_routes.py', ROOT / 'platform/deployment/render_gateway.py',
            ROOT / 'platform/deployment/registry.json',
        )}
        subprocess.run([sys.executable, '-I', '-B', DEPLOYMENT / 'verify_runtime.py', '--root', DEPLOYMENT.parent,
                        '--context', context], check=True, timeout=20)
        shared_cert = certificate(config, 'shared', [SHARED, FILES])
        kdg_cert = certificate(config, 'kdg', [HOST])
        baseline = {'routes': shared_routes(file_origins={'pts': {
            'origin': 'https://' + FILES, 'frontend_origin': 'https://scribeswell.com',
            'cert': str(config / 'shared.crt'), 'key': str(config / 'shared.key'),
        }}), 'ssls': [shared_cert]}
        (config / 'config.yaml').write_text(json.dumps({
            'apisix': {'node_listen': 9080, 'enable_admin': False, 'enable_control': False,
                       'ssl': {'enable': True, 'listen': [{'port': 9443}]}},
            'deployment': {'role': 'data_plane', 'role_data_plane': {'config_provider': 'yaml'}},
            'nginx_config': {'error_log': '/dev/null', 'http': {'enable_access_log': False}},
        }))
        write_document(baseline_path, baseline)
        projection = project(baseline, kdg_cert, candidate_path)
        projection_path.write_text(json.dumps(projection))
        identity = {'compose': str(projection_path), 'kdg_frontend': list(expected.values())}
        retained = project(baseline, retained_kdg_certificate(identity, 'production'), retained_path)
        state['baseline_gateway_sha256'] = sha(baseline_path.read_bytes())
        state['candidate_gateway_sha256'] = sha(candidate_path.read_bytes())
        state['images'] = {image: docker('image', 'inspect', '--format', '{{.Id}}', image) for image in (BASE, APISIX)}
        if web_image:
            packaged_images = (
                (web_image, 'agriplatform.kdg.frontend-sha256', state['frontend_manifest_sha256']),
                (api_image, 'agriplatform.kdg.bundle-sha256', state['api_provenance_sha256']),
            )
            for image, label_key, expected_digest in packaged_images:
                metadata = json.loads(docker('image', 'inspect', '--format',
                    '[{{json .Id}},{{json .Config.User}},{{json .Config.Labels}}]', image))
                assert metadata[:2] == [image, '65532:65532'] and metadata[2][label_key] == expected_digest
            state['packaged_images'] = {'web': web_image, 'api': api_image}
        shared_subnet, ingress_subnet = subnet.subnets(prefixlen_diff=1)
        network = docker('network', 'create', '--internal', '--subnet', shared_subnet, '--label', label, operation)
        state['network'] = network
        ingress = docker('network', 'create', '--internal', '--subnet', ingress_subnet,
                         '--label', label, operation + '-ingress')
        state['ingress_network'] = ingress
        for service in ('pts', 'scribeswell', 'directory'):
            start(service, BASE, *restrict, '--network-alias', service,
                  command=('python', '-I', '-B', '-c', FIXTURE, '{}', service))
        if web_image:
            start('web', web_image, *restrict, '--network-alias', 'kdg-web', '--tmpfs',
                  '/tmp:rw,noexec,nosuid,nodev,size=8m,mode=1777', bridge=ingress)
        else:
            start('web', BASE, *restrict, '--network-alias', 'kdg-web', '--mount',
                  f'type=bind,src={package / "dist"},dst=/dist,readonly',
                  command=('python', '-I', '-B', '-c', FIXTURE, json.dumps(headers), 'web'), bridge=ingress)
        db = 'postgresql+psycopg://kdg_capture_runtime:synthetic@127.0.0.1:55482/kdg_gateway_synthetic'
        settings = {
            'KDG_RUNTIME_PROFILE': 'synthetic',
            'KDG_ORG_ID': '33333333-3333-4333-8333-333333333333',
            'KDG_QUESTIONNAIRE_ID': '55555555-5555-4555-8555-555555555555',
            'KDG_ACCESS_URL': 'https://access.synthetic.invalid',
            'KDG_IDENTITY_URL': 'https://identity.synthetic.invalid',
            'KDG_SERVICE_KEY': 'synthetic-kdg-access-release-0001',
            'KDG_ACTOR_DISPLAY_SERVICE_KEY': 'synthetic-kdg-actor-release-0002',
            'KDG_OWN_DATABASE_URL': db,
            'KDG_ADMIN_READ_DATABASE_URL': db,
            'PYTHONPATH': '/opt/site-packages',
        }
        env = [arg for key, value in settings.items() for arg in ('-e', key + '=' + value)]
        if api_image:
            start('api', api_image, *restrict, '--network-alias', 'kdg-api', *env, bridge=ingress)
        else:
            mounts = [arg for name, target in (('python', '/opt/python'), ('site-packages', '/opt/site-packages'), ('owner-code', '/srv'))
                      for arg in ('--mount', f'type=bind,src={bundle / name},dst={target},readonly')]
            start('api', BASE, *restrict, '--network-alias', 'kdg-api', *env, *mounts,
                  command=('/opt/python/bin/python3.15', '-B', '-m', 'uvicorn', 'release_entry:create_app',
                           '--app-dir', '/srv/api', '--factory', '--host', '0.0.0.0', '--port', '8000',
                           '--no-access-log', '--log-level', 'warning', '--timeout-graceful-shutdown', '5'), bridge=ingress)
        assert all(not any((inspect(service)[3] or {}).values()) for service in containers)
        if web_image:
            def healthy_pair():
                for service in ('web', 'api'):
                    assert inspect(service)[2]['Health']['Status'] == 'healthy', service
            poll(healthy_pair)
            web_address = docker('inspect', '--format',
                f'{{{{(index .NetworkSettings.Networks "{operation}-ingress").IPAddress}}}}', containers['web'])

            def direct_web(path, *, method='GET', host=HOST):
                connection = http.client.HTTPConnection(web_address, 8000, timeout=3)
                try:
                    connection.request(method, path, headers={'Host': host})
                    response = connection.getresponse()
                    return (response.status, response.getheader('Cache-Control'), response.getheader('Content-Type'),
                            response.getheader('X-Content-Type-Options'), response.read())
                finally:
                    connection.close()

            assert direct_web('/?code=synthetic') == (
                200, 'no-store', 'text/html; charset=utf-8', 'nosniff', (package / 'dist/index.html').read_bytes(),
            )
            for path in ('/index.html', '/admin/', '/api/v1/context', '/artifact.json', '/asset.js',
                         '/assets/missing.js', '/assets/%2e%2e/sw.js'):
                assert direct_web(path)[:2] == (404, 'private, no-store'), path
            assert direct_web('/', host='wrong.test')[:2] == (404, 'private, no-store')
            assert direct_web('/admin', method='POST')[:2] == (405, 'private, no-store')
            assert direct_web('/admin', method='HEAD') == (200, 'no-store', 'text/html; charset=utf-8', 'nosniff', b'')
            for path, expected_type in (
                ('manifest.webmanifest', 'application/manifest+json'), ('icon.svg', 'image/svg+xml'),
                ('sw.js', 'application/javascript; charset=utf-8'),
            ):
                assert direct_web('/' + path)[2:4] == (expected_type, 'nosniff'), path
            state['checks'].append('packaged_upstreams_healthy_and_closed_static_host')
        started = {service: inspect(service)[2]['StartedAt'] for service in containers}
        edge_address = activate(baseline_path)
        state['gateway_phases'] = {'baseline': containers['edge']}

        def request(path, host, *, method='GET', sni=None, plaintext=False):
            if plaintext:
                connection = http.client.HTTPConnection(edge_address, 9080, timeout=3)
            else:
                sni = sni or host
                trust = config / ('kdg.crt' if sni == HOST else 'shared.crt')
                connection = GatewayTLS(edge_address, sni, trust)
            try:
                connection.request(method, path, headers={'Host': host})
                response = connection.getresponse()
                return response.status, response.getheader('Cache-Control'), response.read()
            finally:
                connection.close()

        def shared():
            for path, host, service, method in (('/pts/api/poetry', SHARED, 'pts', 'GET'),
                                                ('/directory/api/v2/me/apps', SHARED, 'directory', 'GET'),
                                                ('/scribeswell/api/bible/books', SHARED, 'scribeswell', 'GET'),
                                                ('/api/files/fixture', FILES, 'pts', 'GET'),
                                                ('/api/file-session', FILES, 'pts', 'POST')):
                status, _, body = request(path, host, method=method)
                expected_path = path if host == FILES else path.removeprefix('/' + service)
                assert status == 200 and json.loads(body) == {'path': expected_path, 'host': host, 'service': service}, path

        def withdrawn():
            shared()
            try:
                request('/', HOST)
            except ssl.SSLError:
                pass
            else:
                raise AssertionError('KDG SNI remained available')
            for path in ('/', '/admin', '/sw.js', '/api/v1/context', '/assets/missing.js'):
                status, _, body = request(path, HOST, sni=SHARED)
                assert status == 404 and json.loads(body) == {'error_msg': '404 Route Not Found'}, path

        poll(withdrawn)
        state['checks'].append('baseline_shared_routes_and_kdg_absent')
        edge_address = activate(candidate_path, projection)
        state['gateway_phases']['candidate'] = containers['edge']

        def ready():
            assert request('/', HOST)[0] == 200
            status = request('/api/v1/context', HOST)[0]
            assert status == 401, ('api_readiness_status', status)

        def frontend():
            for path, name in [('/', 'index.html'), ('/admin', 'index.html'),
                               *((f'/{name}', name) for name in expected if name != 'index.html')]:
                status, cache_control, body = request(path, HOST)
                assert status == 200 and sha(body) == expected[name]['sha256'], path
                assert cache_control == headers[name][1], path
            assert request('/admin', HOST, method='HEAD') == (200, 'no-store', b'')

        poll(ready)
        shared()
        frontend()
        for method, path in (('GET', '/api/v1/context'), ('GET', '/api/v1/provision'),
                             ('GET', '/api/v1/admin/captures?from_date=2026-11-01&to_date=2026-11-20'),
                             ('POST', '/api/v1/captures'),
                             ('PUT', '/api/v1/captures/66666666-6666-4666-8666-666666666666')):
            status, cache_control, body = request(path, HOST, method=method)
            assert status == 401 and json.loads(body)['error_id'] == 'authentication_required', (method, path, status)
            assert cache_control == 'private, no-store', path
        for path in ('/health', '/openapi.json', '/index.html', '/v1/check', '/v2/identity/actor-displays', '/directory/api/v2/me/apps'):
            assert request(path, HOST)[0] == 404, path
        assert request('/api/v1/context', SHARED)[0] == 404
        assert request('/api/v1/context', HOST, plaintext=True)[0] == 404
        assert request('/', HOST, plaintext=True)[0] == 404
        state['checks'].append('trusted_https_artifact_cache_and_protected_api')

        edge_address = activate(retained_path, retained)
        state['gateway_phases']['retained'] = containers['edge']
        poll(ready)
        shared()
        frontend()
        state['checks'].append('shared_gateway_replacement_retains_kdg_routes_and_frontend')

        edge_address = activate(baseline_path)
        state['gateway_phases']['withdrawn'] = containers['edge']
        poll(withdrawn)
        assert len(set(state['gateway_phases'].values())) == 4
        assert sha(baseline_path.read_bytes()) == state['baseline_gateway_sha256']
        for service in started:
            identity = containers[service]
            current_id, _, state_now, _ = inspect(service)
            assert current_id == identity and state_now['Running'] and state_now['StartedAt'] == started[service]
        state['checks'].append('withdrawal_restores_exact_shared_config_without_upstream_restarts')
        state['gateway_checks_passed'] = True
    finally:
        try:
            errors = []
            owned = set(containers.values())
            try:
                owned = set(docker('ps', '-aq', '--no-trunc', '--filter', 'label=' + label).split())
                state['owned_containers_at_stop'] = sorted(owned)
            except (RuntimeError, subprocess.TimeoutExpired):
                errors.append('owned_container_discovery')
            terminal = state['terminal'] = {}
            for identity in sorted(owned):
                try:
                    raw = docker('inspect', '--format', '[{{json .Name}},{{json .Image}},{{json .State}}]', identity)
                    name, image, details = json.loads(raw)
                    if details['Running']:
                        docker('stop', '--time', '8', identity)
                        details = json.loads(docker('inspect', '--format', '{{json .State}}', identity))
                    terminal[name.rsplit('-', 1)[1]] = {'image': image, **{key: details[key] for key in ('Running', 'ExitCode', 'OOMKilled')}}
                    if not state.get('gateway_checks_passed'):
                        log = docker('logs', '--tail', '60', identity, include_stderr=True)
                        (receipt / (name.rsplit('/', 1)[1] + '.log')).write_text(log + '\n')
                except (RuntimeError, subprocess.TimeoutExpired, OSError):
                    errors.append('owned_container_stop_or_readback:' + identity)
            state['cleanup_errors'] = errors
            if state.get('gateway_checks_passed') and not errors:
                assert owned == set(containers.values()) and len(terminal) == len(owned)
                assert all(not item['Running'] and not item['OOMKilled'] and item['ExitCode'] in (0, 143)
                           for item in terminal.values())
                docker('rm', *sorted(owned))
                docker('network', 'rm', network, ingress)
                state['cleaned'] = state['passed'] = True
            elif errors:
                raise RuntimeError('gateway_rehearsal_cleanup_incomplete')
        finally:
            for file in config.glob('*.key'):
                file.unlink()
            baseline_path.unlink(missing_ok=True)
            candidate_path.unlink(missing_ok=True)
            retained_path.unlink(missing_ok=True)
            (receipt / 'result.json').write_text(json.dumps(state, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for option in ('package', 'context', 'receipt'):
        parser.add_argument('--' + option, required=True, type=lambda value: Path(value).resolve())
    parser.add_argument('--subnet', required=True, type=IPv4Network)
    parser.add_argument('--web-image')
    parser.add_argument('--api-image')
    args = parser.parse_args()
    if not args.subnet.is_private or args.subnet.prefixlen != 28:
        parser.error('a private IPv4 /28 subnet is required')
    if (bool(args.web_image) != bool(args.api_image)
            or any(not re.fullmatch(r'sha256:[a-f0-9]{64}', item)
                   for item in (args.web_image, args.api_image) if item)):
        parser.error('provide both local immutable image IDs or neither')
    main(args.package, args.context, args.receipt, args.subnet, args.web_image, args.api_image)
