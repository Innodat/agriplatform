---
title: 'Access producer for Leave own context'
type: 'feature'
created: '2026-11-22'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/.local/e1-access-own-context-readiness-20261122/readiness.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Continue the handover at the local Access producer checkpoint for Slice C.
Use the canonical acceptance matrix for the additive owner route, generated
contracts and nested restricted-role fixture oracle. Prepare the owner proof
against the verified sources for separate native execution authorization.

</frozen-after-approval>

## Implementation Notes

- Access producer scope: `services/access/{main,capability_check,capability_contract,identity_context}.py`,
  generated `openapi.json` and `contracts/generated/`, and
  `tests/{test_capability_check,qualify_capabilities,test_capability_qualification}.py`
  in that owner. Pre-existing changes are identified by the same paths in
  [.local preimages](../../.local/e1-access-own-context-owner-20261122/preimages/).
- The owner uses a single read-driven statement in the existing dedicated
  transaction. A present manage row is independently bound before setup error
  handling. The fixture oracle checks nested expectations independently.
- Remaining acceptance includes actual restricted PostgreSQL and the later Leave
  consumer. The owner proof has a separate native execution scope.
- Offline acceptance passed 259 tests on the host. Access OpenAPI and generated
  TypeScript are current. Existing consumer type checks passed.
  [Verification](../../.local/e1-access-own-context-owner-20261122/verification.md)
  · [Proposed native scope](../../.local/e1-access-own-context-owner-20261122/native-proof-plan.md).
- The separately authorized actual restricted-role proof passed all 24 cases
  at Identity 0030 and Access 0019. Independent custody verified clone-only
  writes, both revocations, normal owner shutdown and four ended Auth sessions.
  The successful clone was removed. [Native outcome](../../.local/e1-access-own-context-owner-20261122/native/outcome.md).

## Review Triage Log

- Medium, repaired. Legacy-only fixtures could qualify without calling the new
  route. The new mode requires route-specific cases and same-bearer revocation order.
- Medium, repaired. A nested SQL list could replace a declared witness. The
  focused SQL witnesses require the single statement form that actually executes.
- Medium, repaired. One denial could satisfy several lifecycle labels and token
  aliases could resolve to the same bearer. Each witness has a separate step and
  the independent subjects use distinct bearer values.
- Medium, repaired. A different spelling of the same organization or a different
  bearer could count as a cross-org denial. The witness compares parsed UUIDs and
  uses the authorized subject's bearer.
