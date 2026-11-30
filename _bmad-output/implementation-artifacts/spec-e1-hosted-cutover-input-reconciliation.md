---
title: 'Leave E1 successor cutover input reconciliation'
type: 'chore'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/apps/leave/docs/testing/e1-d5-evidence.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Reconcile the existing packaged qualification and published image receipts
into one offline handoff for the hosted Leave successor. The existing
host invocation checks the earlier Leave revision and cannot validate this
release. Given the retained receipts, verify the published image configs,
both exact owner heads, the separate People and Leave receipt formats,
the retained production inventory and the production Studies artifact
binding. Refuse drift and stale or uncertain Leave migration reports.
Emit a preparation receipt that keeps activation gated. All work uses
local files. Production approvals and effects remain with the controlled
release sequence.

</frozen-after-approval>

## Implementation Notes

The protected verifier and receipt belong in
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/successor-owner-readiness-20261126/`.
The earlier hosted guard remains authoritative for its profile. The
November 25 locally qualified migration order was People then Leave.
The current release sequence keeps People as an independently controlled
prerequisite to the final Leave-only migration. The two latest live
inspections returned a matching retained Compose digest, no pending
operation, and absent People and Leave owner schemas and role groups.

The older migration receipt gate refused the current Leave head
`0006_draft_input_version` in the initial control. The existing focused
test also confirmed the whole-registry hosted refusal before effects.
The private verifier reuses the frozen receipts and archived production
Studies evidence. One positive and 19 refusal controls passed.
[Reconciliation receipt](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/successor-owner-readiness-20261126/input-reconciliation.json) ·
[Focused controls](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/successor-owner-readiness-20261126/reconciliation-controls.log).

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Paired retained image maps could drift together. | Medium, patched and verified against the original hash-bound host image map. |
| The owner receipt accepted an absent observation body or an existing People schema. | Medium, patched and verified against the required production owner preimage. |
| A Repeat could pass with contradictory terminal, witness or ledger evidence. | Medium, patched and verified with all three refusal controls. |
| The Studies receipt accepted stale owner revisions and a different Access manifest digest. | Medium, patched and verified against the exact published manifest and shared heads. |
