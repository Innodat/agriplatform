---
title: 'E1-D5: Return safely to my draft after sign-in expires'
type: feature
created: '2026-11-25'
status: done
route: dispatch
review_loop_iteration: 1
story_key: 1-24-e1-d5-return-safely-to-my-draft-after-sign-in-expires
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/platform/docs/architecture/decisions/0032-session-recovery-and-return-navigation.md'
  - '{project-root}/apps/leave/docs/testing/e1-acceptance-map.md'
---

<frozen-after-approval reason="accepted E1-D5 scope and user's in-scope implementation authority">

## Intent

Complete the approved [E1-D5 journey](../planning-artifacts/epics.md#candidate-story-e1-d5-return-safely-to-my-draft-after-sign-in-expires). A returning employee can recover current authorized saved input after interactive Microsoft sign-in.

## Boundaries & Constraints

Reuse the existing one-use OAuth/PKCE flow and minimal validated account/organization/draft destination. Preserve current authorization, lifecycle, revision and original-operation recovery when the original editor survives. No custom durable browser carrier, TTL, form values or operation references in navigation, automatic mutation after callback, API/schema change, or relaxation of provider/device/release gates.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Protected draft work encounters expired auth | Pause actions and try bounded SDK renewal first. Check current account and authority. Treat a transient provider failure as retryable. |
| Interactive sign-in is required | Explain that saving paused and newer changes may be lost. Use the existing Microsoft flow and keep only the validated destination/account binding. |
| Same account and current scope / valid callback | Establish the authorized organization, read the current saved draft/revision and explain saved-only restoration. No automatic Apply, Save, discard or submit. |
| Different account, revoked access, malformed target, another tab, late or repeated callback | Use safe navigation with no stale data, duplicate effects, or prior-account draft read. |
| Closed or read-only draft on return | Render the current safe lifecycle or read-only state. |
| Delayed original Save / user edits after return | Use current revision and normal conflict protection. No automatic reconstruction when original input is lost. |

</frozen-after-approval>

## Code Map

- `apps/leave/web/src/{leave-session,leave-controller}.ts` own OAuth and scope selection. A1's per-flow metadata currently holds only account/organization. Bind the draft to an exact owner route and consume it after same-account, fresh authority and committed selection. Keep older organization-only metadata compatible. Prevent late observations from navigating after a newer intent.
- `apps/leave/web/src/{App,DraftContext,DraftEditor}.tsx` and `draft-controller.ts` own opening and expiry presentation. Currently editor expiry has no sign-in action, selection recovery strips the draft, and composed opening drops the typed error. Use the current scoped editor-open. Preserve D3 switch and D4 discard behavior.
- `auth/lifecycle.ts` owns SDK refresh and leases. Reuse neutral renewal and return guards. Any shared change belongs in the owning builder Auth template and its unit tests. Check the actual SDK event order and distinguish invalid/expired credentials from transport unavailability.
- `platform/builder-cli/tests/leave-session-browser.test.mjs` runs real SDK and React with controlled Auth HTTP and full-page callback. Add a draft recovery matrix, first observing the missing maintained browser behavior. Follow D4 overlay/adoption checks for an optional D5 profile and verify fresh generation.

## Tasks & Acceptance

- [x] Add controlled browser regression and record the first desired assertion failure before runtime edits.
- [x] Implement bounded session recovery, one-use draft navigation and saved-only feedback. Verify the matrix, including a response lost after a committed Save and a newer unsent edit. Scope any retained memory to the same live editor/account.
- [x] Update builder pattern, generated guidance and maintained seeds. Run the same journey on fresh generated Leave. Assess shared UI, documentation and accepted ADR impact.
- [x] Coordinator: adapt the guarded D4 clone proof for D5, perform native custody review and report the distinct hosted/device prerequisites. The implementation delegate owns controlled tests, runtime and generation.

## Implementation Notes

Local readiness uses consumed D3 `proof-yihf1g86` and D4 `proof-0e52806m`, both independently reconciled and disposed. Three unsuccessful fixtures remain in custody. D2-A `proof-1C1m0r` already verified both delayed/reopened write orders. The older candidate and per-tab carrier notes predate the approved 2026-10-05 contract. Actual Entra expiry triggering and hosted/device verification remain external. Preserve unrelated dirty work and existing fixture seals.

Independent readiness confirmed the one-use carrier and pinned SDK path. The selected implementation configuration is GPT-6.2 Sol High. The factory's D00 marker began at 12:04:52 UTC before implementation.

Maintained Chromium first reproduced the missing Microsoft sign-in action and then passed the same saved-only return case. An expanded run passed 26 of 27 cases and exposed a superseded startup publication that could clear the unavailable-draft notice. The repair keeps the return decision through an executing lease replacement and reuses the same organization selection operation until acknowledgement. Full API verification passed 228 tests.

Final maintained and generated Chromium passed 39 cases each, Leave web passed 213, builder passed 40, and the prior shell plus cached Back checks passed 32. Type-check, build, client generation consistency and shared Auth parity passed. Repaired `proof-x2mjyuyl` passed six synthetic native browser cases with independent custody and verified disposal. Hosted, device and release gates remain in the [acceptance record](../../apps/leave/docs/testing/e1-d5-evidence.md#integrated-epic-1-gates).

## Spec Change Log

- Review required preserving the returned-draft mode through a later SDK publication, distinguishing local passive expiry from cross-tab sign-out, and resolving retained discard evidence before attribution. The fixes keep the same account/organization/draft boundary, preserve exact existing operation identities and retain saved-only behavior on full-page return. The repaired source received separate native acceptance.

## Review Triage Log

| Finding | Verdict and evidence |
| --- | --- |
| Saved-only marker lost after selection acknowledgement | High. Two reviewers traced the remount. Chromium reproduced an extra Save, cleared choice and missing notice while the returned editor read was held. Restore the account-scoped marker across SDK publications and verify the adverse ordering. |
| Passive SDK expiry received as generic sign-out | High. The pinned SDK can remove an expired session after terminal refresh rejection and emit signed-out before a protected draft call. Retain return only when the local expiry can be attributed to the current open draft. |
| Confirmed discard attribution after renewed read of a closed row | Medium. A direct controller run observed no second scoped lookup and a closed state reported as discarded elsewhere. Resolve a known original receipt after renewal or report the closed state without attributing the action. |
| Retry of an outstanding discard after renewal | Medium verification gap. Existing D4 browser tests double the adapter and don't enter SDK renewal. Prove the exact original operation and guard with explicit retry and no preceding discard write. |
| Older receipt after current newer revision | Medium verification gap. Existing tests used the same receipt and renewed revision or exercised a later server-side conflict. Prove that a newer observed revision takes priority before a new write can run. |
| Renewed choice observation refers to the older saved type | Medium. The new seed skips the catalogue read even when the live editor kept a different type. Re-read the selected type when the seed and live editor differ. |
| Unavailable fresh organization lookup consumes the return | Medium. The owner mapped both failed and nonmatching lookups to null. Retain the validated pending return for retryable failures. |
| Stay with one permitted organization offers no direct continuation | Medium. The one-organization display renders a label while the selection has been cleared. Provide a deliberate continuation action from the allowed scope. |
| Malformed or absent draft return with one eligible organization | False as an authority defect. Ordinary current authorized navigation is the specified fallback. A single permitted organization may be selected by normal audited entry. No malformed draft becomes eligible. |
| Owner Vite launcher missing from native seal | False. The primary Vite inventory includes its executable path, and the D5 extension includes dist. Verified the exact owner-local bin entry in the consumed packet. |
| Earlier scaffold adoption guidance | Medium documentation gap. The maintained guide now retains organization-switch and discard instructions while existing generated guidance carries the applicable earlier profile commands. |

## Verification

Use the retained Node 26.11.1 selected in D3 evidence. Run D5 browser and generation checks, A1 OAuth and D3/D4 shell regressions, Leave web unit/type/build checks and affected API checks. Record exact commands, matrix results and independent review. Complete a separately sealed local native pass with current one-use standing authorization.
