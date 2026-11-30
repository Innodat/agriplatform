---
title: 'E1-D3: Switch organizations without losing or mixing draft data'
type: feature
created: '2026-11-25'
status: done
route: dispatch
review_loop_iteration: 0
story_key: 1-22-e1-d3-switch-organizations-without-losing-or-mixing-draft-da
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/platform/docs/architecture/contracts/e1-security-audit-ownership.md'
  - '{project-root}/apps/leave/docs/testing/e1-acceptance-map.md'
---

<frozen-after-approval reason="accepted E1-D3 story scope and standing in-scope implementation authority">

## Intent

An employee editing a Leave draft can switch organizations from within the editor. Preserve input in the source organization before requesting target selection. Open the target My Leave only on its current audited acknowledgement.

## Boundaries & Constraints

Use existing account leases, source-owned draft input and receipts, and independent current target selection. Preserve deadlines, inline Retry, ordinary Close, tab isolation, and account-scoped language. Keep data and operation IDs in their original scopes. Scope covers local development and verification. The real-stack D3 invocation requires native scope authority. Hosted/device and full E1 retain their own gates.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Dirty or in-flight A draft / choose B | Await acknowledgement of the latest A input before any target selection. A clean draft issues no extra Save. A current B receipt opens B My Leave without creating a draft. |
| Known or uncertain A save failure / bounded exit ends | Show Stay / Switch anyway. Stay restores A input, focus and inline Retry. Switch anyway gives up unsent local input and keeps the saved draft, including any server commit already made. |
| B selection unavailable or its acknowledgement lost | Hold target entry, offer Retry selection with the same operation and Stay. After Stay, ignore late B responses and redisplay A only after a current source check. |
| B denied, A access lost, or account changed | Distinguish target denial from service failure. Check A independently before showing protected source content. Clear protected data on source/account denial. |
| Keyboard, narrow layout, separate tabs | Show active A and a reachable selector inside the task for eligible multi-organization users. Maintain focus and tab-local context. |

</frozen-after-approval>

## Code Map

- `apps/leave/web/src/{App,DraftContext,DraftEditor}.tsx`: workspace selection, editor lifetime and scoped switch intent. Keep the source mounted through the Save decision.
- `apps/leave/web/src/{draft-editor-controller,leave-controller}.ts`: existing bounded flush and selection-retry paths. Cancel superseded operations and ignore stale acknowledgements.
- `platform/ui-business/src/components/task-surface.tsx`: task header slot and configurable shared exit wording. Preserve inert outside content and focus containment.
- `platform/builder-cli/src/leave-renderer.ts` and `templates/application/leave/editor-opening`: deliver the composed editor seed. Preserve predecessor profiles.
- `platform/builder-cli/scripts/leave_draft_input_native_fixture.py`: existing isolated two-organization seed. Reuse its authorized HTTP owners. A1 and D2-B show separate commit/response-loss fault mechanisms.

## Tasks & Acceptance

- [x] `platform/builder-cli/tests/leave-organization-switch-browser.test.mjs`: observe the real in-editor entry failure before product edits. The first red found the task chooser missing. The same test holds the source acknowledgement and asserts target request ordering after implementation.
- [x] Implement the owner, shared task UI and additive seeds. Verify both browser arms and the focused Save/Stay/Retry and isolation cases.
- [x] Prepare and verify the separate correctness-only native fixture against the exact source, selected tools, local prerequisites, controls and one-use scope.
- [x] Invoke the authorized replacement packet once. Independently reconcile and retain its failed startup fixture.
- [x] Verify both browser startups with a fixture configuration correction and prepare a fresh verified packet.
- [x] Invoke the authorized startup-corrected successor once and reconcile its retained nonpass independently.
- [x] Verify the corrected pending-selection oracle and control-server teardown. Prepare the bound successor.
- [x] Obtain authority for a fresh invocation. Complete the native matrix, independent custody and passing fixture disposal.
- [x] Record E1-AC-09/12/13/15/16/17/18 browser controls and remaining native witnesses. Regenerate the owner guidance. Existing HTTP, migration and ADR contracts cover the change.

## Implementation Notes

- Coordinator observed the expected Chromium red with the retained Node on 2026-11-25. The editor opened with the source note, then the task-contained chooser was absent. [Red output](../../.local/e1-d3-20261125/browser-red.log).
- Preserve typing while the source flush is pending. After preservation or explicit abandonment, target selection may unmount the editor. Prefer current authorized source My Leave on target Stay or denial, with source read rechecked independently. Preserve the bounded recovery and operation identity. Target `service_access_denied` is service failure, whereas `access_denied` is user denial.
- Keep existing predecessor seed bytes. Add a Leave-only generation layer requiring editor opening, with preservation checks. If an existing manifest classifies a file as generated, update its owning generator and regenerate through the supported path.
- The coordinator owns native fixture authorization and delivery evidence. The implementer owns local frontend, shared task primitive, generator changes and offline tests. Use the selected toolchain at `platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node`. The loopback Chromium test needed the execution environment's localhost permission. Product native invocation is outside this implementation dispatch.

## Spec Change Log

## Review Triage Log

Independent review verified the source and target denial paths, fresh source
reauthentication, co-batched denial precedence, and protected URL cleanup on
direct account replacement or after sign-out. The Chromium fixture now models
receipt-first Save replay. The native fixture review confirmed the correct
cross-scope outcome contract and lead/late acknowledgement barriers and
strengthened tool binding, admission and shutdown custody.
[Findings and resolutions](../../.local/e1-d3-20261125/review-findings.md).

## Verification

Use the retained selected Node 26.11.1. Run the new platform builder browser test first, then Leave entry/draft/auth tests, frontend type-check and the affected generation suite. Verify the native fixture separately under its bound authority.

Local controlled Chromium passed 16 cases in each of the maintained and fresh
arms. The focused Leave frontend suite passed 207 tests, the API suite passed
135, and the affected recipe, generation and scaffold suites passed 49. Leave, UI and builder type
checks and the maintained production build passed. The authorized native
packet consumed its nonce once and exited 1 before the switch exercises.
Both proof caches encountered the missing root TypeScript reference to
`apps/receipts-web` during Vite's React dependency transforms. The stopped
fixture and failure evidence were independently reconciled and retained.
The offline transform passed with explicit Leave TypeScript configuration.
Both browser startups passed with the fixture correction on the exact
maintained and successor sources. The approved successor then passed three
maintained-arm cases and stopped while checking unresolved target selection,
before the retry and fresh arm. Its control server raised a separate cleanup
exception. Independent custody verified the partial evidence and retained the
fixture. The fixture-only repair preserved the pending source draft path and
strengthened Retry assertions. The controlled matrix passed 17 each on the
maintained and exact fresh peer. Both control-server terminal paths preserved
their outcomes and closed their sockets. The approved packet `proof-yihf1g86`
passed all 12 native Chromium checks. Independent custody matched six observed
Save receipts and six selection events in the clone alone. The exclusive
successful resources were removed and independently verified absent. Both
failed fixtures remain in custody. Local verification is complete. Epic-end
human review and existing release gates remain. Existing scaffold, shared UI,
generated guidance, application contract and ADR decisions apply.
[Commands, outcome and custody](../../apps/leave/docs/testing/e1-d3-evidence.md).
