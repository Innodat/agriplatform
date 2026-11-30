---
title: 'E1-WRITE: Prove safe owned writes for generated backends'
type: feature
created: '2026-10-28'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: 7eb27133a887b481e84b0c2f2ce2de5c5c112e55
story_key: 1-11-e1-write-prove-safe-owned-writes-for-generated-backends
context:
  - '{project-root}/platform/docs/architecture/contracts/generated-owned-write-reference.md'
  - '{project-root}/_bmad-output/implementation-artifacts/e1-write-readiness.md'
---

<frozen-after-approval reason="human-owned delivery intent">

## Intent

Prove one generated organization-scoped create/read backend with current Access HTTP,
restricted PostgreSQL, verified attribution and recoverable atomic operation outcomes.
Promote only the neutral mechanisms actually exercised; E1-REF adds the browser journey.

## Boundaries & Constraints

Follow the linked contract: isolated `reference` application, bounded label resource,
exact-input retries and retained compact receipts. Preserve KDG first-committed-result
behavior and owner boundaries; copy neutral helpers, never another owner's server.

Use existing pins and guarded fresh Leave-topology fixtures. Preserve concurrent work,
history and retained fixtures. No commits/pushes, production/live operations, customer
imports, fixture resets, shared runtime engine, mutable CRUD, Leave domain or frontend
implementation. Controlled migrations remain separate from runtime.

## I/O & Edge-Case Matrix

| Scenario | Required behavior |
| --- | --- |
| Authorized create/read | Attributed row and compact receipt commit together. |
| Identical/concurrent retry; lost response | One effect; recover original receipt. |
| Changed label under committed ID |409 operation_payload_mismatch. |
| Absent/unsupported outcome; missing key | Unresolved/unavailable, never assumed rollback. |
| Denied/outage/foreign scope | No disclosure or mutation. |
| Precommit failure/late acknowledgement | Atomic rollback or truthful uncertainty. |

</frozen-after-approval>

## Code Map

- `platform/builder-cli/templates/application/write-tools/`: reuse promoted transaction/context/lock and tests.
- `platform/builder-cli/examples/owned-service/`: reuse fingerprint and atomic sample techniques, not older duplicate transaction code.
- `platform/builder-cli/src/`: reuse installer/service PostgreSQL packaging; public application currently health-only.
- `services/access/caller_policy.py`: Reference permissions exist; POST /v2/check supplies authority. Readiness records KDG comparison and completed People continuity.

## Tasks & Acceptance

**Execution:**

Paths below are relative to `platform/builder-cli/`, except Leave evidence.

- [x] `tests/owned-write-generation.test.mjs`, `scripts/prove-owned-write.mjs` -- observe absent profile/API acceptance RED before implementation.
- [x] `src/{recipe,generate,owned-write-renderer}.ts`, `schema/{scaffold-v1,patterns-v1}.json`, `examples/owned-write-reference.json` -- add bounded opt-in profile through existing installer.
- [x] `templates/application/owned-write/` -- emit contracts, Access adapter, repository, migrations, pins, packaging and tests; owner policy is seeded, neutral helpers managed.
- [x] `templates/application/write-tools/command_fingerprint.py` and tests -- promote proven comparison helper/vectors; preserve KDG parity.
- [x] `templates/application/owned-write/tests/test_owned_write.py`, `scripts/owned_write_native_fixture.py` -- prove linked contract on two generated targets with real HTTP/PostgreSQL and regeneration.
- [x] `README.md`, `CHANGELOG.md`, `package.json`, generated AGENTS and `apps/leave/docs/testing/e1-write-evidence.md` -- record results, traceability, impacts and evidenced tracker/checkpoint state.

**Acceptance Criteria:**

