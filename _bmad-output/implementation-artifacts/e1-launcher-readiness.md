# E1-LAUNCHER investigation and readiness — 2026-10-28

Spec: [current app navigation](spec-1-12-e1-launcher-current-app-navigation.md).
Authority: the existing [admission/discovery contract](../../platform/docs/architecture/contracts/application-admission-and-discovery.md),
especially its canonical capability-scope refinement; E1-LAUNCHER's actual criteria in
`_bmad-output/planning-artifacts/epics.md`, not only its sprint title.

Planning baseline is `a266f9815c74bf189b560c7e6c8c14c8c3fb47ef` on `main`.
The inherited dirty tree and concurrent owner work are expressly preserved. The user
authorized continuation from the handoff through E1, beginning with launcher planning.
This continues that shared workspace; no stash, reset, stage or commit is authorized.
Capture scoped source hashes before implementation because HEAD alone cannot bind
uncommitted predecessor bytes. Planning changes only this record, its spec and narrow
handoff/tracker annotations. Do not replace existing documents wholesale.

## Completed continuity

E1-WRITE is done; its tracker remains review for the accepted epic gate. The final
`proof-Kcbud1` evidence records139 tests/50subtests per generated target,50native checks
and13packaging checks; three reviews closed, nothing deferred. This planning phase
does not rerun or enlarge those claims. Preserve exact-input WRITE replay and KDG's
different first-committed-result semantics. E1-DISCOVERY already supplies the private
Directory-only `/v2/applications` route and its native/database evidence; do not repeat
its implementation or model/BMAD research.

## Findings and selected implementation boundaries

| Area | Existing behavior | Required work/reuse |
| --- | --- | --- |
| Directory | v1 advertises all enabled entries to any valid JWT; invalid authentication becomes anonymous; `/api/apps` exposes unpublished catalogue | New owning HTTP adapter to Access; no import of Access server or database code. Keep catalogue policy here. Remove full-catalogue route rather than invent an administration permission. |
| Access | Directory key policy, canonical sorted unique app/scope rows, 128-app bound, no-store,3s execution/2s provider budget | Existing HTTP integration is sufficient; no Access migration, role/grant change or new capability. Any new synthetic authority uses controlled isolated fixture commands only. |
| Client | Zod/Pydantic mirrors; v1 methods throw generic errors | Add versioned v2 method/model, stable typed errors, abort support and no-store; retain old exports and response shapes. No React dependency in this package. |
| Shared UI | Styled cards, new-tab links, labelled/icon-only trigger and roving keyboard focus; empty list returns null | Reuse styles/control; add visible distinct states and Retry among navigable controls. Add shared session-bound React hook under ui-business, consuming the typed client. |
| Consumers | PtS silently clears failures and uses legacy context; Scribeswell anonymously calls getAllApps and suppresses errors | Adopt shared state handling with current host session. Public reading remains independently usable. Full PtS API/account/resource cutover remains E1-PTS-ADOPT. |
| Generation | Public generator emits health shell only; legacy templates/web is retired | Prove optional neutral launcher composition through current public shell generation, with a create-once host session adapter and explicit test sessions. Do not expose Reference writes, fake runtime authentication or claim REF acceptance. |
| Release | Public `/api/apps` is a TLS, host-release and production-record probe | Replace with safe anonymous `/api/v2/me/apps` status/body checks and update manifests/gateway/probe fixtures together. No live release or certificate operation. |

### Directory and compatibility selections

Implement `GET /api/v2/me/apps` using the owning contract's unchanged AppEntry shape
and closed `protected_access_status` union. Missing Authorization gives empty
`sign_in_required` without contacting Access. A supplied invalid/malformed/expired
bearer is401 `authentication_required`; duplicate Authorization headers fail closed.
Access's account denial is403 `access_denied`, not anonymous/empty success. Dependency
timeout, wrong service credential, malformed upstream envelope, upstream5xx or total
Directory transport failure yields unavailable UI with no links. For v2's recoverable
dependency case use HTTP200 `{apps:[],protected_access_status:"unavailable"}`; typed
HTTP errors retain safe `error`, `error_id`, `details` with no payload echo. The client
maps failures by identifiers/status, never English message matching.

Call only configured Access `/v2/applications` with the supplied exact bearer and a
server-only Directory key. Bound total dependency execution to3s and Directory request
to5s, including response reading/composition; no automatic internal retries or redirects.
Use a bounded response body (64KiB) and validate the canonical128-row envelope, IDs,
unique sorted rows, scope order and UTC observation before composition. Unknown valid
IDs are omitted with selected safe diagnostics; malformed/duplicate/oversized data is
unavailable. Never log bearer/key, payload, upstream response body or exception text.
No shared positive cache. Every route returns private/no-store, including errors.

