---
title: 'Access B0 — bounded ordinary pool feasibility'
type: 'chore'
created: '2026-11-16'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/_bmad-output/implementation-artifacts/e1-access-b-readiness.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Proposed Access pooling lacks verified Python3.15 asyncio dependencies
and bounded cancellation/cleanup evidence.

**Approach:** Prove or stop an isolated SQLAlchemy/Psycopg checkpoint before active B
integration; the proposed canonical contract owns B's design.

## Boundaries & Constraints

**Always:** Selected Python3.15/uv0.13.1, SQLAlchemy2.1.4/Psycopg3.3.6, standard async
Core pool. Preserve active source/locks/index, historical evidence/markers/fixtures
and clock boundaries. Retain failures; outer timeout proves no bounded server rollback.

**Never:** Active runtime changes, C/People/Q1/Q2, library patches, bespoke pool,
borrowed-fixture writes, qualification replay, threshold relaxation, commit/push/
deployment/production or latency/savings credit.

## I/O & Edge-Case Matrix

| Scenario | Input/state | Expected witness | Failure handling |
| --- | --- | --- | --- |
| Dependency | Isolated copy plus asyncio extra | Selected-runtime import, driver operation and frozen offline package | Stop if incompatible; no toolchain substitution |
| Reuse | Restricted connection across synthetic accounts/orgs | Transaction-local context clears; read-only retained per transaction | No authority inferred from GUCs alone |
| Exhaustion | Five held connections, sixth caller | No overflow; checkout obeys250ms and smaller remaining budget | Record actual wall interval/error |
| Cancellation | Connect/query/rollback/exit interruption | Within declared existing bound; clean reuse or invalidation/replacement | First real failure stops; preserve backend/lock evidence |
| Shutdown | Active checkout plus service shutdown | Owned work ends before disposal; no orphan cleanup | Dispose alone is insufficient |

</frozen-after-approval>

## Code Map

- `services/access/tests/probe_pool_bounds.py` — proof-only harness, standard pool,
  restricted PostgreSQL, sanitized receipts.
- `services/access/tests/identity_native_guard.py` — reuse approved local target/run/
  network checks; one fresh exclusive nonce-bound clone, no A/opening fixture reuse.
- `services/access/{pyproject.toml,uv.lock,deployment/package_runtime.py}` — read-only
  seeds for an isolated owner copy. Add asyncio extra only in that copy.
- [Readiness map](e1-access-b-readiness.md) — consumers, budgets, installed-code
  evidence and later integration. Those runtime paths stay unchanged.

## Tasks & Acceptance

**Execution:**
- [x] `services/access/tests/test_pool_probe_guards.py` — characterize wrong
  target/nonce/role refusal before connection, then implement harness guards.
- [x] `.local/e1-access-b-feasibility/<run>/` — record source/tool/resource identities
  and concrete plan before execution: one clone, pool5/overflow0,60minutes,1GiB new
  disk,100MiB downloads,90seconds/probe, zero external inference API calls; stop
  at first dependency, guard, source or genuine deadline failure.
- [x] Isolated `pyproject.toml`/`uv.lock` — resolve SQLAlchemy asyncio extra with
  selected tools; record greenlet/build artifacts, actual driver and frozen offline
  owner bundle. Active dependencies stay unchanged.
- [x] `services/access/tests/probe_pool_bounds.py` — execute matrix sequentially.
  Keep connection/query/cleanup/total wall bounds distinct, with positive SQL
  deadlines inside2s SQL and5s capability/3s discovery totals. Prove smaller remaining
  checkout bounds. Label injected cleanup delays as faults; preserve first nonpass.
- [ ] Same harness/frame — observe backend identity, transaction/lock disposition,
  clean next borrower and active-lease shutdown within the existing20s graceful
  window. No stale timer may affect another borrower.
- [x] `e1-access-b-readiness.md` — record continue/defer/reject, exact limits,
  BMAD reviews, failures and successful cleanup. Active B needs separate approval.

**Acceptance Criteria:**
- Given a compatible isolated dependency graph, when selected-runtime async SQL and
  offline packaging execute, then imports/artifact provenance and actual driver pass.