- Given two organizations including for-profit and synthetic callers, when generated create/read/recovery uses real Access, then exact capabilities, projections and actor/UTC attribution pass without employment requirements.
- Given concurrent retries and injected commit/response failures, when resolving operations, then atomicity, changed-input rejection and truthful uncertainty hold with safe diagnostics.
- Given restricted runtime credentials, when foreign/missing scope, account receipt isolation, pool reuse, DDL and cross-owner access are tested, then database enforcement prevents disclosure/effects/context leaks.
- Given clean/previous/repeat/failed migrations, when controlled release runs, then prior consumers remain compatible, failure blocks activation and forward recovery succeeds.
- Given passing API/database evidence, when a second target is regenerated, then the same contract passes and extensions/manual-edit protection survive; three independent reviews and repairs close before completion.

## Implementation Notes

Checkpoint 1 approved by the user on 2026-10-28 with explicit instruction to
implement in this session. Frozen intent preserved. Resume HEAD is
`856ec0eb58df952813098fa4056bce4d7442121a`; original investigation baseline retained.
Concurrent tracked/untracked work remains preserved; no staging/commits authorized.
Implementation dispatch selected `gpt-6.1-sol`, effort `high`; coordinator actual
model/effort and usage are not exposed. No retries at dispatch.

### Resume after interruption — 2026-10-28

The initial implementation agent ended when the turn was interrupted; authored source
is retained. It reported observed RED (`recipe_invalid`), then two generation tests,
TypeScript checking and 41 generated runtime tests passing. These are agent-reported
interim results, not final coordinator acceptance. Inspect/re-run exact current source.
New async psycopg adapter avoids adding greenlet and reuses canonical context/lock keys;
native proof and delivery evidence remain incomplete. Native proof scripts are drafted.
Parent is resuming the existing approved Leave run through the guarded `dev.py up`,
using retained Supabase from toolchain `ad277eef-a10e-4aac-bb82-5743653fb2e0`.
No preparation/reset is authorized. Earlier bare Supabase version invocation failed
because its telemetry attempted an outside-workspace write; an escalation was aborted.
The guarded wrapper uses existing run-local SUPABASE_HOME and is the supported path.
Use positive fixture `.local/e1-people-20261027/positive-people-private/fixture.json`
and provider source `.local/leave-discovery-20261027/qualified-v3/review-v1-positive/auth-private-current.json`;
never rerun old preparers or use the 129-app rejection source. Existing provider/HTTP
orchestration reference is `.local/e1-people-20261027/prove_people_http.py` (read only).
Replacement dispatch uses the same Sol High settings; one interruption, no downgrade.

### Final implementation proof before independent review — 2026-10-28

Retained current-source proof: `platform/deployment/.local/e1-write/proof-h89DGA/`.
Both generated/regenerated targets preserve owner seeds and imported extensions;
their independent frozen environments each passed137 tests/50 subtests (12.86s and
19.34s). Native real-provider/Access HTTP and restricted PostgreSQL proof passed44
checks. Full builder snapshot105 sources and3 executable hashes stayed stable; native
adapter separately binds22 selected sources. Exact commands/stdout are numbered JSON
records. API guidance and offline OpenAPI request/replay/recovery/error contracts are
now current. Controlled migrations use existing release coordination; no startup
migration or reset was introduced. KDG's default helper policy and first-committed
result behavior remain unchanged; applicable database helper copies were installed
through their preservation script.

Focused type/schema/generation/parity, fingerprint120-test and owner54-test/OpenAPI
checks passed. The sandbox recipe spawn gap was resolved by parent escalation:5 tests
passed. Final custom-extension production packaging passed13checks against the final
second target, including both application-layout images and hardened nonroot runtime.
Evidence is `proof-h89DGA/packaging-1793209125095272205/checks.json`. No independent review has yet been claimed;
parent owns the three required reviews, repair/verification and status transition.
See `apps/leave/docs/testing/e1-write-evidence.md` for complete paths and limitations.
No commits/pushes, retained fixture resets, live/production operations or Leave domain/
browser implementation occurred.

## Spec Change Log

Final bookkeeping corrects the owner-test task path to its implemented template
location; generated copies run under each target's `api/tests/test_owned_write.py`.
Frozen intent and acceptance behavior are unchanged.

### Coordinator task and matrix audit

