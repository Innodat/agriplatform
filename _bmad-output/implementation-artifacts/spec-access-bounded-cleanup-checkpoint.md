---
title: 'Access B1 acquired-lease cleanup feasibility checkpoint'
type: 'chore'
created: '2026-11-16'
status: 'done'
disposition: 'deferred'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/_bmad-output/implementation-artifacts/e1-access-b-readiness.md'
  - '{project-root}/platform/docs/development/factory-improvement-study.md'
---

<frozen-after-approval reason="proposed proof-only scope; checkpoint1 decision outstanding">

## Intent

**Problem:** B0's acquired-connection exit fault exceeds SQL2s. Shielded exit, public
driver cancellation waits and disposal of only idle connections prevent an active B
readiness claim. B0 is done; repeating it supplies no new candidate evidence.

**Approach:** Test the canonical proposed acquired-lease cleanup design in one isolated
proof, using B0's retained exact runtime bundle read-only. This evaluates public explicit
connection lifecycle plus lease-owned close-before-cancel, never a new pool or library
patch. A pass covers only acquired leases; stalled acquisition remains unresolved.

## Boundaries & Constraints

**Always:** Keep Python3.15, SQLAlchemy2.1.4/Psycopg3.3.6/greenlet3.5.6, pool5/overflow0/
checkout250ms, SQL2s/capability5s/discovery3s and shutdown20s. Use one absolute SQL deadline
and an inner200ms cleanup reserve. Read-only source/bundle hashes before and after; no
qualification/dependency/package replay. Declare actual start/deadline, Linux/Windows
space and a fresh nonce clone from the previously approved synthetic People template
before execution. Only this fresh clone receives its tiny restricted probe table.
Preserve original B0 clone/table, receipts and sources. Bound the new checkpoint to
30minutes,256MiB new disk, zero downloads and external inference calls,90s per probe.
Stop at first genuine nonpass or bound/source/isolation violation; later stages remain
unexecuted. Retain failures and perform only owned terminal cleanup with custody.

**Never:** Active B integration/dependencies, borrowed-fixture writes, SQLAlchemy or
Psycopg internals patches, bespoke pools, private driver access, new socket timers that
outlive their lease, timeout relaxation, C/People/Q1/Q2 decisions, HTTP/current-grant or
performance acceptance, full B0/qualification replay, production/deployment/commit/push.
Do not infer server rollback from caller timeout or socket close. No acceptance claim
for stalled acquisition or event-loop starvation.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- |
| Exit fault | Acquired transaction; same declared2.2s public rollback-hook delay | New candidate returns and safely discards within original SQL2s; original0, backend/locks observed separately | Stop on bound/task/disposition failure |
| Driver wait | Actual backend in query wait before cancellation | Driver-close-before-owner-cancel, owner quiescence, clean replacement and context | No concurrent SQLAlchemy invalidation; retain first failure |
| Reborrow | Normal checkin then a different lease crosses original deadline | Synchronously retired old token cannot close new borrower; context/read-only preserved | Actual backend/driver identity and late-horizon witness |
| Shutdown | At least one held active lease when shutdown starts | Stop admission, close/drain owners and deadline tasks, then dispose within20s | Surviving task/backend/checkout fails; no recovery claim |

</frozen-after-approval>

## Code Map

- `platform/docs/architecture/contracts/access-pooling-and-own-decisions.md` — canonical candidate and remaining acquisition gap; do not duplicate it as a second design.
- `.local/e1-access-b-feasibility/20261116T171821Z/` — immutable original executed source, failed matrix, private clone binding and sealed5429-file runtime; read only.
- `services/access/tests/probe_pool_bounds.py` — existing guards/actual-role witnesses to reuse conceptually; preserve completed B0 source and portable tests.
- `services/access/tests/probe_pool_cleanup.py`, `test_pool_cleanup_guards.py` — proposed new bounded proof/control files only, imported through an external overlay rather than modifying the sealed bundle.
- `services/access/main.py`, `database.py`, `pyproject.toml`, `uv.lock` — unchanged; no owner runtime acceptance from this proof.

