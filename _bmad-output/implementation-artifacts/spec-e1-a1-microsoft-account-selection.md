---
title: 'Offer Microsoft account selection on explicit Leave sign-in'
type: bugfix
created: '2026-11-01'
status: done
route: oneshot
review_loop_iteration: 0
baseline_commit: e16d441ff26cee838f81fe118f980c7971c1745f
context: []
---

<frozen-after-approval reason="authorized local A1 qualification and reported account-switch defect">

## Intent

After Leave sign-out, Microsoft silently reuses the Sagelift browser session, so
the operator cannot choose personal for the same-window account-switch check.
Keep normal Microsoft sign-in and add secondary **Use another Microsoft account**;
only that explicit option requests Microsoft's account selector.
Retain normal session refresh, current admission, organization isolation, PKCE,
one-use callbacks, bounded execution and the completed browser Back repair.

Given Microsoft remembers a work account, when **Sign in with Microsoft** starts,
then retain normal Microsoft SSO without forcing selection. When **Use another
Microsoft account** starts, then request account selection, including another account.
Given an account-selector request, when validating the outbound URL, then only the
explicitly declared selector value is accepted; missing, changed, duplicate and
undeclared prompt parameters are refused. Given a pending transaction, when the
declared prompt policy changes, then its callback is refused before exchange.
Given either explicit path, when its one-use callback returns after a reload, then
validate the matching declared policy before exchange and current admission.
Given another application without an explicit selector policy, when signing in,
then its existing strict URL policy and transaction binding remain compatible.

Keep this a reversible browser/scaffold fix. Preserve unrelated dirty work and all
retained fixtures. No migrations, provider configuration, production operations,
credentials, tokens, global Microsoft logout, grants, commits or new Leave workflows.
Full A1/E1 and the real remembered-account operator retake remain separately open.

</frozen-after-approval>

## Implementation Notes

- BMAD route facts: no unresolved user-visible choice; no irreversible operations;
  a small owner adapter correction plus an optional, narrowly typed neutral OAuth
  policy and its generator-managed copies. Use oneshot, implement inline. Existing
  handoff authorization covers preservation of the dirty tree; do not commit/reset.
- Code map: Leave `web/src/leave-session.ts` and matching builder Leave seed own
  SDK options. Neutral owner `templates/application/web/src/auth/lifecycle.ts`
  strictly permits exactly five authorize parameters today. Add only optional
  `prompt: select_account`, exact URL validation and flow binding. Preserve the
  four-part binding for consumers that omit the policy; never allow arbitrary SDK
  query parameters. Installed SDK `node_modules/@supabase/auth-js/src/GoTrueClient.ts`
  forwards `options.queryParams` into the authorize URL.
- Tests: owner `templates/application/web/scripts/test-auth-lifecycle.mjs` for
  exact selector validation and callback binding; `tests/leave-session-browser.test.mjs`
  for genuine SDK URL and same-window sign-out/personal denial without old workspace;
  `tests/leave-back-cache.test.mjs` retains cached/retry proof and checks selector.
  `tests/leave-generation.test.mjs` already proves fresh adapter equals owner seed.
- Use preservation installer via `scripts/sync-kdg-auth.mjs --write`, and generator
  `--regenerate` for Leave/Reference, never hand-edit generated files/manifests.
  Keep all unrelated owner customizations. Optional default keeps other apps unchanged.
- Five impacts: scaffold owner/controller/tests and installed copies updated;
  shared UI unchanged; agent context unchanged; evidence/handoff/readiness updated;
  existing ADR-0032/session and admission decisions suffice, no new ADR.
- Verify failing SDK-selector acceptance before implementation, focused neutral
  positive/negative tests, affected browser/Back/generation, builder regression,
  generated Auth proof, installed parity, Leave entry/Auth and type-check/build.
  Check actual local Auth forwards selector to Microsoft without entering credentials
  or recording sensitive URLs. No native DB replay for this browser-only correction.
- Sources: Microsoft official auth-code-flow documentation specifies
  `prompt=select_account`; Supabase signInWithOAuth API and installed SDK support
  `options.queryParams`. Real remembered-session account selection and personal denial
  require the operator's retake; automated doubles alone cannot establish that result.
- Exact changed-file scope and preimages will be retained under ignored
  `.local/e1-a1-microsoft/account-selection/`; independent blind reviewer must inspect
  actual source and compare preimages, without treating this spec as proof.

- ATDD RED: same-window browser case failed with SDK authorize `prompt:null`
  (route assertion plus navigation timeout), retained `red.log`; focused neutral
  tests independently failed accepting the undeclared policy/refusing valid selector.
  `neutral-red.log` retains that result. GREEN: four focused neutral tests and the
  browser same-window sign-out/personal-denial case pass (`focused-green.log`).
- Implemented optional literal prompt policy, exact single URL parameter and bound
  callback; default binding unchanged. Leave declares the policy and supplies it via
  SDK queryParams. Neutral/generated guards remain strict, no additional scopes.
