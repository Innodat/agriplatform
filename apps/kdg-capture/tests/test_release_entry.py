"""Packaged KDG configuration and the existing anonymous route boundaries."""
import asyncio
from pathlib import Path
import sys

import httpx
import psycopg
import pytest

API = Path(__file__).resolve().parents[1] / 'api'
sys.path.insert(0, str(API))

CONFIG = {
    'KDG_ORG_ID': 'a99d23aa-be73-4dd4-9cfb-5d2283644633',
    'KDG_ACCESS_URL': 'https://access.invalid',
    'KDG_SERVICE_KEY': 'synthetic-access-key',
    'KDG_OWN_DATABASE_URL': 'postgresql+psycopg://kdg_capture_runtime:synthetic@127.0.0.1:1/synthetic',
    'KDG_QUESTIONNAIRE_ID': '499965c5-c4f7-431e-8a94-c7e081a177d2',
    'KDG_ADMIN_READ_DATABASE_URL': 'postgresql+psycopg://kdg_capture_runtime:synthetic@127.0.0.1:1/synthetic',
    'KDG_IDENTITY_URL': 'https://identity.invalid',
    'KDG_ACTOR_DISPLAY_SERVICE_KEY': 'synthetic-release-display-key-0001',
}

def test_complete_configuration_serves_liveness_and_existing_bearer_boundary(monkeypatch):
    from release_entry import create_app
    from runtime import create_app as configured_app

    def unexpected_io(*args, **kwargs):
        pytest.fail('anonymous release request attempted owner I/O')

    monkeypatch.setattr(psycopg, 'connect', unexpected_io)
    transport = httpx.MockTransport(unexpected_io)
    app = create_app(CONFIG, transport=transport, identity_transport=transport)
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

@pytest.mark.parametrize('missing', CONFIG)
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
