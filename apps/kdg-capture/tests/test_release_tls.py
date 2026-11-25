"""Production release HTTPS policy over two disposable loopback services."""
import asyncio
from contextlib import asynccontextmanager, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import ssl
import subprocess
from threading import Thread

import httpx
import psycopg
import pytest
from fastapi import FastAPI

from test_configured_admin import AUDIT, DETAIL, fixtures
from test_release_entry import CA_SETTINGS, CONFIG, DATABASE_SETTINGS, verified_database


@pytest.fixture(scope='module')
def certificates(tmp_path_factory):
    folder = tmp_path_factory.mktemp('kdg-release-certs')
    certificates = {}
    for owner in ('access', 'identity'):
        certificate = folder / f'{owner}.pem'
        key = folder / f'{owner}.key'
        subprocess.run([
            'openssl', 'req', '-new', '-x509', '-newkey', 'rsa:2048', '-noenc', '-days', '1',
            '-subj', f'/CN={owner}.synthetic', '-addext', 'subjectAltName=IP:127.0.0.1',
            '-keyout', str(key), '-out', str(certificate),
        ], capture_output=True, check=True, timeout=15)
        certificates[owner] = certificate, key
    return certificates


@contextmanager
def https_owner(certificate, key, reply):
    calls = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            calls.append((self.client_address, self.path, self.headers['X-Service-Key'],
                          self.headers['Authorization'], request))
            payload = json.dumps(reply(request)).encode()
            self.send_response(200)
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'private, no-store')
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format, *args):
            pass

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=certificate, keyfile=key)
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        worker = Thread(target=server.serve_forever, kwargs={'poll_interval': 0.02}, daemon=True)
        worker.start()
        try:
            yield f'https://127.0.0.1:{server.server_port}', calls
        finally:
            server.shutdown()
            worker.join(timeout=3)


def release_configuration(certificates):
    access_ca = str(certificates['access'][0])
    identity_ca = str(certificates['identity'][0])
    return (
        {name: value for name, value in CONFIG.items() if name != 'KDG_RUNTIME_PROFILE'}
        | dict.fromkeys(DATABASE_SETTINGS, verified_database(access_ca))
        | dict(zip(CA_SETTINGS, (access_ca, identity_ca), strict=True))
        | {'KDG_ORG_ID': fixtures.wire.support.ORG}
    )


def test_administrator_checkout_uses_its_configured_database_ca(certificates, monkeypatch):
    from release_entry import create_app

    configuration = release_configuration(certificates)
    admin_ca = str(certificates['identity'][0])
    configuration['KDG_ADMIN_READ_DATABASE_URL'] = verified_database(admin_ca)
    checkouts = []

    async def access(_transport, request):
        assert request.url.path == '/v2/check'
        return httpx.Response(200, json=fixtures.wire.evidence())

    def record(*args, **options):
        checkouts.append(options['sslrootcert'])
        raise psycopg.OperationalError('synthetic checkout stop')

    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', access)
    monkeypatch.setattr(psycopg, 'connect', record)
    app = create_app(configuration)
    assert not checkouts

    async def check():
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url='https://kdg.synthetic') as client:
                reply = await client.get(DETAIL, headers={'Authorization': 'Bearer synthetic-user'})
                assert (reply.status_code, reply.json()['error_id']) == (503, 'capture_read_unavailable')

    asyncio.run(check())
    assert checkouts == [admin_ca]


