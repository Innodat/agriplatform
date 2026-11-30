"""
App catalog — source of truth for all apps in the platform suite.

Publication metadata only. Access owns all current admission decisions.

To add a new app: append an AppEntry to APP_CATALOG.
icon: lucide-react icon name (kebab-case), e.g. "book-open", "network", "wallet"
url: set via environment variable in production; defaults to localhost for dev.
"""
from schemas.app_schemas import AppEntry
from config import settings
import os
import logging
from urllib.parse import urlsplit
from discovery_config import settings as discovery_settings

APP_CATALOG: list[AppEntry] = [
    AppEntry(id="leave", name="Leave", url=discovery_settings.app_url_leave, icon="calendar", description="Leave requests and balances", enabled=discovery_settings.app_publish_leave),
    AppEntry(id="reference", name="Platform verification", url=discovery_settings.app_url_reference, icon="flask-conical", description="Shared platform examples", enabled=discovery_settings.app_publish_reference),
    AppEntry(id="pts", name="PtS", url=os.environ.get("APP_URL_PTS", "http://localhost:5179"), icon="book-open", description="Swahili Poetry: poems, sources and witnesses", enabled=True),
    AppEntry(
        id="scribeswell",
        name="Scribeswell",
        url=settings.app_url_scribeswell,
        icon="book-open",
        description="Hebrew Bible reader with morphological analysis",
        enabled=True,
    ),
    AppEntry(
        id="system-engineering",
        name="System Engineering",
        url=settings.app_url_system_engineering,
        icon="network",
        description="Sites, components, requirements and maintenance",
        enabled=False,  # not yet built — hidden until live
    ),
    AppEntry(
        id="budgeting",
        name="Budgeting",
        url=settings.app_url_budgeting,
        icon="wallet",
        description="Budgets, approvals and financial controls",
        enabled=False,
    ),
    AppEntry(
        id="school-management",
        name="School Management",
        url=settings.app_url_school_management,
        icon="school",
        description="Learners, classes, staff and administration",
        enabled=False,
    ),
    AppEntry(
        id="modelling-simulation",
        name="Modelling & Simulation",
        url=settings.app_url_modelling_simulation,
        icon="flask-conical",
        description="System model snapshots and scenario simulation",
        enabled=False,
    ),
]


def get_enabled_apps() -> list[AppEntry]:
    """Return all enabled apps from the catalog."""
    return [app for app in APP_CATALOG if app.enabled]


def get_all_apps() -> list[AppEntry]:
    """Return the full catalog (admin use)."""
    return APP_CATALOG


def validate_catalogue(entries):
    if len(entries)>128 or len({entry.id for entry in entries})!=len(entries):
        raise ValueError('Catalogue IDs must be unique and bounded')
    for entry in entries:
        parsed=urlsplit(entry.url)
        loopback=parsed.hostname in ('localhost','127.0.0.1','::1')
        if any(ord(char)<=32 for char in entry.url) or parsed.port is not None and not 0<parsed.port<=65535 or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or not (parsed.scheme=='https' or parsed.scheme=='http' and loopback):
            raise ValueError('Catalogue URLs require HTTPS or loopback HTTP without credentials, query or fragment')
    return entries

validate_catalogue(APP_CATALOG)

def visible_apps(rows):
    admitted={row['app_id']:row['eligible_scope_kinds'] for row in rows}
    known={entry.id for entry in APP_CATALOG}
    if any(app not in known for app in admitted):
        logging.getLogger('directory.catalogue').info('unknown_application_omitted')
    return [entry for entry in APP_CATALOG if entry.enabled and (
        'account' in admitted.get('pts',[]) if entry.id=='scribeswell' else entry.id in admitted)]
