---
title: 'Access B2 short-statement acquired-lease checkpoint'
type: 'chore'
created: '2026-11-17'
status: 'done'
outcome: 'stopped-native-unexecuted'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/_bmad-output/implementation-artifacts/e1-access-b-readiness.md'
  - '{project-root}/platform/docs/development/factory-improvement-study.md'
---

<frozen-after-approval reason="proposed proof-only checkpoint; actual checkpoint1 approval outstanding">

## Intent

**Problem:** B1's long-statement fault relaxed server timeout, so it provides no
unchanged-conditions cancellation acceptance. Reborrow/shutdown were unexecuted;
current diagnostics also cannot prove server recovery inside SQL2s.

**Approach:** Test a new finite short-statement acquired-lease fault, then reborrow
and active-lease shutdown only if earlier stages pass. Use standard public lifecycle
and retained runtime read-only. Preserve B0/B1 results; do not replay their completed
stages for freshness. Pre-driver acquisition remains a separate unresolved mechanism.

## Boundaries & Constraints

**Always:** Python3.15/SQLAlchemy2.1.4/Psycopg3.3.6/greenlet3.5.6; pool5/overflow0/
checkout250ms; SQL2s including recovery evidence, capability5s/discovery3s,200ms inner
cleanup reserve, shutdown20s. Keep one absolute deadline. Record actual start/deadline,
Linux and Windows space and immediate source/index/usage custody before execution.
Use B0's exact5429-entry sealed bundle read-only; no package/dependency/toolchain
qualification. One fresh exclusive nonce clone from the already approved synthetic
People template; only it receives a tiny probe table. Declare30minutes/256MiB new
disk/zero downloads and external inference/90s per stage. Stop at first nonpass,
missing witness, or source/resource/bound violation; no automatic retries or tuning.
Retain failures; clean successful exclusively owned resources only after custody.

**Never:** Change B1's eligibility guard/frozen intent or original executed sources;
relax/disable timeouts, restart deadlines, library/private-generator patches, bespoke
pool, active B/dependency integration, borrowed-fixture writes, B0 replay, acquisition/
HTTP/current-grant/performance acceptance, C/People decisions, production/commit/push.
Socket close or later observation is not proof of rollback within the deadline.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- |
| New wait fault | One synthetic update, then at most eight sequential0.4s sleeps; each actual server cap1500ms | Lease alarm during a later actual PgSleep with matching PID/open transaction/RowExclusiveLock; close before cancel; caller/owners and server recovery by original2s | Stop if sequence finishes, server timeout wins, actual cap differs or near-alarm evidence missing |
| Reborrow | Normal checkin, next lease spans old alarm | Synchronous old-token retirement cannot close new borrower; context/read-only remain correct | Bound driver/backend identity and late-horizon witness |
| Shutdown | Held active lease when shutdown begins | Admission stops, owned operations/timers/observers and checkouts finish, engine disposed within20s | Surviving work fails; no claimed recovery |
| Guard failure | Changed sources/limits/fixture, late observer or deadline | Refuse before consequential proof step; preserve primary failure | Later stages unexecuted; owned cleanup recorded separately |

</frozen-after-approval>

## Code Map

- `services/access/tests/probe_pool_cleanup.py` — reuse stable public lease/coordinator
  concepts, not its refused driver-wait operation or unbounded diagnostic chain.
- `services/access/tests/probe_pool_cleanup_short_statements.py` — new proof module
  with finite operation, actual timeout readback and tracked bounded observer only.
- `services/access/tests/test_pool_cleanup_short_statement_guards.py` — new portable
  refusal/timing/source tests; existing B1 controls remain unchanged.
- `.local/e1-access-b-feasibility/20261116T171821Z/` — sealed runtime/source/failed
  result, immutable and reused read-only; verify via existing owner custody helper.
- `.local/e1-access-b-cleanup/20261116T194029Z/` — original executed B1 source/results,
  retained exit-fault witness and nonconforming row; do not modify or replay.
- New declared `.local/` frame — source overlay, guarded clone binding/orchestration,
  first-failure receipt and independently reconciled task/server evidence.

## Tasks & Acceptance

**Execution:**
- [x] New frame — capture approval, original identities, exact selected runtime and
  resource/deadline observations; guard before fixture action.
- [x] New guard tests — observe RED, cover altered/disabled timeouts, excessive/unbounded
  statements, deadline restart/late SQL, missing actual cap/PID/lock, observer uncertainty,
  early server timeout, late evidence, survivor and first-failure persistence.
- [x] New proof — track an already-connected separate observer, actual statement start/
  completion indices, alarm/driver-close/owner completion times and original deadline.
  Near-alarm evidence must finish within50ms before alarm; observation interval at most
 50ms. Reject an unestablished witness; never infer simultaneity from separate snapshots.
  Bound each observer wait by remaining time; no abandoned `to_thread` or fresh2s connect
  inside200ms reserve. Bound backend disappearance, original0 and successful lock
  reacquisition by original deadline, each with timestamp interval/uncertainty.
