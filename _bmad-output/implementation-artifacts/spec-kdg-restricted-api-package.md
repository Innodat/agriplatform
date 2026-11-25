---
title: 'Restricted KDG API package'
type: 'feature'
created: '2026-11-25'
status: 'done'
route: 'dispatch'
baseline_commit: '94c275d3459b454155edbf8e5514f9124598502b'
review_loop_iteration: 0
context:
  - AGENTS.md
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="owner authorized the next KDG production step">

## Intent

Deliver the offline, verifiable KDG Capture API bundle and its non-root launch
image recipe. The first production frontend needs the complete restricted own
and administrator read API, which currently starts only from its source tree.

## Boundaries & Constraints

Use the selected Python 3.15.0, uv 0.13.1 and the existing KDG API lock. Preserve
KDG's current HTTP contract, database role, Access checks and distinct actor-display
authority. Add process liveness at the packaged entry point. Package only the
existing runtime source closure. Qualify offline with synthetic inputs. Initial
provisioning, the production PostgreSQL and private TLS target binding, migrations,
public release registration and live activation remain subsequent steps.

Never read, copy, hash or execute `apps/kdg-capture/migrations/tests/schema_fixture.py`.
The bundle, Docker build context and startup must exclude migration code, operator
tools, credentials, developer dependencies, exports, and unmounted routes.

## I/O & Edge-Case Matrix

| Scenario | Input | Expected behavior |
| --- | --- | --- |
| Offline build | Selected tools, complete frozen cache, fresh output | Verified bundle with source/package digests and preserved owner directories |
| Custody failure | Occupied path, changed artifact or omitted source | Safe refusal and preservation of previous output |
| Packaged start | Explicit complete synthetic configuration with the restricted role and distinct service keys | Liveness returns 200. Anonymous context, own setup and admin history return 401 with private no-store and no upstream I/O |
| Incomplete or broad startup | Missing full runtime value, migrator role, or shared service keys | Fail before serving without logging values |

</frozen-after-approval>

## Code Map

- `apps/kdg-capture/api/runtime.py`, `own_runtime.py`, and `admin_runtime.py` compose
  existing routes. Add an app-owned `api/release_entry.py` that requires the full
  existing runtime configuration and then adds a liveness-only `/health` outside
  the published OpenAPI. Reuse existing role and service-key validators. Preserve
  partial configuration in the existing factory. Close the packaged launch on a
  bad input. Do not add startup connections or touch business route logic.
- Add `apps/kdg-capture/deployment/{package_runtime.py,verify_runtime.py,Dockerfile}`.
  Follow the offline carrier pattern in `services/app-directory/deployment` and
  use the same digest-pinned Bookworm base as Access. Use the KDG owner root and
  uv project `api`. Preserve `owner-code/{api,write-candidate,write-tools}`. The
  verifier checks explicit source inventory, dependency lock, artifact bytes,
  inventoried file modes and bounded symlink targets. Keep output outside git.
  Docker copies only the verified runtime payload, starts the release factory
  as UID 65532, with access logs off, no installer and no health calls to owners.
- The runtime closure is API `admin_runtime`, `capture_commands`, `context`, `main`,
  `own_runtime`, `questionnaire`, `runtime`, `safe_errors`, and the new entry;
  `write-tools/transaction_context.py`; and write candidates `admin_http`,
  `admin_openapi`, `admin_read`, `audit_display`, `audit_display_http`,
  `audit_display_openapi`, `audit_http`, `audit_openapi`, `audit_read`,
  `capture_create`, `capture_create_handler`, `capture_edit`,
  `capture_edit_handler`, `capture_history`, `capture_read`, `create_http`,
  `create_openapi`, `edit_context`, `edit_context_http`, `edit_context_openapi`,
  `edit_http`, `edit_openapi`, `history_http`, `history_openapi`,
  `identity_actor_display`, `operation_outcomes`, `operation_recovery`,
  `own_observation_openapi`, `provision`, `provision_http`, `provision_openapi`,
  `read_http`, `read_openapi`, `recovery_http`, `recovery_openapi`.
- Reuse selected tools from
  `platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload`
  and retained `platform/deployment/.local/python-baseline-qualification/cache`.
  Build and verify one isolated offline bundle. Reuse the pinned base only if
  available locally and verify actual container launch on an isolated network
  if available within the execution environment. Keep the installed bundle
  process smoke as evidence even if a container check cannot run.

## Tasks & Acceptance

- [x] Observe a focused acceptance failure for the missing packaged entry point.
  Add complete-config, liveness, bearer-boundary and failure checks.
- [x] Package and independently verify the exact runtime inventory and pinned
  dependencies. Exercise tamper and occupied-output refusal.
- [x] Launch from packaged files only with synthetic inputs. Verify default
  release checks and existing KDG configured API tests remain green.

## Implementation Notes