- Given the matrix and fixed bounds, when a probe runs, then record a witnessed pass
  or stop with the original nonpass and a concrete disposition; never weaken a bound.
- Given completion, when deciding B readiness, then every required witness is linked
  or explicitly unresolved and active source/data/authority remain preserved.

## Implementation Notes

2026-11-16 — User approved and continued B0 only. Approved frozen block is locked.
Evidence frame `.local/e1-access-b-feasibility/20261116T171821Z` contains immediate source preimages, HEAD/index,
previous usage hashes and the approval. Selected implementation/review: Sol High.
Record the exact experiment plan before execution and preserve first nonpass.
No active dependency/runtime change or B integration approval. Honor the approved
stop rule even if later matrix cases remain unexecuted; report them unresolved,
never as passing. The coordinator owns formal review and terminal custody.

## Spec Change Log

## Review Triage Log

| Finding | Verdict / route | Verified evidence |
| --- | --- | --- |
| B1 | medium / patch | Server observation in active.update/finally executes before original error save/dispose; an outage replaces failure and skips disposal. |
| B2 | medium / patch | The elapsed check uses fresh start, not experiment declared_at; a late continuation executes beyond original60minutes. |
| B3 | medium / patch | Sync/package have no download/disk supervisor; shared cache growth is excluded. Actual full wire coverage is already disclosed unknown. |
| V1 | medium / patch | Pre-verified gap: cleanup records after_cleanup value and lock_reacquired_value, but does not assert either equals original0. |
| V2 | medium / patch | Same supported observation-before-save/dispose failure path as B1. |
| E1 | medium / patch | Observation outage can replace primary failure and prevent final cleanup/save. |
| E2 | medium / patch | Committed increment1 can pass if cleanup is timely; next borrower checks context, not stored value. |
| E3 | medium / patch | query_cancel starts task before witness; startup/witness failure has no encompassing finally to cancel/join task. |
| E4 | medium / patch | Continuation timeout may exceed remaining original experiment budget. |
| E5 | medium / patch | Source hashes are checked only in final receipt flag; later commands run and status can be passed despite changed inputs. |

All three layers returned before triage. Ten findings group into six internal proof
guard fixes; no active B integration change. Executed sources archived before edits;
original native receipt, fault/bounds and stop remain unchanged. V1 is a pre-verified
verification gap; other claims follow directly from the recorded source control flow.

Coordinator checkpoint: review proceeds on the approved stopped experiment. The
active-lease shutdown task stays unchecked/unexecuted because the first genuine
nonpass requires stopping. B0 completion means a witnessed disposition, not a pass
of every pooling property. No stopped matrix row is rerun to satisfy generic audit.

## Design Notes

Planning assessment: no product-intent gaps; real dependency/cancellation uncertainty
is the experiment's question. Scope is proof machinery and isolated synthetic writes,
not production integration. Source evidence alone cannot establish actual bounds.
Scaffold/shared UI/agent context/ADR: no change; document owner proof and limitations.

## Verification

Proposed focused guard suite: selected Access Python `-I -B -m pytest -p no:cacheprovider
services/access/tests/test_pool_probe_guards.py -q` with plugin autoload disabled.
The harness consumes a private fixture path and writes sanitized receipts; exact
commands/source/resource bindings are sealed before execution. Observe the failing
guard before implementation. At approval, no probe or new dependency verification had run; executed results follow below.


### B0 stopped checkpoint — 2026-11-16

Selected Sol High implementer observed guard RED, retained an eager-import setup
failure, then passed12pre-connection refusal checks with lazy async import. The fixed
resource/source plan is sealed in the approved frame's `experiment-plan.json`.
Selected Python3.15.0/uv0.13.1 pass; isolated `uv lock` then exits2 after4.758s on
PyPI DNS failure fetching uvicorn metadata. `dependency-result.json` preserves the
first nonpass and unchanged active input hashes. Per the approved stop rule, no
retry/sync/import/offline package/clone/native SQL/matrix ran. This establishes no
dependency incompatibility or pool bound. Coordinator setup classification/possible separately declared network repair and
every unresolved witness are recorded in [B readiness](e1-access-b-readiness.md).
At this initial checkpoint, the native harness was incomplete beyond guards/fixed
factory and no matrix checkbox was complete; the later native outcome supersedes that state. Formal review, terminal source/index custody and completion status
remain coordinator-owned. No cleanup of retained failed artifacts was performed.


