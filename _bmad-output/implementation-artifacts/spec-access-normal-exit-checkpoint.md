---
title: 'Access B5 normal-exit ownership checkpoint'
type: 'chore'
created: '2026-11-18'
status: 'done'
outcome: 'clean-return-and-declared-return-barrier-passed; active-B-deferred'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
---

<frozen-after-approval reason="human-owned intent; approval required before implementation/native execution">

## Intent

**Problem:** B4 proves one acquired-active-query cancellation; its normal path retires
the alarm before close. Merely moving retirement leaves a race with pool rollback.

**Approach:** Prove normal-return ownership using SQLAlchemy's public custom-reset
hook, keeping the deadline active through rollback and disposition. No active B adoption.

## Boundaries & Constraints

**Always:** After approval declare one actual30minute/256MiB frame, zero downloads/
external inference,90s per setup/native process including termination. Permission waits
consume the window. Capture preimages, HEAD/index, prior evidence/usage, launched sources and Linux/Windows
space. Reuse B0 sealed5429-entry Python3.15/SQLAlchemy2.1.4/Psycopg3.3.6/greenlet3.5.6
runtime; verify cancellation capability before SQL. One new nonce-bound clone; retain failures.

Keep pool5/overflow0/acquisition250ms, original SQL2s/capability5s/discovery3s,
200ms cleanup reserve,1500ms statements and20s shutdown. Admission and cleanup consume that original deadline. No acquisition claim/fault;
stop first nonpass, without retry/tuning/extension.

The operation owner also explicitly closes its connection with its alarm armed.
Use public pool_reset_on_return=None and PoolEvents.reset/run_async for ordinary
driver rollback, then a synchronous cutoff/claim check. Claimed reset drains its
independent worker and requests invalidation through a safe reset failure. Healthy
reset proceeds directly to synchronous checkin retirement before nonblocking pool
return. No default second rollback remains. Missing/mismatched lease identity fails
closed; disabling default reset must never bypass cleanup. Preserve normal driver
bookkeeping and existing SQLAlchemy disconnect/invalidation handling.

The worker never awaits its owner or operates SQLAlchemy transactions. Claim before
scheduling; explicitly finish cancellation by deadline-minus150ms, close the original
driver, then cancel any surviving owner. Join both before final disposition. Implicit
invalidation may skip reset: allow only a closed original driver back through checkin;
retain worker tracking independently. Bind tokens to actual record/driver identities;
no stale worker may affect a later borrower. Preserve caller cancellation and failures.

One native invocation: clean return, then a post-rollback normal-return barrier fault,
using separate case engines without a reborrow row. Tiny update completes normally;
reset rolls back then awaits the barrier, still pending at alarm. This witnesses
that cleanup suspension, not network-stalled rollback or an active query.

**Never:** Reissue B0–B4, fill old rows, replay qualification, change pins, patch library
internals, build a pool, use blocking/thread cancellation or rely on garbage collection.
No native reborrow/active-checkout shutdown, HTTP authority, historical-cause,
performance/D3/full E1 claims. No production, commit, push or deployment.

## I/O & Edge-Case Matrix

| Scenario | Expected behavior | Failure |
| --- | --- | --- |
| Clean return | Rollback, original0/lock release, checkin retirement and no late alarm within SQL2s | Stop |
| Return barrier | Normal operation ends; reset barrier pending at alarm; caller/worker/owner/handle/driver/checkouts quiescent, backend gone and original0 lock reacquired by original SQL2s | Stop; eventual recovery earns no credit |
| Claim race | Reset ends near alarm; claimed driver discarded, healthy lease retires before reborrow; closed-driver implicit checkin cannot cancel worker | Portable controls fail |
| Interruptions | Caller cancellation, rollback/reset/dispatch failure, absent token or failed persistence preserve failure and dispose owned resources | Survivors/breach fail |

</frozen-after-approval>

## Code Map

- `services/access/tests/probe_pool_normal_exit.py` — new owner/reset witness; reuse
  public dispatch from `probe_pool_cancel.py` without editing B4.
- `services/access/tests/test_pool_normal_exit_guards.py` — new focused controls.
- `.local/e1-access-normal-exit-design/20261118T105726Z/findings.md` — pinned source map.

## Tasks & Acceptance

**Execution:**
- [x] `services/access/tests/test_pool_normal_exit_guards.py` — RED/GREEN actual
  return path, claim/checkin races, missing identity and interruption cleanup.
