---
title: 'First KDG production package'
type: 'feature'
created: '2026-11-25'
status: 'done'
route: 'dispatch'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
review_loop_iteration: 0
context:
  - AGENTS.md
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/implementation-readiness.md
  - apps/kdg-capture/docs/shared-platform-handoff.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

## Intent

Prepare the first deployable KDG Capture release for Khula Development Group at
`https://kdg.machon.io`. The owner accepted Chrome DevTools iPhone and Samsung
emulation before release and scheduled the installed-device sessions afterward.
Reuse the qualified `hosted-e1-v1` Identity and Access owner contracts and existing
email-code Auth. The frontend, backend and owned migration need a production
package and a controlled rehearsal before activation.

<frozen-after-approval reason="owner selected the production hostname and authorized the next package work">

## Active increment

Deliver and verify the production frontend artifact on the selected KDG app origin.
Bind the existing production platform Auth origin
`https://gjbsnxmbhxsvcblzgfts.supabase.co`, an explicit organization UUID and
a public publishable or anon Auth key. Preserve same-origin `/api/v1` calls, the
current Afrikaans own capture, and the existing public-only service worker shell.
The API, migration and DNS activation continue as separately rehearsed parts of the
same first release. The disposable device server is a test transport.

</frozen-after-approval>

## Code Map

- `apps/kdg-capture/web/src/local-public-config.ts` and `shell-build.config.ts` own
  explicit build and browser origin checks. Add an exact release input for the
  selected HTTPS origin and the existing Auth public configuration.
- `apps/kdg-capture/api/runtime.py` composes the ordinary own and administrator API.
  Package it with restricted production credentials and private Access/Identity
  connections. The synthetic device relay belongs to the test environment.
- `apps/kdg-capture/migrations/policy.py` and `alembic.ini` govern the owned schema.
  The existing policy refuses production. Qualify an explicit KDG owner migration
  group and deliberate target binding using the platform coordinator.
- `platform/deployment/release.py`, `registry.json`, gateway rendering and the
  existing publisher own artifact inventory and coordinated activation. Add KDG
  through the existing release workflow while preserving existing app manifests.

### Frontend package implementation

