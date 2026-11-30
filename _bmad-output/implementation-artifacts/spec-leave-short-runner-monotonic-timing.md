---
title: 'Measure Leave short browser journeys on the runner monotonic clock'
type: 'bugfix'
created: '2026-11-22'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The retained 500-employee control used a monotonic cadence but used wall time for
runner Open and Close. A journal-confirmed 2.677 s forward step fell within the
slow Open, and the slower Save reproduced without a step inside its service span.
Prepare a private browser runner correction so a future dedicated-control diagnostic
can use consistent monotonic runner durations, receipt ordering and elapsed deadlines.
Keep browser readiness and committed acknowledgement on the existing browser clock.
Session expiry continues to use epoch time. Existing workload, limits, acceptance,
owner sources and all executed proofs retain their original identities.

</frozen-after-approval>

## Implementation Notes

Use a separate copy of the retained browser source in
[the clock audit frame](../../.local/e1-opening-clock-audit/20261122T121026Z/).
Bind the exact preimage, exercise the real phase and observation expressions with
synthetic wall clock changes before the fix, and check the established cadence,
read-observer and policy controls afterward. Export the clock domain in the new
runner result. Pair telemetry requirements with the audit evidence before any
further native packet is prepared. The pre-existing dirty checkout is the current
handoff's approved context. All executable changes remain within the new frame.
No native execution, release, fixture change or dependency installation belongs
to this slice.

The code under review is limited to the [derived browser runner](../../.local/e1-opening-clock-audit/20261122T121026Z/leave-editor-browser.ts)
and its [inert timing test](../../.local/e1-opening-clock-audit/20261122T121026Z/test-runner-clocks.mjs).
The [unified diff](../../.local/e1-opening-clock-audit/20261122T121026Z/runner.diff)
compares the new runner to the executed comparison preimage. Node runner timestamps
are process-relative. Browser-side timestamps and real session expiry keep their
original domains. The runner receipt declares the domains. It has no launcher and
has not been adopted into a sealed packet.

The retained runner failed the clock-jump controls and the private successor
passed all four. Twenty-six existing inert controls passed. Three Chromium
cases hit the sandbox's browser and loopback restrictions and remain unverified
in this continuation. The retained preimage matches its consumed packet.
Scaffold, shared UI, agent context and ADRs require no change. Leave evidence,
handoff and factory documentation record the result. The existing private
fixture and product source were preserved. [Commands and results](../../.local/e1-opening-clock-audit/20261122T121026Z/verification.md).

## Review Triage Log

| Finding | Verdict and resolution |
| --- | --- |
| Mock request start bypassed the actual request timestamp | Medium. The VM test now evaluates the runner's request stamp and verifies older same-editor requests stay outside the new Open witness. A deliberately mixed epoch request stamp fails. |
| Acknowledgement loop was bypassed | Medium. The inert test now executes the existing acknowledgement poll block under a wall step, requires the delayed current witness and rejects an epoch-versus-monotonic loop-check mutation. |