@pytest.mark.parametrize(('owner', 'failure'), [
    (None, None), ('access', 'ca'), ('identity', 'ca'), ('access', 'hostname'), ('identity', 'hostname'),
])
def test_release_tls_uses_separate_trust_caller_keys_and_lifespan(
    certificates, monkeypatch, tmp_path, owner, failure,
):
    from release_entry import create_app

    pools = []

    class TrackedTransport(httpx.AsyncHTTPTransport):
        def __init__(self, **options):
            super().__init__(**options)
            self.trust = options['verify']
            self.closed = 0
            pools.append(self)

        async def aclose(self):
            self.closed += 1
            await super().aclose()

    storage = fixtures.Pool()
    monkeypatch.setattr(httpx, 'AsyncHTTPTransport', TrackedTransport)
    monkeypatch.setattr(fixtures.wire.boundary, 'create_engine', lambda *args, **kwargs: storage)
    monkeypatch.setattr(fixtures.boundary, 'create_engine', lambda *args, **kwargs: storage)
    for key in ('HTTPS_PROXY', 'ALL_PROXY', 'https_proxy', 'all_proxy'):
        monkeypatch.setenv(key, 'http://127.0.0.1:1')
    for key in ('NO_PROXY', 'no_proxy'):
        monkeypatch.setenv(key, '')
    ambient_ca = tmp_path / 'ambient.pem'
    ambient_ca.write_bytes(b''.join(certificate.read_bytes() for certificate, _ in certificates.values()))
    keylog = tmp_path / 'ambient-keylog'
    monkeypatch.setenv('SSL_CERT_FILE', str(ambient_ca))
    monkeypatch.setenv('SSL_CERT_DIR', str(tmp_path))
    monkeypatch.setenv('SSLKEYLOGFILE', str(keylog))

    def access_reply(request):
        return fixtures.wire.evidence()

    def identity_reply(request):
        return {'org_id': request['org_id'], 'labels': [
            {'actor_id': value, 'status': 'resolved', 'display_name': 'Synthetic name'}
            for value in request['actor_ids']
        ]}

    with (
        https_owner(*certificates['access'], access_reply) as (access_url, access_calls),
        https_owner(*certificates['identity'], identity_reply) as (identity_url, identity_calls),
    ):
        config = release_configuration(certificates)
        config.update(KDG_ACCESS_URL=access_url, KDG_IDENTITY_URL=identity_url)
        if failure == 'ca':
            configured_ca = f'KDG_{owner.upper()}_TLS_CA_FILE'
            other_ca = 'KDG_ACCESS_TLS_CA_FILE' if owner == 'identity' else 'KDG_IDENTITY_TLS_CA_FILE'
            config[configured_ca] = config[other_ca]
        if failure == 'hostname':
            configured_url = f'KDG_{owner.upper()}_URL'
            config[configured_url] = config[configured_url].replace('127.0.0.1', 'localhost')
        app = create_app(config)
        assert not pools and not access_calls and not identity_calls and storage.borrows == 0

        async def request_twice():
            async with app.router.lifespan_context(app):
                assert len(pools) == 2
                assert pools[0].trust is not pools[1].trust
                assert all(pool.trust.check_hostname and pool.trust.verify_mode == ssl.CERT_REQUIRED
                           for pool in pools)
                assert all(pool.trust.keylog_filename is None for pool in pools)
                assert not access_calls and not identity_calls
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                             base_url='https://kdg.synthetic') as client:
                    for _ in range(2):
                        reply = await client.get(AUDIT, headers={'Authorization': 'Bearer synthetic-user'})
                        if owner == 'access':
                            assert (reply.status_code, reply.json()['error_id']) == (503, 'authorization_unavailable')
                        else:
                            assert reply.status_code == 200
                            expected = 'temporarily_unavailable' if owner == 'identity' else 'loaded'
                            assert reply.json()['actor_display']['status'] == expected
                assert [pool.closed for pool in pools] == [0, 0]

        asyncio.run(request_twice())
        assert [pool.closed for pool in pools] == [1, 1]
        assert not keylog.exists()

    if owner == 'access':
        assert not access_calls and not identity_calls and storage.borrows == 0
        return
    assert storage.borrows == storage.releases == 2
    assert len(access_calls) == 4
    assert len({call[0] for call in access_calls}) == 1
    assert all(call[1:4] == ('/v2/check', config['KDG_SERVICE_KEY'], 'Bearer synthetic-user')
               and call[4]['permission'] == 'kdg_capture.capture.read.all' for call in access_calls)
    if owner == 'identity':
        assert not identity_calls
        return
    assert len(identity_calls) == 2
    assert len({call[0] for call in identity_calls}) == 1
    expected_actors = sorted({fixtures.wire.support.ACTOR, fixtures.wire.FOREIGN})
    assert all(call[1:4] == ('/v2/identity/actor-displays', config['KDG_ACTOR_DISPLAY_SERVICE_KEY'], None)
               and call[4] == {'org_id': config['KDG_ORG_ID'], 'actor_ids': expected_actors}
               for call in identity_calls)


@pytest.mark.parametrize('failing_phase', ['second_pool', 'configured_startup'])
def test_partial_release_startup_closes_every_open_pool(certificates, monkeypatch, failing_phase):
    import release_entry

    events = []

    class SyntheticTransport:
        def __init__(self, **options):
            self.number = events.count('opened') + 1
            if self.number == 2 and failing_phase == 'second_pool':
                raise RuntimeError('synthetic startup failure')
            events.append('opened')

        async def aclose(self):
            events.append(('closed', self.number))

    @asynccontextmanager
    async def failing_lifespan(app):
        raise RuntimeError('synthetic startup failure')
        yield

    monkeypatch.setattr(httpx, 'AsyncHTTPTransport', SyntheticTransport)
    monkeypatch.setattr(release_entry, 'configured_app', lambda *args, **kwargs: FastAPI(lifespan=failing_lifespan))
    app = release_entry.create_app(release_configuration(certificates))
    assert not events

    async def check():
        with pytest.raises(RuntimeError, match='^synthetic startup failure$'):
            async with app.router.lifespan_context(app):
                pytest.fail('lifespan became ready after a synthetic startup failure')

    asyncio.run(check())
    expected = ['opened', ('closed', 1)] if failing_phase == 'second_pool' else [
        'opened', 'opened', ('closed', 2), ('closed', 1),
    ]
    assert events == expected
