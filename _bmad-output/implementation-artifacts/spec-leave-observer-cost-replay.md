---
title: 'Measure Leave observer CPU cost under concurrent trace replay'
type: 'chore'
created: '2026-11-22'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-full-window-20261122/observer-comparison-readiness.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Determine whether per-request observer CPU and write elapsed time can be measured with concurrent writers while retaining the evidence needed for Leave attribution after interruption. Replay the same owner inputs with synchronous recording alone and with per-request measurements. Record what the host and workers witness alongside elapsed timings.

Given complete inputs, both modes must preserve exact source events after removing only the extra cost field, and all 372 short and 537 full-window request joins must still reproduce. Given an abruptly stopped writer, complete records already written must remain usable, and an unfinished request must not receive a complete cost observation. Keep the used production code and sealed native inputs in custody. This comparison uses retained, local synthetic events.

</frozen-after-approval>

## Implementation Notes

Use one private frame. The full-window service observer uses synchronous line buffering and already stores whole-process write elapsed time. Reuse the retained short and full alignment entry points and source receipts. Compare four concurrent writer processes under inherited affinity and under a declared shared-CPU stress condition. A cost receipt ends at the last written pre-terminal event. Nested owner costs are interpreted as separate thread measurements. Record host pressure from Linux and worker runnable delay when available. No buffering change is being evaluated for adoption here. Assessment covers proof tooling and documentation, with no scaffold, shared UI, agent-context, or ADR edits.

Implementation scope is [observer_cost.py](../../.local/e1-opening-observer-cost-20261122/observer_cost.py),
[replay.py](../../.local/e1-opening-observer-cost-20261122/replay.py) and
[test_observer_cost.py](../../.local/e1-opening-observer-cost-20261122/test_observer_cost.py).
The prototype appends CPU, elapsed and successful prior-row count to the
terminal row of each witnessed trace. Every other event remains byte
equivalent. The replay measures whole writer cohort cost separately from
those per-request counters, so it includes the additional instrumentation
bookkeeping. Linux aggregate CPU pressure and per-writer schedstat counters
are measured over the replay arms. The stress case pins the four replay
processes to one allowed logical CPU. Both modes alternate order six times.

## Review Triage Log

- High, interruption reader rejected the whole stream after a torn final line. The observed complete prefix was reachable. The repair injects a torn suffix in the real process-stop control and validates the independently witnessed prefix.
- High, an unchanged plain output could pass timed verification. The repair requires complete or absent cost evidence according to each recorded trace on every trial.
- Medium, parsing and re-encoding could hide a duplicate non-cost JSON member. The repair checks raw bytes after accounting for the exact appended terminal cost field.
- Medium, the receipt kept only root statistics and omitted linked owners' per-request measurements. The repair summarizes linked owners across trials and retains their action-level records from the first timed trial in each condition.


## Verification

The final replay covered 48 complete arms and one abrupt-stop arm. All 372
short and 537 full-window joins reproduced. The abrupt stop preserved 401
supported joins and excluded two unfinished requests from cost claims. Eight
controls passed on each selected interpreter. The focused review's four
findings were repaired. Retained evidence and the native integration checkpoint
are in the [comparison findings](../../.local/e1-opening-observer-cost-20261122/findings.md).

The D00 spec window observed 43 requests across two attributable sessions.
It includes implementation, focused review and replay verification through its
cutoff. [Usage](../../.local/factory-usage/reports/138bec068001bd69ee9f24fd.json).
