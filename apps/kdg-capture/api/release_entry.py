"""Release composition of the complete restricted API and process liveness."""
from collections.abc import Mapping
from contextlib import AsyncExitStack, asynccontextmanager
from ipaddress import ip_address
import os

from sqlalchemy.exc import SQLAlchemyError

from release_transport import ReleaseTransport
from runtime import ADMIN_SETTINGS, CONTEXT_SETTINGS, OWN_SETTINGS, create_app as configured_app
from runtime_database import RUNTIME_ROLE, database_connection

REQUIRED_SETTINGS = (*CONTEXT_SETTINGS, *OWN_SETTINGS, *ADMIN_SETTINGS)
DATABASE_SETTINGS = ('KDG_OWN_DATABASE_URL', 'KDG_ADMIN_READ_DATABASE_URL')


def _validate_databases(selected, profile):
    endpoints = []
    for name in DATABASE_SETTINGS:
        database_url = selected[name]
        url, options = database_connection(database_url)
        if url.username != RUNTIME_ROLE:
            raise ValueError('invalid_release_database_role')
        verified = 'sslmode' in options
        if profile == 'production':
            if not verified:
                raise ValueError('invalid_release_database_trust')
            endpoints.append((url.host, options['hostaddr'], options['port'], url.database))
        # A raw question mark in the legacy password is part of userinfo.
        elif (verified or '?' in database_url.partition('@')[2] or '%' in url.host
              or not ip_address(url.host).is_loopback):
            raise ValueError('invalid_release_synthetic_database')
    if profile == 'production' and endpoints[0] != endpoints[1]:
        raise ValueError('invalid_release_database_endpoint')


def _own_transports(app, transports):
    configured_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def lifespan(application):
        async with AsyncExitStack() as stack:
            for transport in transports:
                await stack.enter_async_context(transport.open())
            state = await stack.enter_async_context(configured_lifespan(application))
            yield state

    app.router.lifespan_context = lifespan


def create_app(environment: Mapping[str, str] | None = None, *, transport=None, identity_transport=None):
    selected = os.environ if environment is None else environment
    profile = selected.get('KDG_RUNTIME_PROFILE', 'production')
    pools = ()
    try:
        if (profile not in ('production', 'synthetic')
                or any(not isinstance(selected.get(name), str) or not selected[name] for name in REQUIRED_SETTINGS)):
            raise ValueError('invalid_release_settings')
        _validate_databases(selected, profile)
        if profile == 'production':
            for name in ('KDG_ACCESS_URL', 'KDG_IDENTITY_URL'):
                origin = selected[name]
                if '?' in origin or '#' in origin or any(character.isspace() for character in origin):
                    raise ValueError('invalid_release_service_origin')
            if transport is not None or identity_transport is not None:
                raise ValueError('invalid_release_transport_override')
            transport = ReleaseTransport(selected['KDG_ACCESS_TLS_CA_FILE'])
            identity_transport = ReleaseTransport(selected['KDG_IDENTITY_TLS_CA_FILE'])
            pools = (transport, identity_transport)
        app = configured_app(selected, transport=transport, identity_transport=identity_transport)
    except (KeyError, OSError, RuntimeError, TypeError, ValueError, SQLAlchemyError):
        raise RuntimeError('kdg_release_configuration_invalid') from None
    if pools:
        _own_transports(app, pools)

    @app.get('/health', include_in_schema=False)
    async def health():
        return {'status': 'ok'}

    return app
