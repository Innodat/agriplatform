"""Explicit configured API factory. Reading policy performs no network or setup I/O."""
import os
from collections.abc import Mapping

from main import create_app as context_app

CONTEXT_SETTINGS = ('KDG_ORG_ID', 'KDG_ACCESS_URL', 'KDG_SERVICE_KEY')
OWN_SETTINGS = ('KDG_OWN_DATABASE_URL', 'KDG_QUESTIONNAIRE_ID')
ADMIN_SETTINGS = ('KDG_ADMIN_READ_DATABASE_URL', 'KDG_IDENTITY_URL', 'KDG_ACTOR_DISPLAY_SERVICE_KEY')


def create_app(environment: Mapping[str, str] | None = None, *, transport=None, identity_transport=None):
    selected = os.environ if environment is None else environment
    org_id, access_url, service_key = (selected.get(key) for key in CONTEXT_SETTINGS)
    if not all(isinstance(value, str) and value for value in (org_id, access_url, service_key)):
        raise RuntimeError('kdg_context_configuration_invalid')
    app = context_app(org_id=org_id, access_url=access_url, service_key=service_key,
                      transport=transport)
    own_enabled = any(name in selected for name in OWN_SETTINGS)
    if own_enabled and not all(isinstance(selected.get(name), str) and selected[name] for name in OWN_SETTINGS):
        raise RuntimeError('kdg_own_configuration_invalid')
    if any(name in selected for name in ADMIN_SETTINGS):
        if not all(isinstance(selected.get(name), str) and selected[name] for name in ADMIN_SETTINGS):
            raise RuntimeError('kdg_admin_configuration_invalid')
        from admin_runtime import compose
        app = compose(app, selected, transport=transport, identity_transport=identity_transport)
    if own_enabled:
        from own_runtime import compose
        app = compose(app, selected, transport=transport)
    return app