- [ ] New native frame — run once in declared order; stop immediately on nonpass.
  Preserve receipts before independent cleanup, all actual executed sources and result.
- [x] Readiness/handoff/study — three BMAD review layers, control-only repair without
  native replay for freshness, source custody and explicit pass/defer/unexecuted rows.

**Acceptance Criteria:**
- Given actual short statements and fixed bounds, when the lease alarm fires, then
  correlated near-alarm evidence establishes the fault and all required cleanup/server
  observations complete by the same original deadline; otherwise stop without credit.
- Given normal return/reborrow or shutdown, when ownership changes, then no old deadline
  affects a new lease and all tracked work reaches a witnessed bounded disposition.
- Given any outcome, when readiness is recorded, then only acquired-lease feasibility
  is claimed; pre-driver acquisition and active owner integration remain deferred.

## Implementation Notes

Historical checkpoint1 preparation (superseded by execution records below): no B2
begin/native/fixture action had run. Coordinator and
read-only Sol/High investigation agree to keep pre-driver acquisition separate: it
lacks a concrete resource-lifetime mechanism and requires real handshake/auth/resolver
stalls plus native FD/task/peer evidence. A creator sleep/refusal double is insufficient.
Scaffold/shared UI/agent context/accepted ADR: no changes; existing proposed contract
is authoritative. Prepared observer allowances are strict experiment eligibility,
not a product latency claim or a new universal operational requirement. No open human
intent question; implementation cannot proceed until this concrete spec is approved.

## B2 execution coordination — 2026-11-17

User approved B2 and continued this session; concrete checkpoint1 choices were
presented before implementation. Frozen block preserved verbatim. Active frame: `.local/e1-access-b2/20261117T032655Z`. Its `experiment-plan.json`
pins the actual original start/deadline and fixed resource/source conditions.
Implementation must use that frame and stop native work at its original deadline;
no deadline extension. Source/index/usage/failure preimages are captured there.
Selected dispatch: Sol High for concurrency/resource ownership. Coordinator owns
final shared readiness/handoff/study updates and D08 desk preparation; implementer
returns results/receipts and leaves shared handoff/study documents to coordinator.
Windows resource observation required read-only host permission after sandbox WSL
vsock refusal; observed16155254784bytes, separate from Linux virtual free space.

## Terminal execution result — 2026-11-17

**Stopped/unexecuted; acquired-lease feasibility is not established.** Original
03:26:55.970580Z–03:56:55.970580Z window closed without a fixture, native plan,
attempt marker or matrix/result. Sandbox setup refused `network_unavailable` in
1.739670s before fixture declaration. The exact-command host-access continuation
remained pending and was interrupted after1335.6s; no execution result, approval
rejection or native attempt is inferred. No reissue or deadline extension.

RED: missing new module, pytest collection exit2. New portable controls:32passes
in0.16s, exit0. Combined B1/B2 controls interrupted after41dots, exit130; separate
20s-supervised B1 controls stop124after18dots. Neither incomplete run is a pass.
No B0/B1 native proof or qualification replay occurred.

All three native rows (short-statements, reborrow, shutdown) are **unexecuted**;
only the guard refusal/stop branch has actual setup evidence. Existing B0/B1
results do not backfill these rows. Current-role privilege flags remain an identified
control gap entering terminal review. Full setup preimages were not archived before
the sandbox invocation: current raw snapshots are explicitly terminal/preflight
observations, not proven raw executed setup sources. Logs and original failures stay
retained. No runtime fixture/container/volume exists from this observed refusal.

The separately declared `terminal-review-plan.json` covers20minutes/32MiB and
30sper synthetic process for three BMAD layers, custody and control-only repairs.
It authorizes no DB/fixture/native replay, downloads, inference trial or changed
original deadline. Coordinator owns this terminal phase.

Evidence: [stopped receipt](../../.local/e1-access-b2/20261117T032655Z/implementation-stopped-result.json),
[terminal stop](../../.local/e1-access-b2/20261117T032655Z/terminal-execution-stop.json).
Review diff is scoped to immediate-session new proof/tests/orchestration; unrelated
dirty baseline work and private selectors are excluded, with source hashes retained
in `review-source.json`. HEAD/index remain untouched.

## Review Triage Log

All three Sol High layers returned before triage. Review scope is stopped proof
controls; no native run or receipt is fabricated.