v1 `/api/me/apps` keeps `{apps,context}` and its old context field types, but filters
through the same current Access response. v1 unavailability is a safe retryable503,
not empty success. Legacy `/api/me/context` remains informational and uses the same
strict current bearer verification; it grants no authority. To preserve legacy PtS
behavior without a second provider roundtrip, parse the selected JWT context claims
only after Access successfully verifies that exact token; validate their types and
never use them for admission or organization selection in v2 consumers. Anonymous
or malformed/missing legacy context remains null/null/empty; malformed informational
claims never create a second authentication decision or500. Legacy verifier/template parity is preserved: new
discovery handling belongs in owner modules, not hand-edited generated Auth files.

Add Leave catalogue metadata with explicit publication configuration, default hidden
until an actually available target is selected; tests deliberately publish its local
synthetic destination. `enabled` means catalogue publication, never admission. Preserve
PtS/Scribeswell configured routes; production URLs follow ADR-0065 (`machon.io`, public
`scribeswell.com`, selected PtS `/pts`) without DNS/hosting work. Validate catalogue
uniqueness/limits and approved HTTP(S) URLs at configuration time; reject credentials,
query/fragment secrets and unsafe schemes, allowing HTTP only for loopback development.
Directory owns settings for new discovery/publication choices in a nongenerated module;
do not hand-edit generated `config.py` or `auth/jwt_optional.py`.

### Session and UI selections

Use explicit loading, complete, sign_in_required, authentication_required and unavailable
states; empty complete shows an honest no-apps message.403 access denial clears links
and explains current access without revealing other accounts. Anonymous sign-in guidance
does not force public readers into authentication. Existing host sign-in routes handle
expired authentication; no new login/SSO subsystem. A missing host sign-in action must
not create a dead button.

Mask previous session results synchronously during rendering; effect cleanup alone
does not prevent a one-frame old-account list. Key each observation to host account
and session generation, cancel superseded requests, and reject late replies even when
transport ignores abort. Same-account token refresh also invalidates the old request.
Retry always uses current host session. On menu reopening/focus return, request fresh
discovery and clear old links while checking; no list is used as cached authority.
Manual Retry is visible for unavailable state; no continuous polling. Enclose client
request/body handling in an8s total budget so transport stalls become actionable.

Preserve existing new-tab links without token/org/form query parameters. Include Retry
in Arrow/Home/End navigation and keep Escape/focus-return/outside-dismissal/Tab behavior.
Handle zero focusable menu entries without modulo-zero or focus traps. Prove44px touch
targets,320px and390px viewports,200% zoom and labelled/icon-only variants. Existing
anonymous-launcher browser oracles conflict with the accepted ADR-0047; characterize
their old behavior and deliberately replace those assertions with policy-correct ones.

### Current generated-shell proof

Add one optional `web.app-launcher.v1` pattern and thin `launcher.directory_origin`
input to the existing recipe, only for the public health-shell profile. Keep ordinary
four-pattern health shells unchanged. Update `recipe.ts`, the owning schema exporter,
pattern catalogue, `src/generate.ts` public dispatch validation and `shell-renderer.ts`
together: recipe validation and public dispatch independently enforce exact pattern
counts. Do not use `renderApplication`, which requires the Auth candidate and rejects
public-shell display_name/local inputs. Existing installer behavior is sufficient;
no installer refactor is needed.
Emit a neutral wrapper/host session adapter seed under current `templates/application/web`;
default host state is anonymous, with no invented user or provider configuration.
Fixture wrapper supplies explicit sessions for browser/state tests; production Auth
binding belongs to E1-REF/A1. Use root workspace dependencies/lock and existing installer
preservation. A second generated target must pass the same behavior, regeneration and
seed/extension protection. Do not claim legacy templates/web updates alone as evidence.
Existing `App.tsx` remains create-once: regeneration preserves its owner edits rather
than promising automatic launcher insertion. Optional output's generated SCAFFOLD.md/
AGENTS guidance must accurately describe the launcher and unresolved Auth binding.

## Verification and custody

Approved Leave run remains `88a737dd-ad7b-429a-a83c-5d103716d659`, DB55582/Auth55581,
with `platform/deployment/environments/leave-local.json` and the existing native guard.
The handoff says stopped; this phase does not claim live inspection. Resume only through
guarded `dev.py up`, never reprepare/reset. Use fresh scratch databases/roles/output on
that topology and recheck target binding before any mutation. Preserve all positive,
negative and failed fixture history. The retained Discovery129-app case is intentionally
invalid; use its separately identified positive source custody from E1-WRITE readiness.
Never read/run/copy/hash KDG's prohibited schema fixture. No production/live adoption.

Use retained executables (repository-relative paths):

- Node `platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node` (confirmed26.11.1).
- Python `platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python` (confirmed3.15.0); it lacks jose/pydantic-settings and is not silently a Directory owner environment.
- uv `platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/uv/uv`; check version before use. Give Directory an independent pinned pyproject/uv.lock, following proven FastAPI/httpx pins, and frozen runtime/image installation. Keep legacy auth test dependencies explicit.
- Existing PtS Python `apps/pts/.local/venv/bin/python` is3.12.3 with Directory's legacy dependencies; suitable only for the recorded prechange characterization, not claimed as target3.15 proof.

Ordered command plan, from repository root; `N` and `D` below mean the exact selected
Node and newly frozen Directory interpreter, never a floating system executable:

