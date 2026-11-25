"""Explicit per-owner HTTPS trust and transport custody for the packaged API."""
from contextlib import asynccontextmanager
from pathlib import Path
import ssl

import httpx


class ReleaseTransport(httpx.AsyncBaseTransport):
    """Let request clients borrow a pool that is owned by the application lifespan."""

    def __init__(self, ca_file):
        ca = Path(ca_file)
        if not ca.is_absolute() or not ca.is_file():
            raise ValueError('invalid_release_ca')
        self._trust = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self._trust.load_verify_locations(cafile=ca)
        self._pool = None

    @asynccontextmanager
    async def open(self):
        if self._pool is not None:
            raise RuntimeError('kdg_release_transport_already_open')
        pool = httpx.AsyncHTTPTransport(verify=self._trust, trust_env=False)
        self._pool = pool
        try:
            yield
        finally:
            self._pool = None
            await pool.aclose()

    async def handle_async_request(self, request):
        if self._pool is None:
            raise RuntimeError('kdg_release_transport_not_open')
        return await self._pool.handle_async_request(request)
