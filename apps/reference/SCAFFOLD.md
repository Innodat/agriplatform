# Reference owned create/read

Bounded opt-in backend under api/; web composes ordinary Auth and owner create/read. No Leave domain or employment requirement. Authority: platform/docs/architecture/contracts/generated-owned-write-reference.md.

From api/: uv lock --python 3.15.0; uv sync --frozen --group test; uv run --frozen pytest; uv run --frozen python export_openapi.py. Keep independent uv.lock. Startup uv run --frozen python start.py never migrates.

Protected setup applies api/tools/prepare_roles.sql and supplies separate runtime/migrator passwords. Nonlogin reference_owner owns schema/objects. Run api/migrate.py with only REFERENCE_MIGRATION_DATABASE_URL as an explicit controlled release before API activation, through platform/deployment/release.py. Migration failure blocks activation; retain attempts and reconcile forward; never downgrade/reset. No production registration follows.

API runtime needs REFERENCE_DATABASE_URL (reference_runtime), REFERENCE_ACCESS_ORIGIN, server-only REFERENCE_SERVICE_KEY, REFERENCE_FINGERPRINT_ACTIVE_KEY_ID and REFERENCE_FINGERPRINT_KEYS (bounded JSON key-ID to canonical base64-encoded32-byte keys). No fallback. Retain every key and receipt for fixture lifetime; exact-input retries reuse operation ID and label. Missing operation lookup is unresolved, never proof of rollback. Unknown metadata/results or missing retained key refuses recovery. Keys remain outside recipes/images/source/logs.

Production packaging from api/: use selected Python3.15.0 package_production.py --python /selected/python --uv /selected/uv0.13.1 --cache /explicit/cache, with explicit --owner-import for extensions. Existing bundle refuses replacement; archive it at a unique retained path before rebuilding after source changes. Both images bind independent pins/lock, migrations and owned API sources. Build deployment/Dockerfile and deployment/Migrations.Dockerfile from containing isolated root; supply runtime secrets only outside images. Controlled migrations remain separate.

Scaffold impact: new bounded opt-in profile and exercised neutral helpers. Shared UI: reuse neutral Auth lifecycle and optional launcher. Agent context: this guidance links accepted safeguards. Documentation: SCAFFOLD and evidence updated. ADR: implements existing decisions; no new ADR. E1-REF owns browser behavior.

Authenticated Reference profile: ordinary Supabase password sign-in uses explicit public VITE_REFERENCE_AUTH_URL and VITE_REFERENCE_AUTH_ANON_KEY, with reference.auth.v1 session storage. Optional VITE_REFERENCE_DIRECTORY_ORIGIN selects a validated Directory origin; publish only the actual available target and allow its explicit frontend CORS origin. Configure the synthetic local provider only for native fixtures. Missing/invalid settings fail visibly; never supply server keys to web configuration. All business requests go through Reference API. GET /v1/me/organizations forwards current bearer plus server-only Reference key to fixed Access discovery; every create/read/lookup independently rechecks authority.

Create example is an explicit initial create, not a draft or Submit. Unknown outcomes retain one exact label and operation UUID in memory. Check result/Retry reuse that operation; unresolved never means rollback. Session/token/account/organization transitions clear visible input/results and cancel superseded work. No reload or unsent-input survival promise. Native REF proves synthetic password sign-in. Hosted Reference delivery remains E1-VERIFY; the actual Leave Entra callback/device journey belongs to E1-A1.

Run web test:reference and test:auth, API pytest, OpenAPI export then api:generate/api:check, type-check/build. Run platform/builder-cli/scripts/prove-reference.mjs with protected fixture references for maintained and fresh generated browser/Auth/API/Access/DB proof. Unit mocks are not native authorization evidence.

Impacts: bounded Reference scaffold composition; shared Auth/launcher reuse with owner-local form/picker; generated owner guidance; setup/proof documentation; existing accepted ADRs suffice. API controlled migrations/package rules above remain binding.
