---
title: 'Access A — neutral helpers with preserved owner behavior'
type: 'refactor'
created: '2026-11-15'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/platform/docs/development/bmad-codex-usage.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Generic Access consumers depend on Studies-named infrastructure. This
obscures owner boundaries before proposed performance changes.

**Approach:** Deliver only Slice A of the canonical proposed Access contract: extract
neutral helpers, characterize existing behavior and reconcile active consumers and
source-bound packaging. This record plans execution; the canonical contract owns design.

## Boundaries & Constraints

**Always:** Preserve provider eligibility, fresh authorization, exact bindings, caller
errors, restricted credentials, transaction-local context, deadlines and cancellation.
Keep current private-session/file-cleanup connections separate and unpooled. Preserve
dirty work/index, historical raw evidence, fixtures, release pins and accepted ADRs.

**Never:** Implement pooling B, combined operation C, People adoption/Q1/Q2, dependency
changes, migrations, new authority or endpoints. No performance improvement or
qualification claim, threshold change, commit, push, deployment or production effect.

## I/O & Edge-Case Matrix

| Scenario | Input / state | Expected behavior | Failure handling |
| --- | --- | --- | --- |
| Current provider | Fresh bearer and verified primary account | Same account evidence before SQL | Existing 401/403/503 mapping |
| Expired/interrupted execution | Connect/query/transaction exit or caller cancellation | Same bound, cancellation and timer/close behavior | Preserve propagation and safe caller envelope |
| Scoped SQL | Same account/org and restricted login | Same read-only/GUC/query order and binding | Denial precedes setup disclosure |
| Studies operations | Evidence/setup operation | Same owner SQL and actor handling | Retain IS003/IS006 mappings |
| Source custody | New module graph or old source-bound artifact | Complete active inventories; stale artifact refuses | Never relabel historical proof |

</frozen-after-approval>

## Code Map

- `services/access/studies_identity.py`: move generic failure/deadline to
  `access_errors.py`, verified account/TLS/provider helpers to `account_identity.py`,
  transaction and dedicated adapter/row classes to `database.py`. Keep `bound_actor`,
  `evidence`, `prepare` Studies-specific. Retain a compatibility alias only where an
  active boundary requires it; generic consumers must use neutral imports.
- [Readiness checkpoint](e1-access-a-readiness.md): exact import, packaging, test and
  consuming-fixture map. Use that bounded map during execution. Preserve discovery's
  unexpected-error 500 versus capability unavailable 503, fresh clients and TLS policy.

## Tasks & Acceptance

**Execution:**
- [x] `services/access/tests/test_studies_identity.py` — characterize success,
  execution failure, connect/query/exit cancellation, caller cancellation, expired
  deadlines, exact SQL/GUC order, row cardinality and deadline-timer disposal before
  extraction. Use injected driver doubles for adapter plumbing; record their limits.
- [x] `services/access/studies_identity.py`, new modules and mapped consumers — extract
  without changing observations; focused RED/GREEN for neutral import ownership.
- [x] Mapped deployment/readiness/fixture files and tests — include neutral modules,
  prove omission/staleness refusal and reconcile imports. Preserve old pins.
- [x] `services/access/export_openapi.py` — verify unchanged wire from its exporter;
  generated files are never hand-edited. Run affected HTTP/source checks, then actual
  restricted-role owner/consuming acceptance against new-source synthetic fixtures.
- [x] `services/access/CURRENT-ACCESS.md` and this record — capture commands/results,
  custody, repairs, compatibility and BMAD reviews; audit scoped successful cleanup.

**Acceptance Criteria:**
- Given the existing HTTP/Studies scenarios, when neutral helpers execute, then
  current account/org/caller decisions and safe envelopes remain identical.
- Given cancellation at each characterized phase, when execution ends, then
  cleanup/propagation match the protected original without a retained late timer.
- Given an actual restricted-role consuming proof, when execution and recovery are
  verified, then isolation, revocation and source custody pass; doubles alone do not
  establish PostgreSQL permissions or rollback.
- Given new runtime sources, when packaging/readiness validates them, then all modules
  are included and old artifacts refuse; prior evidence remains unchanged.

## Implementation Notes

2026-11-16 — User approved and continued Access A only. Approved frozen intent is
unchanged; B/C and People Q1/Q2 stay proposed. Implementation evidence/preimages: `.local/e1-access-a/20261116T044803Z`.
Use this frame for command receipts and characterization before/after evidence.
Selected implementation/review configuration: Sol High. Preserve the index and all
unrelated work; review diffs use this immediate source snapshot as well as HEAD.
No application performance experiment is selected. Existing runtime/owner proofs
require a bounded synthetic plan before execution, with retained tooling/dependencies,
actual source/role/recovery witnesses and cleanup custody. Preserve failed fixtures.

