---
title: 'Recover Leave after browser Back from Microsoft sign-in'
type: bugfix
created: '2026-11-01'
status: done
route: oneshot
review_loop_iteration: 0
baseline_commit: e16d441ff26cee838f81fe118f980c7971c1745f
context: []
---

<frozen-after-approval reason="existing authorized local A1 qualification and reported defect">

## Intent

When a user starts Microsoft sign-in and presses browser Back, Leave can remain on
**Checking current access…** with no sign-in button. Restore a usable, currently
verified entry state when the suspended page returns, allowing an explicit fresh
sign-in attempt. Preserve current account/scope checks, one-use callback protection,
concurrent launch handling and all existing authorized-entry behavior.

Given an unsigned user leaves for Microsoft, when browser Back restores the paused
document, then checking resolves to the sign-in surface and a new explicit attempt
can launch. Given an existing session or another account, when a page returns, then
current admission is checked before any protected workspace or selection is restored.
Given a disposed adapter or active callback, when page lifecycle events occur, then
no stale adapter restarts or duplicate callback/launch/selection is performed.

Keep the fix within the Leave adapter and its owning scaffold, with behavioral
browser regression coverage for both cached restoration and normal reload. Preserve
local Auth accounts/sessions, memberships/grants, retained fixtures and unrelated
working-tree changes. No migrations, provider changes, token extraction, production
operations, commits or new request/draft functionality.

</frozen-after-approval>

## Implementation Notes

- BMAD step02 facts: no unresolved user-visible choice; source/test edits are
  reversible; small adapter/template/test footprint, no new public runtime API.
  Use oneshot. Existing dirty-tree work is explicitly retained under the ongoing
  handoff authorization; this fix does not commit or reset it. Parent A1 stays open.
- Code map: `apps/leave/web/src/leave-session.ts` is an owner seed, mirrored by
  `platform/builder-cli/templates/application/leave/web/src/leave-session.ts`.
  OAuth pause disposes the lifecycle/publishes checking; `start()` memoizes its
  completed promise, and App starts only on mount. Cached restoration runs neither.
- `platform/builder-cli/tests/leave-session-browser.test.mjs` currently tests Back
  with routed controlled responses and Playwright's cache-disabling default.
  Add a real HTTP/static-browser cache lane that asserts persisted restoration;
  retain its existing reload/callback/account guards. Add lifecycle-event negative
  cases where needed. `platform/builder-cli/tests/leave-generation.test.mjs` proves
  the fresh owner receives the repaired adapter; managed files stay generator-owned.
- Read-only investigation: gpt-6.1-sol/high; root coordinator model/effort and actual
  execution metadata unavailable. A new empty browser against5190/actual Microsoft
  launched without credentials but reloaded on Back (`persisted:false`), so that
  receipt is explicitly non-proving for cached restoration, not an acceptance pass.
- Existing sources: completed local A1 spec, entry evidence and accepted ADR-0032;
  no new authorization or architecture decision. Browser lifecycle reference:
  https://web.dev/articles/bfcache and MDN Window.pageshow_event. Installed Playwright
  source supplies `--disable-back-forward-cache` by default.
- Five impacts: update Leave's scaffold seed and fresh-generation behavior;
  shared UI unchanged; agent context unchanged; evidence/handoff/readiness updated;
  existing ADRs suffice. No reusable business policy is promoted into neutral Auth.
- Verification plan: observe the cached-Back acceptance failure before implementation;
  repair and run affected cached/reload/callback/account cases, generated-owner parity,
  entry/Auth tests, frontend type-check/build and relevant builder regression.
  No native database suite replay is needed for a browser-only adapter correction.
  Real Microsoft Back/retry remains operator-qualified after the repair.

- ATDD RED retained at `.local/e1-a1-microsoft/back-repair/red.json`/`red.log`:
  static full Chromium restored the exact original document with persisted pageshow,
  then the expected sign-in button timed out while checking remained. Initial optional
  full-browser lookup failed; headless-shell reloaded instead; both are non-proving
  setup attempts. Use installed full Chromium through `SCAFFOLD_CHROMIUM`.
- Implemented the bounded pageshow recovery in the owner adapter and matching template:
  mark outbound OAuth navigation, consume a persisted restore once, restart the real
  lifecycle (including fresh admission), and remove/disable the handler on disposal.
  Ordinary events and callback execution cannot revive the adapter. Flow consumption
  and explicit retry remain with existing OAuth guards; no automatic sign-in.
- Changed-file scope: `apps/leave/web/src/leave-session.ts`, the matching Leave template,
  `platform/builder-cli/tests/leave-back-cache.test.mjs` (new isolated static/full-browser
  fixture), `platform/builder-cli/tests/leave-session-browser.test.mjs`, and
  `platform/builder-cli/tests/leave-generation.test.mjs`. Initial preimages are retained
  in `.local/e1-a1-microsoft/back-repair/preimage/`; all unrelated dirty work is outside
  review scope. Documentation/evidence will be added after verification.

- Verification complete: builder114 and Leave entry/Auth141 passed; frontend type-check,
  Vite build and read-only generator check exit0. Exact selected tools/argv/cwd/log
  hashes and repaired source bindings: `.local/e1-a1-microsoft/back-repair/verification/results.json`.
- Independent context-free blind review at inherited coordinator capability returned
  zero supported findings after tracing all five scoped files against their preimages.
  No patches or deferrals resulted. Separate edge/verification reviewers are not active
  on this oneshot route. Actual reviewer model execution metadata is unavailable.
- Actual Microsoft empty full-Chromium launch/back/retry also passes with original heap
  and persisted pageshow proved, checking resolved, sign-in visible and retry reaching
  Microsoft; no credentials/session created. The provider/retained-fixture preflight
  at09:59:19Z preserves3Auth users/Azure identities and7sessions, all6retained container
  bindings/6input hashes. Runtime/provider/database/API/grant configuration unchanged.
- Documentation updated in builder README, Leave A1 evidence/handoff and readiness.
  The operator must refresh once to load the new browser code and repeat Back/retry;
  that human retake and full A1/E1 remain open. Existing native proofs are historical
  source-bound receipts, not relabeled as new full-native qualification.
- No commit: the user's existing no-commit constraint overrides the workflow default.
  No unrelated work was staged/reset. Read-only investigation used Sol High; the
  coordinator/review actual model and model-only elapsed time remain unknown.
- Operator retake accepted2026-11-01: **Sign in → browser Back → Sign in works**.
  Receipt `.local/e1-a1-microsoft/back-repair/operator-retest-20261101T105232Z.json`;
  all5repaired source bindings still match. This supersedes the pending human-retake
  note above, without completing full A1/E1 or unrelated provider/device/hosted gates.
  Later read-only observation records1original Auth session absent, cause unverified;
  users/identities, approved memberships/grants and owner source remain intact. That
  historical preservation nonpass is retained in the current handoff/evidence and
  is not silently dismissed or attributed to this browser-only repair.
