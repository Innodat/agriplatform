# App Directory Service — CHANGELOG

---

## 2026-10-28 — Internal Reference publication

Add configurable Platform verification presentation for E1-REF, hidden by default.
Explicit publication and current Reference entry access are both required. No grant,
wire-shape, public fallback, migration or live configuration change.

## 2026-10-28 — Current application navigation

Access-backed bounded HTTP discovery, closed v2 states, filtered compatible v1/context,
typed safe errors and private/no-store responses. Remove full-catalogue HTTP exposure;
Leave publication defaults hidden and account-scoped PtS controls Scribeswell visibility.
Add independent frozen Python3.15 packaging and local nonroot image qualification.
No Auth template changes, owner migrations or live activation. See Leave launcher evidence.


## 2026-06-14 — Phase 2: initial build

### Delivered
- FastAPI service scaffolded from `platform/builder-cli/templates/backend/` (vendored).
- `catalog.py`: 5-app catalog (scribeswell enabled; SE/budgeting/school/modelling disabled until live).
- `GET /api/me/apps`: JWT-optional; signed-in → all enabled apps; anonymous → empty list.
- `GET /api/me/context`: resolves org_id, member_id, roles from JWT.
- `GET /api/apps`: full catalog including disabled apps.
- Pydantic schemas: `AppEntry`, `MeContext`, `MeAppsResponse`.
- `docs/app-directory.md`: full service documentation.

### Entitlement rule (Phase 2)
Signed-in → all enabled apps. Extension point documented for Phase 3+ org/role filtering.

### Remaining TODOs
- Populate `.env` with `SUPABASE_JWT_SECRET` + production `APP_URL_*` values.
- Phase 3+: filter `/me/apps` by org entitlement / role / license.
- Phase 3+: gate `GET /apps` behind admin role.
- Phase 3+: add `POST /apps` (admin) to manage catalog dynamically.
