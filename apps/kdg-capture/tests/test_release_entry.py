"""Packaged KDG configuration and the existing anonymous route boundaries."""
import asyncio
from pathlib import Path
import sys
from urllib.parse import urlencode

import certifi
import httpx
import psycopg
import pytest

API = Path(__file__).resolve().parents[1] / 'api'
sys.path.insert(0, str(API))

CONFIG = {
    'KDG_RUNTIME_PROFILE': 'synthetic',
    'KDG_ORG_ID': 'a99d23aa-be73-4dd4-9cfb-5d2283644633',
    'KDG_ACCESS_URL': 'https://access.invalid',
    'KDG_SERVICE_KEY': 'synthetic-access-key',
    'KDG_OWN_DATABASE_URL': 'postgresql+psycopg://kdg_capture_runtime:synthetic@127.0.0.1:1/synthetic',
    'KDG_QUESTIONNAIRE_ID': '499965c5-c4f7-431e-8a94-c7e081a177d2',
    'KDG_ADMIN_READ_DATABASE_URL': 'postgresql+psycopg://kdg_capture_runtime:synthetic@127.0.0.1:1/synthetic',
    'KDG_IDENTITY_URL': 'https://identity.invalid',
    'KDG_ACTOR_DISPLAY_SERVICE_KEY': 'synthetic-release-display-key-0001',
}
DATABASE_SETTINGS = ('KDG_OWN_DATABASE_URL', 'KDG_ADMIN_READ_DATABASE_URL')
CA_SETTINGS = ('KDG_ACCESS_TLS_CA_FILE', 'KDG_IDENTITY_TLS_CA_FILE')


def verified_database(ca_file, *, host='postgres.synthetic', address='127.0.0.1', port=55432,
                      database='synthetic', role='kdg_capture_runtime', password='synthetic%40secret'):
    options = urlencode({'hostaddr': address, 'sslmode': 'verify-full', 'sslrootcert': ca_file})
    return f'postgresql+psycopg://{role}:{password}@{host}:{port}/{database}?{options}'


@pytest.fixture
def production():
    return (
        {name: value for name, value in CONFIG.items() if name != 'KDG_RUNTIME_PROFILE'}
        | {name: verified_database(certifi.where()) for name in DATABASE_SETTINGS}
        | dict.fromkeys(CA_SETTINGS, certifi.where())
    )


def test_default_release_refuses_synthetic_database_configuration():
    from release_entry import create_app

    configuration = {name: value for name, value in CONFIG.items()
                     if name != 'KDG_RUNTIME_PROFILE'}
    with pytest.raises(RuntimeError, match='^kdg_release_configuration_invalid$'):
        create_app(configuration)


@pytest.mark.parametrize('profile', ['default', 'production', 'synthetic'])
def test_complete_configuration_serves_liveness_and_existing_bearer_boundary(monkeypatch, production, profile):
    from release_entry import create_app
    from runtime import create_app as configured_app

    def unexpected_io(*args, **kwargs):
        pytest.fail('anonymous release request attempted owner I/O')

    monkeypatch.setattr(psycopg, 'connect', unexpected_io)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', unexpected_io)
    if profile == 'synthetic':
        transport = httpx.MockTransport(unexpected_io)
        app = create_app(CONFIG, transport=transport, identity_transport=transport)
    else:
        configuration = production if profile == 'default' else production | {'KDG_RUNTIME_PROFILE': profile}
        app = create_app(configuration)
    assert app.openapi() == configured_app(CONFIG).openapi()
    assert '/health' not in app.openapi()['paths']

    async def check():
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url='https://kdg.invalid') as client:
                health = await client.get('/health')
                assert (health.status_code, health.json()) == (200, {'status': 'ok'})
                for path in ('/api/v1/context', '/api/v1/provision',
                             '/api/v1/admin/captures?from_date=2026-10-01&to_date=2026-10-28'):
                    result = await client.get(path)
                    assert (result.status_code, result.json()['error_id']) == (401, 'authentication_required')
                    assert result.headers['Cache-Control'] == 'private, no-store'
                    assert result.headers['WWW-Authenticate'] == 'Bearer'

    asyncio.run(check())

@pytest.mark.parametrize('missing', [name for name in CONFIG if name != 'KDG_RUNTIME_PROFILE'])
def test_release_requires_each_runtime_value(missing, caplog):
    from release_entry import create_app

    with pytest.raises(RuntimeError, match='^kdg_release_configuration_invalid$') as error:
        create_app({name: value for name, value in CONFIG.items() if name != missing})
    assert not any(value in str(error.value) + caplog.text for value in CONFIG.values())

