"""No I/O at startup; optional explicit dedicated session policy and native login."""
from urllib.parse import urlsplit

from current_session_http import ACTIVE, PREVIOUS, LEAVE_ACTIVE, LEAVE_PREVIOUS, CurrentSessionPolicy, create_router as owner_router

DATABASE = 'IDENTITY_CURRENT_SESSION_DATABASE_URL'
AUTH_URL = 'IDENTITY_CURRENT_SESSION_AUTH_URL'
ISSUER = 'IDENTITY_CURRENT_SESSION_ISSUER'
AUDIENCE = 'IDENTITY_CURRENT_SESSION_AUDIENCE'
POLICY = 'IDENTITY_CURRENT_SESSION_POLICY'
SETTINGS = (ACTIVE, PREVIOUS, LEAVE_ACTIVE, LEAVE_PREVIOUS, DATABASE, AUTH_URL, ISSUER, AUDIENCE, POLICY)


async def disabled(*args): raise RuntimeError('identity_current_session_unavailable')


def create_router(configuration):
    if not any(name in configuration for name in SETTINGS): return owner_router({}, disabled, disabled)
    try:
        CurrentSessionPolicy(configuration)
        if not any(name in configuration for name in (ACTIVE, LEAVE_ACTIVE)): raise ValueError()
        if configuration[POLICY] != 'supabase-auth-2.197.0-default': raise ValueError()
        auth_url, issuer, audience = (configuration[name] for name in (AUTH_URL, ISSUER, AUDIENCE))
        for value in (auth_url, issuer):
            parsed = urlsplit(value)
            if (parsed.username or parsed.password or parsed.query or parsed.fragment or not parsed.hostname
                or (parsed.scheme != 'https' and not (parsed.scheme == 'http' and parsed.hostname in ('127.0.0.1','localhost')))):
                raise ValueError()
        if not isinstance(audience, str) or not audience or len(audience) > 128: raise ValueError()
        public_key = configuration['SUPABASE_ANON_KEY']
        if not isinstance(public_key, str) or not public_key.strip(): raise ValueError()
        from current_session_native import PrivateConnection, NativeCurrentSessionReader, ProviderVerifier
        from file_cleanup_native import NativeFileCleanup
        reader = NativeCurrentSessionReader(PrivateConnection(configuration[DATABASE]))
        verifier = ProviderVerifier(auth_url, public_key, issuer, audience)
        cleanup = NativeFileCleanup(PrivateConnection(configuration[DATABASE]))
    except Exception:
        raise RuntimeError('current_session_configuration_invalid') from None
    return owner_router(configuration, verifier, reader, cleanup)
