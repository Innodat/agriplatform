---
title: 'Access B4 explicit server-cancellation checkpoint'
type: 'chore'
created: '2026-11-17'
status: 'done'
outcome: 'single-active-query-passed; active-B-deferred'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'dispatch'
review_loop_iteration: 0
---

<frozen-after-approval reason="human-owned intent; new checkpoint approval required">

## Intent

**Problem:** B3 finished client cleanup in1.804124s but retained the backend,
transaction and lock at SQL+1.995110s. Client close alone did not establish recovery.

**Approach:** One active-query witness using public Psycopg/libpq nonblocking
cancellation before driver close; no active integration.

## Boundaries & Constraints

**Always:** Declare one actual30minute window after approval, before implementation,
256MiB total new frame/clone storage, zero downloads/external inference and90s per
setup/native process including termination; permission waits consume the window.
Capture preimages, HEAD/index, prior usage/failure identities and Linux/Windows space.
Reuse B0's sealed5429-entry runtime: Python3.15, SQLAlchemy2.1.4,
Psycopg3.3.6/greenlet3.5.6. Require actual libpq build/runtime cancellation capability
before fixture SQL; unsupported stops.

Keep pool5/overflow0/checkout250ms, SQL2s, capability5s/discovery3s,
200ms cleanup reserve, shutdown20s and statement1500ms. Declare a cancellation
cutoff at original SQL deadline minus150ms: at most50ms of the existing reserve,
never restarted. Expired/failed dispatch fails despite eventual recovery.
Use one new nonce-bound clone; preserve retained failures.

One worker claims expiry before creating its public
`driver.pgconn.cancel_conn()` handle. Use only `start/poll/socket/finish` and asyncio
readiness under that absolute cutoff; always remove registered callbacks and explicitly
finish the handle, then close the original driver before cancelling its owner.
The owner performs only the operation, never connection return. Checkin retires its
token without cancelling a claimed worker. Join both before explicit SQLAlchemy
disposition; implicit disconnect checkin cannot reuse the closed driver. Record
finish/close/checkin ordering; no late cancellation may affect another lease.

**Never:** Reissue B0/B1/B2/B3, fill their missing rows, replay qualification, relax
limits, patch libraries/private generators, use blocking/thread cancellation, rely on
garbage collection, build a pool, integrate active B, or claim acquisition/reborrow/
normal-exit/shutdown/HTTP/performance acceptance. No dependency changes, commit,
push, deployment or production action. Stop at first nonpass; no retry or tuning.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- |
| Preflight | Fresh source/runtime/provider binding | Actual nonblocking capability before SQL | Refuse/stop |
| Active query | Update; at most eight0.4s sleeps | PID/transaction/lock/PgSleep within50ms before alarm; dispatch by cutoff; caller/tasks/driver/backend disappearance/original0/lock reacquisition by SQL2s | Missing/late evidence stops |
| Ownership | Query ends/checkin during cancellation | Worker survives retirement; finish before close; no later-lease effect | Ordering violation fails |
| Cleanup | Start/poll/timeout/caller cancellation/receipt error | Finish handle, remove callbacks, independently attempt cleanup; retain primary failure | Survivors/breach fail |

</frozen-after-approval>

## Code Map

- `services/access/tests/probe_pool_cancel.py` — new coordinator; import B3 fault,
  Observer/role checks without editing old probes.
- `.local/e1-access-b3/20261117T052755Z/` — immutable failure/reviewed frame controls.
- `.local/e1-access-cancel-design/20261117T060842Z/` — sealed-source findings/custody.

## Tasks & Acceptance

**Execution:**
- [x] `services/access/tests/test_pool_cancel_guards.py` — focused RED/GREEN for
  dispatch/finish, worker retirement, matrix errors, duplicate claims/missed cutoff.
- [x] `services/access/tests/probe_pool_cancel.py` — implement public cancellation,
  claimed-worker lifetime, guarded one-row fault/observer and safe receipts.
- [x] `.local/e1-access-b4/<actual-start>/` — rebind reviewed frame controls, capture
  launched sources; reap before slow persistence; portable checks then one native
  attempt. Preserve failure before cleanup.
- [x] `apps/leave/docs/activation-next-session.md`, Access readiness and factory
  status — reconcile receipts, record separate outcomes/usage and exact next action.

**Acceptance Criteria:**
- Given approved bounds, when running, then actual source-bound observations satisfy
  the matrix; synthetic checks establish no native acceptance.
- Given failure, when reporting, then stop without SQL2s credit for eventual recovery;
  retain failure/resources. Given success, when closing, then preserve source/image/
  exit/OOM evidence before receipted exclusive cleanup. Broader B/Leave stay open.

## Implementation Notes

## Spec Change Log

## Review Triage Log

| Finding | Verdict / route | Evidence |
| --- | --- | --- |
| BH1 | medium / patch fixed | Caller-cancellation replacement now claims synchronously; original cancellation rethrown after cleanup. Blind confirms. |
| EC1 | medium / patch fixed | Independent same-race finding; actual coordinator RED/GREEN and Edge confirmation. |
| VG1 | medium / patch fixed | Six actual DBAPI wrappers and broad-classifier mutation close negative-coverage gap. Gap reviewer confirms. |
| P1 parent | medium / patch corrected prospectively | Terminal diagnostic self-lock filter/persistence corrected; failed execution retained and not rerun. |

## Design Notes

No intent gaps. Side effects: synthetic clone/probe writes. Footprint: two proof/test
files, frame/tracking. Scaffold/shared UI/agent context/ADRs: unchanged.

## Verification

