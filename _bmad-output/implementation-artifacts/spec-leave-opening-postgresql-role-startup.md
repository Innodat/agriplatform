---
title: 'Preserve bounded startup evidence for overlap worker child roles'
type: 'bugfix'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-worker-layout-20261123/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The worker imports successfully in the native fixture and exits while
starting its child roles. Preserve bounded, typed evidence for the
provider and Access startup steps and custody when startup stops.
Continue the same fixed measurement only after both role listeners
verify their existing identity and readiness.

Keep the same workload, native limits, role isolation, cutover and
stop rules. Use the user's standing approval with a fresh verified
packet and nonce. Preserve predecessor evidence and the unclassified
Save. Leave acquisition stays held at 250 ms. Pooling, ordinary
opening qualification and D3 stay at their current gates.

</frozen-after-approval>

## Implementation Notes

The private successor is `.local/e1-opening-postgresql-overlap-role-startup-20261123/`.
Its changed sources are `launcher.py`, `measured.py`, `worker_control.py`
and new `role_startup.py`, covered by `test_role_startup.py`. The worker
retains a typed role startup report on failure. The host accepts a
single complete bounded observation, checking the ordered allowlisted
milestones and matching child exit identities. Startup keeps the
existing five seconds per role. The measured workload begins only
after the original verified listener identity.

The shell check and 88 system tests passed with one qualified-only
skip. Qualified Access Python passed 98 tests. The sealed nonce is
`4f0106e050c71a69308e25b5`. Its approval receipt binds the verified
packet and unchanged scope to the user's standing authority. The
change is private proof tooling and delivery evidence. Product runtime,
scaffold, shared UI and accepted ADRs required no changes.
[Offline verification](../../.local/e1-opening-postgresql-overlap-role-startup-20261123/offline-result.md).

**Native addendum.** The run consumed `4f0106e050c71a69308e25b5`.
Provider readiness passed. Access timed out after importing Uvicorn,
before owner application construction reported ready. Both child
roles exited 0 during cleanup. No offers ran. Four stopped fixture
containers were retained.
[Native outcome](../../.local/e1-opening-postgresql-overlap-role-startup-20261123/native-outcome.md).

## Review Triage Log

- Medium, repaired. Cleanup could consume the remaining host readiness
  window before the only startup record was published. The worker now
  publishes progress before cleanup and follows it with typed custody.
- Medium, repaired. The receipt accepted impossible ordering, duplicate
  role PIDs and incomplete final custody. The validator now checks phase,
  milestones, PID identity and checkpoint-specific custody.
  [Red regressions](../../.local/e1-opening-postgresql-overlap-role-startup-20261123/offline-review-red.log).
