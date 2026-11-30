---
title: 'Observe worker readiness before running its Python control client'
type: 'bugfix'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-role-startup-20261123/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The native startup witness reached the Access child runtime import,
then the child timed out while the host repeatedly invoked the Python
hello client in its CPU budget. Wait for a bounded, typed private
listener marker through the existing Docker log path before starting
hello. Require the same live hello and terminal checks. Preserve a
more specific Access app import milestone to classify any further stop.

Keep workload, fixture isolation, child and host readiness deadlines,
measurement and custody. Use the standing approval for the fresh
verified packet. Preserve prior failures, the unclassified Save, the
250 ms acquisition hold, pooling deferral and ordinary-repeat pause.
Both-scale qualification and D3 remain open.

</frozen-after-approval>

## Implementation Notes

The successor is `.local/e1-opening-postgresql-overlap-quiet-readiness-20261123/`.
Its changed files are `launcher.py`, `worker_control.py`, `measured.py`,
`role_startup.py` and `test_worker_layout.py`. The host uses the
existing owned log command until the worker confirms its listener is
bound. A valid hello still gates offers. The worker terminal parser
requires the exact readiness marker followed by the validated role
record. The Access child records the import boundary before app setup.

The shell check and 91 system tests passed with one qualified-only
skip. Qualified Access Python passed 101 tests. The verified fresh
nonce `a8fec50123b5fd38544fa23a` was bound to the standing authority.
The change is private proof tooling and evidence. Product runtime,
scaffold, shared UI and accepted ADRs required no changes.
[Offline verification](../../.local/e1-opening-postgresql-overlap-quiet-readiness-20261123/offline-result.md).

**Native addendum.** The verified run consumed
`a8fec50123b5fd38544fa23a`, passed both cutovers and 16 windows and
measured five serial/staggered pairs. The independent replay reproduced
all joins. Both child roles and six containers exited 0. Verified
cleanup removed the successful resources, with earlier failures
retained. [Native outcome](../../.local/e1-opening-postgresql-overlap-quiet-readiness-20261123/native-outcome.md).

## Review Triage Log

- Medium, repaired. A Docker log error could bypass immediate
  detection of an exited worker. The fallback now checks owned
  terminal state on either log or hello refusal.
  [Red regression](../../.local/e1-opening-postgresql-overlap-quiet-readiness-20261123/offline-review-red.log).
