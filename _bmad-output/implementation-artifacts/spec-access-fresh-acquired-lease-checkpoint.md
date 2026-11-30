---
title: 'Access B3 fresh acquired-lease proof checkpoint'
type: 'chore'
outcome: 'stopped-native-nonpass'
created: '2026-11-17'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/_bmad-output/implementation-artifacts/e1-access-b-readiness.md'
---

<frozen-after-approval reason="human-owned intent; new checkpoint approval required">

## Intent

**Problem:** B2 expired before native execution; cleanup, reborrow and shutdown
remain unproved. Host binding access now passes.

**Approach:** Rebind reviewed controls into a new frame; attempt the three
unexecuted rows once in order. Preserve B2's stopped result.

## Boundaries & Constraints

**Always:** After approval, record one actual start/deadline before implementation
or fixture work: 30 minutes, 256 MiB total new frame/clone storage, zero downloads
or external inference, 90 seconds per setup/native process including termination.
Permission waits consume this window; never launch after expiry.
Capture source preimages, HEAD/index, prior usage/failure identities and
Linux/Windows free space. Recheck the read-only provider guard before cloning.
Reuse B0's sealed 5429-entry runtime read-only: Python3.15, SQLAlchemy2.1.4,
Psycopg3.3.6, greenlet3.5.6. Keep pool5/overflow0/checkout250ms, SQL2s,
capability5s/discovery3s, 200ms cleanup reserve and shutdown20s.

Use one nonce-bound clone of the approved synthetic People template for the tiny
probe table. Preserve actual restricted-role checks, pre-launch
source capture, shared process ownership/absolute cutoffs and cleanup despite receipt
write failure. Stop at first nonpass, missing witness, changed source or exceeded
bound. Retain failures; remove successful exclusive resources only after custody.

**Never:** Invoke or edit the expired B2 plan, replay B0/B1 or qualification for
freshness, relax timeouts, patch libraries, create a bespoke pool, integrate active B,
write borrowed fixtures, or claim pre-driver acquisition/HTTP/performance acceptance.
No dependency changes, commit, push, deployment or production action.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- |
| Short statements | Update then at most eight sequential 0.4s sleeps; actual cap1500ms | Matching PID/open transaction/RowExclusiveLock/PgSleep within50ms before alarm; caller/owners/backend disappearance/original0/lock reacquisition by original SQL2s | Missing/late witness or server timeout wins: stop |
| Reborrow | First row passed; normal return then lease spans old alarm | Retired token cannot close new borrower; actual identity/context/read-only and late-horizon evidence | Nonpass stops shutdown row |
| Shutdown | Previous rows passed; held active checkout | Admission stops; owned work/timers/observers/checkouts finish and engine disposes within20s | Survivors/forced termination fail |
| Guard/persistence fault | Drift, expiry, receipt failure or surviving child | Preserve primary failure and independently attempt owned cleanup | Later rows unexecuted; no retry |

</frozen-after-approval>

## Code Map

- `services/access/tests/probe_pool_cleanup_short_statements.py` — reviewed fault,
  observer, restricted-role check and unconditional cleanup; reuse unchanged.
- `services/access/tests/probe_pool_cleanup.py` — unchanged lease primitives.
- `.local/e1-access-b2/20261117T032655Z/` — read-only reviewed adapters/tests;
  copy/rebind, never invoke expired entrypoints.
- `.local/e1-access-host-guard/20261117T044528Z/` — binding pass and retained
  nine-source/45-pass reconciliation; no native evidence.

## Tasks & Acceptance

- [x] New `.local/e1-access-b3/<UTC>/` — freeze plan/custody/sources; bind copied
  controls/entrypoints exclusively to its new plan hash.
- [x] New frame tests — observe cross-frame/expired-plan failure first; cover matrix
  guards and retain repaired B2 controls. Use selected tools; archive argv/results.
- [x] New frame `run_frame.py` — supervise setup and one native attempt; capture
  executed sources before invocation. Independently reconcile timestamps, role flags,
  server witnesses and results. Missing/failed evidence stops later rows.
- [x] `e1-access-b-readiness.md`, `activation-next-session.md`, factory status —
  record rows, three BMAD review layers, repairs, usage and resource disposition.

**Acceptance Criteria:**
- Given approval, when execution starts, then every action uses the new limits,
  custody and deadline; no expired plan executes.
- Given any outcome, when assessed, then only witnessed rows receive credit;
  late recovery or synthetic controls cannot replace native evidence.
- Given handoff, when readiness is recorded, then active B/acquisition,
  performance/D3/full E1 stay open and prior failures/markers remain preserved.

## Implementation Notes

## Spec Change Log

## Review Triage Log

| ID | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| EC1 | medium | patch | Timeout callback synchronously writes failure receipt before finally kills/reaps. A write taking longer than remaining200ms reserve leaves owned child running beyond cutoff. Move owned termination/reaping ahead of callback; retain failure metadata and exception capture. Original native run had no persistence stall; do not recast its result. |
| EC2 | medium | patch | Stopped assessor reads native plan and matrix but never compares nonce/database, so a structurally valid foreign-clone failure can be attributed to this frame. Add direct matching assertions and portable mismatch cases; actual receipts are separately reconcilable. |
| VG1 | medium | patch | Pre-verified gap: all four binding tests call helper directly; bypassing helper inside production guard leaves them green and the valid-plan native run adds no refusal coverage. Add direct guard refusal before downstream checks; synthetic only. |

## Design Notes

No intent gaps. Dispatch: concurrency/process ownership and synthetic DB mutation.
Footprint: frame adapters/tests and tracking docs; owner runtime unchanged. Repair
reviewed controls only for concrete defects. Scaffold/shared UI/agent context: no
change. Documentation: proof/handoff. ADR: existing decisions suffice. Preserve
already-authorized dirty work, HEAD/index, unrelated files and old markers/windows.

