---
title: 'Move Leave diagnostic receipt publication off the cadence event loop'
type: 'bugfix'
created: '2026-11-24'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
---

<frozen-after-approval reason="user requested the next offline proof-runner change">

## Intent

Implement an offline successor of the private Leave browser proof whose progress,
failure and final receipts remain compatible and atomically published. Move
whole-receipt encoding and file publication to a worker. Measure runner-side
capture and dispatch with the retained 11.78 MB receipt. Preserve
ordered progress, consistent point-in-time checkpoints, the primary browser
failure and the last complete receipt on interruption. Keep the existing
workload, cadence, correctness steps and acceptance timing. Exercise the
periodic, failure and terminal integration offline. Preserve sealed sources
and retained nonpasses. Native execution and product acceptance are separate.

</frozen-after-approval>

## Implementation Notes

Use the source-bound private sibling `.local/e1-opening-receipt-publisher-20261124/`.
The approved predecessor browser remains the exact transformation source.
Coalesce queued cumulative snapshots while publication is in flight and
retain the last atomically published checkpoint on interruption. Measure
the remaining capture/transfer work and report the pending snapshot window.

The worker produced byte-identical retained receipts. Nine paired trials
reduced median timer delay from 62.17 to 0.93 ms. Median publication
completion increased from 62.24 to 80.13 ms. The largest measured transfer
turn was 1.84 ms. Offline runner and writer tests passed. The next native
packet will integrate the candidate and assess its workload effect.
[Result and verification](../../.local/e1-opening-receipt-publisher-20261124/result.md).

## Review Triage Log

- Restored awaited setup checkpoints before subsequent fixture or editor work.
- Checked phase-ending publication after the existing offers-end marker
  and before Saved-state waits. The generated phase tests preserved a
  concurrent browser failure and surfaced an isolated publication failure.
- Added a fully staged write held before atomic replacement to complement
  the real process interruption check.
