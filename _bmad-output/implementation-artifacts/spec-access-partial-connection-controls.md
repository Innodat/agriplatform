---
title: 'Portable partial PostgreSQL connection ownership controls'
type: 'chore'
created: '2026-11-19'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '.local/e1-access-resolver-recovery/20261119T034612Z/readiness.md'
---

<frozen-after-approval reason="human-owned intent; in-scope implementation authorized under normal readiness">

## Intent

Implement an isolated portable partial-connection owner in
`.local/e1-access-resolver-recovery/20261119T034612Z/partial_connection.py` with focused tests in
`.local/e1-access-resolver-recovery/20261119T034612Z/test_partial_connection.py`. Own a default-profile synthetic PGconn attempt
from public connect_start through connect_poll, explicit finish or default-wrapper
handoff. Use injected starter, wrapper constructor, asyncio-style readiness selector
and monotonic clock, never actual driver/runtime resources. Continue implementation
and review without separate permission; native execution is unapproved.

## Boundaries & Constraints

**Always:** original SQL start fixes `sql_deadline=min(request_deadline,start+2)` and
`cutoff=min(start+.250,sql_deadline-.200)`. Check the original cutoff before/after each
synchronous operation, including terminal OK, nonblocking setter and constructor,
and immediately before explicit handoff. Readiness registration cannot renew clocks.
Retain explicit PGconn ownership once connect_start returns. Fence before removing
watchers and finishing. Remove the prior reader/writer before polling; reread the
socket after poll and fence stale callbacks by registration generation even if an FD
number is reused. A cancelled/expired/failed owner cannot resurrect or transfer.
Report finish and watcher disposition independently, with cleanup timely only before
original SQL deadline. No garbage-collection proof, silent cleanup error or raw
conninfo/native error text in observations. Handle late start returns by disposing
the returned handle; synchronous native calls cannot be preempted.

**Never:** import actual Psycopg/SQLAlchemy, use real selectors/sockets/processes/SQL,
change old proof/runtime sources, replay R46 or qualification, integrate into Access,
choose a production TLS/GSS/address policy, add options/multi-host pooling or claim
complete checkout. Default constructor compatibility remains future native evidence.
The scope ends at explicit same-handle wrapper transfer before the original cutoff.
After transfer the controller must never finish that externally owned handle.

## I/O & Edge-Case Matrix

| Given | When | Then |
| --- | --- | --- |
| Synthetic pre-resolved immutable conninfo, valid original budget | Start/poll READ or WRITE, change FD then OK | One owned handle; old watcher removed before next poll; current watcher only; nonblocking1 before constructor; same handle transferred once before cutoff. |
| Immediate BAD, FAILED/unknown poll, native/property/constructor error | A phase fails | Fence; remove readiness and finish exactly once where a handle exists; no wrapper exposed; safe typed phase/error evidence only. |
| Original budget mostly consumed, late start/poll/OK/nonblocking/constructor or expired READY | Call, callback or take | No late result/transfer, explicit bounded cleanup under original SQL deadline; no new attempt/budget. |
| Cancellation/retirement, queued old callback or reused FD number | Old callback fires or transfer is retried | No native poll/use-after-finish, new registration effects or ownership resurrection; transferred handle remains caller-owned. |
| Removal/finish raises or completes at/after SQL deadline | Dispose | Retain failed/incomplete or late evidence; never claim quiescence from caller completion alone. |

</frozen-after-approval>

## Code Map

- `.local/e1-access-resolver-recovery/20261119T034612Z/readiness.md`: source-ready isolated boundary and blocked production
  first-stop/lifespan, profile and SQLAlchemy handoff requirements.
- Pinned `psycopg/generators.py:72–105`: BAD/poll READ/WRITE/OK/FAILED, changing socket,
  nonblocking1; `psycopg/_connection_base.py:99–122,437–441`: default same-handle wrapper.
- R46 sources/results are immutable evidence, not a runtime import/test dependency.

## Tasks & Acceptance

- [x] `partial_connection.py` — one injected owner with original immutable bounds,
  start/readiness/expiry/cancel and explicit take operations. Return safe observable
  state and separate resource disposition; no automatic task/timer/I/O creation.
- [x] `test_partial_connection.py` — behavioral acceptance RED then incremental TDD
  for every matrix row, including operation order, FD change/reuse, stale callbacks,
  pre/post-call deadline races, late constructor/take, cleanup failures and transfer
  boundary. Use inert fakes only; retain exact RED preimages/commands/logs before fixes.
