---
title: 'Observe Leave E1 recipient payload and service stages'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-contention-contrast-20261123/readiness.md'
  - '.local/e1-opening-current-observer-20261123/verification.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Extend the private E1 observer to validate the HTTP payload boundary separately from
the ASGI terminal body event and localize waits within Access and People. Verify
framing, overlap and partial evidence offline. Use the existing 25 ms actual-role
admission and a fresh source-bound nonce for any eligible native diagnostic.
Keep historical receipts, the unclassified warmup Save, failed fixture custody,
workload and stops, 250 ms acquisition hold, production pooling deferral, and pause
on unchanged ordinary repeats. Both-scale ordinary qualification and D3 stay open.

</frozen-after-approval>

## Implementation Notes

Create a successor under `.local/e1-opening-stage-observer-20261123/` using the
current observer entry, strict source binding and custody flow. Observe scalar
framing at owner and caller boundaries and validate stage containment and identity
in the aligner. Reuse the Access provider hop and dedicated connection and driver
SQL hooks, plus the People organization hop and SQL hooks. Preserve role counters
and sample wall cost independently of CPU anomalies. Keep role runnable rates at
fixed window scope. This private proof changes no runtime, scaffold, shared UI,
agent guidance or ADR. Record evidence in the Leave handoffs and D00.

The implementation uses the inherited private launcher and derives the same
browser and fixture scripts. `service_spans.py`, `wire_body.py` and
`owner_stages.py` observe scalar framing and stage events. `align.py` keeps
legacy interpretation for legacy sources and joins the successor using matched
wire-byte counts. `reconcile.py` and `stage_report.py` retain separately supported
results and report fixed role windows. Focused controls and commands are indexed
in [verification](../../.local/e1-opening-stage-observer-20261123/verification.md).

The bound run admitted at 3.220 ms and stopped under the original cadence
guard after 21.001 measured seconds. It joined every observed action and
retained all 501 wall samples. Independent custody matched both retained
fixtures. This completes the private observer checkpoint. Ordinary
qualification and D3 remain open.
[Native result](../../.local/e1-opening-stage-observer-20261123/native-outcome.md).

## Review Triage Log

- Medium, repaired. The browser join used ASGI termination for Save and Open
  ordering. A controlled 60 ms empty-terminator delay caused one lost join.
  The corrected join uses the validated owner payload boundary and retains
  terminal time independently. All 3,000 control joins pass.
- Medium, repaired. Fixed-window runnable rates accepted inconsistent optional
  delta fields. They now use successive absolute counters for the bound role.
  An invalid derived delta no longer interferes with independent wall, role or
  request evidence. Reconciliation retains alignment if stage-report output fails.
