---
title: 'Portable controls for an individually owned Access resolver'
type: 'chore'
created: '2026-11-18'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
---

<frozen-after-approval reason="human-owned intent">

## Intent

Implement isolated resolver proof controls in `.local/e1-access-resolver-controls/20261118T161044Z/resolver_controls.py` and `.local/e1-access-resolver-controls/20261118T161044Z/test_resolver_controls.py` using only a synthetic transport and clock. Use the R42 ownership design in `.local/e1-access-resolver-readiness/20261118T154653Z/findings.md`.

Bound and validate IPC messages. Require exclusive ownership and a current sequence before accepting results. Reject results at the acquisition cutoff, keep the remaining SQL deadline for proof of disposal, and close admission before shutdown. A stalled or retired helper cannot block an independent ready helper. Only a complete, timely terminal receipt establishes cleanup.

Keep the 250 ms acquisition hold, SQL 2 s and shutdown 20 s. The scope is portable proof controls. Native, SQL, DNS, deployment, production integration and old proof replays are outside this item. User approved implementation and removed the prior blanket additional implementation approval instruction. Separate native execution approval and existing readiness gates apply.

</frozen-after-approval>

## Implementation Notes

- Portable acceptance uses only the two files above and an inert transport. The fake clock preserves pass/fail boundaries without measuring runtime latency.
- Review the changed implementation and tests, plus the narrowly scoped implementation-approval update in AGENTS.md and the current Leave handoff/readiness/factory records. Earlier R42 and B0–B6 files are historical inputs.
- First test run reached the expected missing-module RED. All ten tests then passed on system Python 3.12.
- Blind Hunter found the resolver could restart the acquisition clock and discard an independently observed spontaneous helper exit. Regression cases failed against the first implementation. Admission now requires the original start for both deadlines. Reaping evidence fences an idle or active helper and retains its terminal disposition once closure is complete. The revised 13-test suite passes on both interpreters.
- Deliberate pre-review mutations that allowed stale sequence, late reply, or incomplete cleanup each reached their expected behavioral failure. The initial RED was a missing-module failure. Corrected behavioral RED logs and initial results are retained separately.

## Review Triage Log

- Patched (medium). Admission could create a new 250 ms clock after the lookup had already consumed part of the budget. The controller now derives both deadlines from the caller’s original SQL start. The 200 ms already-spent case rejects a 300 ms reply.
- Patched (medium). Early spontaneous exit evidence was discarded and could leave a dead helper eligible. Reaped evidence now fences the helper immediately, and complete closure records a terminal result exactly once. Idle, incomplete and active exit cases verify the fix.
- Resolved (low). Three current handoff links pointed to a pending receipt. The receipt now exists and all three links resolve.
- Blind Hunter independently confirmed all three closures. [Verification](../../.local/e1-access-resolver-controls/20261118T161044Z/verification.md).