- [x] `verification.md` — requirement-to-test mapping, exact source hashes and commands,
  chronological RED/GREEN evidence, limitations. Do not label first passing tests or
  missing-module setup errors as behavioral RED.

Given these controls, when new portable acceptance and independent review complete,
then only physical-owner control readiness is claimed. Source tests do not establish
native timing, constructor compatibility, deployed security profile or full checkout.

## Implementation Notes

- Scope selected from independent R47 source investigations. No intent gaps or irreversible
  operations. Footprint is isolated proof files/spec/docs; dispatch because resource
  lifetime/readiness and handoff boundaries need consequential focused ownership review.
- Selected implementer GPT-6.2 Sol/High and reviewers GPT-6.2 Astra/High, following prior
  user model selection; provider routing remains unknown. Retained BMAD snapshot reused.
- Scaffold/shared UI/agent context/accepted ADR impact none; no schema/release operation.
- Parent owns shared current records, usage and custody; implementer edits only this
  spec's implementation notes and its new isolated proof files.
- The injected owner and its 27 behavioral tests passed on system Python 3.12.3 and
  retained Python 3.15.0. The [implementation verification](../../.local/e1-access-resolver-recovery/20261119T034612Z/verification.md)
  records the matrix, commands, source hashes, and actual RED and GREEN results.
  Independent review remains open.
- The first review repair closes invalid or unavailable clock paths, keeps disposal
  independent when timing is unknown, normalizes invalid finish responses, and
  disposes before propagating interrupted polls. Literal libpq return codes and
  late poll exception precedence have direct coverage. All 35 tests passed on
  both interpreters. The verification record retains the focused failures and repairs.

## Review Triage Log

- PC-E1 — medium / patch — partial_connection.py:226: NaN/nonfinite clock after construction makes all cutoff comparisons false and permits unobserved-time handoff. Fail closed on invalid time.
- PC-E2 — medium / patch — partial_connection.py:226: Clock exception after claimed handle escapes without retiring the CONNECTING owner. Dispose owned handle, with typed failure.
- PC-E3 — medium / patch — partial_connection.py:356: Clock exception while stamping removal aborts finish of already-cancelled owned handle. Retain timing unknown and continue disposal.
- PC-E4 — medium / patch — partial_connection.py:349: Unexpected finish return string is copied into public ResourceEvidence.reason. Validate cleanup result type before exposing fixed typed evidence.
- PC-B1 — medium / patch — partial_connection.py:356: Same timestamp failure blocks finish as PC-E3, reproduced via waiting cancel and raising clock.
- PC-B2 — medium / patch — partial_connection.py:217: KeyboardInterrupt during poll propagates while handle remains pending. Retire/dispose before propagating the interruption.
- PC-V1 — medium / patch — test_partial_connection.py:156: Preverified ABI verification gap: driver fake and code share PollStatus integer assignments. Use independent1/2/3 and0 inputs with reader/writer/transfer/failure assertions.
- PC-V2 — medium / patch — partial_connection.py:238: Preverified late-exception gap: a readiness poll reaching cutoff then raising RuntimeError/CancelledError lacks deadline assertion. Require EXPIRED/POLL/DEADLINE and one finish.

All three configured review layers returned before triage;8 findings across5 repair roots,0 deferred. Resource ownership must stay explicit if the injected time source/operation adapter fails; no native evidence is inferred.

Repair closure review: all three layers returned before triage.

- PC-B3 — medium / patch — Cleanup operation/clock KeyboardInterrupt leaves already attempted resource permanently PENDING.
- PC-E5 — medium / patch — Cleanup operation interruption leaves PENDING despite failed operation; record FAILED/INTERRUPTED before propagation.
- PC-E6 — medium / patch — Post-cleanup timestamp interruption loses completed disposition and retains finished handle; preserve COMPLETE/unknown timing before propagation.
- PC-V3 — medium / patch — Preverified missing one-shot handoff clock interruption test; require FAILED/TAKE/INTERRUPTED, one finish, no later transfer.
- PC-V4 — medium / patch — Same independently reproduced cleanup interruption/late timestamp root as PC-B3/E5/E6.

Five findings across2 repair roots,0 deferred. Source tracing confirms cleanup assignment is skipped on BaseException, leaving permanently pending evidence; the handoff gap is accepted as filed.

Final closure:40 parent cases passed on both system3.12.3 and retained3.15.0; all three review layers returned no remaining findings.13 findings patched across7 roots over two repair rounds,0 deferred. No native execution or prior proof/qualification replay. See local review-closure.json and parent-final-verification.json. HEAD/index preserved; no commit under the retained custody boundary.