- [x] `services/access/tests/probe_pool_normal_exit.py` — implement matrix under one
  original deadline; no production imports or old-probe modifications.
- [x] `.local/e1-access-b5/<actual-start>/` — bind reviewed B4 frame controls/new sources;
  portable checks then one native invocation. Reap before persistence; retain failures
  and container/image/exit/OOM evidence. After custody/reviews remove only successful
  exclusive resources; preserve failed/shared resources.
- [x] Access readiness, proposed contract, Leave continuation and factory status —
  reconcile exact outcomes, three BMAD reviews, prospective repairs and usage coverage.

**Acceptance Criteria:**
- Given approved bounds, when cases execute, then independent source/role/timing/
  observer/task/callback/FD evidence satisfies the matrix.
- Given a failure, when reporting, then stop and preserve it; no later row or retry.

## Implementation Notes

User approved and continued on2026-11-18. Current execution frame: `.local/e1-access-b5/20261118T115143Z/`; its experiment-plan.json fixes the one actual30minute window and absolute deadline. Permission waits consume it; never restart/extend. Parent captured baseline/intent/preimages/usage custody before dispatch. Disk checks passed before clone/disk-intensive work: Linux836269998080bytes and Windows13090160640bytes; exact host read after sandbox WSL socket refusal. See frame disk-precheck.json. Begin marker11:52:05.723944Z excludes initial custody/setup; previous markers/reports remain preserved. Retained BMAD step03 dispatch uses Sol High; parent owns independent verification, tracking and reviews. No old proof/source is edited or replayed.

## Spec Change Log

## Review Triage Log

| Finding | Verdict / route | Evidence |
| --- | --- | --- |
| BH1 | medium / patch fixed | Selected real SQLAlchemy QueuePool swallows ordinary reset exception after invalidation; lease records none, execute can return success. Fake close rethrows so existing test misses it. |
| EC1 | medium / patch fixed | Repeated caller cancellation interrupts shielded await and can return before owned tasks/disposition finish; first-cancellation test does not cover this. |
| VG1 | medium / patch fixed | B5 copy lacks synthetic timeout/grandchild/reap-before-blocking-persistence control; successful native receipt never forces termination. Prior B3 controls import B3 module only. |
| VG-other1 | medium / patch fixed | Independent selected QueuePool reproduction returns success/failure_typeNone after rollback LookupError; same root as BH1. |

## Design Notes

No intent gaps; writes only in new clone. Custom reset is proof-only. Scaffold/shared
UI/agent context/accepted ADRs/runtime/dependencies unchanged; acquisition deferred.

## Verification

Use retained sealed-runtime launcher, -I -B, exact pytest argv/log/XML and archives.
Trace matrix requirements to observations; reconcile original SQL2s independently.
Reuse retained BMAD snapshot. Approval received; execution coordination and original
window are recorded in Implementation Notes and the frame experiment-plan.json.

## Terminal result — 2026-11-18

One original native invocation passes clean return25.623ms and declared return barrier:
caller1.846007s/backend disappearance1.849051s/original0 lock reacquisition1.852245s
under unchanged SQL2s. Actual libpq180006/binary capability and restricted-role flags
verified; callback pairs4, tasks/observer done, checkouts0,FD8→8; supervised exit0/
unforced/reaped. Twelve source inputs and17/12prelaunch source archives reconcile.

All three BMAD reviews returned before triage. Four findings/three groups fixed
prospectively: real SQLAlchemy reset-error propagation, repeated caller cancellation,
B5 timeout/grandchild/reap-before-failing-persistence coverage. Actual repair RED
retained; parent28passes with zero failures/errors/skips and unchanged sources. All
reviewers confirm closure. No patched native run or proof retry. Initial prototype
preceded meaningful RED; preserve the explicit ATDD sequencing gap/setup failures.

After review/custody, successful11,318,963-byte clone removed and absence verified;
all failed/shared resources preserved. Parent control scratch archived/verified then
removed. Host reclaim unknown. Native event arrays include later administrative
cleanup events; only original caller/stage/observer/lock timestamps earn SQL2s credit.

Active B/acquisition/native reborrow/active-checkout shutdown/HTTP authority/historical
cause/current both-scale qualification/D3/full E1 stay open. Next bounded read-only
remaining B readiness; reconcile R30 acquisition hold, then inspect reborrow/shutdown
ownership from retained current sources before another concrete checkpoint. No native
approval follows. D00 continues; no sums/savings claim or commit/push/deployment.