1. `D -m pytest services/app-directory/tests/test_launcher.py -q`: observe required
   route/admission/error RED before runtime edits; preserve existing launcher browser
   characterization and trace policy-oracle changes. Deliberately adapt only the
   endpoint-level test in `test_supabase_auth.py` to an Access fixture and malformed
   bearer401; preserve standalone legacy verifier behavior and template byte parity.
2. `D -m pytest services/app-directory/tests -q`; `N --import tsx --test platform/app-directory-client/tests/*.test.ts`;
   shared UI's new package test command. Check Pydantic/Zod/OpenAPI parity and all matrix
   rows, cancellation, deadlines/body bounds and sensitive-error redaction.
3. New `services/app-directory/tests/qualify_launcher.py` against a freshly guarded
   synthetic fixture: real Directory→Access→Auth/PostgreSQL and source-bound packaged
   runtime. Prove account-only/no-membership, two organizations including for-profit,
   entry capability, publication, mixed PtS scopes, revoke/disable/re-enable, invalid
   authentication, service isolation, outage and budget behavior. No new owner migration.
4. With selected Node/npm PATH, `npm run test:browser --workspace pts-web -- launcher.spec.cjs`
   and `npm run test:browser --workspace scribeswell-web -- launcher.spec.cjs reader.spec.cjs account-entry.spec.cjs`;
   run applicable `tests/session.integration.cjs` through its existing owning harness.
   Both desktop/mobile plus targeted race/failure,320px/zoom cases; distinguish fixture
   browser evidence from native service evidence and real-device/Entra qualification.
5. `N --test platform/builder-cli/tests/launcher-generation.test.mjs`, new current-shell
   public proof, schema drift and generator type-check; two real generated targets with
   rendered states and preserved seeds/extensions. Re-run affected public shell/WRITE
   generation regression without relabelling the historical broad-suite timeout.
6. `N node_modules/typescript/bin/tsc --noEmit -p platform/app-directory-client/tsconfig.json`;
   corrected ui-business package check; both consumer builds; affected deployment
   gateway, host, TLS-renewal, frontend-selection and production-record unit suites.
   Exact fixtures are `platform/deployment/tests/{test_gateway.py,gateway_smoke.py,test_host.py,test_tls_renewal.py,test_frontend_selection.py,test_production_record.py}`;
   test_host includes Directory runtime-input requirements.
   Build frozen nonroot Directory image and run its HTTP/probe/caller-boundary checks.
   No deploy, certificate renewal, root npm build claim or broad repository proof.

Retain exact commands/results, source hashes, safe fixture identifiers and requirement
traceability in `apps/leave/docs/testing/e1-launcher-evidence.md`. Complete all three
independent implementation reviews and reverify repairs before spec done/tracker review.

## Checks actually run during planning

- Selected Node version:26.11.1; selected neutral Python:3.15.0.
- `N node_modules/typescript/bin/tsc --noEmit -p platform/app-directory-client/tsconfig.json`: exit0.
- The analogous ui-business check exits1: pre-existing cross-package rootDir TS6059
  errors and missing CSS import declaration TS2882. Include the focused package config/
  declaration correction in this delivery; no passing shared-UI type-check is claimed.
- `apps/pts/.local/venv/bin/python -m pytest services/app-directory/tests/test_supabase_auth.py -q`:
  **14passed**, one upstream TestClient deprecation warning,1.82s, exit0, with sandbox
  escalation. Initial sandbox TestClient stalled after12tests and was interrupted
  normally (exit130); escalation resolved the historical sandbox limitation. This is
  legacy Python3.12 characterization, not new Directory acceptance or target3.15 proof.

These are prerequisite observations, not E1-LAUNCHER acceptance. Initial acceptance
RED and all new runtime/browser/native/image results remain unexecuted.

## Readiness and impacts

No product intent question remains. Dispatch is appropriate: one navigation goal has
coordinated service/client/UI/consumer/generator/release-probe footprint. No production,
irreversible operation or new migration is needed. Isolated fixture writes are later
controlled verification, not permission for retained-data changes.

Scaffold: optional current-shell pattern, adapter, preservation and actual two-target
proof. Shared UI: promote only proven neutral states/session handling in this story.
Agent context: existing root/builder rules suffice; generated guidance references the
owning contract. Documentation: owner docs/changelogs plus Leave evidence/tracking.
ADR: apply existing0031/0032/0046/0047/0053/0065; no accepted ADR edited or new decision
needed. Saving is none; no drafts/business effects are introduced.

Investigation delegated to gpt-6.1-sol/high; actual coordinator model/effort, usage and
model-only elapsed time are unavailable. One read-only investigation agent, no downgrade
or retry. Existing baseline test required one sandbox retry; keep waits separate from
model work. Required checkpoint1 approval has not yet been claimed.

Final read-only feasibility pass confirmed no architecture blocker and corrected the
exact-count generator gates, seed preservation, neutral malformed v1 context, legacy
endpoint oracle and additional release-input fixture above. No new runtime proof.