## Tasks & Acceptance

**Execution:**
- [x] New frame — preserve immediate sources/index/usage and record approved scope, original B0 identities and actual resource/deadline observations.
- [x] `test_pool_cleanup_guards.py` — observe missing-proof RED; guard clone ownership, deadlines, source/bundle mismatch, primary-failure persistence and no late-stage continuation.
- [x] `probe_pool_cleanup.py` — implement only the canonical public-API candidate and four sequential witnesses, with separately attributed caller/cleanup/backend observations.
- [x] New frame — create one guarded fresh clone; run once, stop at first nonpass, independently reconcile actual task/backend state and original0/lock observations. Retain logs/source preimages. Review proof controls through all three dispatch layers; repair controls without replaying native stages for freshness.
- [x] `e1-access-b-readiness.md`, Leave handoff and factory state — record pass/defer, unexecuted stages, actual coverage and next acquisition-readiness action. Record scoped cleanup after terminal verification.

**Acceptance Criteria:**
- Given the declared fresh clone and sealed runtime, when each new stage executes, then actual restricted-role witnesses and the original bounds determine pass/fail; outer timeouts never replace server observations.
- Given any first failure, when the runner finalizes, then original evidence persists, later stages are unexecuted and disposal is reported separately from shutdown acceptance.
- Given any outcome, when readiness is updated, then active B remains deferred until acquisition and owner integration readiness are separately resolved.

## Implementation Notes

Planning only at BMAD checkpoint1; no new begin marker, native test or fixture action.
Read-only Sol/High investigation and coordinator inspection support the candidate,
not bounded execution. Scaffold/shared UI/agent context/ADR: no changes; documentation
updates the existing proposed owner contract. Accepted ADRs remain immutable. Commands
must be finalized against the approved new frame and native guards before execution;
no missing credentials/fixture bindings are invented in this draft.

## Spec Change Log

## Review Triage Log

## Approved implementation continuation

User `next` approves this concrete B1 proof-only checkpoint, not active B integration.
Frozen intent remains byte-identical to the saved approval. Current frame: `.local/e1-access-b-cleanup/20261116T194029Z/`; its `experiment-plan.json` fixes actual start/deadline/resources and original source identities. Use that original deadline throughout. No new toolchain/package/dependency qualification or B0 replay.

Selected implementation: gpt-6.1-sol/high, context-free BMAD dispatch. Reuse B0 frame `prepare_native.py`, `execute_native.py`, `native-source-executed.py` as read-only references, and existing `identity_native_guard.py`/private-json guards. Write B1 orchestration only in the new frame, and new proof/control modules only in the Code Map. Verify the retained5429-file bundle against its existing provenance before/after; do not package/copy it. Use its actual interpreter/site-packages through a new external source overlay. Record caller timing and server cleanup separately. Source template private path/hash and original clone identity are in the plan; never print URLs or credentials. Keep a private fixture binding for the fresh clone.

Coordinator updates final handoff/readiness/study and usage, and independently audits all actual results and review layers. Implementation may update non-frozen spec notes/tasks with its real evidence. D03 executes sequentially at a terminal product checkpoint; do not run it in parallel with native B1.

## Implementation evidence — 2026-11-16

Dispatch implementation used selected Sol/High; this is proof-only work. The original
frame/deadline remain `20261116T194029Z` / `20:10:29.931912Z`. No active owner runtime,
dependency manifest/lock, accepted ADR, scaffold, shared UI or agent-context change.
Coordinator owns final readiness/Leave/study updates, independent observations and
all three formal review layers.

- New proof/control sources: `services/access/tests/probe_pool_cleanup.py` and
  `test_pool_cleanup_guards.py`. Frame-only orchestration uses B0's retained exact
  packaged Python/site-packages through an external overlay. Original B0 source,
  matrix, clone, private bindings and5429-entry bundle are unchanged by implementation.