## Verification

After approval, record exact control/native commands before execution. Controls must
finish without errors; native credit needs timestamp/server/source reconciliation.
No completed-control replay during planning. Current evidence: host binding guard
and retained-source/XML reconciliation.

## B3 execution coordination — 2026-11-17

User approved unchanged proposal with `approve and continue`. New approved frame:
`.local/e1-access-b3/20261117T052755Z`. Original start `2026-11-17T05:27:55.725784+00:00`;
absolute deadline `2026-11-17T05:57:55.725784+00:00`. Use this frame and frozen plan;
never create another window or invoke the expired B2 entrypoints.
Coordinator captured immediate custody and original source preimages before dispatch.
Windows free-space observation is pending; capture it before clone/disk-intensive work,
then freeze the completed plan hash in new frame controls.
Dispatch Sol High; implementer owns frame adaptation, new RED/GREEN controls and
one bounded native attempt. Coordinator owns final shared tracking/handoff/study
updates and three-layer review. Return logs/receipts and retain this implementation
agent for review repairs. No old source or plan may be modified.

## Native stop and independent reconciliation — 2026-11-17

New binding RED: four expected missing-validator failures. Combined affected controls:
49 passed1.36s, zero errors/failures/skips. Actual setup exits0 in1.763062s.
One native attempt exits1 without forced termination; inner4.148437s, outer5.297065s.
The valid near-alarm witness starts11.981497ms before alarm, same PID/open transaction/
RowExclusiveLock/PgSleep, actual unchanged1500ms caps and observation intervals <=50ms.
Caller/owner/timer/driver finish1.804124315s. Last server snapshot at original
SQL+1.995110060s still has PID/open transaction/lock/PgSleep. Original SQL deadline
expires: TimeoutError, stage2.000779438s; no backend-disappearance/lock-reacquisition
witness within2s. Reborrow/shutdown are unexecuted, never passing.

Matrix audit: first-row success criteria are not met; later native coverage is
missing because approved first-nonpass stop is binding. Guard/stop/owned-finalization
controls pass. No retry to fill the matrix. Checkpoint outcome is stopped/deferred,
not acquired-lease acceptance. Parent independently reconciled original receipts,
49-test XML, source/log identities and timing in `parent-execution-reconciliation.json`
inside the active frame. All actual role privilege flags false; final owned tasks and
observer closed. Executed sources and sealed bundle checks match. Failed clone stays
retained; terminal read-only size/container/eventual-state receipt adds no SQL2s credit.
No source/control repair or native replay has followed this nonpass. Three-layer
BMAD review and final tracking/custody remain pending.

## Terminal review repair scope — 2026-11-17

All three layers returned before triage. Blind: no supported findings; Edge: two
medium/patch; Verification Gap: one medium/patch. Controls only under active frame
`terminal-review-plan.json`, absolute deadline06:10:15.749071Z,32MiB/30s per
synthetic process. No SQL, fixture/native retry, later row or deadline extension.
Keep every exact executed preimage/receipt and original failed result immutable;
current control repairs are prospective and separately labelled. Root restart and
missing temporary diff required review recovery; durable source-bound diff survives.

## Terminal completion — 2026-11-17

**Done/deferred: genuine native recovery nonpass, no acquired-lease acceptance.**
All three BMAD layers returned before triage. EC1/EC2/VG1 are fixed with focused
RED/GREEN controls; parent full affected verification:55passes2.08s, exit0,
zero failures/errors/skips (`parent-controls-before.json`, log/XML/result).
No native replay or claimed patched native result. Original window is closed.

EC1: timeout now kills/reaps before failure persistence; former slow callback defect
was observed RED. Owned-work `finished_at` and later `persistence_finished_at` are
separate; first failure and persistence error remain recorded independently.
EC2: import-safe stopped assessor checks native/matrix nonce/database before other
reconciliation; actual mismatched-receipt cases refuse. Parent independently checked
actual matrix/native/provision binding, which matches. Three initial old-assessor
RED imports hit its source guard after test-source changes, with no receipt writes;
this limitation is retained. VG1: actual guard rejects a hash-matching foreign frame
before downstream checks; a plain-read bypass mutation is caught.

Requirement trace: frame/deadline/custody refusal -> test_frame_binding; role and
receipt/finalization/process ownership -> shared short-statement tests plus
test_terminal_repairs/test_review_repairs; native timing/server requirement ->
original failed short-statements receipt and independent parent reconciliation.
Reborrow/shutdown remain unexecuted under the mandatory first-nonpass stop, not
covered by a native pass. Matrix success remains incomplete.

Exact setup/native sources survive in the pre-launch archives. Current run_frame,
assess_stopped and binding tests are prospective post-stop repairs; never label them
original native sources or rerun entrypoints against the expired plan. Durable final
diff/source hashes and all review/failure logs are retained. Two continuation/restart recoveries found the temporary diff missing; verified
durable scope survived.
No original cause or restart cause is inferred. The failed synthetic clone remains.
Passed parent scratch alone was archived/verified (21files) then removed:29,687logical
bytes,6,776-byte archive retained. Initial cleanup inventory refused12pytest current
aliases before deletion; corrected inventory verified aliases stayed inside owned
scratch. No runtime resource removal or host-reclaim claim.

Scaffold/shared UI/agent context/ADRs: unchanged. Documentation and local proof
controls only; no active pooling, commit/push/deployment. Factory D00 continues;
D08 evaluation and older factory reopenings remain deferred. Next product action:
read-only bounded server-cancellation mechanism investigation from retained sources/
failure before proposing any new native checkpoint; pre-driver acquisition stays
separate. Completion usage/coverage is recorded in the frame after this status update.
