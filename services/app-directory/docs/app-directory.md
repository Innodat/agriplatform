# App Directory Service

**Service:** `services/app-directory`  
**Port (dev):** 8001  
**Architecture:** Cross-app runtime service (not a silo app — shared by all apps)  
**Status:** Current Access-backed discovery (E1-LAUNCHER)

---

## Purpose

Directory owns published application presentation. Access alone owns current admission; Directory intersects its HTTP observation with published catalogue metadata. Frontends use the shared typed client and launcher.

This is a **runtime service** (not a shared package). Apps call it over HTTP — they do not import from it.

---

## API

```
GET /health                → liveness probe
GET /api/me/apps           → current filtered apps, compatible v1 response
GET /api/me/context        → informational legacy context after current verification
GET /api/v2/me/apps        → current published apps + protected_access_status
# /api/apps was removed; unpublished catalogue is never exposed over HTTP.
```

OpenAPI docs: `http://localhost:8001/docs`

### GET /api/me/apps

**Auth:** Optional current bearer, verified by Access. V1 preserves `{apps,context}`;
context is informational JWT data parsed only after that exact bearer succeeds at
Access. Its roles and organization never determine admission. Invalid/malformed bearer
is typed401; account denial403; dependency unavailability503. Anonymous context is
null/null/empty and applications are empty.

### GET /api/v2/me/apps

Returns `{apps,protected_access_status}`. Anonymous is empty `sign_in_required`;
verified successful discovery is `complete` (including an empty list). Dependency,
service-credential, transport or schema failures are empty `unavailable` with Retry.
Supplied invalid/expired bearer is401 `authentication_required`; current account denial
is403 `access_denied`. All routes and errors are private/no-store. No fallback catalogue
or positive grant cache exists. Scribeswell appears only with account-scoped PtS entry
admission; its public reader URL remains independent. Destination APIs recheck authority.

Access `/v2/applications` receives the current bearer and server-only
`DIRECTORY_SERVICE_KEY` at `ACCESS_URL`. The dependency total is3s, Directory request
budget5s,64KiB maximum body,128 canonical unique app rows, UTC RFC3339 observations
and canonical account/organization scope order. No redirects or automatic retries.
Only selected safe diagnostic categories are logged.
When releasing Directory, configure the same dedicated nonempty key in Access and
Directory. Host preflight rejects missing, mismatched or reused service keys before
migrations/activation; anonymous probes alone cannot establish authenticated discovery.

The following is the retained **v1 response shape**, not a grant:

**Response:**
```json
{
  "apps": [
    {
      "id": "scribeswell",
      "name": "Scribeswell",
      "url": "https://scribeswell.example.com",
      "icon": "book-open",
      "description": "Hebrew Bible reader with morphological analysis",
      "enabled": true
    }
  ],
  "context": {
    "org_id": "uuid-here",
    "member_id": 42,
    "roles": ["employee"]
  }
}
```

---

## App catalog

Defined in `catalog.py`. To add a new app:
1. Add an `AppEntry` to `APP_CATALOG` with `enabled=False`.
2. Put new owner configuration in `discovery_config.py`; generated legacy `config.py` is unchanged.
3. Publish only an actually available destination. `enabled` controls publication, never admission. Leave defaults hidden through `APP_PUBLISH_LEAVE=false` and `APP_URL_LEAVE`. URLs require HTTPS or loopback HTTP, with no credentials/query/fragment; IDs are unique and catalogue size bounded.

The maintained internal Reference app uses `APP_PUBLISH_REFERENCE=false` by default
and `APP_URL_REFERENCE` (local default `http://localhost:5198`). Enable publication only
for an available target. Its “Platform verification” entry requires current Reference
entry access; PtS access, employment or a fixture label never grants visibility.
Reference's own API rechecks current organization/capability authority on each action.

---

## Running locally

```bash
cd services/app-directory
cp deployment/runtime.env.example .env # set Access origin and Directory-only service key
uv sync --frozen --python 3.15.0
uv run --frozen uvicorn main:app --reload --port 8001
uv run --frozen pytest tests -q
```

---

## Structure

```
services/app-directory/
├── main.py                 # FastAPI app entry point
├── config.py               # pydantic-settings (reads .env)
├── discovery.py            # bounded Access HTTP adapter and safe error envelope
├── discovery_config.py     # Directory-owned Access/publication configuration
├── catalog.py              # published presentation and current-scope intersection
├── auth/
│   └── jwt_optional.py     # OptionalUser / RequiredUser dependencies
├── routers/
│   └── apps.py             # /v2/me/apps, /me/apps, /me/context
├── schemas/
│   └── app_schemas.py      # compatible v1 DTOs and closed v2 response/error models
├── pyproject.toml          # independently pinned runtime and test dependencies
├── uv.lock
├── .env.example
├── docs/                   # This file
└── CHANGELOG.md
```

---

## Contract alignment

`AppEntry` and `MeContext` are mirrored in:
- **Backend (Pydantic):** `schemas/app_schemas.py`
- **Frontend (Zod):** `platform/app-directory-client/src/schemas.ts`

Keep these in sync. If you change a field, update both.

---

## Silo note

This service lives in `services/` (not `apps/` or `platform/`). It is a **cross-app runtime service** — it has a clear API contract, can be versioned, secured, monitored, and replaced independently. Apps call it over HTTP; they do not import from it at build time.

### Retained legacy verifier and release packaging

The standalone vendored Auth verifier and generated configuration remain byte-compatible
with their templates for supported legacy callers/tests. Directory routes now rely on
Access's current verification rather than this optional verifier. Malformed legacy
informational claims yield null/null/empty context without a second Auth decision.

The production image uses the pinned Python3.15 runtime, independent frozen `uv.lock`
and nonroot uid65532. Build an explicit offline bundle with
`deployment/package_runtime.py --python <selected-python> --uv <selected-uv> --cache
<qualified-cache> --output <new-runtime-bundle>`. Supply that bundle under this owner's
`runtime-bundle` build-context path; Docker verifies source/lock/file provenance before
copying executable artifacts. `deployment/prove_image.py --bundle <bundle>` performs a
local image/probe proof. Never run a migration on startup; this story adds no migrations.

Production catalogue destinations follow ADR-0065: selected PtS `https://machon.io/pts/`
and public `https://scribeswell.com/`; existing environment routes remain configurable.
Gateway/host/TLS/production probes use anonymous `/directory/api/v2/me/apps` and require
exact empty `sign_in_required` output. No live release, provider or DNS work is implied.

Traceability, native fixture custody and executable results:
[Leave launcher evidence](../../../apps/leave/docs/testing/e1-launcher-evidence.md).
The later Reference publication increment is tracked in
[Reference evidence](../../../apps/leave/docs/testing/e1-ref-evidence.md).
