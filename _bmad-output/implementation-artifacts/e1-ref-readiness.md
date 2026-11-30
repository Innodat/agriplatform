# E1-REF readiness — 2026-10-28

Authority: E1-REF in the approved epics/source map, the maintained-application
boundary in `platform/docs/architecture/contracts/platform-verification-app.md`, and
the concrete approved `generated-owned-write-reference.md`. The latter's 2026-10-28
wire supersedes historical `/examples`, Unicode120 and run_id examples: consume
`/v1/organizations/{org_id}/records`, exact ASCII1–80 label, scoped operation UUID,
flat compact receipt, current Access and server attribution. No backend redesign.

## Continuity and scope

Launcher spec1-12 is done, tracker review; three independent reviews closed, six
findings repaired, none deferred. WRITE spec1-11 is done with two generated targets,
139tests/50subtests each, native50 and packaging13 in proof-Kcbud1. These are predecessor
claims with their recorded source custody, not REF browser evidence. The next source-map
leaf is REF1.13, depending on WRITE/ACCESS-B/P1. Historical prose placing PtS/hosted
checks earlier does not change the reconciled leaf dependencies.

No maintained apps/reference exists. Build that one application and a fresh generated
CI test artifact with the same templates/scenarios; VERIFY later hosts the same source.
No autosave/editor/draft/submission, employment requirement, product test proxy,
privileged test runner or hosted publication. No new Access grant/capability contract.

Current canonical planning baseline is 00c087ac655e10218f82b8c20fe12b390522e828 on main;
another owner advanced HEAD during launcher work. Preserve all inherited dirty changes.
The scoped preimplementation checkpoint is
`platform/deployment/.local/e1-ref-coordinator/preimplementation-source-hashes.json`
(533 source inputs); it is distinct from launcher history. All533 byte preimages were
recovered from matching qualified copies/current unchanged sources and exact verified
Reference-workspace reversals; custody is in preimplementation-byte-custody.json.
Implementation dispatch captured later HEAD5f995f437dc4bcc3d5de66dc5bd0db8a9479ed02
after another KDG-owner commit. Neither commit was made by this workflow. Never
stage/reset/commit.

## Selected technical composition

Extend the existing bounded Reference owned-write profile, retaining the ordinary
six-pattern backend unchanged. Add opt-in `web.reference-records.v1` together with
existing `auth.organization-account.fixed.v1`; optional `web.app-launcher.v1` composes
only with its existing validated launcher origin. Enforce exact8/9pattern composition
in recipe validation and public dispatch. The profile remains Reference-specific,
not a generic CRUD/schema-driven UI. Recipes carry choices/references, no DTO/DDL,
grants, credentials or runtime workflow. Qualify only after real generated proof;
use an internal bootstrap harness for candidate proof, no public bypass switch.

Use `src/auth-pattern.ts::renderAuthPattern()` and its managed lifecycle and tests.
Reference's owner session adapter drives that lifecycle through the ordinary Supabase
SDK, with normal password sign-in for pre-provisioned local synthetic accounts. No
test-token/login route or new authentication subsystem. Public runtime configuration
is explicit `VITE_REFERENCE_AUTH_URL`/`VITE_REFERENCE_AUTH_ANON_KEY`, with a dedicated
`reference.auth.v1` storage namespace; missing/invalid configuration is visible and
never falls back to a real provider. Service/fingerprint/migration credentials remain
server-only. Wire the shared launcher to the actual current SDK session. Reuse the
existing lifecycle's execution lease/current checks; do not publish bearer leases in
React state or persistence. Owner UI/entry policy stays in owner seeds, neutral lifecycle
behavior stays in its existing template. Avoid changing shared Auth lifecycle unless a
demonstrated gap requires it; any such change must preserve existing managed parity.

Add Reference-owned `GET /v1/me/organizations` with optional canonical cursor only.
Forward current exact bearer plus server-only Reference key to existing Access
`GET /v2/organizations?application=reference&page_size=100[&cursor=...]`.
Use bounded3second transport/body handling, 64KiB response, closed DTOs, canonical UUID,
membership/cursor validation, no redirects/retries or positive cache. Keep fixed app
selection server-side; reject duplicate/unknown query fields and duplicate/malformed
Authorization. Preserve Access401/403/identity-setup distinctions and safe503 outage;
never branch on English errors or log exception/payload text. OpenAPI-derived TypeScript
types plus a thin runtime-validating bounded/cancellable client cover entry/create/read/
operation lookup. API runtime packages must include the new owner modules via generator
composition, not edits to generated bundle contents.

The browser chooses only a currently listed organization and handles cursor pagination,
empty success, denial, authentication expiry and unavailable with useful Retry/sign-in.
Each business call independently rechecks authority. On account/token/org transition,
mask records and pending results immediately, cancel superseded work and reject late
responses. Keep all business HTTP on the owner API; Supabase browser traffic is Auth only.
No universal organization picker exists; keep this small consumer picker owner-owned.

Create example is an explicit initial create, not an autosaved draft or Submit. Validate
the exact approved label without trimming. Capture one operation UUID and immutable
accepted label before dispatch. Unknown/lost response keeps that pair, offers explicit
Check result/Retry and never creates a replacement operation or allows changed input
under its pending key. Lookup202 means unresolved, not rollback. Once committed, later
authorized read shows exact label plus actor/time attribution. No read data is derived
from create authority. Same-scope replay returns the original receipt; changed payload
is rejected by the existing backend. Session/org changes clear visible input/results;
no reload/unsent-input survival guarantee is introduced. Persisting new drafts is outside
this story. Use shared visual tokens, labels, keyboard/status/focus and narrow/zoom tests.

