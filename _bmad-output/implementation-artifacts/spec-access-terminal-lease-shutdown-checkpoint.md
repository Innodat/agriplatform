---
title: 'Access B6 terminal lease and shutdown ownership checkpoint'
type: 'chore'
created: '2026-11-18'
status: 'done'
outcome: 'stopped-runtime-inventory-nonpass'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
---

<frozen-after-approval reason="human-owned intent; implementation approval and a separate native execution approval required">

## Intent

**Problem:** R33 identifies stale-wrapper invalidation after interrupted checkin and
shutdown that can miss admitted checkout waiters and final disposition.

**Approach:** Prove terminal lease handoff and shutdown ownership in isolated B6.
The [source design](../../.local/e1-access-terminal-ownership-design/20261118T131823Z/design.md)
owns transitions, public API guards and failure disposition.

## Boundaries & Constraints

**Always:** Obtain implementation approval at checkpoint1; obtain separate native
approval after portable verification and a concrete execution plan. Use retained
BMAD snapshot and B0 sealed Python3.15/SQLAlchemy2.1.4/Psycopg3.3.6/greenlet3.5.6.
Preserve original pool5/overflow0/acquisition250ms/SQL2s/capability5s/discovery3s,
1500ms statements,200ms reserve and one20s shutdown including disposal.
Early claims allocate cancellation at most50ms within the remaining original bound.

Register operations synchronously at admission and leases inside checkout before
promotion/rejection. Capture the original driver from the DBAPI argument. A
nonthrowing synchronous checkin irreversibly marks that lease terminal before
publication; retain per-operation errors and independently tracked workers.
Healthy publication requires rollback and no pending driver worker; claimed
publication requires the original driver closed. Never call a terminal lease's old
wrapper. Join the inner owner before fallback; guard public
record/token/in_use/driver identity inside run_sync immediately before invalidation,
and recheck terminal before close. Unknown ownership is a nonpass.

Close admission before drain, including queue waiters, late grants, final disposition
and worker/timer joins. Verify original-pool checkout/task/handle quiescence before
disposal. Cancellation cannot orphan finalizers or reset deadlines.

R30 physical acquisition stays held pending supported cancellable resolution or an
explicitly accepted address/TLS/freshness contract. Constrain this proof to acquired
leases and independently confirmed full-pool waiters; disclose setup acquisition.

After separate native approval only: one actual30minute/256MiB frame, zero downloads/
external inference,90s per setup/native process including termination. Capture
preimages, HEAD/index, previous usage/evidence, exact launched sources and Linux/
Windows space. Verify restricted role/libpq capability before SQL. One nonce-bound
clone/invocation; stop first nonpass. Retain failures/custody; clean successful
exclusive fixtures after reviews.

**Never:** Replay B0–B5/qualification, fill an old row, extend a window, patch library
internals, detach/reconnect, adopt active pooling or change production. Original B5
native results and later reviewed repairs stay distinct. No HTTP/current-authority,
general acquisition, historical-cause, performance/D3/full E1 or savings claim.

## I/O & Edge-Case Matrix

| Scenario | Required behavior | Failure handling |
| --- | --- | --- |
| Healthy reuse | B uses A's same record/driver across A's former alarm without stale effects | Stop |
| Interrupted reset/replacement | Early caller cancellation causes A terminal checkin; B holds same record/new driver while A finalizer is pending; A issues no wrapper calls | Stop; independent A server/caller disposition before A's original2s |
| Shutdown | Five actual holders, one live transaction, confirmed sixth queue waiter and post-gate attempt; join all dispositions/workers then dispose within one20s | Stop; report survivors as failed drain |
| Races/errors | Late grant, None driver, missing token, swallowed reset error, repeated cancellations and exhausted deadlines remain attributed | Never infer terminal from wrapper flags or checkout0 |

</frozen-after-approval>

## Code Map

Preserve `services/access/tests/probe_pool_cancel.py` and `probe_pool_normal_exit.py`;
reuse verified cancellation primitives without production imports. Adapt reviewed B5
supervision/persistence controls into the new frame; never invoke old plans.

## Tasks & Acceptance

