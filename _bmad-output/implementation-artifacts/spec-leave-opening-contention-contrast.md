---
title: 'Verify the next Leave service wait and runnable contention comparison'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-current-observer-20261123/native-outcome.md'
  - '.local/e1-opening-delay-readiness-20261123/readiness.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Use retained Leave traces and a bounded local control to decide what can
distinguish service-local waits from overlapping runnable contention.
Preserve the ordinary workload and its stop and custody rules. Record
which measurements support the next readiness decision and which gaps
remain open.

</frozen-after-approval>

## Implementation Notes

Keep analysis and control code in `.local/e1-opening-contention-contrast-20261123/`.
Use the current replay's aligned owner trees and raw host witnesses.
Match Saves by editor and tick position across six late-warmup and six
complete measurement ticks. Measure caller versus dependency header
intervals and owner overlap using validated role clocks. Keep uncovered
intervals and sampler CPU anomalies visible. Test scheduler attribution
with owned, bounded children. Test the split between HTTP payload completion
and ASGI final-body emission using the qualified local server and client.
The native fixture and all retained source-bound inputs stay in custody.

This is a proof methodology checkpoint. Product runtime, scaffold, shared UI,
agent context and ADRs need no edits. Update the owner handoff and D00 record.

The source-verified retained comparison reproduced across interpreters.
Sixty same-editor pairs showed median recipient increases of 43–86 ms and
median handoff residual increases of 2–6 ms. Peer lifetimes overlapped
474 of 480 recipient intervals. The late-warmup comparison preserved one
missing pair. All 20 isolated counter trials and both qualified HTTP
response framing controls passed. Six focused verification tests passed.
The next observer should preserve payload and ASGI terminal boundaries and
retain wall evidence where the CPU witness is unusable.
[Readiness and verification](../../.local/e1-opening-contention-contrast-20261123/readiness.md).

## Review Triage Log

- Medium, repaired. A competitor beginning just before target exit passed the
  initial overlap test. A focused negative control preserves that trigger.
  The final run requires a bounded start and observed coverage of the target
  CPU demand. Twenty final witnesses passed.
- Medium, repaired. A caller bracket could include a costly sampler slot
  outside the nominal phase window. Per-hop coverage now retains those
  slot IDs. Raw CPU cost faults remain visible alongside validated wall
  evidence. Both replay outputs match.