Selected implementation model GPT-6.2 Sol High. Reused the platform's pinned
Bookworm carrier, frozen installer workflow and verified-runtime layout. KDG
owns the explicit sibling source inventory and complete configuration checks.
The package uses the existing protected endpoints. Its liveness endpoint is for
the process supervisor. The current target accepts synthetic loopback URLs, and
the production database and service trust binding remain separate release work.

Scaffold consumes the existing offline carrier pattern. The release entry has no
UI surface, and existing agent ownership rules apply. The API runbook documents
packaging and verification. The current release recovery ADR governs the next
migration and activation steps.

## Review Triage Log

| Finding | Verdict and evidence | Disposition |
| --- | --- | --- |
| Blind, private Access and Identity roots are unavailable to the packaged launcher | Medium. The existing HTTPX clients ignore ambient CA settings, and the hosted fixture supplies a private trust context explicitly. | Production target binding |
| Blind, a metadata-only carrier passed structural verification | Medium. The synthetic custody fixture has only dependency metadata and a stub Python binary. The final image must exercise its relocated runtime as the service user. | Patch |
| Edge, a regenerated manifest may hide altered runtime files | Medium. The in-context inventory checks internal consistency and the lock checks distribution identities. The prepared bundle proof anchors the manifest independently, and the image adds a relocated launch import check. | Patch the build probe and record provenance bounds |
| Edge, copied source binding and payload may be replaced together | Medium for image builds that skip independent source verification. The standalone verifier compares the binding and owner payload against the checkout. The Docker step uses the already verified context. | Document the required independent source check and retain the manifest digest |
| Edge, a symlink may leave its runtime directory and reenter | Medium. Checking only the final resolved path accepts a reference that depends on the pre-copy directory layout. | Patch |
| Edge, matching-version CPython may need its original prefix | Medium. The version probe runs the original binary and cannot establish relocation. | Patch with final-image import check |
| Edge, failed rename can strand the reserved destination | Medium for a reported rename failure. Remove the reservation on failure. Abrupt process loss leaves a visible empty path and fails safe. | Patch |
| Edge, cleanup can report failure after valid publication | Medium. A post-rename cleanup exception suppresses the success report and blocks an ordinary retry. | Patch |
| Verification, stale provenance rejection obscures the independent source digest guard | Medium. Reviewer mutation removed that guard and all original custody tests passed. | Patch |
| Verification, the escape fixture originally pointed at a nonexistent file | Medium. The original assertion could pass solely on strict resolution. | Patched existing target and separate dangling test |
| Verification, name-only dependency comparison survived earlier tests | Medium. An installed package with the same name and a wrong version needs independent comparison. | Patched wrong-version case |
| Verification, matching manifests accepted private file modes | Medium. Synthetic owner and stdlib files set to `0700` or `0600` can prevent the final UID from starting. | Patch |
| Coordinator, isolated Python cannot start the package CLI | Medium. `python3 -I -B ... --help` reproduced a missing sibling verifier import. | Patch and verify the isolated entry |

## Verification

- Run focused tests for packaged startup and bundle custody, followed by the
  actual frozen offline package command and a process smoke with the packaged
  interpreter. Record commands, safe results and source provenance.
- Run the related KDG context, configured own and admin suites and default
  `python3 -B platform/deployment/release.py check`.

The first packaged entry test failed at the absent `release_entry` module.
The review controls then reproduced six custody failures before repair.
The final configured API and package run passed 187 tests using
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 services/access/.venv/bin/python -I -B -m pytest
-q -p no:cacheprovider` on `test_context_api.py`, `test_configured_context.py`,
`test_configured_own.py`, `test_configured_admin.py`, `test_release_entry.py` and
`test_release_package.py` under `apps/kdg-capture/tests`. It includes 25 focused
custody cases. The configured OpenAPI check, default manifest check, and Supabase
composition dry run passed.

The documented isolated `package_runtime.py` and `verify_runtime.py` commands
passed against the retained frozen cache. The final bundle binds 45 runtime
sources and 20 installed distributions. Its packaged-only loopback process
made zero upstream connections and refused missing settings, a migrator role and
a shared caller key. The cached digest-pinned image built with networking disabled.
It launched as UID 65532 with a read-only filesystem and no network, returned
200 for `/health` and 401 with `private, no-store` for all three protected probes,
and exited normally under SIGTERM. The proof container and its image tag were
removed. The final bundle and the initial source binding and receipts are retained.

[Final bundle provenance](../../.local/kdg-api-package/proof.final.4A5zjA/context/runtime-bundle/provenance.json) ·
[Packaged process proof](../../.local/kdg-api-package/proof.final.4A5zjA/process-smoke.json) ·
[Docker proof](../../.local/kdg-api-package/proof.final.4A5zjA/container/result.json) ·
[Superseded bundle cleanup](../../.local/kdg-api-package/proof.final.4A5zjA/cleanup.json).