Use B0's sealed-runtime launcher/selected Python with `-I -B`, exact import paths and
pytest argv/log/XML/counts. Independently reconcile native timing/roles/callbacks/FDs/
tasks/checkouts and container/image evidence. No preparation runtime execution.
Retained BMAD snapshot; checkpoint1 pending. Canonical design/readiness remain binding.

## Approved execution coordination — 2026-11-17

User approved and continued the unchanged frozen intent. Parent owns tracking, review,
independent reconciliation and final usage report; implementer owns new proof/tests
and the fresh frame setup/native controls. No old proof file is edited or executed.

Frame `.local/e1-access-b4/20261117T061822Z/` fixes `2026-11-17T06:18:22.217884+00:00`–`2026-11-17T06:48:22.217884+00:00`;
never restart/extend this window. Its experiment-plan.json is the only new native
plan. Windows space is checked by parent before disk-intensive work; read its receipt.

Rebind reviewed B3 frame_controls/run_frame/prepare_native/execute_native controls
into the new frame, preserving source-frame/deadline/source guards, subreaper/group
ownership, pre-launch source archives, actual role checks and cleanup despite failed
persistence. All inherited labels/bindings must identify B4. Add actual capability
check before any fixture SQL, with safe libpq build/runtime evidence; no fallback.
Use B0 sealed python/site-packages through existing -I -B runpy launch pattern;
services/access/.venv contains existing pytest if needed, but never change dependencies.
Old B3 original sources and every receipt stay immutable. Runtime permission refusal
must be escalated with the exact command as required by environment policy; waits
consume original window. Do not launch native work after expiry. Native failure is
terminal; source-only review may follow, never a patched native rerun.

One operation owner holds SQLAlchemy until expiry worker finishes. Explicitly retain
the worker through early QueryCanceled/checkin; dormant timer retirement differs from
claimed expiry. Finish callbacks/handle before driver.close, then owner.cancel;
serialize explicit invalidation after both quiesce. Always attempt cleanup separately
from receipt persistence; record safe error identifiers/types only.

On return report actual argv/log/XML/source and native receipts, unresolved limitations,
owned-task/process/container disposition. Do not update parent-owned tracking files.

## Pre-review verification — 2026-11-17

One native attempt passes; parent independently reconciles original SQL2s witness,
source archives, roles/capability, supervision and FD/task/checkout receipts. Native
caller1.805744926s; backend disappearance/original0 at1.807217116s; lock reacquisition
original0 by1.811215622s. No native replay. Portable pre-native27passes0.68s.
A later terminal observer failed because its lock query counted its own read lock;
retain failure/source, never treat it as a failed native row or replay the proof.
Container/image/exit/OOM and successful clone cleanup remain parent terminal work.
All three BMAD layers review the exact source diff before triage.

## Review triage — 2026-11-17

All three Sol High layers returned before triage. Every finding is recorded separately:

| Finding | Verdict / route | Evidence |
| --- | --- | --- |
| BH1 | medium / patch | Caller cancellation schedules then retires the unclaimed replacement worker; retain cleanup and original cancellation. |
| EC1 | medium / patch | Independent harness confirms the same open-driver/pending-owner race; grouped with BH1 only after verdict. |
| VG1 | medium / patch | DBAPIError-all mutation escapes ValueError-only negative coverage; add typed database failure controls. |
| P1 parent | medium / patch | Actual terminal diagnostic counted its own read lock and lost observation before assertion; correct filter/persistence prospectively. |

Repairs are source/portable controls only inside the original execution window. No
native retry, observer replay, later row or changed cutoff. Exact native sources and
receipts remain archived; patched source results never replace that executed version.
Frozen intent is unchanged; these are small corrections with no new public surface.

## Terminal completion — 2026-11-17

**Done: single acquired-active-query mechanism witness passed; active B deferred.**
All three BMAD layers completed before triage; three repair groups resolved, no
supported residual finding in follow-up confirmations. Caller-cancellation failure
was observed RED before repair; typed DBAPI negative/mutant controls now pass.
Parent post-review affected suite:67passes0.80s, zero failures/errors/skips, normal
exit/no forced termination/reaped process group; exact argv/log/XML/source identities
are in parent-post-review-controls-before/result.json and corresponding log/XML.
The original27-pass portable/native sources and native pass remain separately sealed.
No patched native or terminal-observer execution occurred.

Requirement trace: preflight/nonce/deadline -> capability receipt and frame binding
tests; cancellation disposal/ownership/error/persistence -> test_pool_cancel_guards;
actual near-alarm/server/lock boundary -> original native-matrix-result.json and
parent-execution-reconciliation.json. The original witness completes caller1.805745s,
backend disappearance/original0 by1.807217s and original0 lock reacquisition by1.811216s.
Four callbacks removed, handle finished, owner/worker/observer done, checkouts0, FD8→8.

The separate terminal diagnostic failed on its own read lock; exact failed source/log
and correction retained. Parent independently observed provider container running,
exit0/noOOM/restarts0 and image/digests. Reviewed cleanup verified exact nonce/comment,
original0/no other sessions, actual clone11,318,963bytes then dropped only that clone
and verified absence. Shared container/images/volumes and every failed clone remain.
Successful parent scratch2,134logical bytes archived/verified then removed; archive
1,960bytes. Host reclaim unknown; Linux free-space observations are separate.

Scaffold/shared UI/agent context/ADRs and active runtime/dependencies: unchanged.
No commit/push/deployment. D00 continues; D08 and older reopening conditions unchanged.
Next: bounded read-only remaining B readiness, starting at pinned AsyncConnection.connect
and async_creator ownership for250ms acquisition, partial handshake/resolution/socket
cleanup, plus normal-exit/reborrow/shutdown gaps. No new native approval or replay;
prepare a concrete checkpoint only if a supported complete mechanism is found.
Completion usage and terminal preservation are recorded in this frame.
