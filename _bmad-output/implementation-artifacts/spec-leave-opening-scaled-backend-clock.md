---
title: 'Qualify the private scaled PostgreSQL backend-start join offline'
type: 'chore'
created: '2026-11-24'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-scaled-witness-20261123/result.md'
---

<frozen-after-approval reason="authorized by continuation from the scaled checkout handover">

## Intent

Qualify a private offline join between a dedicated Access checkout and the
same PostgreSQL backend's start timestamp. Given one bound checkout and
context-command observation with adequate independent clock coverage, report
conservative intervals before and after backend start. Refuse PID mismatch,
reconnect, missing or ambiguous observations, incompatible clock evidence
and insufficient resolution. Keep the independent clock assumption explicit
and preserve the uncertainty in the result.

Use inert records and retained receipts. The isolated proof is complete.
The offline scope has no SQL execution, live fixture or product changes.
Live shared-clock qualification, restricted-role SQL, added cost, a sealed
scaled packet and both-scale qualification remain separate open evidence.
Preserve the 250 ms hold, pooling deferral, cadence, stops and custody.

</frozen-after-approval>

## Implementation Notes

The private frame is `.local/e1-opening-scaled-witness-20261124/`.
`witness.py` binds request, connection generation and backend PID and
projects time around a backend start only from compatible clock bounds.
`test_witness.py` covers the acceptance examples. System Python and
qualified Leave Python each passed 15 new checks and 16 retained join
checks. The 501-fence historical replay measured host clock geometry.
Live placement, clock continuity, SQL visibility, added cost and scaled
workload evidence remain open. [Verification](../../.local/e1-opening-scaled-witness-20261124/result.md).

## Review Triage Log

- Medium, repaired. The SQL witness could intersect a broad supplied
  range while contradicting the common host fences. The regression
  reproduced a bounded outcome and now requires a single compatible
  offset. [Red regression](../../.local/e1-opening-scaled-witness-20261124/review-clock-red.log).
