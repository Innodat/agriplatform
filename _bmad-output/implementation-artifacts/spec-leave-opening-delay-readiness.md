---
title: 'Verify readiness to distinguish Leave upstream wait from runnable delay'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - 'apps/leave/docs/implementation-handoff.md'
  - '.local/e1-opening-combined-contract-final-20261122/native-outcome.md'
  - '.local/e1-opening-native-observer-20261122/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Use the retained failed and successful Leave proofs to reconcile the first 40
measured seconds and the focal journeys. Test a bounded way to distinguish
upstream wait from runnable delay before another load invocation. The outcome
is a readiness decision with explicit evidence, limits and a prospective
admission check. Preserve all earlier workload outcomes, fixture custody
and the existing workload, acquisition, pooling and D3 boundaries.

</frozen-after-approval>

## Implementation Notes

Use the private readiness directory `.local/e1-opening-delay-readiness-20261123/`.
Read retained evidence without changing its fixtures. Compare only matching
complete cadence ticks. Use independent local synthetic sleep and runnable
contention controls to verify the scheduler counter and observer cost before
recommending any new native packet. Keep product runtime and scaffold untouched.

- `retained.py` matches exact leading cadence membership on the three ordinary
  arms and binds older instrumented and current focal evidence by digest.
  A source witness reproduces the combined-route classification gap.
- `scheduler_control.py` verifies runnable-versus-sleeping counters on this
  local kernel and measures a compact procfs sample on disposable children.
- `owner_projection.py` checks the proposed owner event subset with the
  existing owner-tree verifier against 855 retained joins. The output also
  preserves the separately observed caller body rows for the next hop profile.
- `readiness.md` records the evidence, observer limits and native admission
  decision. Canonical handoff and factory records link to it. Scaffold, shared
  UI, agent context, product runtime and ADR choices need no edits.

Both deterministic replays matched byte for byte across interpreters. Five
paired sleep/spin controls and 40 samples per sampler variant completed. Four
focused Leave topology cases passed. The native admission decision remains
on hold pending the verified private current-route observer.
[Readiness and receipts](../../.local/e1-opening-delay-readiness-20261123/readiness.md).

## Review Triage Log

- Medium, repaired. Historical tree equality cannot establish caller
  body-drain timing. The retained projection includes the outer body
  rows, and the next observer must verify them by hop or mark the wait
  unclassified.
- Medium, repaired. Editable requests with missing work timezone can
  make one People read. The two-read oracle is scoped to configured
  editable preparations. Four focused context checks passed.
- Medium, repaired. The initial sampler cost control could start while
  a child was starting its interpreter. A bounded ready/pipe handshake
  and sleeping-state witnesses precede sampling and bracket its end.
  The revised five paired controls and both 40-sample arms passed.