- Changed source/test/manifest scope is exactly the15paths in private
  `.local/e1-a1-microsoft/account-selection/scope.json`, each with its original
  `preimage/<repository path>`; generated copies were updated by the preservation
  installer, not edited directly. The new spec and later documentation are separate.
- One initial owner-sync command used the wrong cwd and failed before any edit;
  corrected repository-root invocation succeeded for KDG, Leave and Reference.
  Scoped shared changes preserve existing owner seeds and customizations.

- User steering: questions forcing selector on every sign-in because of added clicks.
  Coordinator recommends ordinary SSO plus secondary Use another Microsoft account;
  optional explicit UI choice pending. Forced-selector implementation is paused, not
  accepted as final behavior. Do not mark this spec done or ask operator to retake it.
- Independent blind reviewer reports zero supported findings in current15source paths
  and29focused OAuth checks passed. This applies to the forced-selector implementation
  only; any revised optional-choice behavior requires updated tests and review.
- Read-only11:29:32Z preflight:3Auth users/identities,8sessions, allfour provider
  containers loopback/healthy, localfrontend/API/Auth200, retained6containers/6inputs
  unchanged. Historical absent-original-session nonpass remains; no session repair.

- Before steering, all nine verification commands passed (private verification.json):
  fullbuilder, Leaveentry/Auth, frontendtypecheck/build, fresh rendered Auth, three
  managedparity checks and other installedAuth. These bind the interim forced-default
  source only, not the proposed optional UI. Actual SDK/localAuth→Microsoft launched
  twice with select_account, S256/email preserved; originalheap/persistedBack and retry
  passed, no credentials/session created. `real-provider-result.json` is counts/booleans
  only. Keep these as interim evidence, not final acceptance of the preferred design.

- User explicitly chose normal sign-in plus secondary Use another Microsoft account.
  Frozen intent updated only for this user renegotiation; no unresolved gap remains.
  Continue small reversible oneshot: optional adapter signIn argument, exact fixed
  controller policy chosen from explicit action and recovered from the bound pending
  transaction at callback. No arbitrary prompt values or additional flow metadata.
  Add owner App/styles seeds, installed owner counterparts and generation assertions;
  exact scope now20paths. Preserve original15preimages and append5before editing.
  Supersede interim forced-default acceptance; repeat affected tests and blind review.

- Chosen-design RED: `optional-red.log` proves the old default still requested selector
  where normal SSO expected no prompt. Then normal action was restored and secondary
  action added; focused same-window case passes (`optional-focused-green.log`).
- Adapter re-creates a fixed-policy controller for each explicit action, invalidates
  and disposes its predecessor, and recovers only exact known selector binding on
  callback. Controller still validates/consumes the complete record. Disposal now
  explicitly refuses new signIn calls, protecting against recreation after teardown.
- Tests cover normal/selector full-document callbacks, foreign/stale refusal for both,
  normal→sign-out→selector→personal denial, and real cached Back/retry for each action.
  Owner App/styles/fresh-generation equality proves the optional control is seeded.

- Final chosen design verified: builder118, Leaveentry/Auth144, typecheck/build and
  Leavegenerator check all pass in optional-verification.json. Earlier neutral
  render/KDG/Reference checks remain bound to unchanged source and passed242installed
  Auth cases. Real SDK/Auth forwarding and cachedBack for normal/secondary/retry pass
  at320px with no credentials/session (`optional-real-provider-result.json`).
- New context-free blind reviewer at inherited coordinator capability found0supported
  findings in final20paths; independently ran29focused OAuth checks. No deferrals;
  separate edge/verification review layers skipped. No commit under user constraint.
- All20current source bindings rechecked against passing verification before final
  receipt. Documentation/handoff/readiness updated with final behavior and pending
  operator retake. No new ADR/sharedUI/agent-context change; scaffold maintained.
- Status done means bounded browser/scaffold defect repair is implemented/verified;
  remembered-account human retake and fullA1/E1 remain open. Prior missing-original-
  session nonpass retained, cause unknown. Coordinator/reviewer actual execution
  model/effort and model-only elapsed time unavailable; usage reader records available
  local observations separately after completion. No implementation delegation/retry
  loop; one user-directed UX revision after initial forced-default verification.

- Operator retake accepted2026-11-01: work shows both approved organizations; normal
  Leave sign-out then personal sign-in shows no-organization message. Receipt
  `.local/e1-a1-microsoft/account-selection/operator-retest-20261101T114318Z.json`; all20repair and120owner source bindings match.
  Personal1newsession since repair and0memberships/grants/selection events; no newwork
  session inferred. Exact Microsoft button/workselection/separate DOM absence checks
  unreported. Missingoriginalsession count remains1, cause unknown. This closes bounded
  human account-switch retake, not fullA1/E1. Documentation only; no code/tests rerun.