@pytest.mark.parametrize('overrides', [
    {'KDG_ACCESS_URL': ' '},
    {'KDG_ACTOR_DISPLAY_SERVICE_KEY': CONFIG['KDG_SERVICE_KEY']},
    {'ANOTHER_SERVICE_KEY': CONFIG['KDG_ACTOR_DISPLAY_SERVICE_KEY']},
    {'KDG_OWN_DATABASE_URL': CONFIG['KDG_OWN_DATABASE_URL'].replace('kdg_capture_runtime', 'kdg_capture_migrator')},
    {'KDG_ADMIN_READ_DATABASE_URL': CONFIG['KDG_ADMIN_READ_DATABASE_URL'].replace('kdg_capture_runtime', 'kdg_capture_migrator')},
])
def test_release_rejects_broad_or_invalid_configuration(overrides, caplog):
    from release_entry import create_app

    with pytest.raises(RuntimeError, match='^kdg_release_configuration_invalid$') as error:
        create_app(CONFIG | overrides)
    assert error.value.__suppress_context__
    assert not any(value.strip() in str(error.value) + caplog.text
                   for value in overrides.values() if value.strip())


def releases_fail_safely(configuration, caplog, **transports):
    from release_entry import create_app

    with pytest.raises(RuntimeError, match='^kdg_release_configuration_invalid$') as error:
        create_app(configuration, **transports)
    assert error.value.__suppress_context__
    assert 'synthetic' not in str(error.value) + caplog.text


@pytest.mark.parametrize('profile', ['', 'staging', 'Production', ' production ', None])
def test_release_refuses_invalid_profiles(production, profile, caplog):
    releases_fail_safely(production | {'KDG_RUNTIME_PROFILE': profile}, caplog)


@pytest.mark.parametrize('setting', CA_SETTINGS)
def test_release_requires_each_service_ca(production, setting, tmp_path, caplog):
    malformed = tmp_path / 'malformed-ca.pem'
    malformed.write_text('synthetic invalid CA')
    releases_fail_safely({name: value for name, value in production.items() if name != setting}, caplog)
    for value in ('', 'relative.pem', 'system', str(tmp_path), str(tmp_path / 'missing.pem'), str(malformed)):
        releases_fail_safely(production | {setting: value}, caplog)


@pytest.mark.parametrize('setting', ['KDG_ACCESS_URL', 'KDG_IDENTITY_URL'])
@pytest.mark.parametrize('suffix', ['?', '#', ' ', '\t'])
def test_production_rejects_ambiguous_service_origins(production, setting, suffix, caplog):
    releases_fail_safely(production | {setting: production[setting] + suffix}, caplog)


@pytest.mark.parametrize('kind', ['transport', 'identity_transport'])
def test_release_production_refuses_injected_transports(production, kind, caplog):
    releases_fail_safely(production, caplog, **{kind: httpx.MockTransport(lambda request: None)})


@pytest.mark.parametrize('key', DATABASE_SETTINGS)
@pytest.mark.parametrize('invalid', [
    lambda value: value.replace('postgres.synthetic', '127.0.0.1'),
    lambda value: value.replace('postgres.synthetic', 'db1.synthetic,db2.synthetic'),
    lambda value: value.replace('postgres.synthetic', '[v1.synthetic]'),
    lambda value: value.replace('postgres.synthetic', 'postgres_synthetic'),
    lambda value: value.replace(':55432', ''),
    lambda value: value.replace(':55432', ':0'),
    lambda value: value.replace(':55432', ':65536'),
    lambda value: value.replace('/synthetic?', '/?'),
    lambda value: value.replace('kdg_capture_runtime:', 'kdg_capture_migrator:'),
    lambda value: value.replace(':synthetic%40secret', ''),
    lambda value: value.replace(':synthetic%40secret', ':%00synthetic'),
    lambda value: value.replace('127.0.0.1&', '127.0.0.1%2C127.0.0.2&'),
    lambda value: value.replace('127.0.0.1&', 'localhost&'),
    lambda value: value.replace('127.0.0.1&', '%3A%3A1%25scope&'),
    lambda value: value.replace('sslmode=verify-full&', 'sslmode=require&'),
    lambda value: value.replace('sslmode=verify-full&', ''),
    lambda value: value.replace('sslmode=verify-full&', 'sslmode=verify-full&sslmode=verify-full&'),
    lambda value: value.replace('sslmode=verify-full&', 'sslmode=verify-full&sslmode=&'),
    lambda value: value + '&gssencmode=prefer',
    lambda value: value + '&service=',
    lambda value: value + '&',
    lambda value: value + '#fragment',
    lambda value: value.partition('&sslrootcert=')[0],
    lambda value: value.partition('&sslrootcert=')[0] + '&sslrootcert=system',
])
def test_production_refuses_invalid_database_policy(production, key, invalid, caplog):
    releases_fail_safely(production | {key: invalid(production[key])}, caplog)


