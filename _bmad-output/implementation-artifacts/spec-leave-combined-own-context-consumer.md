---
title: 'Leave draft preparation consumes combined own context'
type: 'feature'
created: '2026-11-22'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/.local/e1-access-own-context-owner-20261122/native/outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Adopt the verified Access operation in maintained Leave and the active editor
scaffold. Current Session and one combined decision precede People observations
on each preparation. Apply the Slice C consuming acceptance matrix, preserving
read-only choices, shell admission, decision evidence, deadlines and draft behavior.

</frozen-after-approval>

## Implementation Notes

- Changed `apps/leave/api/access_client.py`, its active draft-editor seed,
  the draft context tests, and the renderer that selects
  the current or predecessor test portion. The original scope is in the
  [source preimages](../../.local/e1-leave-own-context-consumer-20261122/preimages/).
- The renderer retains the existing output paths and chooses the checks that
  match the profile's Access contract. Its existing draft-editor generation
  test checks both variants. The generated owner guidance and builder README
  document Access-first activation. Shared UI and accepted ADRs apply directly.
- The combined Open and Save tests live with the matching context wire tests.
  Existing owners adopting only composed opening can preserve their draft-editor
  seeds and run the new opening tests without depending on new private test helpers.
- Maintained and fresh each passed 153 offline API checks. The 60 browser-logic
  and 11 builder checks passed. Actual database persistence and browser
  Close/reopen remain open on the new source combination.
  [Verification](../../.local/e1-leave-own-context-consumer-20261122/verification.md).
- The first combined-route ordinary execution passed actual restricted HTTP,
  browser Save and Close/reopen, and both workloads. Independent custody
  matched all 5,760 acknowledgements exclusively in the disposable clone.
  The successful fixture was removed. [Native outcome](../../.local/e1-opening-combined-access-20261122/native-outcome.md).
- The reviewed client adds nested decision ID and timestamp validation. The
  repaired maintained and fresh APIs passed 159 checks each, the generator
  passed 11 checks, and the owner guides cover coordinated activation and
  rollback. Current-source native qualification uses a separate bound packet.
  [Review verification](../../.local/e1-opening-combined-access-20261122/review-verification.md) ·
  [Corrected packet](../../.local/e1-opening-combined-contract-final-20261122/readiness.md).
- The reviewed-source consuming acceptance passed seven restricted HTTP and
  18 native browser checks across both owners. These verify persisted Save and
  browser Close/reopen. This closes the local combined-route consumer slice.
  The separate current-source performance workload stopped at 500 and
  remains open at both scales. [Current native outcome](../../.local/e1-opening-combined-contract-final-20261122/native-outcome.md).

## Review Triage Log

- Medium, repaired. Adding a test to composed opening broke test imports on
  a historical editor adoption with preserved owner seeds. The relocated
  tests depend only on the active context seed. Independent historical adoption
  passed 66 checks.
- Coverage gap confirmed and closed on the reviewed source. The focused
  Save/reopen test uses a store double. The current native run witnessed
  actual persistence and browser Close/reopen on both owners.
- The follow-up three-layer review recorded seven findings. The repair
  rejects repeated decision IDs and malformed timestamps at the combined HTTP
  boundary. It adds direct read-only, pairwise person and Save evidence checks
  and updates the generated guidance. The Edge Case Hunter reported no
  findings. [Triage](../../.local/e1-opening-combined-access-20261122/review-triage.md).
