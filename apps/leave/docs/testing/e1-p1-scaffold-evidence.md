# E1-P1 public application scaffold evidence

2026-10-26. Implementation and actual public-output qualification passed; internal
review is complete. This is the runnable health-shell prerequisite, not the Leave
authenticated journey or whole-epic acceptance.

The existing builder already supplied candidate renderers, locked runtime proof and
preserving installation. E1-P1 adds the documented normal generate command and an
explicit four-pattern public shell composition. Auth/service compositions remain
candidates; public generation checks the catalogue's shell-only qualification scope.
The mutable generation contract explains this bounded refinement. No accepted ADR
was edited, and no application admission is inferred from a running shell.

## Acceptance and commands

| Criterion | Evidence |
| --- | --- |
| Initial failing acceptance | Missing src/generate.ts observed by the implementation agent before adding the public command |
| Public deterministic output | Actual CLI generated27 files twice; sources and ownership manifest matched byte-for-byte |
| Existing docs and custom code | Public check writes nothing; initial generation preserves root/docs bytes; regeneration preserves edited owner seeds and imported extensions, including after source disappearance |
| Safe rejected inputs | Focused tests cover malformed/unsupported recipes, exact safe URL errors, unknown/mixed flags, foreign/escaping/symlink outputs, managed drift and initial collisions |
| Actual documentation-only Leave target | `node platform/builder-cli/src/generate.ts --config .local/leave-p1-20261026/leave-preflight.json --output apps/leave --check` passed with Leave's own features.md authority; no Leave output installed |
| Locked runnable output | Public proof extended a copied root npm lock, ordinary offline npm-ci, independent uv lock/frozen wheel-only API install,7 real-loopback API tests, client tests, type-check/build |
| Startup/configuration | Generated api/start.py returned actual health200; invalid local config failed with local_config_invalid under ordinary and optimized Python; Vite also rejected it |
| Browser and service isolation | Chromium desktop/mobile shell, keyboard skip/navigation/reload,4 own-API health responses and real outage passed with no unexpected request; owned API/browser/preview cleanup confirmed |
| Controlled migration layout | Empty owner-only migrations/versions layout and release guidance; no business revisions/tables, database runtime dependency or startup migration |

Initial RED was observed with this exact command:

```sh
platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node platform/builder-cli/tests/application-public-generation.test.mjs
```

The first assertion in `public acceptance: read-only preflight, documented owner preservation, deterministic output and regeneration` expected status0 for `--check` and observed status1, with `Cannot find module .../platform/builder-cli/src/generate.ts` (`MODULE_NOT_FOUND`). The direct run reported 1 failed / 2 passed tests. The original log was observed in the session; no retained original log is claimed.

Criterion-to-test traceability in `tests/application-public-generation.test.mjs`:

- Determinism, read-only checking, documentation and seed preservation: `public acceptance: read-only preflight, documented owner preservation, deterministic output and regeneration`.
- Safe invalid inputs and path guards: `public acceptance: unsupported and unsafe input refuses without writes or secret echo` and `invalid local URL validation returns typed failure without throwing`.
- Collision preservation: `public acceptance: collision check leaves prospective output byte-identical`.
- Imported extension maintenance: `public acceptance: imported custom maintenance survives absent source on check and regenerate`.
- Display identity: `public display branding does not rewrite matching dependency identifiers`.
- Documentation-only owner authority: `public generation preserves authority documents inside the matching documentation-only owner`.
- Initial interruption and foreign-journal protection: `public regeneration recovers an interrupted initial installation before its manifest exists`.
- Configuration limits and setup order: `recipe configuration boundaries match the generated runtime proof matrix`; actual API/Vite validation and development/browser behavior are exercised by `configuration-boundaries` and `web-development-journey` in the public proof.

Use selected Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1. The public example's
documented npm generate --check command passed; it left apps/example-shell absent.
The retained execution wrapper `.local/leave-p1-20261026/run-proof.sh` sets exact
existing tools/caches and invokes:

```sh
node platform/builder-cli/scripts/prove-public-application.mjs
```

Final source-bound reviewed proof: `platform/deployment/.local/scaffold-public/proof-shAWpc`.
All28 commands met their expected result (the three invalid-config probes deliberately
exit1). The nonsecret machine record in
[evidence/e1-p1-scaffold-20261026.json](evidence/e1-p1-scaffold-20261026.json) retains
source/tool/generated-file identities, commands, log digests and browser cleanup.
No dependencies were installed in the checkout. npm12's existing script policy was
retained; no new lifecycle script approval was introduced. The generated API lock
is independently resolved, and the generated web uses a copied root workspace lock.

## Internal review closeout

Three independent reviewers completed review. The initial-install manifest-last crash
now reaches guarded recovery through the public command; live/foreign/unknown pending
states refuse without mutation. A real initial SIGKILL fixture verifies this path.
Public acceptance children have a30s deadline. All53 affected tests passed.

The final runtime proof adds10 boundary cases against actual recipe/API/Vite validators,
including supported localhost, min/max ports, equal ports, malformed JSON, missing/extra
keys and invalid types. It starts the generated api/start.py and actual npm run dev using
emitted local.json; configured /api/health forwarding, brand and document title passed
on desktop/mobile. Built-browser brand verification also passed. Both journeys confirm
owned API/browser/server cleanup with no forced termination. The imported proof process
runner and dependency qualifier now participate in source binding. Setup guidance orders
owner install/export and client generation before type-check/build. Early preflight
retention wording and exact initial RED/test traceability are corrected.

The optional suggestion to add path-valued collision diagnostics was rejected: stable
scaffold_conflict already reports the required condition without payload echo. No new
error wire contract was required. The machine record preserves the initial phase and
binds final reviewed sources, outputs, commands and evidence separately in review_followup.

## Limits and retained failures

The whole builder suite was interrupted after stalling (exit130); it is not qualified.
The final reviewed focused affected suites passed53tests in45.063s (the earlier pre-review run passed51 in54.267s). Type-check/schema checks
and KDG Auth/write/database parity passed. Generated actual runtime has separate
evidence. Interrupted test fixtures remain retained rather than deleting uncertain
shared-worktree material. Some sandbox attempts returned EPERM for child spawning;
permitted child-process runs are recorded separately.

Initial proof MXBjEI safely refused the selected browser's alternate vendor version
prefix; the harness now recognizes the observed Google Chrome for Testing identity.
TDOQA2 and NyRD4G passed all runtime stages but failed their final source-drift guard
because implementation edits were still in progress; they are not complete passes.
Y0fTkc passed the initial source-bound harness. Review then exposed missing dev-proxy/recovery evidence; shAWpc passed the expanded final harness on the patched sources. After successful tool/cache preflight, all created failed proof directories remain. Tool/cache refusals before proof creation produce no retained proof artifact.

This qualifies the selected Linux runtime and Chromium engine/emulated viewports.
It does not qualify other host/tool/browser/device combinations, real Entra, Auth,
Access, PostgreSQL/release behavior or a deployed application. The existing full
Scribeswell qualification gap from E1-ENV remains separately tracked.

## Impact decisions

Scaffold: extend existing recipe/renderer/installer owners and add public shell proof;
no second environment or preservation engine. Shared UI: reuse neutral shell only.
Agent context: generated owner guidance cites authoritative sources and repository
rules with actual commands. Documentation: builder runbook/example/changelog, mutable
contract and this evidence. ADRs: unchanged. No real tenant data/grants/provider change,
application migration, deployment, commit or remote action occurred.
