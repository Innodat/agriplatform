"""Release composition of the complete restricted API and process liveness."""
from collections.abc import Mapping
import os

from runtime import ADMIN_SETTINGS, CONTEXT_SETTINGS, OWN_SETTINGS, create_app as configured_app

REQUIRED_SETTINGS = (*CONTEXT_SETTINGS, *OWN_SETTINGS, *ADMIN_SETTINGS)


def create_app(environment: Mapping[str, str] | None = None, *, transport=None, identity_transport=None):
    selected = os.environ if environment is None else environment
    if any(not isinstance(selected.get(name), str) or not selected[name] for name in REQUIRED_SETTINGS):
        raise RuntimeError('kdg_release_configuration_invalid')
    try:
        app = configured_app(selected, transport=transport, identity_transport=identity_transport)
    except RuntimeError:
        raise RuntimeError('kdg_release_configuration_invalid') from None

    @app.get('/health', include_in_schema=False)
    async def health():
        return {'status': 'ok'}

    return app
