---
title: 'Leave E1 first production database credential assignment'
type: 'chore'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0023-structured-operational-logs-and-sensitive-data.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Prepare one separately approved, host-custodied first assignment for the
four People and Leave application database logins and the two restricted
Identity readers they need. Bind the original hosted PostgreSQL target,
the six exact role OIDs, managed authority, unset-password preimage,
provider logging policy and retained release identity. Generate new
credentials in protected host custody, transmit only client-generated
SCRAM verifiers to PostgreSQL, verify all six real logins and leave a
durable reconciliation marker on uncertainty. Refuse any existing
password or role drift and preserve operator roles, services, migrations,
pilot access and launch authority. Qualify privately with synthetic data
before requesting production execution approval.

</frozen-after-approval>

## Implementation Notes

Private frame `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-first-credentials-20261126/`.
Live authority and password catalog preflight returned only role
metadata and boolean nullness. Production logging currently records DDL
and has statement durations, sampling and audit parameter logging
disabled. Qualify the exact selected mechanism under that policy.

The final synthetic packet exercised the exact worker with six fresh
SCRAM logins, wrong-password refusals, atomic partial rollback and
repeat refusal. It preserved an independently assigned competing
password, rejected a wrong readback OID and found zero password or
verifier material in the database logs. The first scan matched the
static SCRAM SQL guard and the first concurrency assertion missed
PostgreSQL's native concurrent catalog-update refusal. Both resolved
fixtures were removed after reconciliation. The final test verified
the winning password through an original login.

Four host protocol controls verified interrupted reconciliation and
duplicate refusal. The live read-only host, provider settings and
credential catalog matched the exact proposed target. The safe
production launcher refused before dispatch without approval.
[Exact scope and inputs](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-first-credentials-20261126/proposal.json) ·
[Final synthetic evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-first-credentials-20261126/b2079b66771a8a3b27d196e53f189a0d/result.json).

Scaffold, shared UI, agent-context and ADR review kept the current
owner, credential and logging contracts. Operational documentation
records the scoped first assignment and tested recovery behavior.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| A concurrent direct role update could win after the nullness check. | High, patched. Acquire each selected role tuple lock through an optionless ALTER, then recheck the live state at READ COMMITTED. The actual competing assignment passed authentication after the candidate refused. |
| Reconciliation did not bind the role OIDs and could leave a confirmed marker in place. | High, patched. Verify the exact catalog and original logins under the exclusive host lock, record the immutable result, then clear only the matched marker. |
| Proposal validation depended on a repeated worker hash. | Medium, patched. The real native manifest, proof and complete set of passing observations are now bound and consumed. |
| Dispatch obscured sanitized failures and could lose attempt detail. | Medium, patched. Use a per-attempt local receipt and the durable once-only host journal. Preserve safe remote reason and exit status for reconciliation. |
| Password expiry was missing from the production preflight. | Medium, patched. The fresh catalog verified all six unset password and expiry states and exact managed edges. |