- Missing-module RED is retained in `guard-red.log`; initial new controls pass14.
  New plus existing native-target controls pass38in0.31s before native execution.
  Terminal portable new/B0/native-target controls pass50in0.52s using
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 services/access/.venv/bin/python -I -B -m pytest -p no:cacheprovider services/access/tests/test_pool_cleanup_guards.py services/access/tests/test_pool_probe_guards.py services/access/tests/test_identity_native_guard.py -q`.
  These synthetic controls do not establish database or server-cleanup acceptance.
- Initial manifest verification raised `KeyError` because its first implementation
  assumed every manifest entry had a file hash; the existing bundle also records
  symlinks. Reusing the owner's `verify_runtime.inventory()` corrected this setup
  control before any fixture action. The full first source preimage was not captured;
  `setup-verifier-failure.txt` explicitly labels its reconstructed transcript excerpt.
  Excessive provenance/symlink output and an extra workflow render are factory overhead.
- First native preparation refused in the sandbox's native-target guard before any
  fixture declaration. Exact host-access continuation created one fresh nonce clone,
  `apc_88a737ddad7b_ed183f33db6d4999b10fb3e224bc1d4c`, from the approved synthetic
  template. Tool host-access justification preceded execution; the separate JSON
  environment-repair receipt was written after provisioning and says so without
  backdating. Only this new clone received `public.b1_pool_state`.
- Sole packaged native invocation exits1in9.321663s. Exit-fault stage records caller
  and serialized disposition in1.828153s; close precedes owner cancellation, owner/
  timer finish, original0/lock reacquisition and no backend/lock remain separately
  observed. A different clean backend/context follows. This is injected2.2s fault
  behavior, not ordinary rollback latency.
- Driver-wait records actual restricted backend in PgSleep with a transaction and
  RowExclusiveLock. Driver closes before owner cancellation; caller completes in
  1.801028s. Backend/transaction/lock remain at the separate observation and a300ms
  lock reacquisition fails (`LockNotAvailable`), ending this stage after2.141638s.
  **Scope/control violation:** executed driver-wait sets PostgreSQL
  `statement_timeout='10s'`; caller's absolute2s stays in place, but this undeclared
  server-timeout relaxation prevents interpreting this row as an unchanged-conditions
  B1 acceptance/failure or ordinary-runtime server timing. Preserve it only as
  nonconforming fault evidence. No native correction/replay is authorized here.
- Matrix stops at that first nonpass; reborrow and active-lease shutdown are
  **unexecuted**. Owned task/disposal completion is separate: the final observation
  still shows the server transaction/lock, so it establishes no rollback or shutdown
  recovery. Native log also retains SQLAlchemy's closed-connection pool-reset warning.
  Independent later server reconciliation is coordinator-owned.
- `native-plan.json`, `executed-probe_pool_cleanup.py`, source/execution hashes,
  native matrix/log, runtime versions/extension hash and `implementation-outcome.json`
  retain actual execution. Bundle/source after verification passes. Failed clone/table
  remain retained; no qualification, dependency replay, downloads, Docker container/
  volume creation, migration, commit, push or deployment ran.

Active B remains deferred. Pre-driver acquisition, owner integration, HTTP/current-
grant and performance acceptance remain unresolved; the two unexecuted rows provide
no evidence. Proof-control review/triage and final custody are next, with no native
replay for freshness.

## Review Triage Log — completed three-layer pass

- B1 medium/patch: undeclared10s server timeout; original source/receipt remains nonconforming; remove override without native replay.
- B2 medium/patch: invalidation/close failure bypasses unconditional completion deregistration, enabling self-gather.
- B3 medium/patch: diagnostic observer failure can skip owned terminal shutdown.
- E1 medium/patch: duplicate B3 observation dependency.
- E2 medium/patch: cleanup-only failure marks receipt failed but can leave process successful.
- E3 medium/patch: disposal exception can replace the primary operation failure.
- E4 medium/patch: elapsed assertion alone cannot enforce shutdown20s when awaits stall.
- E5 medium/patch: synchronous admin observation inside lease blocks the deadline timer.
- E6 medium/patch: duplicate B1 timeout violation.
- V1 medium/patch: preverified regression gap: either URL database can differ without a negative control.
- V2 medium/patch: duplicate B1 timeout violation.

Eight shared-root proof-control groups; all fixes stay within the existing proof-only intent. Original executed source and native results remain immutable. Missing edge/verification review layers resumed after session recovery; the completed original Blind Hunter findings were retained rather than rerun. Retained implementation agent was unavailable after recovery, so coordinator applies control-only patches inline.

## Terminal disposition — 2026-11-17

**Proof checkpoint done; active B deferred.** Checked tasks above record execution,
review and disposition, not four successful native witnesses. Original frozen intent
is unchanged. One native matrix ran; reborrow and active-lease shutdown remain
unexecuted. Driver-wait is nonconforming because of the10s server override. The
independent read-only observation at19:48:33.572795Z found no runtime backend/relation
lock, original0 and successful lock reacquisition: eventual recovery only, not SQL2s
rollback. Retain the failed clone and original executed sources/receipts. No native
replay, dependency/toolchain qualification or active owner change.

All three BMAD layers returned before triage. Eleven individual findings in eight
root groups were patched in proof controls. Two followups were also patched: V3
strengthens the test to inspect the complete emitted driver-wait SQL (the exact former
10s override is killed in a separate isolated mutant); E7 refuses an ineligible fault
before lease/task/SQL because the retained1500ms server cap precedes the1800ms lease
alarm. A valid future driver-wait fault design remains open. Completion bookkeeping,
primary-failure preservation, independent finalization, cleanup-only exit failure,
executing shutdown bound, asynchronous observations and both URL database negatives
are covered. Edge and verification followups confirm the repairs with no outstanding
proof-control finding; no native acceptance is inferred.

Control-repair RED:7failed/16passed. The first default-sandbox repaired run stalled
at an asyncio thread offload and was interrupted (exit130); its original supervisor
bound coverage is unknown. Separate host verification enforced28s plus2s kill grace.
Final command:

```sh
timeout --signal=TERM --kill-after=2s 28s env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 services/access/.venv/bin/python -I -B -m pytest -p no:cacheprovider services/access/tests/test_pool_cleanup_guards.py services/access/tests/test_pool_probe_guards.py services/access/tests/test_identity_native_guard.py -q
```

Result: **60passed in0.25s**. Exact-timeout mutant:1expected failure in0.21s. Receipts,
preimages and review completion: `.local/e1-b1-resume/20261117T022744Z/control-repairs/`.
Current proof code is synthetic-control-verified and differs from immutable original
native code. Scaffold/shared UI/agent-context/accepted ADR impact: none; documentation
updates only, no promotion or active runtime/dependency/generator change. No commit,
push or deployment under the retained user restrictions.

Session recovery found50empty artifacts in the original D03 attempt; surviving exit
codes alone cannot establish its mutation result. Cause unknown; retain originals.
User `retry` authorized a new bounded isolated D03 plan, which passes10controls and
kills precisely the foreign-org mutation (9pass/1expected failure). Active sources
are preserved; archived38source entries precede removal of the successful duplicate
project/tmp. Logical272708bytes removed, physical host reclaim unknown. D03 does
not replace native authorization/RLS/release assurance or establish factory savings.
D04 desk execution is deferred pending invocation/project/data/spend/shared-harness
prerequisites. Next product action: design an eligible unchanged-timeout acquired-
lease fault and resolve pre-driver acquisition before proposing a new checkpoint;
never extend the expired B1 plan or replay B0 for freshness.
