# Leave Epic 1 device and Microsoft sign-in checklist

**Production pilot target.** `https://leave.machon.io/` and its
`/auth/callback` route passed public DNS and trusted HTTPS checks on
2026-11-29. The real Sagelift sign-in and protected Directory listing
passed. Keep the multi-account device and session-revocation exercises
tied to their dedicated test accounts and the accepted physical device
follow-up.
[Production pilot checkpoint](../activation-next-session.md#sagelift-hosted-sign-in-and-directory-listing-verified--2026-11-29).

## Before testing the selected target

- Confirm trusted HTTPS from the test browser, the reviewed Epic 1 build,
  the bound Leave API and current-session check, and both provider redirects.
  [Release and reachability preflight](../activation-next-session.md#hosted-verification-preflight--2026-11-25).
- Bind three dedicated Microsoft test accounts. The primary account needs
  two enabled test organizations with active membership, employment/leave
  setup, usable leave types and own read/manage grants. The second can
  enter one test organization. The third can sign in and has zero Leave
  organization access. Share credentials privately. Use disposable
  synthetic drafts only.

## Chrome DevTools before production rollout

The user approved Chrome DevTools Device Mode for pre-production mobile
verification. Select iPhone and Samsung profiles and record the profiles,
Chrome version, orientation and observations. Use the selected candidate
when it is reachable. The real Microsoft/provider checks apply wherever
the approved target and test sessions are available.

The signed-out smoke check on the exact CI candidate passed in Chromium
with iPhone 13 and Samsung Galaxy S9+ profiles in portrait and landscape.
On the shorter Samsung landscape viewport, scrolling exposes the full
sign-in control. The smoke check used a local asset server.
[Candidate emulation receipt](../../../../.local/e1-d5-packaged-20261125.fGVFUA/mobile-emulation-result.json).

1. Open the bound URL, select **Sign in
   with Microsoft**, and enter the first test organization. From **My Leave**,
   choose **Apply for leave**, enter a recognizable synthetic value and wait
   for **Draft saved**. Close and reopen the draft. The saved value returns.
2. Switch to the second test organization while the draft is open and then
   return. Each organization shows only its own draft. In a separate
   disposable test draft, select **Discard draft**, cancel once, then confirm.
   Cancel leaves the draft available. Confirm returns to My Leave and the
   next explicit Apply opens a fresh draft without the discarded input.
3. Check that the one-organization account enters and the zero-access
   account sees no protected data. Check controls, orientation, reflow
   and enlarged text in both emulated profiles.

## Physical mobile follow-up after rollout

Repeat the journey with the user on their available mobile device.
Record actual touch, orientation, zoom and input behavior. The Samsung
A16/Chrome and iPhone or iPad/Safari profiles remain available for
additional coverage. Record Safari and VoiceOver evidence when exercised.
The existing Mac Safari keyboard and VoiceOver check covers focus, Save
status and errors.

## Real Microsoft return with an open draft

The coordinator uses a private Microsoft-authenticated client on the
same Supabase project in a separate browser profile or device. Verify the
dedicated account has exactly two distinct sessions, then call
`await supabase.auth.signOut({ scope: 'others' })` once from the operator
session. Supabase revokes the draft session and keeps the operator session.
Require a successful response. Target binding, test authority and live
trial are pending.
[Supabase sign-out API](https://supabase.com/docs/reference/javascript/auth-signout) ·
[GoTrue v2.197.0 logout implementation](https://github.com/supabase/auth/blob/v2.197.0/internal/api/logout.go).

1. Start with a fresh browser session and leave the original tab open after
   **Draft saved**. Make a fresh synthetic edit promptly after the
   coordinator confirms revocation. Expect saving to pause and **Sign in
   with Microsoft** to appear. Record the API auth rejection or any
   provider refresh rejection that came first.
2. Sign in through Microsoft in the original tab using the same account.
   Expect fresh organization admission, the same draft at its saved
   revision and **Only your saved changes were restored**. The rejected
   edit should be absent. The verifier checks for zero automatic draft
   writes. Make one new edit and confirm **Draft saved**.
3. On a separately scoped repeat, use **Use another Microsoft account**
   and the second test identity. Expect safe navigation with no old
   organization or draft data. Exercise provider cancellation only if
   Microsoft offers it, verify a usable retry and record browser Back
   separately.

For a pass, the open editor needs the authentication-required transition
and the restored saved revision. Ordinary token renewal, Leave **Sign out**,
SQL session writes and browser-token manipulation are outside this procedure.
[Local D5 acceptance and custody](e1-d5-evidence.md#final-native-acceptance-and-verified-disposal) ·
[Current-session owner check](../../../../services/access/identity-migrations/versions/0029_current_session.py).

## Evidence to record

Record UTC time, operator, exact URL, artifact ID, account alias, emulated
profile or actual device, OS, browser and assistive technology versions.
Mark each result pass, fail
or not exercised with the reason. Capture safe trace references for
revocation, auth rejection, callback, organization selection, recovered
revision and first new Save. Keep the revision and zero-write comparison
with the owner evidence. Redact screenshots and omit callback query strings,
tokens, account addresses and draft contents from shared evidence.