- `apps/kdg-capture/web/src/local-public-config.ts` admits a closed production
  profile only at the exact app origin and selected Auth origin. Use existing
  public-key and UUID validators. Bind mode explicitly in `shell-build.config.ts`
  using a dedicated production JSON input. Preserve current local build input and
  reject combined inputs, foreign origins and unrecognized or private fields.
  The legacy anon path admits the structure of a signed HS256 JWT. The live
  release verifies key validity with Auth. [Supabase legacy API keys](https://supabase.com/docs/guides/self-hosting/self-hosted-auth-keys).
- `apps/kdg-capture/web/package.json` and the root workspace lock own dependencies.
  Use the qualified pins used by Leave and KDG's browser proofs: Node 26.11.1,
  npm 12.2.0, React/React DOM 19.3.0, Supabase JS 2.117.3, Vite 8.3.4,
  plugin React 6.1.2, TypeScript 7.0.2, matching locked type dependencies.
  Preserve preexisting root manifest and lock changes. A root workspace import
  is the package authority under the KDG architecture spine.
- Provide a KDG-owned production build command that writes a selected new output
  directory and records artifact hashes and public configuration identity. Reuse
  the shell emission plugin and root-relative app API. The build must not emit
  API credentials, local fixture addresses, or assign a release revision for a
  dirty source build. Keep publisher and live activation work with the release owner.
- Start with an observed failing positive production-origin assertion in
  `web/tests/local-public-config.test.mjs`. Keep all local and device tests. Exercise
  an actual Vite build, verify emitted PWA assets and close the app at a foreign
  origin. Use placeholder public inputs in any locally built artifact. Retain
  scoped verification in evidence. Avoid broad repository installs or outputs.

## Tasks & Acceptance

- [x] Add explicit production build and browser input policy with negative tests.
- [x] Add the pinned KDG workspace dependencies and produce a build on the normal
  package entry point. Verify the output and preserve the default release paths.
- [x] Verify the production frontend with synthetic public inputs, exact trusted
  origin and same-origin protected API path. Preserve existing browser contracts.

## Verification

### Frontend acceptance

- Given the selected release input, the built app starts on `kdg.machon.io` and
  binds only the selected Auth and same-origin protected KDG API. A mismatched
  build origin stays closed and anonymous `/api/v1/context` returns 401.

### Release acceptance still open

- Given an isolated rehearsal of the production owner profile, the controlled KDG
  migration reaches its expected head. Failure blocks activation and leaves
  recorded outcomes and a recovery path. The restricted API cannot migrate.
- Given approved explicit Khula membership and grants, the bound release proves
  emailed-code own and administrator entry, capture, sync, original actor audit
  and current grant revocation against synthetic observations.

## Implementation Notes

Baseline `RELEASE_PROFILE=kdg python3 -B platform/deployment/release.py check`
refuses the missing production profile. The default registry check passes. Bind
the actual production host, Supabase Auth project and private KDG database and
credential owners when preparing the release packet. Keep Khula's real child-data
handling and retention policy attached to real-data admission.

The existing capture setup route issues eligibility from already-provisioned child,
assignment and questionnaire records. The hosted-owner proof used fixture-owner seed
data. Qualify the controlled initial KDG setup command under the existing operator
contract before introducing those records to production.

For the API and migration package, reuse the registered platform frozen-bundle
mechanics and qualify an owner-specific invocation against the existing hosted
Access and Identity contracts. The retained hosted fixture uses Access over an
explicit HTTPS trust context for both current authorization and actor display.
The two calls use separate credentials. The release must bind the actual private
service origin and trust chain, the restricted PostgreSQL runtime and migrator
roles, and the verified target database. The generic host runner operates on the
whole registered group. Use the established targeted hosted release approach to
limit migration and activation to KDG and preserve active shared consumers.

## Frontend verification evidence

Completed the frontend increment. The first production release still needs the
owner package, migration rehearsal, initial setup and activation evidence above.

| Command or boundary | Result |
| --- | --- |
| Selected Node 26.11.1 and TypeScript 7.0.2 strict compile of `web/src/local-public-config.ts`, followed by `node --test --test-isolation=none` against the isolated parser suite | Expected RED with 15 passes and the production profile failure. Final GREEN with 33 passes. |
| npm 12.2.0 `ci --workspace apps/kdg-capture/web --include-workspace-root=false --offline --ignore-scripts --no-audit --no-fund` | 44 packages installed in an isolated workspace using the retained package cache. Seventeen KDG entries added to the root lock, and every existing dependency entry retained its resolution. |
| `KDG_CHROMIUM_EXECUTABLE=<selected Chromium> npm run test:production --workspace apps/kdg-capture/web` | Seven checks passed with intercepted synthetic traffic. The anonymous context request received 401. Email-code entry reached the selected organization’s setup boundary and direct `/admin` opened its review route. The foreign origin stayed closed. Verified the nine-file artifact, output path safeguards, bounded inventory, and exact service-worker revision. |
| Selected Node `apps/kdg-capture/web/tests/auth-proof.mjs --unit-only` and `platform/builder-cli/scripts/sync-kdg-auth.mjs --check` | Strict types, 601 tests, and Auth template parity passed. |
| Selected Node `apps/kdg-capture/web/tests/own-shell-proof.mjs`, `own-workspace-proof.mjs --review=afrikaans`, and `local-host-proof.mjs` | Eight offline-shell checks, four mounted Afrikaans checks and ten local-host checks passed. |
| `services/access/.venv/bin/python -I -B -m pytest -q -p no:cacheprovider apps/kdg-capture/tests/test_context_api.py apps/kdg-capture/tests/test_configured_own.py` with plugin autoload disabled | 104 existing API boundary tests passed with synthetic transports, including the real application's anonymous 401. |
| `python3 -B platform/deployment/release.py check`, `python3 -B -m unittest discover -s platform/deployment/tests -p 'test_frontend_*.py'`, selected Node `--test --test-isolation=none platform/deployment/tests/frontend-inputs.test.mjs platform/deployment/tests/release.test.mjs`, and `python3 -B tools/py/run_compose_supabase.py --check-only` | Default registry valid, 23 Python tests and 15 Node tests passed, and composition dry run completed. |

[Production browser receipt](../../.local/kdg-first-production/20261125-frontend-final/result.json) ·
[Artifact manifest](../../.local/kdg-first-production/20261125-frontend-final/package/artifact.json) ·
[98 source bindings](../../.local/kdg-first-production/20261125-frontend-final/source-custody.json) ·
[Disposable install cleanup](../../.local/kdg-first-production/20261125-frontend-final/cleanup.json) ·
[Auth proof](../../platform/deployment/.local/kdg-auth-entry-20261023/auth-50267758-9b2c-4800-8980-33f22f94efdd/result.json) ·
[Parser RED transcript](../../.local/kdg-first-production/20261125-frontend-initial/red-parser.log) ·
[Local host proof](../../platform/deployment/.local/kdg-local-host-20261023/proof-29491102-d911-4cd3-b91c-8a8914373c37/result.json).

Scaffold reuses the adopted browser startup and PWA patterns. Shared UI continues
to use the mounted KDG workspace and its established follow-up. Agent context uses
the existing ownership and verification rules. Documentation adds the workspace
build and readiness record. The existing release recovery ADR governs activation.
The source remains in the working tree because the verified root lock and KDG
browser files include earlier uncommitted work.

## Review Triage Log

| Finding | Verdict and evidence | Route |
| --- | --- | --- |
| Blind, malformed legacy anon input could carry private material | Medium. An isolated synthetic JWT-shaped input with an `sb_secret_` canary entered the produced HTML. Tighten the production structural check and reject unsafe content. | Patch |
| Blind, artifact receipt produced before output safety audit | Medium. The candidate scanner inventoried every regular file. Only the test inspected the contents. | Patch |
| Blind, worker revision used intermediate JavaScript | Medium. The final precache bytes hashed differently after Vite's module-preload rewrite. Public-key rotation did produce a new revision. | Patch |
| Blind, trusted-origin proof blocks the service worker | Maybe-false for a runtime defect. The built precache list is checked and the same shell runs offline in Chromium under the disposable proof. The production transport still needs verifying with worker installation and cache routing. | Deferred to hosted verification |
| Blind, production browser never admitted a signed-in user | Medium. The fixture always returned 401 and could not detect a mismatched runtime organization. | Patch |
| Blind, publication guide omitted `/admin` and route/cache behavior | Medium. Static HTML mapping and protected route priority are needed for direct entry. Existing local host supplies the matching behavior. | Patch |
| Blind, current readiness described frontend build as pending | Low. Updated current evidence and labeled the earlier November checkpoint. | Patch |
| Edge, output normalization with symlink and parent segment | High. A disposable `jump/../occupied` input overwrote a sentinel after raw `mkdir` and normalized subsequent writes selected different directories. | Patch |
| Edge, read size can grow after stat | Medium. Initial stat allowed a later unbounded read. Single handle and a bounded read enforce the configured size limit. | Patch |
| Edge, legacy signature/header could be missing | Medium. The inherited public-only validator checked decoded role and count. The production parser now needs valid nonempty JWT segments. | Patch |
| Edge, wrong-mode test can miss subprocess error | Low. `spawnSync` can return a timeout error with matching captured text, so this negative check must assert the process error too. | Patch |
| Verification, configured organization admission uncovered | Medium. Confirmed the production browser's only context response was 401. The proof adds selected-organization evidence after sign-in. | Patch |
| Verification, no production test for in-app input or alias | Medium. A removed `realpath` constraint would survive the prior suite. | Patch |
| Verification, failed output cleanup uncovered | Medium. Prior negative cases used different paths from the successful build and could miss a retry blocked by abandoned output. | Patch |