**Execution:**
- [x] `services/access/tests/test_pool_terminal_ownership_guards.py` — meaningful ATDD failures before
  implementation; cover finalizer/worker barriers and real-pool swallowed errors.
- [x] `services/access/tests/probe_pool_terminal_ownership.py` — focused TDD for terminal/exclusive
  disposition, queue cancellation/grant races and absolute deadline failures.
- [x] `.local/e1-access-b6-implementation/20261118T133110Z/` — portable launcher/
  supervision/receipt controls and source-bound native proposal, independently verified.
- [x] `.local/e1-access-b6/20261118T143554Z/` — approved frame launched once and
  stopped at exact runtime inventory. Native acceptance rows remain unexecuted.
- [x] Access readiness, Leave continuation and factory status — record pre-native
  source/verification/review/model/usage coverage and the separate approval boundary.
- [x] Those tracking records — reconcile the terminal setup nonpass and preserve
  the unexecuted native acceptance rows.

**Acceptance Criteria:**
- Given the selected engine and declared witnesses, when each row completes, then
  exact-source, role, timing, independent backend/transaction/lock/original0,
  callback/handle/task/FD and original-pool evidence meets its unchanged bounds.
- Given a failure or missing prerequisite, when reporting, then retain the first
  nonpass and stop without executing a later native row or counting later recovery.

## Implementation Notes

Portable implementation milestone2026-11-18: parent39passes4.02s, zero failures/
errors/skips, exact argv/log/XML/source archive in implementation frame. This is
pre-native review only; native task/acceptance remain unexecuted and unapproved.
Delegated gpt-6.2-sol turn was interrupted by a platform content flag before final
report; work/receipts retained, parent verified actual source. Review layers use
gpt-6.2-astra/high under the user's GPT-6.2 selection. No performance/savings claim.

User approved and continued B6 implementation on2026-11-18. Native execution is
not approved and requires a separate concrete source-bound plan/decision. Portable
implementation/verification may proceed; do not create a native execution window
or run fixture SQL. Implementation custody/model boundary is .local/e1-access-b6-implementation/20261118T133110Z.
User requested GPT-6.2: delegated implementation uses gpt-6.2-sol/high, overriding
the retained workflow's gpt-6.1-sol default for this task. Coordinator model is not
changed by available tools. D00 records this as a distinct model segment, not a
controlled comparison or savings claim. Frozen intent and original bounds unchanged.

## Spec Change Log

## Review Triage Log

| Finding | Verdict / route | Evidence |
| --- | --- | --- |
| BH1 | medium / patch | claimed live transaction close can raise after original driver closes; synthetic pool proxy omits actual transaction-close path |
| BH2 | medium / patch | checkout None-driver identity failure leaves admission open; current driver_none control expects shutdown success |
| BH3 | medium / patch | gate closes before asynchronous admitted-set snapshot; failing finalizer can retire before drain sees it |
| BH4 | medium / patch | native row first typed failure not persisted before potentially stalled cleanup |
| EC1 | medium / patch | missing or mismatched driver identity records operation error without coordinator fault; admission can remain OPEN |
| EC2 | medium / patch | same gate-time failure omission as BH3 |
| EC3 | medium / patch | drain publishes STOPPED after post-dispose checks/listener removal without final deadline check |
| EC4 | medium / patch | interrupted-replacement row first independently observes A only after rollback; no live writer/lock witness before fault |
| EC5 | medium / patch | setup archive digest is not compared to approved source_inputs; transient capture drift can escape live-source recheck |
| EC6 | medium / patch | approved native entrypoint can be invoked directly without stage cutoff or verified supervisor context |
| VG1 | medium / patch | shutdown success tests accept alarm-claimed holders rather than requiring shutdown claims |
| VG2 | medium / patch | exclusive guard regression controls never reach changed ownership before fallback close |
| VG3 | medium / patch | no portable active owner reaches its own alarm without external cancellation |
| VG4 | medium / patch | role helper test does not establish preflight ordering in actual provisioning entrypoint |
| EC3-R2 | medium / patch | final survivor scan still occurs after successful shutdown end timestamp |
| EC7 | medium / patch | closed-driver final state does not prove worker closure preceded transaction rollback attempt |
| EC8 | medium / patch | pre-cleanup synchronous save/fsync can stall event loop and prevent owned cleanup |
| BH5 | low / patch | portable run_matrix control leaves process-global pool logger level mutated |
| VG5 | medium / patch | transaction-aware control lacks server SQLSTATE negative case |
| VG6 | medium / patch | native context tests validate reader but not real producer marker/environment handshake |
| BH6 | medium / patch | completed row observations remain only in memory after persistence repair; later forced termination loses them |
| EC9 | medium / patch | same row checkpoint removal also loses current row identity during later stall |
| BH7 | medium / patch | typed diagnostic receipt write error skips independent supervision receipt |
| EC10 | medium / patch | same typed write exception bypasses supervision result persistence |
| VG7 | medium / patch | outer launcher receipt-handling block lacks actual-entrypoint integration control |

