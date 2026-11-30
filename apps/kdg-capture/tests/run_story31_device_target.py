"""Build and run the synthetic KDG device target on an explicit private origin."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from http.client import HTTPSConnection
from ipaddress import ip_address, ip_network
import json
import os
from pathlib import Path
import plistlib
import socket
import ssl
import subprocess
import sys
import time
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qualify_hosted_story31 import APP, ENV, NODE, ROOT, await_ready, email_session, main, require, run, save

SCRIPT = APP / 'web/scripts/serve-device-shell.mjs'
RELAY = Path(__file__).with_name('windows_device_relay.py')
WINDOWS_PYTHON = '/mnt/c/Python313/python.exe'
WINDOWS_CURL = '/mnt/c/Windows/System32/curl.exe'
OCTETS = tuple(ip_network(net) for net in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'))


def private_ip(value):
    address = ip_address(value)
    if not any(address in network for network in OCTETS):
        raise argparse.ArgumentTypeError('private_ipv4_required')
    return str(address)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def windows_path(path):
    return subprocess.check_output(['/usr/bin/wslpath', '-w', str(path)], text=True).strip()


def certificates(path, address, fixture):
    ca, ca_key = path / 'kdg-device-root.pem', path / 'ca-once.key'
    leaf, leaf_key = path / 'device.pem', path / 'device.key'
    request = path / 'device.csr'
    extensions = path / 'device.ext'
    extensions.write_text(f'basicConstraints=critical,CA:false\nkeyUsage=critical,digitalSignature,keyEncipherment\n'
                          f'extendedKeyUsage=serverAuth\nsubjectAltName=IP:{address}\n')
    der = path / 'kdg-device-root.cer'
    try:
        fixture.command(['/usr/bin/openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                         '-keyout', ca_key, '-out', ca, '-subj', '/CN=KDG Synthetic Device Test',
                         '-addext', 'basicConstraints=critical,CA:true,pathlen:0',
                         '-addext', 'keyUsage=critical,keyCertSign,cRLSign'], 'device-ca')
        fixture.command(['/usr/bin/openssl', 'req', '-new', '-newkey', 'rsa:2048', '-nodes', '-keyout', leaf_key,
                         '-out', request, '-subj', '/CN=' + address], 'device-csr')
        fixture.command(['/usr/bin/openssl', 'x509', '-req', '-in', request, '-CA', ca, '-CAkey', ca_key, '-CAcreateserial',
                         '-out', leaf, '-days', '1', '-extfile', extensions], 'device-leaf')
    finally:
        ca_key.unlink(missing_ok=True)
    fixture.command(['/usr/bin/openssl', 'verify', '-CAfile', ca, '-verify_ip', address, leaf], 'device-tls-chain')
    fixture.command(['/usr/bin/openssl', 'x509', '-in', ca, '-outform', 'DER', '-out', der], 'device-public-ca')
    payload = {'PayloadType': 'com.apple.security.root', 'PayloadVersion': 1, 'PayloadUUID': str(uuid4()),
               'PayloadIdentifier': 'invalid.example.kdg.fixture.ca', 'PayloadDisplayName': 'KDG Synthetic Device Test',
               'PayloadCertificateFileName': der.name, 'PayloadContent': der.read_bytes()}
    ios = path / 'kdg-device.mobileconfig'
    ios.write_bytes(plistlib.dumps({'PayloadContent': [payload], 'PayloadDisplayName': payload['PayloadDisplayName'],
                                    'PayloadIdentifier': 'invalid.example.kdg.fixture', 'PayloadType': 'Configuration',
                                    'PayloadUUID': str(uuid4()), 'PayloadVersion': 1, 'PayloadRemovalDisallowed': False}))
    return ca, der, ios, leaf, leaf_key


class Reply:
    def __init__(self, response):
        self.status_code = response.status
        self.headers = response.headers
        self.content = response.read(2_100_000)

    def json(self):
        return json.loads(self.content)


class DeviceClient:
    def __init__(self, address, listen, ca):
        self.address = address
        self.listen = listen
        self.tls = ssl.create_default_context(cafile=str(ca))

    def request(self, method, path, headers=None, payload=None):
        connection = HTTPSConnection(self.address, 8443, context=self.tls, timeout=8)
        listen = self.listen
        connection._create_connection = lambda address, timeout, source_address: socket.create_connection(
            (listen, 8443), timeout, source_address)
        headers = dict(headers or {})
        if payload is not None:
            headers['Content-Type'] = 'application/json'
        try:
            connection.request(method, path, None if payload is None else json.dumps(payload), headers)
            return Reply(connection.getresponse())
        finally:
            connection.close()

    def get(self, path, headers=None):
        return self.request('GET', path, headers)

    def post(self, path, headers=None, json=None):
        return self.request('POST', path, headers, json)


@contextmanager
def child(fixture, name, argv, *, parent_pipe=False):
    with (fixture.path / (name + '.log')).open('wb') as log:
        child_process = subprocess.Popen(argv, cwd=ROOT,
                                         stdin=subprocess.PIPE if parent_pipe else subprocess.DEVNULL,
                                         stdout=log, stderr=subprocess.STDOUT, env=ENV)
        failed = False
        try:
            yield child_process
        except BaseException:
            failed = True
            raise
        finally:
            if child_process.poll() is None:
                if parent_pipe:
                    child_process.stdin.close()
                else:
                    child_process.terminate()
            forced = False
            try:
                child_process.wait(timeout=12)
            except subprocess.TimeoutExpired:
                child_process.kill()
                child_process.wait(timeout=5)
                forced = True
            save(fixture.path / (name + '-terminal.json'), {'exit_code': child_process.returncode, 'forced': forced})
            if not failed:
                require(child_process.returncode == 0 and not forced, name + '_shutdown')


class DeviceTarget:
    def __init__(self, address, listen, peers, seconds):
        self.origin = f'https://{address}:8443'
        self.address = address
        self.listen = listen
        self.peers = peers
        self.seconds = seconds
        self.source_paths = [Path(__file__), RELAY, SCRIPT, APP / 'web/scripts/device-auth-relay.mjs',
                             APP / 'web/scripts/serve-local-shell.mjs']
        self.initial_sources = {str(path.relative_to(ROOT)): digest(path) for path in self.source_paths}

    def serve(self, fixture, api_origin, gateway, mailbox, accounts, org, anon):
        fixture.stage = 'device_build_and_trust'
        path = fixture.path
        save(path / 'device-source-binding.json', self.initial_sources)
        ca, der, ios, leaf, key = certificates(path, self.address, fixture)
        public = path / 'device-public.json'
        save(public, {'schema_version': 1, 'environment_kind': 'device_disposable', 'org_id': org,
                      'auth_url': self.origin, 'auth_public_key': anon, 'api_origin': api_origin})
        output = fixture.command([NODE, APP / 'web/tests/own-shell-proof.mjs', '--build-only'], 'device-build',
                                 env={**ENV, 'KDG_LOCAL_WEB_CONFIG': str(public)})
        build = json.loads(output.splitlines()[-1])
        require(build['passed'], 'device_build_missing')
        dist = Path(build['dist'])
        asset_paths = [dist / name for name in ('index.html', 'sw.js', 'icon.svg', 'manifest.webmanifest')]
        asset_paths.extend(sorted((dist / 'assets').iterdir()))
        asset_hashes = {str(asset.relative_to(dist)): digest(asset) for asset in asset_paths}
        config = path / 'device-host.json'
        save(config, {'origin': self.origin, 'listen': self.listen, 'authUpstream': gateway, 'dist': dist,
                      'configFile': public, 'cert': leaf, 'key': key})
        with child(fixture, 'device-shell', [NODE, SCRIPT, config]) as shell:
            client = DeviceClient(self.address, self.listen, ca)
            await_ready(lambda: '"origin"' in (path / 'device-shell.log').read_text() and shell.poll() is None,
                        'device_tls_listener_not_ready')
            fixture.stage = 'device_https_consumer'
            self.check_https(fixture, client, mailbox, accounts['Capturer'], accounts['Reviewer'], org, anon, asset_hashes)
            if self.peers:
                relay = [WINDOWS_PYTHON, '-B', windows_path(RELAY), '--bind', self.address, '--upstream', self.listen,
                         '--peers', str(self.peers), '--seconds', str(self.seconds + 90)]
                with child(fixture, 'device-windows-relay', relay, parent_pipe=True) as bridge:
                    await_ready(lambda: 'kdg_device_relay_ready' in (path / 'device-windows-relay.log').read_text()
                                and bridge.poll() is None, 'device_lan_relay_not_ready')
                    fixture.stage = 'device_windows_tls_route'
                    data = fixture.command([WINDOWS_CURL, '-q', '--noproxy', '*', '--fail', '--silent', '--show-error',
                                            '--max-time', '8', '--ssl-revoke-best-effort', '--cacert', windows_path(ca),
                                            self.origin + '/manifest.webmanifest'],
                                           'device-windows-tls', timeout=12)
                    require(json.loads(data)['display'] == 'standalone', 'device_windows_manifest')
                    fixture.mark('trusted_tls_through_windows_wifi_address')
                    self.hold(fixture, shell, bridge, accounts, mailbox, ca, der, ios, leaf, build, asset_hashes)
            else:
                self.hold(fixture, shell, None, accounts, mailbox, ca, der, ios, leaf, build, asset_hashes)

    def check_https(self, fixture, client, mailbox, capturer, reviewer, org, anon, asset_hashes):
        checks = {}
        for path, file in (('/', 'index.html'), ('/admin', 'index.html'), ('/manifest.webmanifest', 'manifest.webmanifest'),
                           ('/sw.js', 'sw.js'), ('/icon.svg', 'icon.svg')):
            result = client.get(path)
            require(result.status_code == 200 and sha256(result.content).hexdigest() == asset_hashes[file],
                    'served_device_artifact_mismatch')
        for name, digest_value in asset_hashes.items():
            if name.startswith('assets/'):
                require(sha256(client.get('/' + name).content).hexdigest() == digest_value, 'device_asset_mismatch')
        fixture.mark('device_https_exact_artifact_and_pwa_endpoints')
        cases = (
            ('GET', '/api/v1/context', {}, None, 401),
            ('GET', '/auth/v1/admin/users', {'apikey': anon}, None, 404),
            ('GET', '/api/v1/context', {'Host': 'example.invalid'}, None, 404),
            ('POST', '/auth/v1/otp', {'Origin': 'https://foreign.example.invalid', 'apikey': anon}, {}, 404),
            ('POST', '/auth/v1/otp', {'apikey': anon}, {'email': 'synthetic@example.invalid', 'create_user': True}, 422),
            ('POST', '/auth/v1/otp', {'apikey': anon}, {'email': 'synthetic@real.example', 'create_user': False}, 422),
            ('POST', '/auth/v1/token?grant_type=password', {'apikey': anon}, {}, 404),
            ('POST', '/auth/v1/logout', {'apikey': anon}, None, 404),
            ('GET', '/api/v1/messages', {}, None, 404),
        )
        for method, url, headers, body, status in cases:
            require(client.request(method, url, headers, body).status_code == status, 'device_private_route_boundary')
        fixture.mark('same_origin_edge_refuses_admin_mail_cross_origin_and_signup')
        for name, account in (('capturer', capturer), ('reviewer', reviewer)):
            token = email_session(client, mailbox, account['email'], anon)
            headers = {'Authorization': 'Bearer ' + token}
            access = client.get('/api/v1/context', headers)
            require(access.status_code == (200 if name == 'capturer' else 403), 'device_own_scope')
            if name == 'capturer':
                require(access.json()['authorization_scope']['org_id'] == org, 'device_organization_binding')
                provision = client.get('/api/v1/provision', headers)
                require(provision.status_code == 200 and provision.json()['create_state'] == 'ready', 'device_provision')
                checks[name] = provision.status_code
            else:
                date = datetime.now(timezone.utc).date().isoformat()
                request = client.get(f'/api/v1/admin/captures?from_date={date}&to_date={date}&limit=10', headers)
                require(request.status_code == 200, 'device_admin_read')
                checks[name] = request.status_code
        save(fixture.path / 'device-https-checks.json', {'tls_verified': True, 'same_origin_otp': checks,
                                                        'closed_edge_controls': len(cases), 'assets': asset_hashes})
        fixture.mark('real_emailed_codes_and_restricted_own_and_admin_over_device_https')

    def hold(self, fixture, shell, bridge, accounts, mailbox, ca, der, ios, leaf, build, assets):
        path = fixture.path
        build_receipt = Path(build['proof']) / 'result.json'
        sources = json.loads(build_receipt.read_bytes())['source_sha256']
        for name, recorded in sources.items():
            require(name.startswith(('apps/kdg-capture/web/', 'apps/kdg-capture/contracts/'))
                    and '..' not in Path(name).parts and digest(ROOT / name) == recorded, 'device_web_source_drift')
        require(self.initial_sources == {str(path.relative_to(ROOT)): digest(path) for path in self.source_paths},
                'device_host_source_drift')
        expires = datetime.now(timezone.utc) + timedelta(seconds=self.seconds)
        save(path / 'device-ready.json', {'origin': self.origin, 'valid_until_utc': expires.isoformat(),
             'windows_host_route_verified': bridge is not None, 'physical_device_reachability_verified': False,
             'certificate': {'root_pem': ca, 'android_der': der, 'apple_profile': ios, 'leaf_sha256': digest(leaf),
                             'root_der_sha256': digest(der)}, 'browser_build_receipt_sha256': digest(build_receipt),
             'asset_sha256': assets, 'scope': 'synthetic_kdg_only'})
        save(path / 'device-operator-private.json', {'own_account': accounts['BrowserCapturer']['email'],
             'administrator': accounts['BrowserReviewer']['email'], 'mailpit_loopback': str(mailbox.base_url)})
        fixture.mark('device_operator_target_ready')
        print(json.dumps({'origin': self.origin, 'ready_receipt': str(path / 'device-ready.json'),
                          'valid_until_utc': expires.isoformat()}), flush=True)
        fixture.stage = 'device_operator_window'
        deadline = time.monotonic() + self.seconds
        while time.monotonic() < deadline and not (path / 'stop-device-window').exists():
            require(fixture.api.poll() is None and shell.poll() is None and (bridge is None or bridge.poll() is None),
                    'device_listener_stopped')
            time.sleep(min(1, max(0, deadline - time.monotonic())))
        require(self.initial_sources == {str(path.relative_to(ROOT)): digest(path) for path in self.source_paths},
                'device_host_source_drift')
        for name, recorded in sources.items():
            require(digest(ROOT / name) == recorded, 'device_web_source_drift')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--address', required=True, type=private_ip)
    parser.add_argument('--listen', required=True, type=private_ip)
    parser.add_argument('--windows-peers', type=ip_network)
    parser.add_argument('--seconds', type=int, default=0, choices=range(0, 3601), metavar='0..3600')
    args = parser.parse_args()
    if args.windows_peers and (ip_address(args.address) not in args.windows_peers or args.windows_peers.prefixlen < 24
                               or ip_address(args.listen) in args.windows_peers or args.seconds > 3510):
        parser.error('exact Windows LAN range required')
    target = DeviceTarget(args.address, args.listen, args.windows_peers, args.seconds)
    raise SystemExit(main(lambda fixture: run(fixture, device=target)))
