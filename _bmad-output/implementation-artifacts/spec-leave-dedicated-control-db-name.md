---
title: 'Use the verified Access fixture name for the dedicated Leave control'
type: 'bugfix'
created: '2026-11-22'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The approved dedicated-control run stopped during Access startup. The launcher reserved a database name outside the restricted fixture prefix accepted by its inherited Access observer. Prepare a fresh private frame using the existing database naming contract. Exercise the real observer startup boundary offline with the name supplied by the launcher. Preserve the spent packet, retained fixture, dedicated Access adapter, timing contract and all ownership and native approval rules.

</frozen-after-approval>

## Implementation Notes

Use the new private frame under `.local/e1-opening-dedicated-host-20261122-db-name/`. The behavioral delta is in its `dedicated.py` resource naming, with a focused `test_resource_name.py` regression. Compare to [the executed launcher](../../.local/e1-opening-dedicated-host-20261122/dedicated.py). The [parent diagnostic spec](spec-leave-dedicated-control-host-timeline.md) supplies workload and evidence requirements. Preserve existing local changes. The next packet requires separate explicit approval. This proof-only repair affects the handoff and study documentation. No scaffold, shared UI, agent context or ADR change is required.


The observed failure matched the native Access stack. The corrected qualified
Python startup test, 23 checks per Python interpreter, four Node checks and
12 predecessor checks passed. The spent seal verified after execution.
[Verification](../../.local/e1-opening-dedicated-host-20261122-db-name/verification.md) · [Approval proposal](../../.local/e1-opening-dedicated-host-20261122-db-name/native-approval-proposal.md).

## Review Triage Log

- Medium. The first startup test left the observer instrumentation installed in
  its test process. The final test exercises the same startup in a child
  interpreter. It reproduces the failure on the original frame and passes on
  the successor.
- Medium. The current Leave handoffs still pointed to the spent nonce during
  preparation. The handoff, testing evidence and factory resume record now name
  the first setup failure and the corrected packet awaiting approval.

## Subsequent native execution

The user approved the repaired packet and gave standing approval for future runs
of this same local synthetic diagnostic. The one-use invocation passed with all
240 measured saves acknowledged and all 12 Open/Close journeys complete. Independent
checks verified removal of the owned database and provider. [Native outcome](../../.local/e1-opening-dedicated-host-20261122-db-name/native-outcome.md) · [Standing approval](../../AGENTS.md#implementation-approval-for-leave-continuation).
