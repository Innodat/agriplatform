---
title: 'Leave E1 People-only hosted migration preparation'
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

Prepare the separately controlled production People migration
prerequisite. Use the exact verified successor OCI digest, original
restricted People migrator, host-custodied password and server-verified
TLS. Check the empty People predecessor, untouched Leave schema and
terminal People ledger. Stop on unknown or failed results, preserve the
release pending marker and collect read-only evidence before retry. Keep
the actual production credential and migration decisions with their
existing approval boundaries. Qualify the local coordinator and exact
in-container runner on synthetic inputs.

</frozen-after-approval>

## Implementation Notes

The source and receipts are in
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-people-migration-preparation-20261126/`.
The credential proposal is still awaiting the approval requested at the
preceding checkpoint. Consume its future host journal and verified role
custody before any production migration proposal selects this runner.

The final native worker ran the original packaged People entry point
from the exact published image configuration using a real restricted
synthetic password login. It observed `0002_employment` and the empty
Leave schema. It refused a wrong role OID and repeat dispatch, and
reported that a nonzero process required reconciliation. Both final
containers were removed. The live production TLS credential probe is
pending with the first-assignment approval.

Six local host controls covered approval, missing cache, durable
failure evidence, read-only reconciliation, repeated dispatch and
successful independent ledger confirmation. The production read-only
host preflight matched the retained Compose fingerprint and found
the credential completion beside the intended OCI cache slot pending.
The binding remains a preparation receipt.
[Preparation receipt](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-people-migration-preparation-20261126/preparation.json) ·
[Exact worker qualification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-people-migration-preparation-20261126/229701509b6479db30f388b28042c795/result.json).

Scaffold, shared UI, agent context and ADR review kept the existing
contracts and immutable People image. The controlled runbook describes
the preparation and the pending-marker recovery.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Original People verification accepted a same-name replacement login. | High, patched. Readback binds the exact OID, owns the People schema and uses the original password-authenticated session. The native wrong-OID control refused. |
| The Leave preimage accepted a missing schema or nonrelation objects. | Medium, patched. Require its exact owner and zero relations, routines and types before and after. |
| A privileged direct migration could run between the outer preimage and the existing image entry point. | Medium, mitigated within the release boundary. Keep the immutable owner runner and its transaction guard. The hosted operation is serialized by the release lock and records the verified terminal ledger. Independent causal attribution outside that lock remains outside this receipt. |
| Nonzero worker results lost bounded terminal evidence. | Medium, patched. Record known exit and safe ledger classifications and preserve the marker. The read-only reconciliation reports the observed result with the marker intact for operation-bound recovery. |
| The host worker depends on proposal provenance at dispatch. | Medium, held at the existing dispatch boundary. The offline binding verifies the exact source, CA pin, live credential proposal and published image/qualification identities. Final dispatch still requires a completed credential receipt, staged host image, original live TLS login and explicit operation approval. |