Directory gets Reference presentation metadata with `APP_URL_REFERENCE` and
`APP_PUBLISH_REFERENCE`, default hidden until an actual target is explicitly published.
Reference requires current explicit entry authority like any organization application;
never infer internal access from a fixture label/employment/email. Native tests publish
only the local synthetic target. Public host/production routes and actual deployment
configuration remain unchanged.

## Fixture and proof custody

Approved run remains88a737dd-ad7b-429a-a83c-5d103716d659, target
`platform/deployment/environments/leave-local.json`, DB55582/Auth55581, currently running.
Use `services/access/tests/identity_native_guard.py` before any fixture mutation.
Do not reset/reprepare or remove retained networks. Never read/run/copy/hash
`apps/kdg-capture/migrations/tests/schema_fixture.py`.

Add a narrow REF runner, not a weakened WRITE guard. Its output is a fresh
`platform/deployment/.local/e1-ref/proof-*` with private0700/0600 custody. Load explicit
protected fixture references, validate exact approved target/source, and clone positive
People DB `pep_88a737ddad7b_637fdaa0` to a fresh `ref_88a737ddad7b_<suffix>` database.
The positive source pointer is `.local/e1-people-20261027/positive-people-private/fixture.json`;
Auth/cohort sources are under
`.local/leave-discovery-20261027/qualified-v3/review-v1-positive/`.
Do not dump their contents. The separate129app negative fixture is not a positive source.
Provision only fresh-clone synthetic Reference fixtures through protected owner commands,
retaining receipts; reuse exact role custody and controlled migration coordinator.
No mutation of source/retained WRITE/LAUNCHER environments or live grants. Reference needs
no People tables or employment data. Preserve two organizations including for-profit,
allowed/read-only/create-only/denied identities and independent scoped capabilities.

The runner starts actual Access/Directory/Reference processes on fresh loopback ports
with restricted runtime credentials. Browser enters the real synthetic password through
the normal UI and provider; no injected successful SDK session or Access response counts
as native proof. Reuse real provider password flow already proven in
`scripts/owned_write_native_fixture.py:140`. Share reusable browser assertions between
maintained owner and fresh regenerated target. Use an actual forwarding fault proxy to
drop a committed POST response, then resolve the same operation through real API/DB.
Prove one effect and exact stored input with fresh restricted-role observations.
Known-denied, disable/revoke, malformed/error/outage, other-org IDs and response races
remain isolated scenarios. Never report mocked frontend fixtures as native authorization.

Reuse WRITE's deeper SQL/transaction/role/migration recovery evidence with source hashes;
do not rerun all destructive foundation tests against maintained sources. Run affected
generated backend tests and regression proof if shared backend source changes. Bind
before/after source, independent owner lock, API exports/client, selected tools and package
provenance; native/source hash drift requires the relevant recheck. Package the app with
existing nonroot runtime/migration mechanisms and verify new module inclusion. Do not
parallelize heavy browser/native/image jobs with short startup budgets. Retain failed
attempts and normal/forced shutdown evidence.

## Executables and ordered verification

Use retained Node26.11.1 at
`platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node`;
npm12.2.0 and uv0.13.1 under
`platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/`.
Python3.15 fixture tool is
`platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`.
Directory has its own frozen `services/app-directory/.venv`. New maintained API owns
its independent pyproject/uv.lock/environment. Root npm workspace/lock owns web deps;
never create a nested lock or run a destructive root install over concurrent owners.
Extend a copied root lock offline for generated proof, as existing public proof does.

1. Observe new REF acceptance failure before user-visible/API edits; focused adapter,
   session/operation, schema/composition tests supply inner TDD. Record actual RED.
2. Focused generated backend/entry client/Auth/recipe tests; source/template parity,
   `src/export-schema.ts --check`, generated `api:check`, builder/app/client type checks.
3. Actual maintained and fresh generated installs, API export/client generation, builds,
   regeneration preserving seeds/extensions and refusing modified managed code.
4. Native browser/API/Auth/Access/PostgreSQL journeys, desktop390/320/zoom/keyboard,
   exact input/readback, safe operation recovery and current-access failures.
5. App runtime/migration package proof; affected Directory tests/image if its source
   changes; affected shell/WRITE/launcher regression. No repository-wide verification.
6. Requirement-to-test traceability, final source reconciliation and three independent
   implementation reviews before spec done/tracker review.

## Readiness decision and impacts

No user-visible intent gap remains; technical selections above resolve implementation
choices. Reversible app/template/fixture work is authorized by continuing E1. No hosted
activation, provider configuration, production mutation or retained reset is needed.
Scaffold: qualify bounded authenticated Reference composition and prove fresh output.
Shared UI: reuse launcher/tokens; owner forms stay local unless demonstrably neutral.
Agent context: generated guidance and app ownership references, no root rules change.
Docs: owner/setup/proof commands and evidence/handoff/tracker. ADR: existing accepted
decisions suffice; no new or edited accepted ADR. Saving: explicit initial create only.

Investigation used two read-only gpt-6.1-sol/high agents; actual model usage/model-only
elapsed time unavailable. No tests/install/native mutations occurred during investigation.
