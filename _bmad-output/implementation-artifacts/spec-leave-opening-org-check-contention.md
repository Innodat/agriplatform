---
title: 'Run the isolated Access organization-context contention control'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-org-check-sensitivity-20261123/readiness.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Run five counterbalanced pairs of isolated organization-context requests using
fixed authorized synthetic replies, a real loopback HTTP provider and scripted
dedicated-driver waits. Vary CPU competition only for the Access role. Verify
distinct physical cores, competitor onset and overlap, role identity, reply
and dependency-script equivalence. Keep role runnable delay at trial scope.
Preserve earlier receipts, fixture custody and the Leave release and workload
gates. Record the result and next action in Leave and D00.

</frozen-after-approval>

## Implementation Notes

Keep the experiment and tests in `.local/e1-opening-org-check-contention-20261123/`.
Use the actual Access organization-context route, live provider verification
and dedicated adapter over a scripted driver. Use the qualified Access Python
and separate loopback provider process. The private instrumentation captures
safe scalar clocks and source identities. Scaffold, shared UI, application
runtime, agent guidance and ADR changes are outside the proof footprint.

The private loopback harness used the existing Access route and actual
dedicated adapter with scripted driver responses. The final source and
runtime qualification bound all five measured pairs. Runnable wait rose
3.750 ms at the paired median, while provider send-to-headers rose
0.330 ms and the checkout and SQL medians decreased. This completes the
isolated contention checkpoint and bounds the next two-request control.
[Result and matched receipts](../../.local/e1-opening-org-check-contention-20261123/result.md).

## Review Triage Log

- Medium, repaired. Fresh role processes put HTTP lazy initialization in
  the first unloaded measurement. Each measured process now completes an
  unmeasured readiness request before either arm.
- Medium, repaired. The paired entry could accept a missing or mismatched
  qualification. It now verifies the interpreter binary and version,
  transport package versions, active source inputs and topology against
  the qualified receipt before spawning.
- Medium, qualified. Kernel sibling masks establish separate guest
  core groups on WSL2. The result describes this verified scope and
  leaves Windows host placement unmeasured.
