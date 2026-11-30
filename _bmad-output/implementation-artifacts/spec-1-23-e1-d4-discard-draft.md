---
title: 'E1-D4: Deliberately discard my draft and start again'
type: feature
created: '2026-11-25'
status: done
route: dispatch
review_loop_iteration: 0
story_key: 1-23-e1-d4-deliberately-discard-my-draft-and-start-again
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/AGENTS.md'
  - '{project-root}/apps/leave/api/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/platform/docs/architecture/contracts/e1-security-audit-ownership.md'
  - '{project-root}/apps/leave/docs/testing/e1-acceptance-map.md'
---

<frozen-after-approval reason="accepted E1-D4 scope and standing in-scope implementation authority">

## Intent

An employee can explicitly discard their whole saved draft, return to My Leave, and later start an empty draft using Apply for leave. [E1-D4](../planning-artifacts/epics.md#candidate-story-e1-d4-deliberately-discard-my-draft-and-start-again) owns product acceptance.

## Boundaries & Constraints

Preserve the current own-read/manage, employment, revision, deadlines, tab scope and retained-outcome rules. Preserve normal Close and organization switching. E1-D4 covers draft input only. Native, hosted, device, release and epic-end review retain their existing gates.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Editable draft / choose Discard draft | Explain deletion of the entire saved draft and unsaved input. Cancel preserves the form and restores focus. Ordinary autosave retains its meaning. |
| Save in flight or uncertain / confirm | Resolve the original Save before sending discard. Use an acknowledged own Save revision. Pause new autosaves once confirmed. A Save conflict requires review and a new confirmation. |
| Confirm / current authority and revision | Commit SQL NULL input, terminal lifecycle, closure attribution, incremented revision and generation, and one immutable discard receipt together. Return to current My Leave. |
| Evidence failure, response loss or another tab wins | Roll back when evidence fails. Recover uncertainty with the identical operation and guard. On revision conflict retain local input and require Review saved draft plus fresh confirmation. |
| Closed draft / stale write or historical replay | Reject new late Saves and unseen stale starts. Replays resolve their original compact outcome under current authority. Old actions cannot affect a replacement. |
| Apply after resolved discard | Recheck scope and create a new empty draft. Concurrent starts in the same scope converge. |
| Access, employment or account changes | Recheck authority at request boundaries. Preserve protected error disclosure and suppress late UI updates after scope loss. |

</frozen-after-approval>

## Code Map

- `apps/leave/api/{drafts,main}.py` and migration `0005_drafts.py` provide the receipt-first scoped transaction, terminal constraints, server stamping and compact result validator. Add the discard action to these existing paths. The immutable discard receipt and retained terminal row jointly provide the audit evidence. Operation UUID is the scoped evidence reference. Keep existing migration histories intact.
- `apps/leave/web/src/{DraftEditor.tsx,draft-editor-controller.ts,api/leave.ts}` own the confirmation, scoped recovery and typed command. Keep the mounted editor and suspend new Saves only after confirmation. The scheduler must see that guard before a pending Save settles. Use existing protected state and My Leave refresh, with scope checks on late responses.
- `platform/ui-business/src/components/task-surface.tsx` already provides inert confirmation, focus and mobile layout. Extend the existing presentation only where needed. `platform/builder-cli/src/leave-renderer.ts` and the organization-switch overlay show bounded opt-in generation and preservation of prior profiles. Update owning seeds, generated contract and agent guidance through existing mechanisms.

## Tasks & Acceptance

- [x] `platform/builder-cli/tests/leave-draft-discard-browser.test.mjs` and `apps/leave/api/tests/test_draft_discard.py` — run the maintained editor confirmation and FastAPI command acceptance reds before implementation. Record exact commands and failure reasons. Cover cancel, pending and lost Save, stale revision, lost discard outcome, fresh Apply and current scope.
- [x] `apps/leave/api/{main,drafts}.py` — implement current guarded discard. Keep existing replay branches compatible. Add focused transaction checks with failure injection. Export OpenAPI and regenerate browser types.
- [x] `apps/leave/web/src` and `platform/ui-business/src` — implement and verify confirmation, serialized recovery and safe return. Exercise real React through controlled Chromium. Run affected existing Leave regressions.
- [x] `platform/builder-cli` — implement explicit Leave discard generation and test the same controlled journey on freshly generated Leave. Verify predecessor preservation. Record scaffold, shared UI, generated context, documentation and ADR impacts.
- [x] Prepare the separate native proof. Use restricted real owners to assert SQL NULL input, immutable evidence, both race orders, failed evidence rollback, commit-response loss, replay/replacement and isolation. Bind current user authority to the verified digest and unused nonce before each invocation. Record disposition and independent custody.

## Implementation Notes

The BMAD story gate passed for local ATDD. The provisional story label predates Phase 1 approval. The API action, browser flow and consuming fixtures are delivery gaps. D1/D2 contracts and D3 review evidence establish the applicable prerequisites. The workspace contains accepted uncommitted predecessors. Preserve their files and scope reviews to the D4 changes. D3 packet `proof-yihf1g86` is consumed and remains recorded evidence.

Observed the expected absent command and confirmation failures before product edits. The guarded implementation passed the 228-test API suite and ten maintained Chromium cases. The full API suite used ephemeral localhost permission after the default sandbox rejected socket creation. The API activates before its web consumer under the existing release gates. [Commands and acceptance evidence](../../apps/leave/docs/testing/e1-d4-evidence.md).

The final controlled Chromium cases passed ten per arm after the held-context fix. The generated peer also passed its focused API tests. Builder, frontend, generated contract and build checks passed. The delegated implementation launched as GPT-6.2 Sol High. The usage snapshot has six linked sessions with usage out of seven. Native packet `proof-lqycf3hp` is sealed and verified offline. Await explicit D4 authority, then invoke once and independently reconcile the outcome. [Native packet and release notes](../../apps/leave/docs/testing/e1-d4-evidence.md#offline-packet-ready-for-separate-authority) · [Usage](../../.local/factory-usage/reports/78839a53946ef5d9cba6b5fb.json).

The user approved `proof-lqycf3hp` and future equivalent bounded local synthetic Leave acceptance. The first run stopped on fixture privacy wording after both restricted race orders. Its failed resources remain in custody. The fixture-only correction passed offline and the standing-authorized successor `proof-0e52806m` passed five restricted API and six Chromium checks. Independent custody verified 14 clone-only receipts, three payload-null closures and three empty replacements. Passing resources were removed and verified absent. Tracker at review for epic-end human review. [Native acceptance and disposal](../../apps/leave/docs/testing/e1-d4-evidence.md#native-acceptance-and-verified-disposal).

## Spec Change Log

## Review Triage Log

- Repaired the reachable stale **Open application** action while My Leave reloads after another tab's discard. The held-context regression observed the stale action before the fix and verified its absence and focus restoration after it.
- Recorded the predecessor API's rejection of a new discard receipt. Existing release authority must verify API-before-web activation and keep D4-aware recovery during web rollback while D4 outcomes can be pending.
- The native preparation review identified missing partial-attempt evidence, deadline interruption of teardown, premature scope rejection in the foreign-target assertions and empty-value cancellation. The runner now records attempts incrementally, stops the active-work alarm before bounded teardown, supplies unrelated scopes to its target tests, and cancels with nonempty input.
- The first native invocation exposed a fixture assertion that matched an allowed work-profile label. The repair tests the receipt for form keys and the two exact submitted note values. Independent custody confirmed the original receipt contained no note data, and the corrected sealed invocation passed.

## Verification

Run the new browser file with selected Node 26.11.1 and `--test --test-isolation=none`. Run `apps/leave/api/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_draft_discard.py` from `apps/leave/api`. Then run Leave API and affected frontend suites, generated API checks, type-check and build, plus builder recipe and discard generation checks. Use the selected toolchain linked in [D3 evidence](../../apps/leave/docs/testing/e1-d3-evidence.md#commands-and-records). Record native verification separately.
