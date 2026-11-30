---
title: 'Prepare pre-offer clock and SQL checks for the scaled Leave diagnostic'
type: 'chore'
created: '2026-11-24'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - 'apps/leave/docs/implementation-handoff.md'
  - '.local/e1-opening-scaled-witness-20261124/result.md'
---

<frozen-after-approval reason="authorized Leave continuation from the offline backend-start join">

## Intent

Prepare private pre-offer clock and restricted context-command checks for
the existing dedicated 500-employee opening diagnostic. Qualify clock
samples only with locally bound process lifetimes, a shared Access
monotonic namespace and an uninterrupted clock-step witness. Refuse drift,
clock steps, process replacement and incomplete coverage. Rehearse the
clock witness with local inert subprocesses. Prepare the exact owner
context-setting statement with three optional same-backend scalars and
require the restricted result and measured cost to pass before accepting
it on the scaled clone. Preserve the previous private join, existing proof
workload, acquisition hold, custody and release authority. This increment
prepares the checks and reports their scope and remaining live evidence.

</frozen-after-approval>

## Implementation Notes

The private code and tests are in .local/e1-opening-scaled-preoffer-20261124/.
System Python passed 11 tests with one qualified-only case skipped.
Qualified Leave Python passed 12, including a live process and timer
rehearsal. The actual clone and browser fixture were not started.
Only the November 23 authority addition differs from the inherited source
packet. The historical guide preimage and source hashes are preserved.
[Verification and continuation](../../.local/e1-opening-scaled-preoffer-20261124/result.md).

## Review Triage Log

- Medium, patched and independently rechecked. Both arms initially
  accepted disabled timeout settings. The repair pins the actual
  owner context command, verifies its fixed effective timeouts, and
  bounds both read-only arms. [Regression](../../.local/e1-opening-scaled-preoffer-20261124/review-red.log).