2026-11-16 — Implementation checkpoint: original adapter characterization42passed;
neutral ownership RED1failed/43passed, source membership RED5failed/23passed,
complete inventory RED3failed/41passed. Extracted generic helpers into neutral
modules with11 AST definitions matching immediate preimages (generic failure name
only changed); retained Studies SQL wrappers and exact failure alias. Updated active
consumers, TLS diagnostic and complete deployment/readiness/Scribeswell inventories;
corrected the Docker context's preexisting missing file-cleanup source inputs.
Historical five-file baseline now refuses the extracted graph before copies/processes;
its preserved bytes/hashes and all release pins remain unchanged. Focused proof/custody
suite146passed1.04s; affected host HTTP suite359passed9.19s; expanded combined suite
389passed9.13s before the final stronger timer/archive assertions, which passed67
focused tests0.62s; final combined390passed9.60s. OpenAPI exporter `--check`: `openapi_current`. Retained sandbox
TestClient stall interrupted through its own session (exit130); bounded host execution
passed with one existing Starlette/httpx deprecation warning. Commands, logs, source
hashes and body parity are in the implementation frame. Driver doubles establish no
actual PostgreSQL permission/rollback claim. Coordinator still owns native restricted-
role recovery/maintained-fresh consuming proof, formal reviews and terminal cleanup.
Selected implementation model/effort: Sol High; actual routing/usage/elapsed whole-task
coverage remains coordinator-owned. No performance experiment or qualification claim.

2026-11-16 — Coordinator verified the actual diff and all11 implementation receipt
hashes. Current-source correctness `proof-b2RvoT` passes19commands,26native groups and
18browser groups;747source hashes match before/after/current. Native invocation170.113s
includes setup/build/browser/shutdown waits, not model compute or product latency.
Maintained/fresh current authority, read-only, cross-scope refusal, revision/recovery
and actual concurrent snapshot witnesses pass. Provider and packaged Access container
independently inspected stopped/exit0/noOOM/noDead; all23original services still run.
`coordinator-verification.json` maps each matrix row to executed evidence and limits.

The first extra low-level adapter probe retained a real55P03 lock-reacquisition failure:
direct `begin()` had no server SQL timeout, client returned after0.152s, then a1s row
lock wait expired. Lock-holder attribution/eventual rollback was not witnessed. The
preserved adapter explicitly makes no immediate server-rollback promise; no runtime
change or inferred cause follows. Its schema/script/result remain retained. A distinct
new-schema probe through the supported `transaction()` helper witnesses the row lock,
its configured SQL deadline, rollback to prior committed value, bounded lock release
and clean current context:6checks pass (`native-transaction-result.json`). This is
the configured generic helper path, not a shorter bound for every direct consumer.

Actual offline Access packaging and Docker context/unprivileged health/identity pass;
image `sha256:5c885a60c1ab3068753fcb132820b634a4bc2bdcffaab376ed4fb53dd7244d03`.
The coordinator's first standalone verifier omitted -B, adding35bytecode files and
invalidating the sealed inventory. Exact inventory analysis, failure and cache-file
preimages remain; removing only those generated additions and using -B verified the
same bundle. Dependencies were not packaged again. A read-only audit path-prefix
mistake was corrected with its preimage/failure retained. No application fix was
needed for either setup error. Formal reviews and scoped successful cleanup follow.

## Spec Change Log

## Review Triage Log

2026-11-16 — All three context-free Sol/High BMAD layers completed before triage:
blind hunter reports no supported findings; edge-case hunter returns `[]`;
verification-gap reviewer reports no gaps. No finding rows, patches, loopbacks or
review deferrals. Exact final text and review-diff identity are retained in
`.local/e1-access-a/20261116T044803Z/reviews/results.json`.

Terminal custody: removed only the stopped successful Access smoke container and
two exclusively owned duplicate package payloads after preserving file inventories,
source/image identities and terminal state (`cleanup-result.json`). Retained the image,
logs, preimages and failed raw-adapter probe's stopped provider/clone/schema. Linux
free-space observation increased165707776bytes; Windows observation fell196608bytes.
Host reclamation attribution is unknown; no trim or blanket prune ran. The retained
raw-adapter limitation is not a deferred review defect or an extraction regression.
No commit, push, deployment or production action: user restrictions override the
workflow's generic commit instruction.

## Design Notes

Planning assessment was followed by explicit A-only user approval. A needs no Q1/Q2 answer. B/C and
shared work remain proposed. Scaffold: reconcile active proof assembly; no generated
behavior change. Shared UI/agent context: no change. Documentation: Access owner record.
ADR: no decision change. No latency experiment; both-scale qualification precedes D3.

## Verification

Executed commands, timings and hashes: the frame's `implementation-checkpoint.json`,
`native-plan.json`, `native-transaction-plan.json`, `packaging/repair-result.json`
and `coordinator-verification.json`; focused/affected command map remains in the
readiness checkpoint. Final390tests, unchanged OpenAPI,19consuming commands,
26native/18browser groups,6configured-helper checks and actual image smoke pass.
Retain the failed raw-adapter probe, sandbox interruption and setup/repair evidence.
The747source equality audit predates the final documentation additions; terminal
reconciliation must explicitly identify that documentation-only delta. No runtime
source changed after consuming proof/review. Both-scale performance qualification
and historical incident cause remain open; no performance acceptance credit.

Terminal preservation audit passes: HEAD/index, frozen intent, unrelated working
files, all60earlier usage files, runtime freeze, retained image/failed fixture and
23original services are intact. Its first inventory attempt followed pre-existing
symlinks; the script/error and correction are retained, with no application change.
Normal completion usage report ran once with date-only `--since 2026-11-16`:
`.local/factory-usage/reports/fbbca0246a3b58ba2be5ed98.json` observes155requests/
5linked sessions, all configured Sol/High. The A-marker window includes setup,
repairs, investigation/review and factory work, excludes earlier planning, and lacks
the ongoing root's full completed duration and post-snapshot writes. Three unlinked
window sessions are not attributed; never sum overlapping reports. Billing, human
effort, routing and effective plugin overhead remain unknown. Full limits and next
actions are in the frame's `factory-segment-outcome.json` and persistent study record.