### B0 native outcome — 2026-11-16

The coordinator's separately declared environment repair passes the exact original
lock command; initial DNS/setup failures remain preserved. Isolated frozen sync,
selected-runtime greenlet3.5.6/SQLAlchemy2.1.4/Psycopg3.3.6 binary import and actual
frozen offline owner packaging pass. The packaged interpreter executes actual async
SQL in one newly guarded nonce-bound synthetic clone. Active dependencies/runtime
and previous fixtures remain unchanged.

Sequential native receipt `native-matrix-result.json` passes reuse/read-only/context
reset, five-slot/no-overflow and250ms/80ms remaining checkout bounds, actual dialect
connect-path cancellation, query cancellation/rollback/clean borrower and interrupted
rollback fault. The next exit-cancellation fault **fails SQL2s**: total2.211476758s,
cancel-to-cleanup-end2.193938052s with a declared2.2s public-hook cleanup delay.
Backend/transaction/RowExclusiveLock evidence and eventual original0/lock reacquisition
are retained. No library patch, timeout relaxation or later matrix execution follows.
Active-lease shutdown remains explicitly unexecuted; final already-idle engine disposal
is cleanup only. The failed clone is retained. [B readiness](e1-access-b-readiness.md)
records **defer active B**, exact witness limits and reopening condition. This is no
ordinary rollback-latency, product-performance, HTTP/current-grant or full integration
acceptance claim. Guard/native-guard suite passes36checks. Coordinator formal reviews,
terminal custody and successful disposable package cleanup remain pending.

### Review repairs and terminal custody — 2026-11-16

All three independent Sol/High BMAD layers completed before triage. Ten supported
medium/patch findings grouped into six proof-control fixes: primary-failure persistence
and guaranteed finalization, original total deadline, frame/shared-cache/download
monitoring, rollback-value assertions, query-task cancellation/join and source-staleness
refusal. Each B1/B2/B3/V1/V2/E1/E2/E3/E4/E5 is resolved by those scoped fixes. No
intent/bad-spec/deferred review finding or active runtime change. Original executed
sources are archived under `executed-script-preimages/`; `native-source-executed.py`
remains bound to the immutable native result. The patched harness was not rerun natively.

Coordinator found and repaired a test-portability issue after the first60-check pass:
repository tests must not import ignored evidence files. Continuation tests now live
only in the evidence frame. Final exact commands, plugin autoload disabled:

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 services/access/.venv/bin/python -I -B -m pytest -p no:cacheprovider services/access/tests/test_pool_probe_guards.py services/access/tests/test_pool_probe_faults.py services/access/tests/test_identity_native_guard.py -q
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 services/access/.venv/bin/python -I -B -m pytest -p no:cacheprovider .local/e1-access-b-feasibility/20261116T171821Z/reviews/test_continuation_controls.py -q
```

Results:44passed0.22s and16passed0.06s. Synthetic fault tests verify controls; they
do not replace native results. See `reviews/post-review-verification.json`. Offline
bundle verification still matches5429sealed files; `reviews/post-review-custody.json`
distinguishes executed versus patched source hashes. Original full continuation wire
download/cache-growth coverage is unknown; new monitors cannot backfill compliance.

Successful duplicate `environment` and `.production-access-x7f__clm/environment`
payloads removed after inventory/hash custody. Exact frozen runtime bundle, failed
nonce clone, source/template descriptor, logs and preimages remain retained. Cleanup
logical file bytes106989212; Linux available change+1728512bytes, Windows0bytes;
physical host reclaim attribution unknown. No container/volume/prune/trim action.

B0 completes with **defer active B**, not a successful pool integration. Active-lease
shutdown remains unchecked/unexecuted under the approved first-failure stop. Next
prepare a supported bounded-cleanup integration design before a separately declared
focused checkpoint and later B readiness. No latency run, changed acceptance, D3
advance, commit/push/deployment/production effect.