Inspected the scoped unified diff and exact final numbered outputs: all six matrix
rows have passing generated/native coverage; both targets137 tests/50 subtests,
native44 checks and packaging13 checks. Implementation tasks complete; three-review
closure remains the next gate. Scoped diff export preserves concurrent edits and
excludes prohibited fixture data; no staging. Review diff excludes this claims file
so only the edge-case reviewer receives it, as required by the workflow.

## Review Triage Log

Round 1: all three independent reviewers returned before triage. No layers skipped.
Each row below retains its individual finding; lock reports share one repair group.

| Finding | Verdict | Evidence and route |
| --- | --- | --- |
| Blind B1: session timezone breaks timestamp validation | medium | Confirmed raw `stamp()` emits +02:00 rejected by Receipt UTC validator; no connection timezone pin. Patch: normalize database timestamps to UTC, including retained receipt comparison, and prove a non-UTC session. |
| Edge E1: lock timeout classification | medium | Actual psycopg LockNotAvailable/55P03 subclasses OperationalError, caught before busy handling. Patch: exact timeout classification before broad transport handling with native held-lock evidence. Grouped with V3. |
| Edge E2: packaging writes before boundary check | low | `out.mkdir()` precedes target assertion, so rejected external targets create an output directory. Direct patch: validate before any output mutation, prove invalid-target no-write. |
| Verification V1: exactly-one persisted-effect assertion absent | medium | Pre-verified gap: receipt/status equality and `count>=1` cannot catch extra unreferenced rows on replay. Patch existing native cases with exact row/outcome cardinality assertions. |
| Verification V2: account key uniqueness lacks two-account create coverage | medium | Pre-verified gap: foreign-account SELECT denial cannot catch a primary key omitting account_id. Patch native same-org/same-operation two-authorized-account create/recovery cases. |
| Verification V3: actual lock exception maps to unresolved | medium | Independently confirmed exception hierarchy and existing branch ordering; intended busy branch is unreachable for55P03. Patch, grouped with E1. |

All five repair groups add no public surface or intent choice; existing code/contract
settles each correction. No spec/frozen-intent change or finding deferral is needed.

### Review closure and final verification

All three reviewers rechecked their own findings against repaired source and actual
`proof-Kcbud1` outputs and confirmed closure. Six individual findings/five repair
groups fixed; nothing deferred. Final generated targets each139 tests/50 subtests;
native50 checks; final production packaging13 checks, including the preserved extension.
UTC/non-UTC session behavior, actual held-lock409/no effect/retry, exact persisted
cardinality and two authorized account keys are proved. Target guard regression passed.
Full105-source and executable hashes stayed stable during proof. Packaging evidence:
`proof-Kcbud1/packaging-1793210107461034259/checks.json`.

Post-repair type-check and schema parity passed; focused schema/database/generation/
write-context suite9 tests passed. Existing public application/service generation15
tests passed, alongside the earlier resolved recipe5-test and fingerprint120-test
checks. Complete review evidence is in `e1-write-review-round-1.md`; current delivery
traceability is in `apps/leave/docs/testing/e1-write-evidence.md`.

Guarded `dev.py stop` completed for approved Leave run; a subsequent Docker query
found no matching containers. Volumes, scratch databases, failed attempts and key
custody remain retained; KDG was not stopped/reset. Concurrent HEAD advanced to
`a266f9815c74bf189b560c7e6c8c14c8c3fb47ef` and is preserved. No staging/commits/pushes
or production activation by this workflow. User's explicit no-commit boundary
supersedes step05's generic commit instruction. Broad-builder timeout remains a
reported limitation; no root-wide verification claimed.

Selected implementation Sol High, one replacement dispatch and two status recoveries
around pending child tool approval; no model downgrade. Actual model/usage and model-
only elapsed time unavailable. Verification durations are retained in exact outputs.

## Verification

Use Node26.11.1/Python3.15.0/uv0.13.1 and owner pins plus rfc8785==0.1.4.
Run RED, focused tests, generated contracts/native proof, regeneration, affected
builder/types/schema/package/release checks, then independent review. Commands/custody
are in readiness. Broad builder timeout remains; Studies9tests/12subtests pass.