All three layers confirm closure after the recorded repairs. Exact final source/diff
and closure evidence are in the implementation frame; no B6 native result exists.

## Design Notes

R34 and one planning cross-check establish narrow feasibility, not formal review or
native acceptance. At planning no marker/frame existed; the implementation marker/frame now exist,
while the native frame/window remain uncreated. Scaffold/shared UI/agent-context/ADR
impact: none; documentation/proof only. Intent gaps: none. Clone SQL needs approval.

## Verification

After approval use retained sealed-runtime launcher, `-I -B`, pytest argv/log/XML
and archives: smallest RED, affected controls, independent parent checks and BMAD
reviews. Preparation ran no tests. Require the design's witnesses before native.

## Portable implementation complete — native approval pending

Parent final64passes9.61s, zero failures/errors/skips, exact source unchanged during
verification. Three configured gpt-6.2-astra/high BMAD review layers confirmed all
findings closed after source-bound repairs. The delegated gpt-6.2-sol/high initial
turn was interrupted by a platform content flag; the same agent completed repairs
on re-engagement. That interruption/setup/review/repair effort remains study coverage,
not a model comparison or saving. Coordinator setting was not changed by a tool.

[Native proposal](../../.local/e1-access-b6-implementation/20261118T133110Z/native-approval.md),
[source bindings](../../.local/e1-access-b6-implementation/20261118T133110Z/native-source-bindings.json)
and [verification](../../.local/e1-access-b6-implementation/20261118T133110Z/verification.md)
are the concrete next checkpoint. Separate user approval must precede native frame/
nonce/window/SQL/fixture operations. R30 and all broader Leave gates remain open.
Frozen intent, original2s/20s bounds, prior evidence, HEAD/index and unrelated work
are preserved; no runtime adoption, commit/push/deployment or qualification replay.

D00 completion snapshot:239requests/5linked sessions, all5with usage, marker-scoped
13:31:10.712959Z–14:27:48.174168Z;0unlinked/0unreadable. Configured groups are
Sol6.2/high62requests, Astra6.2/high77 and coordinatorSol6.1/high100; not verified
routing or a model comparison. Report0d052d3194781f8fd9e89b1c and frame outcome retain
coverage/exclusions. Earlier reports/markers preserved without sums. Human time,
billing and savings unknown. Successful portable scratch archived/verified/removed;
failed/old/native resources preserved; host reclaim unknown.


## Terminal B6 outcome — 2026-11-18

User approved the single source-bound launch. The launcher exited 1 after 2.567 s at
`cleanup_bundle_inventory` before setup child creation, source archival in the
launcher, fixture SQL or matrix execution. The window closed at its first nonpass.
Native acceptance remains pending under a future checkpoint. The earlier 64 portable
passes and review closure retain their original scope.
[Terminal receipt](../../.local/e1-access-b6/20261118T143554Z/terminal-outcome.json).

The sealed manifest remains byte exact. All 5,429 expected entries match, with
three pre-existing encoding cache files outside the manifest. No source input or
provider identity drift was observed. Preserve the actual bundle and failure evidence.
Settle exact inventory custody before requesting a fresh checkpoint. This attempt
and window are closed. R30 and all wider Leave gates remain open.
[Inventory diagnostic](../../.local/e1-access-b6/20261118T143554Z/bundle-inventory-diagnostic.json).