| ID | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| BH1 | medium | patch | Outer90s starts before inner89s wait; execute_native child creates a separate session. Startup >1s lets outer kill supervisor while native survives. Shared group ownership/absolute cutoff must retain terminal evidence. |
| EC1 | medium | patch | Final save() at proof line298 precedes all cleanup. A concrete persistence OSError such as ENOSPC exits finally before owned shutdown, poller cancellation or observer closure. |
| EC2 | medium | patch | Same reachable outer/inner lifetime defect as BH1; timeout handler currently records and exits without killing detached native group. |
| EC3 | false | reject | Pinned Psycopg3.3.6 AsyncConnection.close lines210–224 has an awaited putconn only for a Psycopg pool with close_returns. Observer uses direct AsyncConnection.connect and never a pool; its selected close path sets closed and synchronously pgconn.finish(). A fabricated stalled async close is not this reachable route; asyncio timeout cannot preempt synchronous finish/event-loop starvation either. Actual elapsed late closure would still fail existing assertion. |
| VG1 | medium | patch | Code trace independently confirms BH1: outer timeout includes bundle/source verification; native has a new session and an independent89s wait. No native execution was required for this lifetime defect. |
| P1 | medium | patch | B2 verifies role name but omits current rolsuper/createdb/createrole/replication/bypassrls query retained in B1. Altered access_runtime role could be labelled restricted without actual evidence. Read and reject flags before runtime work. |
| P2 | medium | patch | Setup archives are created only after native_guard in prepare_native.py. Actual sandbox guard refused first, leaving no pre-invocation full setup source archive; later observations cannot repair historical custody. Capture code before launching guarded setup in future, preserving the original gap. |
| P3 | medium | patch | execute_native timeout handler calls save(supervisor-first-failure) before killpg. An OSError while saving can prevent owned process termination; cleanup must run even when diagnostic persistence fails. |

| P4 | medium | patch | Repaired supervisor initially recorded a late finish without failing when child/group had already exited; actual finished_at now rejects the unchanged cutoff. Targeted fake-clock RED precedes GREEN and parent45passes. |

Four repair groups: outer supervision (BH1/EC2/VG1), persistence/cleanup
(EC1/P3), actual role (P1), and setup-source custody (P2). Existing frozen intent
already requires these guarantees; no human intent change or new public surface.
EC3 is rejected on the pinned route. Historical custody gaps remain disclosed.

## Terminal verification and disposition

**Checkpoint done; native execution deferred/unexecuted.** The unchecked native task
is intentionally not credited: original setup refused and the execution window ended.
A new bounded proposal after host access is established is required before another
proof; this is not a retry permission or an extension. B0/B1 are complete, active B
and pre-driver acquisition remain deferred, and no E1 performance/readiness gate closes.

Four control repair groups are complete. Prospective setup capture does not repair
the original missing setup-preimage evidence. Original sandbox refusal stays in
`sandbox-refusal-*`; an import-side-effect repair test reached the expired-plan guard
without fixture/native work, separately retained as `terminal-red-expired-preflight.log`.
Both entrypoints are now safe to import. Supported original-defect counterexamples
show detached-child survival and persistence skipping cleanup, then clean their
exclusively owned synthetic children. No original result is rewritten as a pass.

Followup P4: **medium/patch** — repaired supervisor initially recorded a late finish
without rejecting it when the child had already exited; actual end time now fails
against the same cutoff. Fake-clock/fast-child targeted RED precedes GREEN. This
belongs to the existing supervision group; no deadline or public surface changed.
All three original reviewers confirmed repairs; edge withdrew EC3. No supported
residual finding in this control-only scope.

Independent parent command (external28s plus2s kill grace):

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout --signal=TERM --kill-after=2s 28s services/access/.venv/bin/python -I -B -m pytest -p no:cacheprovider services/access/tests/test_pool_cleanup_short_statement_guards.py .local/e1-access-b2/20261117T032655Z/test_terminal_repairs.py -q --junitxml=.local/e1-access-b2/20261117T032655Z/parent-controls.xml
```

Result: **45passed in1.36s**, exit0,1.609737s supervised wall;0failures/errors/skips.
Exact absolute argv, source/log hashes and timestamps: `parent-controls-result.json`.
This supersedes the pre-review32portable result only for repaired control sources;
it supplies no patched native result. Existing incomplete B1 control invocations
remain incomplete, and no broader native/qualification replay occurred.

| Matrix row | Actual evidence | Disposition |
| --- | --- | --- |
| New wait fault | Portable eligibility/witness/deadline/SQL controls only | Native unexecuted; no cleanup/server acceptance. |
| Reborrow | Proof implementation only; B0/B1 results remain separate | Native unexecuted; no new late-horizon acceptance. |
| Shutdown | Control ownership/cleanup regressions only | Native unexecuted; no active-checkout acceptance. |
| Guard failure | Actual sandbox refusal/expired-plan refusal, targeted source/deadline/persistence/group controls | Stop branch evidenced; original failures retained. |

Selected implementation/review: Sol High; actual routing/billing/human minutes unknown.
Scaffold/shared UI/agent context/accepted ADR: no change. Documentation: this spec,
Access B readiness, Leave handoff and factory study updated; D08 seed note added.
No app/runtime dependency/lock change, active pooling, commit/push or deployment.
B0 sealed bundle read-only terminal custody matches5429entries and pinned provenance;
this is not qualification. Current provider image/exit/OOM was not inventoried after
access refusal; no consuming fixture/container/volume was created or reclaimed.
Usage and final custody are recorded at this boundary, without overlap sums.