@pytest.mark.parametrize('key', DATABASE_SETTINGS)
def test_production_database_requires_a_readable_absolute_ca(production, key, tmp_path, caplog):
    empty = tmp_path / 'empty.pem'
    empty.touch()
    malformed = tmp_path / 'malformed.pem'
    malformed.write_text('synthetic invalid CA')
    for ca in ('relative.pem', tmp_path, tmp_path / 'missing.pem', empty, malformed):
        releases_fail_safely(production | {key: verified_database(ca)}, caplog)


@pytest.mark.parametrize('change', [
    {'host': 'other.synthetic'}, {'address': '127.0.0.2'}, {'port': 55433}, {'database': 'other'},
])
def test_production_own_and_admin_require_the_same_endpoint(production, change, caplog):
    releases_fail_safely(production | {
        'KDG_ADMIN_READ_DATABASE_URL': verified_database(certifi.where(), **change),
    }, caplog)


def test_synthetic_requires_queryless_numeric_loopback_databases(caplog):
    value = CONFIG['KDG_OWN_DATABASE_URL']
    for invalid in (value.replace('127.0.0.1', 'localhost'), value.replace('127.0.0.1', '192.0.2.8'),
                    value + '?', value + '?sslmode=', verified_database(certifi.where())):
        releases_fail_safely(CONFIG | {'KDG_OWN_DATABASE_URL': invalid}, caplog)


@pytest.mark.parametrize('readonly', [False, True])
@pytest.mark.parametrize('mode', ['verified', 'legacy', 'legacy_raw_question'])
def test_effective_dbapi_arguments_preserve_bounds_and_verify_tls(monkeypatch, tmp_path, readonly, mode):
    from own_runtime import handlers

    verified = mode == 'verified'
    passwords = {'verified': 'synthetic@secret', 'legacy': 'synthetic', 'legacy_raw_question': 'synthetic?secret'}

    class CheckoutObserved(Exception):
        pass

    def record(*positional, **options):
        assert not positional
        assert options['host'] == ('postgres.synthetic' if verified else '127.0.0.1')
        assert options['hostaddr'] == ('::1' if verified else '127.0.0.1')
        assert options['port'] == (55432 if verified else 1)
        assert options['user'] == 'kdg_capture_runtime'
        assert options['password'] == passwords[mode]
        assert options['dbname'] == 'synthetic'
        if verified:
            assert options['sslmode'] == 'verify-full'
            assert options['sslrootcert'] == str(ca)
            assert options['gssencmode'] == 'disable'
        else:
            assert not {'sslmode', 'sslrootcert', 'gssencmode'} & options.keys()
        assert options['passfile'] == '/dev/null'
        assert options['connect_timeout'] == 3
        expected = '-c statement_timeout=5000 -c lock_timeout=2000'
        if readonly:
            expected = '-c default_transaction_read_only=on ' + expected
        assert options['options'] == expected
        raise CheckoutObserved

    ca = tmp_path / 'root bundle.pem'
    ca.write_bytes(Path(certifi.where()).read_bytes())
    monkeypatch.setattr(psycopg, 'connect', record)
    _, _, edit, _, recovery, _, _ = handlers()
    owner = recovery if readonly else edit
    if verified:
        database_url = verified_database(ca, address='0:0:0:0:0:0:0:1')
    else:
        database_url = CONFIG[DATABASE_SETTINGS[0]].replace(':synthetic@', f':{passwords[mode]}@')
    engine = owner._engine(database_url)
    assert engine.pool.size() == 5
    assert engine.pool.timeout() == .25
    with pytest.raises(CheckoutObserved):
        engine.connect()
    engine.dispose()
