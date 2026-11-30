# E1-D5 saved-draft return after sign-in

## Readiness

Local implementation uses the accepted 2026-10-05 saved-draft return contract
and the existing Microsoft PKCE transaction. Current account identity, organization
admission and the saved draft are rechecked through Leave's current paths.
[Draft recovery contract](../architecture/contracts/e1-draft-persistence-and-recovery.md#saved-draft-sign-in-return--agreed-2026-10-05) · [ADR-0032](../../../../platform/docs/architecture/decisions/0032-session-recovery-and-return-navigation.md).

- D3's `proof-yihf1g86` passed six Chromium checks per arm and reconciled six
  saves and six organization selections in the clone alone. D4's
  `proof-0e52806m` passed five restricted API and six Chromium checks and
  reconciled 14 receipts and three payload-null closures. Independent checks
  verified both passing fixtures were removed. Retain both failed D3 fixtures
  and the first D4 fixture. [D3 custody](e1-d3-evidence.md#native-acceptance-and-verified-disposal) · [D4 custody](e1-d4-evidence.md#native-acceptance-and-verified-disposal).
- D2-A already ran the original and reopened-editor Saves in both commit orders
  against restricted PostgreSQL. The losing attempt kept its original guard
  and received the scoped revision conflict. D5 tests whether the composed
  browser return reads the current revision and performs no automatic mutations.
  [D2-A acceptance map](e1-d2-a-evidence.md) · [D2-A both-order fixture](../../../../platform/builder-cli/scripts/leave_draft_input_native_fixture.py#L171).

## Acceptance failure before implementation

The maintained browser opened the draft, committed a Save whose response was
lost, queued newer unsent typing and observed the expiry notice. Chromium then
timed out waiting for **Sign in with Microsoft**. The paused draft still
rendered its disabled local input and only offered **Review saved draft**.
[Browser result](../../../../.local/e1-d5-20261125/browser-red.log).

The first maintained Chromium repair passed the same journey. The callback
opened the current committed revision, dropped the newer unsent typing, and an
explicit edit used the recovered revision. The case observed one audited
return selection and zero automatic draft writes. [First passing result](../../../../.local/e1-d5-20261125/browser-first-green.log).

## API regression evidence

Both commands ran from `apps/leave/api` with the selected Python 3.15.0.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_editor_opening.py tests/test_draft_input.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider
```

The focused run passed 45 tests. The full run passed 228 tests with loopback
enabled. The first full attempt passed 225 and stopped three runtime fixture
setups because the sandbox denied sockets.

## Controlled verification and review

| Acceptance area | Verification |
| --- | --- |
| E1-ENTRY-05/07 and E1-AC-12/13 | The actual SDK performs bounded renewal. Covered same-account renewal, retryable provider failure, idle expiry and cross-tab sign-out, including while explicit renewal is held. |
| E1-DRAFT-16–20 and E1-AC-13/14 | Full-document callback restores current saved input and revision for the same authorized account. Covered different account, revoked organization, malformed or missing target, discarded draft, read-only and unavailable ownership state, another tab, duplicate callback and late SDK admission. |
| E1-AC-06/07/10/15/16/17 | Tested an original Save receipt behind a newer read, lost responses, delayed writes, retained discard outcomes, exact explicit retry, fresh choice resolution, and no automatic mutation during the saved-only return window. |
| E1-AC-18 | Generated the explicit opt-in `web.leave-draft-return.v1` profile and checked earlier profiles, adoption and interrupted recovery. Leave, Reference and KDG generated Auth copies match the owning template. |

A review reproduction held the initial draft read after the organization
selection committed. A same-account SDK publication then caused an extra
Save and removed the saved-only status. The repair preserves the returned
draft mode across that replacement and the test verifies the original choice
and zero extra Saves. The focused suite also covers expiry detected by the
SDK before another draft request, unavailable authority checks, and bounded
read-only recovery of a pending discard receipt. An independent reviewer
matched the tests and generator outputs to the repaired source.
[Review failures](../../../../.local/e1-d5-20261125/review-red.log) · [11 passing focused Chromium cases](../../../../.local/e1-d5-20261125/review-verified-browser.log).

Leave frontend regression tests passed 213. Reference and KDG passed 250
generated Auth cases together, and KDG template parity passed. Leave's
generated API client check, type-check and Vite build passed. Vite reported
its bundle-size warning. Maintained and exactly generated Chromium passed
39 cases each. Builder generation, schema and recipe regressions passed 40.
Earlier shell regressions passed 28, and cached Back passed four with retained
full Chromium. [Maintained Chromium](../../../../.local/e1-d5-20261125/review-maintained-complete.log) · [Generated Chromium](../../../../.local/e1-d5-20261125/review-fresh-complete.log) · [Builder regressions](../../../../.local/e1-d5-20261125/review-builder-complete.log) · [Leave frontend regressions](../../../../.local/e1-d5-20261125/review-web-regressions.log) · [Shell regressions](../../../../.local/e1-d5-20261125/review-shell-regressions.log) · [Cached Back](../../../../.local/e1-d5-20261125/review-back-full-chromium.log).

Both browser matrices use the pinned Node 26.11.1 and the same test entry
point. The generated arm sets `LEAVE_SESSION_WEB_DIR` to the final packet's
`fresh/apps/leave/web`.

```sh
node --test --test-isolation=none platform/builder-cli/tests/leave-session-browser.test.mjs
node --test --test-isolation=none apps/leave/web/scripts/test-*.mjs
node --test --test-isolation=none platform/builder-cli/tests/schema.test.mjs platform/builder-cli/tests/recipe.test.mjs platform/builder-cli/tests/leave-generation.test.mjs platform/builder-cli/tests/leave-*-generation.test.mjs
npm run api:check --workspace @scaffold/leave-web
npm run type-check --workspace @scaffold/leave-web
```

The optional scaffold and generated guidance carry the
same return flow and retain predecessor adoption. The shared Auth template
handles renewal and execution fencing. Leave owns the draft route, recovery
copy, current reads and lifecycle presentation using existing task UI.
The existing API, migrations and accepted ADRs cover the change.

## Native proof scope

Use the D3/D4 owner fixture with one guarded local source, a uniquely named
synthetic clone, one provider at 1 CPU, 256 MiB and 128 PIDs, two synthetic
organizations, two authorized accounts, and separate maintained desktop and
generated phone-width Chromium arms. The third seeded account remains denied.
The proof keeps the 540-second launcher and 240-second browser resource
ceilings. Expiry targets each arm's exact synthetic session in the clone. The
browser uses the real SDK, real synthetic provider sessions and the restricted
owner HTTP routes. The Microsoft authorization and code-exchange ports are
controlled to test a real browser navigation without contacting Entra.

Each arm observes a committed Save with lost response, an unsent edit, renewal,
same-account restoration and a subsequent explicit edit at the recovered
revision. A different account with access to the same organization sees ordinary
authorized entry. The witness correlates only scoped IDs, revisions, outcomes
and selection events. An independently reviewed, verified packet must bind
standing authorization to its digest and unused nonce before one invocation.
The shared launcher's D3/D4 scope, deadlines and entry points are retained.
Three changed launcher/fixture preimages were copied and rehashed against the
consumed D4 packet for historical custody. [Preimages](../../../../.local/e1-d5-20261125/native-preimages).

The first offline packet preparation stopped at sandboxed client generation.
With local execution permission, a second preparation reached fresh type-check
and caught TS2774 in the generated editor. The corrected `proof-in_warhy`
passed OpenAPI export, client generation, type-check, and desktop/phone-width
signed-out Chromium startup. It verified 2,314 bindings. Wrong digest, wrong
nonce, D4 profile mismatch and missing authority all failed before invocation.
Standing approval was bound to the verified digest and unused nonce
`df40b146fbf94f93ab444c8b`, with the same resource scope as the passing D4
packet. [Packet](../../../../platform/deployment/.local/e1-d5/proof-in_warhy/packet.json) · [Approval](../../../../platform/deployment/.local/e1-d5/proof-in_warhy/approval.json) · [Startup](../../../../.local/e1-d5-20261125/startup-in_warhy-r2/result.json).

### First native result and verified disposal

`proof-in_warhy` exited successfully after 63.119 seconds. Both Chromium
arms passed the same-account saved-only return, the first explicit Save at the
read revision and different-account fallback. Independent read-only checks
rehash-bound the packet, verified the two versions of the native source
inventory and matched six draft receipts, four audited selections, two
rejected Save attempts, and four revoked sessions. Every observed operation
and all three synthetic accounts were absent from the source. The provider
exited 0 without OOM or forced shutdown. Guarded cleanup removed the passing
provider, clone and dedicated role. The independent inventory confirmed their
absence and the continued custody of the three failed D3/D4 fixtures.
Linux free space increased by 23,822,336 bytes during guarded disposal and
the Windows backing drive showed no change. Later scratch disposal removed
five exact directories totaling 31,772,506 logical bytes.
[Native result](../../../../platform/deployment/.local/e1-d5/proof-in_warhy/native/result.json) · [Independent reconciliation](../../../../platform/deployment/.local/e1-d5/proof-in_warhy/independent-terminal.json) · [Post-cleanup inventory](../../../../platform/deployment/.local/e1-d5/proof-in_warhy/post-cleanup-inventory.json) · [Scratch disposal](../../../../platform/deployment/.local/e1-d5/proof-in_warhy/scratch-cleanup.json).

Independent review reproduced an SDK publication after selection had committed
and while the resumed draft read was held. The replacement editor lost the
saved-only state and issued an extra Save for an obsolete selection. The
first native result is preserved for that source version. A repaired source
requires a fresh packet and nonce before it can be used for current native
acceptance.

### Interrupted successor

The repaired-source packet `proof-axe9zttd` verified offline and passed both
startups. Its bound invocation reached the browser consumer phase before the
execution session ended without a terminal receipt. Independent read-only
custody verified zero draft receipts and zero synthetic selections. The
provider was stopped with exit 255 and showed no OOM. The exclusive clone and
role remain in custody, with zero open clone sessions and zero synthetic Auth
accounts in the source. A fresh packet reused the exact reviewed source and
resource scope. [Interruption custody](../../../../platform/deployment/.local/e1-d5/proof-axe9zttd/independent-interruption.json).

### Final native acceptance and verified disposal

The corrected `proof-x2mjyuyl` verified all 2,314 bindings and both startup
arms. It used the same source bytes and scope as the interrupted attempt,
with a fresh digest and nonce. Standing approval was recorded against digest
`07251ab8b7d1ad889acdc1c6e253bec58bfb2ac5c361cef9a8010cb38c1f6e97`
and nonce `d8d00302fd7e41f5adfdf020`. The single invocation exited 0 after
146.567 seconds and passed three native Chromium cases in each arm.

Independent read-only checks rehashed the packet and 202 source preimages.
They matched six draft receipts, four audited selections, two rejected Save
attempts and four revoked sessions in the clone. Matching operations and
synthetic accounts were absent from the source. The provider exited 0 with
no OOM or forced shutdown. Guarded disposal removed the provider, clone and
role, and a separate inventory verified their absence and continued custody
of the three D3/D4 failures and interrupted D5 fixture. Linux free space
increased by 23,838,720 bytes and Windows backing-drive free space increased
by 16,969,728 bytes over guarded disposal. Later scratch disposal removed
five exact directories totaling 31,772,506 logical bytes.
[Packet](../../../../platform/deployment/.local/e1-d5/proof-x2mjyuyl/packet.json) · [Approval](../../../../platform/deployment/.local/e1-d5/proof-x2mjyuyl/approval.json) · [Native result](../../../../platform/deployment/.local/e1-d5/proof-x2mjyuyl/native/result.json) · [Independent custody](../../../../platform/deployment/.local/e1-d5/proof-x2mjyuyl/independent-terminal.json) · [Guarded disposal](../../../../platform/deployment/.local/e1-d5/proof-x2mjyuyl/terminal-cleanup.json) · [Post-disposal inventory](../../../../platform/deployment/.local/e1-d5/proof-x2mjyuyl/post-cleanup-inventory.json).

## Integrated Epic 1 gates

The user accepted the local Epic 1 review on 2026-11-25, using the recorded
automated and guarded local evidence. The following operator checks remain.

- The hosted runtime preflight confirmed that the deployed Access image
  lacks the D5 combined authorization route, People and Leave are absent
  from the production topology, and the exact app callback is absent
  from Supabase. The reviewed CI frontend and five digest-verified GHCR
  owner images are available for coordinated successor qualification.
  The packaged local migration and source-native Studies fixtures passed
  with independently verified disposal. The exact packaged Access and
  Scribeswell pair passed TLS, current authorization, Save and reload,
  and compatible recovery. Combined packaged Access, People and Leave
  HTTP passed with independently verified disposal. This includes
  the local GoTrue revocation and preserved D5 draft revision.
  The successor deployment invocation and hosted operator gates follow.
  Production Sagelift and Liseli Foundation are verified with separate
  Identity audits and zero memberships. The organization checkpoint found
  signup disabled and zero Azure identities. The subsequent
  supervised production trial verified the Sagelift work account's exact
  Microsoft identity and fresh ordinary sign-in, with the original Auth
  settings restored. The user deferred the individual Liseli account
  checks until after rollout if needed. Personal-account denial, pilot
  access and the hosted browser callback remain open. The exact
  permanent Leave redirect is present in production Supabase, and
  independent readback verified the previous redirects and provider posture.
  The schema 5
  Studies artifact passed production read-only preparation and candidate
  Access source validation. The five published image configs match
  the packaged migration, HTTP and Studies proof inputs. Live preflight
  confirmed that People and Leave provisioning is still needed. Managed
  qualification exposed a People migration refusal in the earlier
  published package. The replacement exact local image passed both role
  profiles and unsafe-membership refusals. Its approved GHCR publication
  and ordered managed People and Leave rehearsal passed. Hosted
  successor invocation and recovery remain open.
  The approved initial production role-only transaction committed and
  independent readback verified the roles, empty schemas and extension.
  The approved six-login first assignment completed in production.
  A separate invocation verified all six original TLS password logins.
  Host readback found the receipt, an empty pending-operation list and
  the retained release and Compose identities. The People-only runner
  passed native and host protocol controls and the approved production
  migration reached `0002_employment`. Independent readback confirmed
  its ledger over TLS, the empty Leave schema and an empty
  pending-operation list. The exact Leave migration job and its private
  report now pass local managed PostgreSQL qualification, with a
  separate TLS ledger read. The coordinator passed local interruption
  controls. Live read-only checks of the staged digest confirmed both
  owner preimages and the clear release marker. Actual local Compose
  creation verified the eight-service configuration and six-service
  recovery set before startup. A separate running fixture verified that
  exact retained Access and retained Scribeswell with Studies enabled
  reloaded the original acknowledged note and committed receipt on
  the same migrated data. Public reads survived the outage, private
  denials held, and the current PtS Access decision passed. Exact APISIX
  then served both route sets with verified TLS, browser preflight and
  private file headers using synthetic HTTP responders. Integrated
  preparation exposed the People candidate's Access origin and hosted
  database startup refusals. The corrected local image passed its
  default startup and witnessed the exact synthetic Access request.
  The integrated rehearsal uses that image in the full running
  topology and exercises genuine PtS private file recovery, the
  preserved Leave and Studies saves, and the seven owner ledgers.
  The first approved invocation stopped at the PostgreSQL constructor.
  The relay correction reached all seven ledgers and all eight candidate
  services, with a witnessed Leave Save and finalized PtS PDF. It stopped
  before recovery because the fixture omitted the PtS entry-permission
  registration. Independent readback confirmed clean fixture shutdown.
  The approved discovery correction verified the restricted PtS
  entry projections and started all eight candidate services. A
  restart of the local Linux environment interrupted candidate health and
  recovery could complete. All 20 stopped containers reconciled
  independently. The sealed same-workload retry passed 29 offline tests
  and also stopped at a WSL restart. The latest packet launches the
  gateway first and passed 30 offline checks. The approved run then
  passed the complete eight-to-six local recovery, including the
  original Leave Save, Studies note and receipt, PtS private PDF, and
  all seven ledgers. Independent inspection verified fixture disposal.
  The corrected People runtime was published and verified by immutable
  digest. The updated candidate and retained Compose models parsed
  locally. After reconnecting, the production preflight confirmed the
  retained six services, current People and Leave ledger states and
  clear release markers. A confirmed API TLS renewal accounts for the
  changed gateway bindings. The compatible recovery procedure preserves
  live data. Independent production readback confirmed the full
  candidate cache and retained service topology. The guarded Leave-only
  migration reached `0006_draft_input_version` and passed independent
  production readback. The temporary grant cleanup independently
  matched the expected ACL. The approved protected configuration
  staging completed. Independent production readback matched all
  six file fingerprints and resolved Compose with the six retained
  services running. Hosted activation remains open with rollout
  authorized. The CI package and both Cloudflare dry runs passed.
  The exact Worker and hostname inventory were empty. The active
  publishing token can read Worker inventory. Its first write remains
  part of the approved activation. Adjacent effective gateway files passed
  installed TLS renewal preparation for the API and PtS file slots
  and separate production readback. Staged restricted runtime logins
  reauthenticated over pinned TLS. The public and signed-out retained
  baseline passed. Hosted pilot operator and authenticated served
  checks remain open.
  [Local image inventory](../../../../.local/e1-d5-packaged-20261125.fGVFUA/local-image-inventory.json) ·
  [Hosted runtime and pilot evidence](../activation-next-session.md#protected-production-configuration-staged-and-verified--2026-11-29).
- Production readback confirmed the exact Supabase callback allowlist
  change with existing Auth settings preserved. The guarded backend
  coordinator passed 37 focused checks and all 112 synthetic cutover
  checks. All seven service command groups matched production dry runs,
  and the bound release pointer and staged files matched the live host.
  Backend dispatch still needs the qualified production adapter,
  authenticated retained-service probes and restricted Sagelift authority.
  [Callback](../activation-next-session.md#production-callback-staged-and-gateway-drain-selection-verified--2026-11-29) ·
  [Cutover checkpoint](../activation-next-session.md#guarded-backend-coordinator-qualified-locally--2026-11-29).
- Production preflight matched the exact six retained container
  lifetimes and eight staged definitions across two observations.
  The signed-in Studies note and receipt and the authorized PtS PDF
  full and range checks passed through the retained gateway. Anonymous
  PDF metadata returned 401. Bind the current comparison at dispatch
  and qualify live drain and scoped Sagelift authority.
  [Production preflight](../activation-next-session.md#production-host-preflight-passed--2026-11-29).
- Actual Microsoft/Supabase reauthentication needs a bound context-preserving
  trigger on the selected target. The recorded default policy renews sessions
  automatically. The 2026-11-25 preflight identified remote Supabase session
  revocation as a supported trigger pending target binding and live proof.
  A1 also retains explicit cancellation where offered and
  the historical missing-original-session nonpass. [A1 remaining verification](e1-a1-evidence.md#remaining-verification-and-closure-evidence).
- The user approved Chrome DevTools Device Mode in the iPhone and Samsung
  profiles for pre-production mobile verification. Physical mobile testing
  moves to after rollout. Record actual Safari and assistive behavior
  from their own checks.
  [Pilot activation and device matrix](../../../../platform/deployment/LEAVE_PILOT.md#remaining-controlled-activation-work).
- Production independently verified Sagelift membership, both scoped
  Leave grants, and global availability revision 2. The signed-in
  Studies note and receipt and PtS PDF and byte range passed through
  both retained and candidate gateways. The Cloudflare Worker and
  custom domain passed TLS, asset, callback document, API denial, and
  Directory CORS verification. The fresh Sagelift Microsoft return
  passed and the signed-in browser verified the protected Directory
  listing. The hosted draft re-authentication exercise remains open.
  [Current production evidence](../activation-next-session.md#sagelift-hosted-sign-in-and-directory-listing-verified--2026-11-29).
- Hosted Reference VERIFY still needs an explicit approved target and deployed
  version/issuer, restricted synthetic admissions, agreed record and retention
  limits, exact-ID owner cleanup and a bound run authority. Leave release
  additionally requires the exact reviewed source/artifacts, live site/callback,
  pilot permissions and coordinated recovery/window evidence. [Reference contract](../../../../platform/docs/architecture/contracts/platform-verification-app.md#hosted-fixture-boundary--proposed-2026-10-08) · [Leave activation](../../../../platform/deployment/LEAVE_PILOT.md#remaining-controlled-activation-work).

### Mobile browser checks

The 2026-11-25 preflight confirmed the approved hostname still has no
public DNS record. The device checklist records the exact URL and the
provider-supported remote revocation to bind after target approval.
[Operator checklist](e1-device-operator-checklist.md) ·
[Activation preflight](../activation-next-session.md#hosted-verification-preflight--2026-11-25).

On the approved test site with a test account, sign in with Microsoft, open
a Leave draft, make an edit, wait for **Draft saved**, then close and reopen
it. Check the saved edit and mobile layout in Chrome's iPhone and Samsung
profiles. Repeat on actual mobile devices after rollout and record the
observed browser and assistive behavior separately.

Once the supported expiry trigger is available, repeat with the draft open.
Observe the sign-in prompt, return as the same account and verify that the
current saved values reopen. Later device owners can use the same steps.
