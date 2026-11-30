---
title: 'FD 3 host receipt verification'
type: 'chore'
created: '2026-11-20'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - apps/leave/docs/activation-next-session.md
  - _bmad-output/implementation-artifacts/spec-access-fd3-inert-fixture.md
---

<frozen-after-approval reason="user authorized the host verification continuation and reserved native authority">

## Intent

Given two JSON receipts produced by the finished inert fixture with identical raw maps, the fresh host verifier distinguishes census-only FD 3 visibility from direct occupancy at both post-construction checks. Both retain `selected_context_mismatch`. Start by observing this acceptance failure on the copied R50 host. Validate the ordered checkpoints, both census states, the bounded descriptor projections and guard outcome, and independently derive observation completeness. Retain valid partial evidence without complete credit and reject malformed or contradictory receipts. Equal maps still stop before acquisition.

Keep the reviewed R50 launcher lifecycle, initial 0/1/2 contract, exact raw equality guard, native command shape, selected runtime pin and historical custody. Verify with inert tests and BMAD review, then bind the candidate to a fresh one-shot proposal with unused nonce and documented limits and outcome interpretations. Stop at the proposal. R49 and R50 remain closed, native execution requires separate explicit approval, and Leave acquisition remains held at 250 ms. Host Python alignment is separate. Inconclusive future observations return to the acquisition-proof decision.

</frozen-after-approval>

## Implementation Notes

The fresh frame is `.local/e1-access-fd3-host/20261120T052613Z/`. Start with the frozen R50 `partial_launch.py` and byte-identical follow-up fixture sources. Keep implementation changes inside this frame and update the Leave handoff and factory record after review. The candidate changes diagnostic verification only. Scaffold, shared UI, agent context, production documentation, ADRs and product runtime have no affected consumers. The user selected Astra. The fresh frame permits work alongside the existing dirty tree without changing its index or existing source.

The GPT-6.2 Astra/High implementer used the fixture's real CLI serialization with injected bound plan/context, OS sampling, inventory and driver operations. The fresh launcher preserves the existing raw-map completeness field. It adds independent FD 3 completeness and a post-construction classification after receipt validation and the existing source custody check. This keeps earlier direct checks in the receipt and scopes the classification to the two later probes and the after census.

## Verification

- The focused fixture-JSON acceptance test failed in both subtests on the untouched R50 host copy, with `native_diagnostic_schema_invalid`. It passed on the fresh verifier. The full fresh-frame suite first passed 20 tests per interpreter. [Commands](../../.local/e1-access-fd3-host/20261120T052613Z/host-test-commands.txt) · [Acceptance RED](../../.local/e1-access-fd3-host/20261120T052613Z/host-focused-red.log) · [Acceptance GREEN](../../.local/e1-access-fd3-host/20261120T052613Z/host-focused-green.log).
- After the review repair, the coordinator independently ran `python3 -I -B -m unittest discover -s . -p 'test_fd3*.py' -v` and the same command using the pinned bundle's `python3.15` from the fresh frame. Both passed all 22 inert tests, 14 host and 8 fixture. The cases exercise both complete histories with the same projected maps and first fault, equality and no acquisition, phase order, context/source/nonce, census and raw map agreement, overflow, malformed JSON, partial evidence, first-fault order and custody failure. [System Python 3.12.3](../../.local/e1-access-fd3-host/20261120T052613Z/review-interrupt-system.log) · [Qualified Python 3.15.0](../../.local/e1-access-fd3-host/20261120T052613Z/review-interrupt-qualified.log).
- The fixture native entry, controller and wire copies match the completed fixture. The host changes are confined to receipt validation and evidence handling. The original guard compares the raw maps in the native process. The host independently checks the bounded receipt projections and the reported raw outcome. A partial or uncustodied receipt has no complete FD 3 credit. [Historical and runtime digests](../../.local/e1-access-fd3-host/20261120T052613Z/custody-before.json).

## Review Triage Log

- Medium, patched. Removing the pair from an actual final-probe interrupted receipt could produce a falsely accepted partial interruption. Five related contradictory histories failed the new focused test before repair. The host now requires an interruption to match the native signal checkpoints. It preserves valid earlier interruption, a final interruption with equal maps, and raw mismatch precedence. [Review RED](../../.local/e1-access-fd3-host/20261120T052613Z/review-interrupt-red.log) · [Review GREEN](../../.local/e1-access-fd3-host/20261120T052613Z/review-interrupt-green.log).

The GPT-6.2 Astra/High Blind Hunter rechecked the patched source and focused evidence and closed the finding. The inherited R50 Docker final-inspection/force-removal race remains deferred. The one-shot proposal and its packet passed offline source and command binding checks. The proposal is awaiting separate approval, with zero native invocations and no nonce consumption. [Proposal](../../.local/e1-access-fd3-host/20261120T052613Z/native-approval.md) · [Binding evidence](../../.local/e1-access-fd3-host/20261120T052613Z/proposal-custody.json).

## Approved native follow-up

The separate one-shot approval was consumed. The attempt returned exit 1 with `selected_context_mismatch` in 2.9512 seconds before acquisition. FD 3 was absent at the baseline and pre-construction direct checks and open with matching stat identity at the two later direct checks. The after census resolved opaque FD 3, with FDs 0–2 unchanged. The container is stopped and retained with no OOM or forced termination. The observation brackets the first directly observed open to the constructor interval and leaves exact target, opener, lifetime and cause unknown. Leave acquisition remains held at 250 ms. [Final reconciliation](../../.local/e1-access-fd3-host/20261120T052613Z/executions/20261120T055136Z/native-reconciliation-final.json) · [Terminal custody](../../.local/e1-access-fd3-host/20261120T052613Z/executions/20261120T055136Z/terminal-custody.json).
