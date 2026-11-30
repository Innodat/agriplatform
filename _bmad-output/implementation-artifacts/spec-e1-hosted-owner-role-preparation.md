---
title: 'Leave E1 managed production owner role preparation'
type: 'chore'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Prepare an exact, separately approvable initial owner transaction for
the supported managed PostgreSQL target. Create the four People and five
Leave roles, their empty schemas, and the required public `btree_gist`
extension. Preserve the managed administrator role graph, remove temporary
SET memberships, and keep unrelated schema and database privileges.
Prove complete PostgreSQL rollback and collision refusal with the exact
SQL in isolation. Prepare the controlled host lock, preimage, one-use
journal and independent readback for future execution. Credentials,
owner migrations, pilot access and runtime activation retain their
existing authority. This item authorizes preparation and local proof.

</frozen-after-approval>

## Implementation Notes

Use the private frame
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-owner-provisioning-preflight-20261126/`.
Reuse the exact managed fixture and original restricted administrator
from the ordered People/Leave rehearsal. Keep the shared active checkout
and historical receipts in their existing custody.

The exact SQL qualified on managed PostgreSQL 17.6. An injected error
after the postconditions rolled back all role, schema and extension
changes. A successful transaction produced nine roles, two empty
schemas and one extension with the shared ACLs and the fixture's
unrelated data preserved. Repeat, partial preimage and wrong-original-role
controls refused. The exact Python execution functions rejected stale
shared state inside the write transaction and observed a real COMMIT.
All three local disposable containers were removed.

The remote protocol passed six local controls with Python optimization
enabled, including EOF after arming, foreign reconciliation and duplicate
operation after completion. The pinned live read-only preflight rechecked
the empty slot and shared ledger and ACL preimage. Supabase listed the
02:37 UTC completed backup. The reviewed proposal binds the role-only
transaction, existing release lock, pending marker and once-only journal.
[Exact SQL](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-owner-provisioning-preflight-20261126/prepare-owner-roles.sql) ·
[Proposal](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-owner-provisioning-preflight-20261126/proposal.json).

Scaffold, shared UI, agent-context and ADR impact review keeps the
existing deployment and owner policies. Operational documentation
carries the new role-only step and its reconciliation behavior.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Hash checks reopened the executable sources and preimage. | High, patched. The proposal and executable inputs are captured once. The SQL digest must match the actual isolated qualification receipt. |
| Local one-use guard and a live SSH lock could both be lost. | High, patched. The sole forwarded connection owns the existing lock, an exclusive host operation journal and a durable release marker. Host protocol controls cover an interrupted armed operation and copied retry. |
| Production host guard relied on assertions. | Medium, patched. Unconditional checks passed with Python optimization enabled. |
| Shared state was only checked around the write. | Medium, patched. The Python path checks the shared preimage in the write transaction before running the qualified body. A stale snapshot failed in actual PostgreSQL. |
| Reconciliation omitted owner schema ACLs and routine/type presence. | Medium, patched. The independent catalog reader verifies the expanded state and exact shared preimage, and records operation-linked observations. |
