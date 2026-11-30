# E1 PtS adoption evidence — implementation verification

## Asynchronous logout and account replacement — loopback5, 2026-10-31

Review feedback added one maintained actual-App initialization failure case.
Root observed desktop/mobile RED (two failures, 8.804180s) before correction:
a thrown pts-auth read occurred, but no honest incomplete/Retry message appeared.
Logout initialization now runs inside the existing try/finally. A missing initialized
operation uses the established incomplete/Retry state, and the flag always resets;
existing successful operations keep their const callback scope and custody/auth guards.
Current focused GREEN passed 2/2 in 3.075327s with all 24 bindings unchanged;
full SDK/custody bytes remain unchanged during the fault, and first Retry completes
after storage recovery. This is UI/provider-double evidence, not native proof.

Copied-owner tests now execute the actual head30 activation postcondition alongside
supported head29. Untouched copies accept; changed historical migrations and six
predecessor references reject through the real inherited-source validator. Catalog/
role I/O remains explicitly stubbed for this source-only check. The initial run
passed 26 cases but failed the untouched head30 copy because its stub supplied the
head29 catalogue. Supplying the correct additive head30 catalogue fixed that fixture;
source-integrity expectations and real inherited-source validation stayed unchanged.
The initial output remains in the implementation tool transcript; no separate log
artifact was saved. All 27 tests then passed
(5.67s pytest, 6.132172s driver); no historical migration or production policy changed.

Current frontend attempt 8 passed 46 named tests, zero skips, TypeScript 1.969539s,
build 2.521117s and composition 0.064472s. Full HTTPS UI attempt 8 passed 162/162
in 94.968914s driver with all 24 source/test bindings unchanged. Fresh full native
cleanup attempt 8 passed all 21 browser checks, eight owner observations and 18
umbrella checks in 465.537514s driver, with all 500 source bindings unchanged. Five
owned PIDs stopped without force; five containers exited 0 without OOM. Session
attempt 2 passed five actual browser proof rows and 17 umbrella checks in
150.801633s driver, also with 500 unchanged bindings and clean owned shutdown. Sole
existing SDK refresh, bounded renewed cookie/native reads, actual delayed cookie
overwrite/refusal/repair and closed-App 60-second expiry denial passed. Final
coordinator artifact/task/matrix audits and three-review acceptance passed. The earlier frontend7/focused40/UI160/native7/session1 and
coordinator audits below are passed historical checkpoints with their exact pre-patch
bindings. No new 42-case focused run was executed. Fresh corpus16/48 remains current;
resource reconciliation final10 records 486 unchanged bindings, 14 deltas, seven exact
executed inputs and one conditional input, without a new timed measurement. Independent
review outcomes remain fixed: three filed findings in two patch groups were fixed
(L5-B1/L5-E1 logout latch, L5-V1 head30 tests); low L5-E2 was rejected because its
rare recoverable cookie-ordering interruption did not justify added guard/serialization
complexity. The isolated leaf is complete; E1 and production activation remain separate.

Each cleanup operation observes its original provider session, private custody
revision and the sole auth owner's persisted SDK pair. These observations only
reject stale work; they never authenticate a user or grant file authority. The
existing SDK's supported fetch/storage adapters refuse stale selection, writes
and removals across awaits. Independent active claims scopes retain separate
snapshots, so a newer call cannot hide an obsolete request. Only explicit nested
SDK scopes hand off their own mutation. Provider-verified original/captured
replacement rotations may advance recovery; independent later sessions cannot.
No private SDK methods, extra auth client/subscription/refresh owner or auth lock
was added. Private Web Locks remain bounded and storage-only.

Account-change notifications clear prior rendered content/actions and invalidate
in-flight results before awaited verification. Failed claims and unreadable custody
leave safe UI and Retry. Recovery does not restore an obsolete replacement over
a later SDK session. Scoped clear 401 recovery checks freshness before and after
owner waits and inside private writes; accepted own revisions hand off correctly.
Direct original cleanup and provider attempts remain independent of private faults
or unrelated held claims. Generic SDK logout always has an original-owner scope,
including an empty-original sentinel that refuses any later selected token.

Final provider/SDK cleanup checks auth freshness; private completion separately
checks custody. SDK-null recovery marks only fresh matching original account/session
custody pending under the existing lock, preserving foreign later custody. Final
logout observes the sole SDK and verifies selected original account/session claims.
Only typed missing-session error with its own guarded SDK removal may complete
naturally through SDK Sign out with no remaining session. Generic provider errors
and expired-session SDK refresh 400 retain their error/Retry contract. No provider completion or
response is fabricated.

Maintained actual-App RED preceded each behavior correction: the three filed
outcomes, SDK-internal delayed logout response, SDK-only supersession during
automatic switching, profile 401/403 SDK removal, and independent original provider
attempts during held claims or SDK observation. Module RED covered stale custody
and clear 401 recovery. All exact commands, named cases, timings, source bindings,
failed attempts and current results are referenced by the evidence manifest.
The additional named adapter cases cover parsed-profile-error removal after fetch
returns and empty-original SDK selection of a later token.

Fixture limits remain explicit. Historical onmessage-only notification wrappers
did not intercept the installed SDK's addEventListener delivery; earlier physical
SDK/custody assertions ran, but withholding was not established. The maintained
helper captures native dispatch, preserves listener/removal semantics and requires
actual held notifications before delivery. Early snapshot/overlap attempts failed
preconditions and are non-proving. Full UI attempt 1 passed 132/138; four reader
failures used a malformed literal token and now keep all original assertions with
the existing valid session fixture. Full UI attempt 3 passed 144/146; its automatic
rotation fixture edited SDK expiry JSON during an awaited request. Coherent browser
clock stimuli now preserve real JWT/session expiry and SDK refresh behavior without
editing SDK storage. Expectations were retained; no product fix dismissed these
fixture failures. All older passing UI/frontend checkpoints remain source-bound.

The first three fresh full native cleanup attempts failed and remain preserved. Attempt 1
failed after 16 umbrella prerequisites (90.268172s), with Sign in/SDK absence but
pending cleanup credentials after first receipted Retry. Attempt 2 passed seven
private browser checkpoints and 16 prerequisites (119.424698s), then final logout
left SDK/custody absent with an ordinary error. Its selected profile 403/
session_not_found and exact absence 200 observations corroborate the guarded removal
correction; uninstrumented attempt 1's exact cause remains an inference. Attempt 3
passed eight browser checkpoints and 16 prerequisites (118.525956s), then never
observed the expected ordinary provider request. Its exact pre-request cause was
not logged and remains an inference; subsequent App RED established the relevant
await/private-supersession failure. Every failed run retained 500 unchanged source
bindings, five PIDs stopped without force and five containers exited 0 without OOM.
None establishes all 21 browser cases and eight owner checks. New selected native
diagnostics contain status/error identifiers and safe state fields only.

Native cleanup attempt 4 passed nine browser checkpoints and 16 prerequisites,
then failed 108.400120s into the first new delayed-original case: Node route.fetch
could not resolve the browser-only fixture hostname. This was no product failure.
The fixture now holds an actual upstream clear 200 response in its existing ingress
gate, then requires the real TLS/browser response to arrive 200 and finish after
release. Exact old absence, later session/custody, no wrong logout and actual Open
assertions remain. All 500 source bindings stayed unchanged during the failed run;
five PIDs stopped unforced and five containers exited 0 without OOM. Its unhandled
Node failure had printed four sensitive request-header lines into private stdout.
That stdout was sanitized without retaining another secret copy; explicit redaction
provenance preserves original/current hashes and original execution/source/shutdown
receipts. It is not byte-exact original output. Future waiter failures use safe
identifiers; fresh full native proof passed in attempt 7 below.

Native cleanup attempt 5 passed 11 browser checkpoints and 16 prerequisites before
failing 205.772298s into the later same-account case's final logout. Both new core
cases passed actual held browser 200 arrival, retained later session/custody, no
wrong logout and authorized Open. Final logout then retained pending credentials
with SDK absent. All 500 source bindings stayed unchanged; five PIDs stopped
unforced and five containers exited 0 without OOM. Its exact cause remains an
inference; selected final-logout diagnostics were added for fresh qualification.

Maintained App RED then failed two cases (3.528598s) after another real App's
profile 403 removed the same original SDK session. Exact final provider-absence
proof, byte-unchanged original private custody and actual held notifications were
established before release, yet credentials remained. The candidate converges only
AFTER completed exact-original absence proof: previously owned pending recovery
for that same account/session must retain its entire original base, without any
replacement. Only revision and verified rotation credentials may differ; fresh
private observation and SDK-null freshness are rechecked inside final writes. A
fresh sole-SDK observation must be null without error and remain current. SDK nil
alone proves no provider absence. Foreign/new custody, replacement recovery,
private faults and expired-session SDK refresh 400 feedback retain their protection.
A paired peer-owned revision RED passed both unchanged-private cases but failed
two peer-retention cases (5.082956s); only the explicitly allowed revision and
verified original revocation token changed. The correction now preserves the
original base while accepting that recovery-only handoff after exact absence.
Pre-review-patch full native/session and coordinator audits passed below under their original bindings; current requalification and independent review acceptance remain pending.

Native cleanup attempt 6 failed 203.374072s after 10 browser checkpoints and 16
prerequisites. The different-account core and its later normal logout completed;
selected provider 204/peer profile 403/session_not_found/exact absence 200 observations
corroborate current original-only nil convergence. The same-account case then timed
out waiting for a popup during later authorized Open, before its core checkpoint.
Safe state had a fresh SDK pair and matching, non-pending custody; document/control/
native response statuses were not yet instrumented. No failed 200 assertion or
product cause is inferred. All 500 bindings stayed unchanged; five PIDs stopped
unforced and five containers exited 0 without OOM. New selected metadata/control/
GET/HEAD/range-status observations and closed document-error booleans retain the
original Open/200/206 assertions and budgets. An observation-only window.open
counter preserves the actual call via Reflect.apply and records no arguments or
URL. Fresh full native proof passed in attempt 7 below.

Native cleanup attempt 7 then passed all 21 browser checks, eight owner
observations and 18 umbrella checks in a fresh genuine-provider/native-database/TLS
fixture using the current immutable images. The existing browser budget completed;
no timing assertion or product timeout changed. Original-only cleanup, private
faults, delayed response/custody races, expiry/recovery, owner permissions and
outage recovery all passed. Selected native provider 204/peer profile 403/exact
absence 200 observations corroborate guarded same-original convergence. This does
not assign a cause to attempt 6's uninstrumented popup timeout. Execution receipts,
proofs, source binding, safe progress and clean-shutdown audit are hashed in the
manifest. The separate fresh session-races fixture also passed below.

Fresh image-session-races attempt 1 passed five genuine native browser proof
rows and 17 umbrella checks in 155.178469s driver. Desktop/mobile real login,
Directory/native PDF/download hash, host-only cookie and local logout/denials passed.
The existing sole UI SDK performed a real refresh preserving account/session;
renewed cookie lifetime stayed bounded by its actual credential and native GET 200,
range 206 and HEAD 200 passed. An actual delayed cookie overwrite was refused for
new/old mismatched contexts, then repaired. With the App closed, genuine 60-second
credential expiry denied fresh viewer GET/HEAD/range without a new refresh owner.
Three owner baseline refresh observations remain synthetic prerequisite support,
separate from the browser renewal proof. All 500 source bindings stayed unchanged;
five PIDs stopped without force and five containers exited 0 without OOM. Final
coordinator artifact/task/matrix audits passed; independent review acceptance remains
pending; no production activation or physical-device qualification is claimed.

Fresh current corpus qualification passed all 16 native checks in 17.432447s,
with all 48 proof source hashes verified current and the native container stopped
exit 0 without OOM or force. Migration failure/rollback/predecessor compatibility,
restricted rights, replay/concurrency/FKs, history/attribution, binding/context and
reclamation proofs passed. The earlier reuse audit was valid when captured; final
artifact audit attempt 1 later found the response-gate fixture had changed (47 exact,
one changed), so that retained snapshot is historical. The failed audit is preserved;
this fresh run replaces the current corpus claim. Retained timed resource run
(21 checks) is reconciled against 486 unchanged
source bindings, 14 explicit deltas, seven exact executed sources and one cleanup-only
conditional budget. The new one-shot clear-response gate is inactive on the
retained resource path; that explicit judgment is recorded with current hashes.
This is no new timed measurement. Exactly 261 artifact files,
77 inputs across four verified owner bundles, five generated outputs and five
immutable image IDs/users were checked before reuse. Fresh full native/browser qualification is recorded separately above. Generic production-CI, hosted/A1/Reference,
physical-device and activation limits remain explicit.

Five impacts: neutral shared HTTP transport/scaffold ownership stays unchanged;
no application-specific auth/custody policy or UI is promoted. The maintained
notification fixture is reused by PtS UI/native tests. Existing agent context
suffices; owner and Leave documentation record exact evidence boundaries. Accepted
ADR history remains unchanged; no new architecture decision is required.


## Private custody failures and provider logout — loopback4, 2026-10-31

Current implementation checks passed within the approved isolated boundary.
This section supersedes earlier “current”
wording only for the loopback4 browser correction; prior receipts retain their
original source/image bindings. Current full native cleanup and session races passed. Coordinator
artifact/task/matrix audit passed; independent review remains open.

Ordinary authorized readers who never prepared native authentication retain the
existing SDK provider-local Sign out when private Web Locks are absent, acquisition
fails or times out, or private storage writes fail. Available shared invalidation
still runs. Known native cleanup instead keeps its original/replacement distinction:
private mutation failure does not prevent an exact original-token provider attempt,
and failed persistence cannot trigger an unsafe SDK session load or refresh. Exact
original provider absence and local file invalidation remain mandatory; incomplete
cleanup is visible and Retry remains available. Unreadable custody is unknown,
never proof that no cleanup exists or that logout completed. An ordinary final
clear refuses native custody another tab prepares during provider logout; it keeps
that cleanup visible and recoverable through Retry. With healthy private storage,
that refusal records pending state under the same lock so its notice survives reload.

Failed writes may retain cleanup-only credentials in the loaded tab, anchored to
its exact shared raw revision and generation. This gives no file authority or
reload-durability promise. Another tab's mutation/clear supersedes that memory.
The latest verified original/replacement rotation wins even behind a held lock.
All actual custody writes retain the bounded shared Web Lock protocol; external
owner/auth waits stay outside it.

A delayed preparation also checks the existing auth owner's configured persisted
account/access-token and optional refresh-token pair synchronously inside its
final storage-only callback. This negative freshness check grants no authority and performs no SDK load, refresh or network
operation. It prevents stale durable and volatile credentials even while another
tab's ordinary logout cannot write private custody and auth notifications are held.
An earlier asynchronous SDK-load candidate failed the genuine 60s provider fixture;
maintained actual-App 60s RED also lacked custody. The installed SDK's 90s load
margin supports the refresh-feedback inference, but the failed native attempt lacks
safe response counts and its exact cause is not independently observed. Its receipt
remains unchanged; the later full cleanup result below supplies current proof.

Current root frontend qualification passed 39 individually named cases with zero
skips, TypeScript 1.971s/build 2.773s and composition 0.065s. Focused concurrent
new-custody/reload App cases passed 2/2 in 3.4s. Current full HTTPS UI passed
120/120 desktop/mobile cases in 69.192s driver, with source/test hashes unchanged.
Full native cleanup and session races passed. Earlier frontend37/UI118
and previous120 results retain their checkpoint bindings.
Focused repository-owned actual module/App RED preceded each correction, including
ordinary faults, exact-original cleanup/replacement, failed-write rotations, queued
mutation/final-write races and short-lived SDK behavior. Exact commands, logs and
source/image hashes are in the [evidence manifest](evidence/e1-pts-adopt-20261031.json). Initial native7
passed at an earlier candidate; later native8 attempt2 failed at custody readiness,
with clean recorded shutdown. Neither is substituted for current full qualification.
The retained timed resource boundary has 489 unchanged source bindings, 11 explicit
frontend/fixture deltas, seven byte-exact executed sources and one inspected
cleanup-only conditional budget (final5 reconciliation, including the latest
fixture retry-helper hash). It retains executed stream proof, not current
browser proof; resource/session stays at 300s while expanded cleanup alone uses
390s. All 261 artifact files, 77 owner bundle inputs, five images/users and five
owner-generated outputs were verified unchanged before reuse.
Fresh native corpus3 passed 16 checks in 18.269s with all 48 source bindings exact
after the fixture gate change; its PostgreSQL stopped0/noOOM. The first
pre-acceptance PostgreSQL startup
failure (exit137/noOOM) retains an unknown cause. Existing hosted, A1/Reference, physical
mobile and generic production-CI limits remain explicit. E1 remains unfinished.

The first full cleanup attempt failed after 111.902s with all 500 source bindings
unchanged and clean recorded five-process/five-container shutdown. Its first seven
new private-fault checkpoints passed; the eighth failed before owner-response
release, and an unhandled pending browser-response promise masked the primary
cause during teardown. The next fixture-only change immediately handles that
promise and records selected safe state while preserving the original error.
No product, timeout or assertion changed to dismiss that unexplained failure.
A subsequent targeted diagnostic failed at the strict other-tab no-custody
precondition: a valid nonpending record already matched the live SDK recovery pair
before the first held response was released. One delayed response could not hold
all valid preparations from the real SDK. Fixture-only sequencing now initializes
the ordinary fault tab first and separately holds every actual owner200 for the
exact verified pair. It uses an actually held bearer privately for cleanup proof;
old single-response modes, SDK behavior, TTL and strict absence remain unchanged.
At that checkpoint, fresh targeted/full native cleanup and session qualification
remained open; the later targeted result is recorded below.

The next targeted attempt passed the strict queued-write, physical SDK clear,
exact original absence, credential absence before notifications, later outage-entry
and actual Open assertions. Its final subsequent ordinary SDK logout then remained
visibly failed with SDK/custody absent; the whole attempt failed (131.600s), with
500 unchanged bindings and clean five-process/five-container shutdown. Its exact
native cause remains unobserved. The fixture now reuses the existing separately
characterized bounded recovery: require fresh actual200/exact-pair/absence and
strict SDK/custody absence before one actual Sign out retry, then require the final
Sign in heading and no alerts. It records whether retry occurred. This preserves
the failed receipt and makes no product, TTL or false-completion change.

Fresh targeted private5 passed all nine browser checkpoints and eight owner
observations (18 umbrella checks, 157.030s), with 500 unchanged bindings and clean
five-process/five-container shutdown. It includes strict queued-final-write and
physical SDK clear before delayed notifications, later outage-entry/Open/logout,
and new native custody during ordinary logout with honest failure/Retry. The
subsequent logout completed normally: retry_observed:false. Selected genuine
refresh400(refresh_token_not_found) accompanied normal completion; this does not
explain the prior failed cause or establish native execution of its conditional
retry branch. The existing controlled actual-App characterization remains separate.
This run explicitly selected private-only coverage. The full cleanup result below
is separate from this targeted selection; current session proof is recorded below.

Five impacts: the existing shared neutral HTTP client/fixtures remain; private
custody and session policy stay PtS/auth-owner local. No new scaffold engine or
app-specific shared UI is promoted. Existing agent instructions suffice; owner and
Leave evidence record exact outcomes, and accepted ADR history is unchanged.

The [approved dispatch spec](../../../../_bmad-output/implementation-artifacts/spec-1-15-e1-pts-account-corpus-files.md)
passed implementation qualification for its historical approved isolated loopback3 leaf:
27 named TAP cases/zero skips, 86 UI cases, type/build/composition, corpus16,
cleanup18/browser10/owner7 and session17/browser5. Coordinator artifact/task/matrix audit passed; subsequent independent review
completed with three medium findings that required loopback4. Earlier results retain their original
source/image bindings; timed resource21 is reused only across explicitly unchanged
boundaries. This does not close E1 or authorize production activation.

The [sanitized evidence manifest](evidence/e1-pts-adopt-20261031.json) retains exact
command receipts, proof/log hashes, all eight matrix rows, source-boundary deltas
and five impact decisions. Private outputs remain under
`platform/deployment/.local/e1-pts-adoption/`; credentials, account/session/container
identifiers, provider locators and synthetic browser inputs stay in private custody.

Current FULL cleanup2 passed all 18 umbrella checks, 19 browser journeys (nine
new private/concurrent plus ten retained) and eight owner observations in
391.091984s, with both targeted selection flags false and scrubbed from the child
environment. All 500 source bindings remained unchanged. Five source processes
were absent without forced termination; five containers stopped with exit 0 and
no OOM. The owner proof includes three exact provider-account/session absences
and seven restricted-role denials; actual pending upload, PUT, finalization and
ready replay preserved all 650 bytes, content identity and one association. Both
private8 and the retained two-tab case completed their subsequent logout normally
with retry_observed:false. This full run does not establish execution of the
conditional native retry branch or explain earlier failed causes.

Fresh image-session-races attempt2 passed 17 umbrella checks and all five genuine
browser journeys in 160.786322s, with all 500 source bindings independently matching
current source and clean five-process/five-container shutdown. Desktop/mobile real
login, native PDF/Download and provider-local logout passed. Genuine existing-owner
refresh preserved the provider pair, renewed a bounded cookie and enabled native
GET 200, range 206 and HEAD 200. A real delayed cookie physically overwrote a newer
cookie; old/new context isolation and authorized repair passed. With the app closed,
the genuine 60s credential expired and new viewer GET/HEAD/range reads were denied
without another refresh owner. Attempt1 was rejected before fixture creation because
the coordinator supplied the unsupported phase session-races: exit 1 in 1.117s,
zero checks, no resources and unchanged source. Its command-error receipt is retained.

The current manifest maps all eight requirement rows to exact completed result
keys. Current frontend39/UI120/corpus16/cleanup19browser/session5browser are qualified
within their recorded boundaries. Coordinator artifact/task/matrix audit passed;
independent BMAD reviews remain open; E1 and production activation remain separate.

## Loopback3 shared-tab custody — 2026-10-31

The next review demonstrated a client defect after another real app tab completed
logout: a delayed preparation could reintroduce old original/replacement recovery
credentials into shared storage and trap a later authorized login behind unavailable
cleanup. Server authority was not recreated. Root's actual-module RED ran seven
named cases: the four existing cases passed and all three new cross-tab cases
failed. The actual-App desktop/mobile RED failed both strict credential-absence
assertions after the other tab completed logout and released the held response.
Both receipts retain exact source/log bindings under `review-loopback-3/`.

The existing PtS custody owner now serializes short storage mutations with one
private Web Lock and a two-second acquisition deadline. Every mutation carries a
shared revision; completed clear writes only a secret-free marker. Legacy valid
version1 original/replacement records remain supported. Owner HTTP/auth waits run
outside the lock; no auth client, subscription, refresh owner or server contract
is added. Marker state means neither pending cleanup nor authority. Private
lock/storage failure refuses native custody without gating ordinary authorized
reading. Existing observation, replacement/recovery and per-request server checks
remain binding.

Root's final frozen frontend verification passed 27 individually named TAP cases
with zero skips: file custody10, auth custody8, session revocation4 and logout5.
TypeScript, production build and composition `--check-only` passed. Full current
HTTPS UI doubles passed 86/86 with all web source/test bindings unchanged. The
suite now includes two actual app tabs sharing browser storage, held preparation
across completed logout, no credential resurrection, later authorized entry during
file-origin outage, and ordinary authorized reads during private lock/storage
failure. These adapter/UI checks remain separate from genuine provider/native
qualification. Exact commands/logs/source bindings are in
`review-loopback-3/final-frontend-attempt3/receipt.json` and
`review-loopback-3/full-UI-final-attempt3/receipt.json`. These refreshed checks
also include the existing password-setup logout fixture's wait for actual token
custody rather than physical key presence; a secret-free marker cannot satisfy
that intent. The earlier frontend attempts retain their original bindings.

Root verified all261captured clean-source files,77exact owner inputs across the
four frozen bundle owners, all five unchanged generated outputs and all five
immutable image IDs/users before reuse. Full current-image cleanup4 passed18fixture checks in356.481seconds with
10actual browser checkpoints and seven restricted owner observations. All500
source bindings matched; five PIDs are absent/unforced and five containers stopped0
without OOM. The real two-App-tab case proved held owner200, exact original absence
before release, strict credential absence, rendered authorized outage entry and
old/new file isolation. Subsequent authorized logout completed without retry
(`retry_observed: false`); native retry was not observed in this passing run.
Controlled actual-App2/2 covers the supported retry exit; native3 exact cause
remains unknown. Actual successor pending PUT/finalization/attachment and ready
replay also passed with identical650bytes/Content identity and one association. Prior loopback2
cleanup18/resource21/session17/corpus16 and packaging results retain their exact
historical bindings; no new resource or production-CI execution is claimed here.
Coordinator task/matrix audit passed; independent review remains open. All five impact
decisions and hosted/human/A1/Reference/production limitations remain unchanged.

The first fresh loopback3 cleanup run failed in92.071seconds with all500source
bindings unchanged; its five PIDs are absent/unforced and five containers stopped0
without OOM. The fixture had replaced its former bounded cleanup-state poll with
an immediate credential-absence assertion after the SDK-driven sign-in heading.
That heading can precede completion of the awaited storage mutation. The fixture
now restores bounded polling with the same strict logical-cleared predicate;
it accepts only no record or exactly the secret-free version/cleared/revision
marker. The new outage-entry boundary also requires actual rendered collection
results and zero alerts. No product correction or successful native result is
inferred from that failed run; the next native result was pending at that checkpoint.

The second fresh cleanup run failed in288.604seconds at the new two-tab gate's
`actual app preparation was not held` guard, after the five preceding browser
checkpoints passed. All500captured source bindings matched; five PIDs are absent
without forced termination and five containers stopped0/noOOM. Its exact-token
arm remained present and no held/release marker was created; the existing logs
cannot distinguish a rotated credential from missing preparation. The fresh
targeted diagnostic therefore keeps that selector unchanged and records only
actual upstream status plus account/session/token match booleans. Its private
native-browser environment flag selects only the extracted cross-tab case;
production CLI, runtime and TLS adapter remain unchanged. This diagnostic is
explicitly filtered evidence and cannot supply full native matrix acceptance.

That focused diagnostic failed its unchanged token-selector guard in78.826seconds
with all500source bindings unchanged and normal independent cleanup. Its safe
observations prove actual App preparation200 with a different current SDK bearer
but the exact expected owner account/session pair; the collection was rendered,
custody valid/nonpending and no known cleanup error present. The fixture now arms
that owner-verified pair, observes tab A's hold before opening tab B, and checks
the real App response's200/pair again after release. Existing exact-original-token
mode remains for its separate old-preparation proof. No production behavior was
changed for this fixture correction. Targeted GREEN and full native results were pending at that checkpoint.

The first targeted pair-selector GREEN attempt remained failed in94.654seconds:
the actual pair-selected response was held/released, tab B completed logout,
original absence was explicit and tab A received200 with the exact pair, but the
fixture then waited for global network idleness while two real SDK tabs could
continue background traffic. All500source bindings matched and all owned
processes/containers stopped normally. The fixture now awaits the specific held
response's completion, a browser processing turn and bounded private-custody lock
quiescence with250ms stable strict secret-free state. Any observed credential
appearance fails immediately; the observer never waits for stale credentials to
be removed again. Observation-only fixture response metadata identifies that
held response; production App code does not read it. This correction changes
fixture synchronization and does not claim the failed run as acceptance.

The next focused real-browser run passed in132.559seconds:18fixture umbrella
checks, the one selected cross-tab browser case and seven owner observations.
All500captured source bindings matched; five PIDs are absent/unforced and five
containers stopped0/noOOM. Root inspected every actual cross-tab proof boolean:
held owner200, exact original provider absence before release, no original or
replacement credentials afterward, rendered authorized collection during the
file-control-origin outage, old file denial and successful new actual Open.
This was explicitly targeted acceptance. A fresh full cleanup run without the
selection flag was still required at that checkpoint; 18 umbrella checks did not
establish full native matrix completion.

The root resource-boundary reconciliation preserves the previous 21-check timed
resource proof:493of its500source bindings remain byte-identical, with seven
explicit frontend/native-fixture deltas and eight unchanged executed server/HTTP/
stream source boundaries. Its old browser observations remain historical and are
replaced by current cleanup/session qualification. It is not relabeled as a
new resource run or a blanket500-current-source proof. At that checkpoint, corpus/session
qualification, coordinator audit and independent review remained pending.

Full cleanup3 failed in304.375seconds after its preceding recovery checkpoints
and all new cross-tab core assertions passed. The new case's final subsequent
authorized-session Sign out showed the existing ordinary SDK logout error;
credentials and SDK storage were absent, but the expected signed-out view had
not completed. All500source bindings matched and the five PIDs/containers stopped
normally. The stopped provider used log driver `none`, so read-only log recovery
could not establish that attempt's exact provider error; it remains unknown and
the failed attempt is not counted as acceptance.

A controlled actual-App characterization then passed2/2desktop/mobile cases on
unchanged product code. With original file/provider cleanup confirmed, an explicit
SDK session-load refresh400 `refresh_token_not_found` remains visibly failed;
actual repeated Sign out completes through the existing auth owner. This proves
an existing bounded retry behavior without claiming it was the unknown native
error. The final native case records safe actual response IDs and tests that
failure exit if it occurs: require fresh200cleanup proof for the exact last
account/session with provider absent, strict no credentials and SDK storage empty,
then one real retry and the normal signed-out view/zero alerts. SDK emptiness or
generic errors never prove revocation. The checkpoint is emitted only after
completion and records `retry_observed` either way. No product flow was changed.

Fresh current corpus qualification passed16checks in18.462seconds on a NEW
database with PostgreSQL stopped0/noOOM; root retains its48source-bound custody.
At that checkpoint, full cleanup and current-image session qualification remained open. Refreshed
frontend checks passed 27 named cases with zero skips; the full UI passed 86/86
in 52.4 seconds (52.816 seconds driver), capturing the added characterization.
Earlier 27-named/84-case receipts retain their original source bindings.

Final full cleanup4 supersedes the earlier pending full-cleanup checkpoints above.
Its driver, actual proof, source/image/gateway/owner/uploader and independent
shutdown receipts are linked under `loopback3.completed.cleanup`/`uploader` in the
manifest. Current-image session-races1 passed17checks/five browser cases in163.476seconds
with all500source bindings unchanged, five PIDs absent/unforced and five containers
stopped0/noOOM. Actual desktop/mobile login/Directory/native PDF/Download/hash/
host-cookie/typed-HEAD checks passed; genuine existing-SDK renewal added31seconds
with exact UI setup/cookie/new-context provenance. A late cookie physically
replaced the current one after logout/new login, yet revoked/crossed requests
denied and current transport repaired. With the App closed, genuine60-second
expiry denied new GET/HEAD/range without viewer refresh. Exact proof/source/image/
gateway/cleanup/audit receipts are under `loopback3.completed.session_races`.
Final coordinator audit passed; independent review remains open. No timed resource rerun, native
retry-branch observation or production-CI completion is claimed.

The current thin requirement-to-proof map is `loopback3.requirement_matrix` in the
manifest. It points to executed current qualifications and the explicitly retained
unchanged resource/release boundaries; it does not duplicate product requirements.

| Frozen row | Current executed or explicitly retained proof |
| --- | --- |
| Entry | Full cleanup/session owner and real-browser account paths; current frontend |
| Authority | Current full owner/capability/revocation/disable/denial checks |
| Corpus | Fresh exact48-source corpus16 and current-image adoption/binding |
| File | Native PDF/Download, owner/association/readiness checks and actual uploader replay |
| Session | Current cleanup10/session5 browser cases, named custody/auth checks and App86; controlled SDK retry2/2 |
| Stream | Retained timed resource21 across493/500 unchanged bindings/seven deltas/eight unchanged executed sources; current native HEAD/range/privacy |
| Import | Fresh restricted native corpus/import/replay/concurrency and actual successor upload/attach |
| Release | Current native adapter/recovery/previous-consumer gates; verified unchanged owner inputs/images/generated outputs and source-bound packaging/gateway proof |

All required isolated implementation qualifications have passed. No qualifier is
running. Coordinator audit passed; independent BMAD review remains required; hosted,
physical-device, A1/Reference, broader production-CI and activation limits remain
explicit and unchanged. No new product behavior was introduced for SDK retry.

## Historical loopback2 native cleanup

Fresh `loopback2-image-cleanup-attempt5` passed 18 checks in 332.900 seconds, with
all 500 source bindings unchanged. Both PtS and Access/Identity ran the verified
immutable images; Content/Directory were source processes behind generated same-site
TLS. All five recorded processes were absent unforced and five containers stopped
0/noOOM. Nine actual browser checkpoints prove file/provider outage recovery,
external revocation, both expiry recoveries, exact original absence, post-reuse-grace
replacement refresh/reload/Open, independent same-account login and delayed old
preparation, same-account outage/reload/Retry, genuine recovery-link return with
password Save and repeated Open, and ordinary no-actor logout. Seven separately
recorded restricted native owner observations also passed.

The actual successor uploader command completed pending PUT/finalize/attach and
ready replay: both return the same ready Content identity/digest and exact 650 bytes
with one persisted association. Uploads were not mocked and legacy adoption does
not supply this proof. Safe observations and exact proof/gateway/image/source/audit
hashes are in `loopback2.completed.cleanup` and `uploader` in the manifest. Current
session-race matrix is recorded below; final coordinator/reviews remain open.

## Historical loopback2 resources

Fresh `loopback2-image-resources-attempt2` passed 21 checks in 479.598 seconds with
all 500 source bindings unchanged. Both PtS and Access used their qualified immutable
images; Content and Directory remained source processes behind generated same-site
APISIX TLS. All four recorded source processes were absent unforced, and all six
containers stopped0/noOOM. The separate session-race matrix is recorded below.

The transfer delivered exactly 134217728 bytes in 128.001 seconds at 1 MiB/s with
matching byte identity. All 495 samples were retained without monitor failure.
Every single-stream RSS growth was below 64 MiB and every all-phase growth below
192 MiB:

| Measured owner | Single-stream RSS growth (bytes) | All-phase growth (bytes) |
| --- | ---: | ---: |
| PtS | 6107136 | 149995520 |
| Content | 8589312 | 166100992 |
| Gateway process tree | 1531904 | 5812224 |
| Storage process tree | 29908992 | 83689472 |

All eight account/global admission and full reacquisition observations passed,
including sixteen held streams and seventeenth denial. Storage interruption left
a partial 7340032-byte response after 30.670 seconds with no error bytes appended;
a fresh authorized same-ETag range recovered. Held/throttled observations had no idle business
transactions; final disconnect reached zero by the measured 2.047-second deadline.
SIGTERM after bytes started drained all 128 MiB in 4.762 seconds, exit0 without
forcing, and a NEW instance served an authorized range for the same context. No
retained process/container was restarted. These isolated observations do not establish
production capacity or hosted/human-device acceptance. The manifest's
`loopback2.completed.resources` binds exact driver/log/proof/samples/source/image/
gateway/shutdown/recovery/cleanup/audit receipts.

## Interrupted loopback2 resource attempt

A host restart interrupted `loopback2-image-resources-attempt1`. The original driver
exit is unknown; its incomplete receipt and partial browser/gateway/uploader/large-
object proofs remain unchanged. There is no completed resource or graceful-shutdown
proof. Independent inspection found all four recorded processes absent and all five
containers stopped 255/noOOM with restart disabled. All 500 source bindings matched.
No retained fixture was restarted or reset. The manifest preserves the separate
`resource-attempt1-host-interruption.json` audit without reclassifying this attempt
as a pass. The fresh resource2 result above supplies resource qualification;
separate session-race closure is recorded below.

## Historical loopback2 sessions and matrix

Fresh `loopback2-image-session-races-attempt1` passed 17 checks in 171.404 seconds,
with all 500 source bindings unchanged. Five recorded source processes were absent
unforced and five containers stopped0/noOOM. PtS and Access used the qualified
immutable images; Content and Directory remained source processes.

Its five browser observations prove desktop/emulated-mobile genuine login, native
Open/Download and current denials; one genuine existing-UI-SDK refresh with unchanged
account/session, a 31-second expiry extension and exact Sources setup/cookie credential
provenance; a real delayed Set-Cookie arriving after local provider logout/new login,
with revoked/crossed contexts denied and current transport repaired; and native
GET/HEAD/range denial after genuine 60-second expiry with the app tab closed. The
native viewer gains no refresh owner. Exact driver/log/browser/source/image/gateway/
cleanup/audit hashes are in `loopback2.completed.session_races` in the manifest.

These eight-row pointers resolve under `loopback2.completed`; final coordinator
matrix/task/diff judgment and independent reviews remain open.

| Requirement | Current qualification pointers |
| --- | --- |
| Entry | `resources`, `session_races`, `pts_regressions` |
| Authority | `resources`, `cleanup`, `pts_regressions` |
| Corpus | `final_corpus` with its explicit title-only reconciliation, `resources` |
| File | `resources`, `session_races`, `uploader` |
| Session | `cleanup`, `session_races`, `final_frontend`, `final_ui` |
| Stream | `resources` |
| Import | `final_corpus`, `uploader` |
| Release | `final_corpus`, `recovered_clean_source`, `resources`, `pts_regressions`; separately bound gateway smoke in `loopback1.completed[2]` |

The actual adapter proof covers the PtS stage and explicitly isolates other-owner
selection and production-host validation. Identity30 remains separately controlled.
All historical failures/interruption/qualification receipts keep their original
source/image bindings. The broader full-CI diagnostic gap, hosted/provider/A1 inputs,
physical-device observations and production activation remain separate.

## Historical loopback1 qualification

Fresh `loopback1-image-cleanup-attempt10` passed exit0 with17fixture checks in
289.27seconds through the current immutable PtS and Access/Identity images.
Its six browser checkpoints prove file-origin/provider outage recovery, external
revocation, genuine original-session expiry/refresh, durable rotated recovery,
second expiry and fresh same-session reload before actual logout204 and exact
provider absence. Replacement contexts remain blocked until cleanup; no-actor/
no-grant ordinary logout also passes. Seven native owner observations include
restricted permissions, distinct attribution and expired/revoked cleanup proof.
All499bound sources stayed unchanged. The coordinator independently confirmed
five source processes absent unforced and five containers stopped0/noOOM.
Content and Directory remain actual source processes. The manifest's
`loopback1.current_qualification.cleanup` retains the exact proof/source/log hashes.

Fresh `loopback1-image-resources-attempt1` passed exit0 with20checks in427.285seconds
using both frozen images. The128MiB transfer took128.000seconds at1MiB/s with exact
byte identity. Both account/global admission and full reacquisition cycles passed;
single-stream/all-phase RSS growth stayed below64/192MiB for each measured owner.
Upstream idle failure ended after30.788seconds with incomplete bytes and no error
bytes appended; authorized same-ETag range recovery passed. Graceful SIGTERM drained
the full transfer in6.806seconds without force and a new instance served the same
context. All499sources stayed unchanged at closure. Four recorded source processes
were absent unforced and six containers stopped0/noOOM. These isolated workload
observations do not establish production capacity.

The original resource-proof/runtime-binding descriptions and health checkpoint
hardcode source Access, although the actual frozen Access binding/check proves the
image used. Original artifacts remain unchanged. Three later generator-only string
edits in `resource_acceptance.py`, `image_acceptance.py` and `integration_fixture.py`
report the actual selected Access mode. The manifest records the exact captured/
current hashes for cleanup/resource reconciliation. No behavior, assertion or
input changed; new session/corpus runs will capture those final descriptions.
Image reuse preserves the original image receipt and adds reuse provenance, so
its inherited boundary text can still describe the earlier source-Access build.
The current gateway and Access image bindings establish each new run's actual
mode; an inherited description alone does not override those bindings.

Fresh `loopback1-image-session-races-attempt1` passed exit0 with16checks in
178.425seconds using both frozen images and all499sources unchanged. Its five
browser observations cover desktop/emulated-mobile genuine login, native Open,
exact Download and current-session denials; two genuine SDK refresh responses
with exact Sources setup/cookie provenance and31seconds later expiry; delayed
cookie arrival after local provider logout/replacement login, crossed-context
denial and repair; and closed-app60second expiry denying new native GET/HEAD/range.
Five source processes were absent unforced and five containers stopped0/noOOM.
The coordinator independently reconstructed all three original description-only
source hashes; that receipt and the session proofs are linked in the manifest.

The restricted owner cleanup proof uses genuine expired/revoked credentials,
provider/owner outages and recovery, seven privilege denials and distinct
executor/initiator attribution. It remains source-process owner evidence; later
frontend changes and the combined image/browser journey need their own proof.
The actual existing gateway smoke passed dedicated file methods/CORS/host denials,
API multi-certificate renewal with the file certificate preserved, chain/idempotence
and failed-candidate recovery. Its eight bound sources stayed unchanged; owned
containers/networks were removed.

Clean-source packaging completed thirteen stages from 260 source-only files and an
empty dependency cache: explicit network preparation, four offline owner packages
and verification, five network-disabled image builds and five nonroot/read-only/
network-none import smokes. These are local executions of the CI stages, not
hosted Actions or production activation. PtS, Access, Content and Directory keep
their explicit packaging prerequisites; Docker/runtime gain no installer.

A fresh native corpus run, `loopback1-corpus-attempt1`, completed twelve checks,
including refusal of inventory drift when replaying the reviewed binding. The
coordinator confirmed PostgreSQL stopped0/noOOM. Its captured sources remain the
authority for that result: later baseline-refresh/fresh-TLS fixture changes affect
`integration_fixture.py` and `native_acceptance.py`. No corpus behavior changed,
and fresh `loopback1-corpus-attempt2` closes current-source qualification:12checks
passed in6.787seconds, all47source bindings match, and its new PostgreSQL container
stopped0/noOOM. Final fixture guards passed16tests in0.40seconds and the shared
native client passed3actual named TAP cases, none skipped. A separate
fresh provider diagnostic tested two expired credentials: both actual user/logout
requests returned403 just after expiry while the exact provider session remained
present. The native refresh leg therefore retains genuine provider denial and
does not inject an initial401/403.

A delayed-response test against the actual `fileTransport.ts` reproduced an old
preparation overwriting newer same-session refresh custody. The correction observes
preparation order before waiting on the owner and invalidates earlier observations
when auth retains verified cleanup rotation. Actual `auth.ts` tests also reproduced
late verified claims overwriting newer rotation or writing after logout/switch.
The caller now rechecks its current identity observation before retaining that
recovery material. At that checkpoint, thirteen focused custody/logout tests and
the PtS TypeScript check passed. HTTP/storage/configuration substitutions make this adapter evidence;
attempt10 supplies the separate provider/browser proof. Receipt references
and their exact hashes are in the manifest's `loopback1` member.

The subsequent actual native failure observed expired-original403, genuine
refresh200 and the injected post-refresh provider503, while the collection effect
erased the switch-recovery message. Focused UI tests reproduced the missing alerts
before correction. Cleanup errors now remain separate from collection errors,
survive reload through pending custody and retain the existing Sign out recovery.
Collection/discovery work stays suspended while recovery is unresolved. That
checkpoint's custody13, TypeScript and all64 desktop/emulated-mobile HTTPS
UI-double tests passed; its browser run completed in58.9seconds. Replacement-session
and provider-state fixtures now match the declared decisions, and request-owned
file evidence handles preflight without reading a navigating page. Original
account-replacement/late-result/error assertions remain intact.
After the missing-clear-proof success fallback was separately observed failing
its acceptance assertion and removed, each custody/logout file ran individually
with explicit TAP. All14 named cases passed (3/3/4/4, none skipped), with exact
commands, logs and current source bindings retained. File-level summaries from
a multi-file runner are not used to infer these individual case counts.

Combined-image cleanup attempt5 then passed the original-expiry refresh, durable
rotation and visible recovery error, but timed out after the second-expiry reload
and Sign out retry. That failed output remains unchanged. A fresh minimal actual
SDK/provider diagnostic showed ordinary sign-out can return success and a null
local session after confirmed provider revocation, even with refresh400/logout403
observed. The proposed unconditional SDK-failure cause was therefore rejected;
no product workaround was added from it. That checkpoint required a fresh native
run to identify the remaining browser recovery failure before claiming acceptance.

Attempt7 then captured expired old-pair equality passing the reload wait before
the SDK's genuine refresh finished. Subsequent SDK rotations diverged from saved
recovery custody and the explicit old refresh failed400. An actual-auth-module
test reproduced this failure before correction. Cleanup now verifies and retains
the current exact-original SDK pair before revocation; foreign/currently superseded
pairs cannot replace it. An epoch from the existing App subscription guards that
observation, with no extra SDK subscriber. The fixture now requires an observed
successful fresh same-session refresh response and matching future-expiry SDK/
custody credentials before asserting reload recovery. Seventeen named focused
cases pass individually with TAP; attempt10 subsequently supplies native closure.

Current verification limits remain explicit. A full UI run after the auth epoch
change reported63passes/1mobile Sources recovery callback failure; the unchanged
isolated case then passed1/1 in2.0seconds. A fresh final full run passed64/64 in
49.4seconds (49.796seconds driver), with all24web source/test bindings unchanged.
The manifest retains its exact receipt/log hashes alongside the earlier failure;
no cause is inferred for that earlier result. Full production
unittest discovery was interrupted and stopped143, with seven recorded processes
absent. An isolated generic CLI resource-supervisor test failed its expected
backend departure observation. Ten direct/transitive sources match their captured
pre-PtS bytes, which establishes source custody rather than a passing pre-task
execution. No unrelated CLI repair or full production-workflow pass is claimed.
The manifest links the exact gap receipt and commands.

The historical loopback1 eight-row matrix points to the manifest's
`loopback1.current_qualification` members. Earlier matrix receipts below retain
their historical bindings; the final coordinator audit reconciles task closure.

| Requirement | Loopback1 qualification pointers |
| --- | --- |
| Entry | `resources`, `session_races` |
| Authority | `resources`, `cleanup` |
| Corpus | `corpus`, `resources` |
| File | `resources`, `session_races` |
| Session | `cleanup`, `session_races` |
| Stream | `resources` |
| Import | `corpus` |
| Release | `corpus`, `resources`, `final_guards`; separate clean-source/gateway receipts above |

## Historical native qualifications before loopback1

| Fresh output | Actual completed boundary |
| --- | --- |
| `image-resource-acceptance-attempt3` | 19 named checks: genuine provider/Identity29, restricted owners, zero-membership account grants, Content/Storage adoption, corpus binding, real reader/export/source/citation/document paths, owner denials, Directory, generated same-site TLS, native browser and full resource matrix |
| `image-session-acceptance-attempt3` | 15 named checks, including desktop/mobile native Open/Download, actual existing-owner provider refresh, delayed Set-Cookie/logout/switch/crossed contexts, repair and closed-app credential expiry |
| `corpus-attempt-2` | 11 native PostgreSQL checks: failed-upgrade rollback/retry, upgrade/repeat, exact corpus/history/association/attribution preservation, singleton binding/isolation, predecessor compatibility, import replay/conflict/concurrency, context invalidation, alternate-write FKs, catalogue/attachment protection and consistent snapshots |
| `migration-artifact-attempt2` | Actual offline migration-image build and UID10001/read-only/network-none toolchain/entry-point/helper/Alembic-graph import smoke; no database configured and no migration command executed |

Those historical resource and session runs used the same verified immutable PtS
image and bundle. Every reuse verifies current owner source, complete bundle inventory and
provenance before creating a **new** container. The runtime runs as UID65532 with
a read-only filesystem; Access/Identity, Content and Directory remain actual source
processes. The migration artifact has its own image and narrower smoke boundary.
Host-native restricted database migration/recovery is a separate proof.

Root matched all 476 source bindings at each historical image-run closure.
Those bindings predate the loopback changes. Root independently confirmed all six
session-run source PIDs absent and all four containers stopped 0 without OOM; the
resource run's five source PIDs were absent and all five containers stopped 0/noOOM.
The corpus PostgreSQL container also stopped 0/noOOM. No retained fixture restarted.

The pre-loopback source differences are explicit in
`checks/final-native-source-reconciliation-20261031.json`: the resource receipt now
had two differences (migration-image COPY ownership and session-only browser test
coverage), the migration artifact has the browser-helper difference, and corpus
has one custody/CLI-phase-guard difference. Runtime/bundle/corpus behavior is
unchanged by those differences; the historical session and migration artifact
qualified their respective paths at that checkpoint. Receipts remain unchanged.

## Historical pre-loopback acceptance matrix

| Row | Passing coverage |
| --- | --- |
| Entry | Real zero-membership collection/filter/poem/source/citation/export paths and current Directory listing; typed denial/outage |
| Authority | Separate read/export/documents grants, exact revocation/global disable and never-granted accounts; no organization fallback |
| Corpus | Reviewed server singleton binding, overlapping partition/GUC isolation, obsolete selectors, exact payload/order/history/FKs and unavailable missing binding |
| File | Actual native PDF Open and hash-matching browser Download through owned streams; explicit external links; wrong service/application, unrelated finalized object and associated pending object denied |
| Session | Genuine existing-UI provider refresh, exact renewed setup credential/cookie/context, logout/switch/delayed response, crossed account/session contexts and closed-app expiry |
| Stream | HEAD, bounded/open/suffix ranges, If-Range, 416/multirange/privacy, 128 MiB throttle, memory/occupancy, admission, cancel, bounded failure and graceful new-instance recovery |
| Import | Restricted successor/predecessor compatibility, replay/conflict/concurrency, alternate writes and catalogue/attachment replacement protection |
| Release | Missing input/unverified corpus/migration failure block activation; native rollback/retry and strict published identity checks; no destructive downgrade |

The manifest maps each row to the actual named checks and retained receipts. Final
coordinator matrix judgment and independent reviews remain open.

## Historical pre-loopback resource observations

The frozen-image run streamed **134217728 bytes in 128.001 seconds at 1 MiB/s**
with the exact digest. Its 463 retained samples had no monitor failure. Both
account/global admission cycles passed all eight observations, including the
seventeenth denial and full capacity reacquisition.

| Measured owner | Single-stream RSS growth (bytes) | All-phase growth (bytes) |
| --- | ---: | ---: |
| PtS | 4280320 | 148668416 |
| Content | 8720384 | 160571392 |
| Gateway process tree | 86016 | 86016 |
| Storage process tree | 37580800 | 80814080 |

Each single-stream growth stayed below 64 MiB and each all-phase growth below
192 MiB. These are isolated workload observations, not production capacity promises.
The earlier completed source resource run retained 429 samples and TCP peaks of
PtS18/Content16/gateway17; its 128 MiB transfer also completed in 128.001 seconds.

Pausing only fresh Storage produced a detectable incomplete 6291456-byte response
in 30.7 seconds, without appended error bytes. A new authorized same-ETag range
recovered after Storage resumed. Held/throttled observations had no idle business
transactions. Final disconnect reached zero within the measured 2.043-second
cleanup interval, preserving the observed short owned audit lifecycle.

SIGTERM after bytes started drained all 134217728 digest-verified bytes, then the
packaged instance exited 0 in 9.549 seconds without forcing. A new read-only instance
served the exact prefix and authorized same-representation range using its persisted
context. The earlier source instance's accepted -15 follows Uvicorn0.54.0 re-raising
captured TERM after verified graceful drain; forced KILL/other exits remain failures.

## Historical pre-loopback browser and session observations

Actual headed Chromium on desktop and emulated mobile used the production UI build
through generated APISIX same-site TLS. Coordinator and implementer viewed native
PDF screenshots showing the legible synthetic page, thumbnail and page1/1 under the
unchanged restrictive CSP. Browser Download matched the exact finalized bytes.
Cookie attributes were host-only Secure/HttpOnly/SameSite=Lax. A frontend-origin
fetch read typed `X-PtS-Error-Code` after logout through the existing exact CORS policy.
A genuine-provider pause also returned typed native HEAD503 within the current-session
deadline and recovered after resume; credentials/metadata never became a fallback.

The final renewal assertion observed the **existing UI Supabase client's genuine
provider refresh**, unchanged account/session, a changed credential and 31-second
expiry extension. Real Sources Open established the exact credential seen in its
actual bearer-authenticated setup request; that credential also had to come from
an observed successful provider refresh. The cookie expired about 0.880484 seconds
before that credential. Native GET200, range GET206 and HEAD200 passed against the
new bounded context. No extra auth client, injected production hook or refresh owner
was introduced.

The same renewed identity then drove the real delayed-response gate. After confirmed
provider-local logout and a second account login, the old Set-Cookie physically
arrived and overwrote the cookie. Current-session checks rejected it; crossed
cookie/context combinations and revoked-token setup also failed. Reopening repaired
the current account transport. With the app tab closed, genuine 60-second credential
expiry denied new native GET/HEAD/range rather than returning login HTML as PDF.

## Historical pre-loopback regressions and command custody

| Verification | Actual result |
| --- | --- |
| PtS Python suite at that checkpoint | 69 passed in 2.26s; one existing Starlette/httpx deprecation |
| Affected deployment suite | 98 passed and 106 subtests in 5.34s |
| DTO owning generator `--check` | Exit0, no generated changes |
| Node deployment checks | 14 passed |
| Promoted native client | 3 behavioral tests passed |
| Shared/PtS TypeScript and production build | Passed |
| HTTPS UI doubles, desktop/emulated mobile | Prior 12 failures passed focused in 6.3s; then all 60 passed in 48.2s |
| Staging/production-record/Docker/release checks | 32 passed and 49 subtests in 3.82s |
| `python3 tools/py/run_compose_supabase.py --check-only` | Exit0, dry run, no migration writes |

Exact checkpoint commands/log hashes are in private checks receipts and the
sanitized manifest. The earlier Python/deployment/DTO arguments were recovered from actual
coordinator tool invocations into
`checks/recovered-exact-regression-commands-20261031.json`; this is not a rerun,
and inherited environment values were not captured.

The ordinary UI suite uses doubles over disposable loopback HTTPS. Playwright ignores
certificate errors within that isolated context; it does not pin the certificate or
prove current provider sessions/native TLS. The separate native fixture binds its
own generated certificate/SNI and browser SPKI trust.

## Failed attempts and repairs

All earlier failed/interrupted attempts remain retained as failures. The spec and
private receipts keep their detailed chronology. Significant final repairs were:

- The omitted acquisition catalogue first raised FileNotFoundError in the old bundle.
  The owning frozen input list includes it; fresh packaging and image runs use all
  13 recorded acquisition leads.
- HTTP UI doubles produced 48 passes/12 failures after shared transport promotion.
  Disposable loopback HTTPS/matching origins repaired the fixture without weakening
  the selected production transport checks.
- Actual builder-shaped staging identity failed because the verifier omitted the
  public fingerprint. It now uses the existing shared Node algorithm and retains
  exact full identity equality, with wrong/missing origin/fingerprint denials.
- Migration artifact1 built but its nonroot interpreter failed with permission denied,
  exit126. COPY now assigns frozen Python/site-packages to the existing UID10001,
  preserving private modes; artifact2 passed.
- Renewal attempt2 assumed the first observed refresh remained current. Safe diagnosis
  showed a later credential issued/expires one second later with the same account/session.
  The current assertion requires both exact UI setup/cookie equality and observed
  genuine refresh provenance; final session3 passed.

The failed token-valued Node assertion emitted two synthetic access credentials into
private diagnostic stdout. Originals remain in restricted credential custody; the
retained diagnostic is redacted, and
`image-session-acceptance-attempt2/diagnostic-redaction-intervention-20261031.json`
records original/new hashes and failure status. No failed attempt was rewritten as
passing. Current assertions use boolean checks/safe labels that do not dump credentials.

## Five delivery impacts and remaining limits

Scaffold: proven neutral owner/deployment/transport contracts are documented; current
generator profiles do not claim to emit private-file APIs/session tables, corpus policy
or provider qualification engines. PtS's corpus fixtures remain application-owned.
Shared UI: `createNativeFileClient` and its three behavioral tests are promoted to
`platform/ui-business`, consumed by the final qualified PtS UI; native viewer/download
and the existing auth owner retain their responsibilities. Agent context: current
account/owner/release/logging/migration rules suffice; no AGENTS.md change is required.
Documentation: owner/deployment/scaffold/shared notes and this evidence are reconciled.
ADR: accepted decisions are implemented without changing their history.

Physical mobile/human review, production capacity and actual hosted DNS/certificates/
provider policy/callbacks remain separate observations. Production activation must
recheck the historical inventory and bind authorized target/recovery inputs. A1's
real Entra/two-tenant and hosted Reference inputs remain missing; all E1 is unfinished.
No staging/commit/push/live operation or retained fixture restart occurred.

## Historical loopback2 implementation evidence — 2026-10-31

The chronology below preserves intermediate results and pending states at each
checkpoint. The current completed summary above and manifest `loopback2.completed`
identify the latest qualified boundaries.

The reviewed checkpoint was reused only after every owned current preimage and
checkpoint hash matched.111code paths were restored; documentation/inherited work
and five generated outputs were excluded. The owning exporters and pinned client
generator regenerated those outputs, including a successful generator check. The
private restoration receipt is `review-loopback-2/guarded-code-reuse.json` beneath
`platform/deployment/.local/e1-pts-adoption/`.

Root observed actual native exclusive-binding-lock RED, actual adapter-gate bypass
RED and expired departed-session reclamation RED before corrections. The fresh
native corpus GREEN then passed15checks on a NEW PostgreSQL database, including
0002live-context predecessor compatibility/0003upgrade/repeat; real existing query
timeout/pool release; actual adapter PtS-stage missing-binding failure and reviewed
binding evidence;260expired foreign/departed rows drained in fixed128batches while
preserving live foreign rows; and the earlier preservation/import/isolation cases.
Its container independently stopped0/noOOM. The final fresh corpus run passed 16 checks
in 19.001 seconds, including actual 42501 predecessor/importer routine EXECUTE denials
and the 100 ms exclusive-table-lock deadline, pool release and retry. All six
driver-captured sources stayed unchanged; the fresh PostgreSQL container independently
stopped0/noOOM. Source-bound RED/GREEN driver receipts are in `review-loopback-2/`;
the earlier15check result retains its original binding. The final native proof has
48 captured source bindings. A later synthetic-uploader title correction changes
only `native_acceptance.py`; all 47 other bindings still match. Reconstructing that
one title expression exactly recovers its captured hash. The corpus qualifier
records this fixture via its tests glob but does not import or execute it. The
manifest links this custody reconciliation without relabeling the original proof
as a new current-source run.

Root also observed actual-module session-comparison/replacement-custody RED and
actual App replacement-rotation RED before frontend corrections. Named actual
custody/auth/logout/session tests passed19/19 with zero skips, and PtS TypeScript
passed at the implementation checkpoint; refreshed root results are recorded below.
The first focused desktop/mobile cleanup UI run passed6and failed2existing
switching-error assertions; its actual DOM showed signing-out text replacing the
switching failure. The correction retains existing nonempty cleanup errors. Original
assertions and failed receipts remain preserved. Fresh focused cleanup GREEN2
passed 10/10 in 5.9 seconds (6.603 seconds driver), with all web source/test hashes
unchanged. GREEN1 has an empty log, no receipt and unknown exit after interruption;
it remains unqualified. The full suite then reported 68 passes/2 failures in 33.1 seconds:
the same-user refresh case supplied an opaque `refreshed-token`, which could not
produce the verified session-ID evidence now required by the existing auth owner.
Only that test fixture was corrected to use initial/refreshed JWT-shaped doubles
with the same explicit account/session, distinct credentials and the existing
auth-owner verification route. Original poem/bearer/deep-link/filter assertions
remain unchanged. The sandbox focused attempt could not bind its HTTPS listener
(EPERM), so it executed no cases. The fresh root focused rerun passed 2/2 in 2.4 seconds
(2.982 seconds driver), with web source unchanged. That checkpoint's full rerun passed 76/76 in 48.0 seconds (48.403 seconds driver),
with all web source/test bindings unchanged. It predates the later correction and
final 78/78 result above; UI doubles do not supply provider proof.

The actual successor upload/attach command now has a native pending PUT/finalize and
ready-replay path asserting exact Content bytes/identity and a single stored PtS
association. Root's guarded wrong-finalization-identity mutation failed at that real
command and restored the source byte-exact; the failed fixture's source processes
were absent/unforced and both containers independently stopped0/noOOM. Positive
current-image uploader/browser/resource runs were pending at that checkpoint;
cleanup5, resources2 and session-races1 subsequently passed as recorded above.

The clean-source driver retained twelve successful stages and five immutable images
before interruption; its original `clean-source-proof.json` still says running and
is unchanged. The separate `coordinator-build-completion.json` verifies every prior
stage log hash, 261 source files, all four current owner bundle-input inventories and
five image identities, then records a NEW thirteenth migration-image import smoke:
exit 0 in 1.987 seconds, UID 10001/read-only/network-none, with matching actual 0003 bytes.
No database was configured or migrated in that smoke. These two receipts together
establish completed local CI-stage packaging, rather than a completed original
driver or hosted CI run. The canonical PtS runtime image is
`sha256:bb3ae87d37fe47d03ee186c2d493f6c7fe0cb47096d318372d076b4bc6192ddb`;
Access/Identity is
`sha256:c44cde1d6eecbd2253404fb33858dd4745cd4658e33dd07aae20b62bee981e1a`.
The new native runs read those bindings and create fresh containers.

The first current-image cleanup attempt failed after 224.008 seconds with 16
prerequisite checks. Its second-expiry Retry case waited for the already-visible
Sources navigation button, then asserted original refresh before asynchronous
cleanup finished. Five source processes were absent without forcing and five
containers stopped 0/noOOM. Its sole captured delta was the authorized reader
UI-double fixture correction, which this native qualifier does not execute. The
next fixture waits for nonpending replacement custody matching the SDK pair and
no cleanup error, retaining original refresh/absence assertions. It additionally
observes genuine automatic replacement refresh beyond the provider reuse window,
reload and Open. The safer no-custody assertion compares a boolean, preventing
credentials in assertion diagnostics. A fresh native result was required at that
checkpoint; cleanup5 subsequently passed as recorded above.

The second current-image cleanup attempt then supplied actual product RED: after
two implicit replacement rotations, original refresh/revocation and exact absence,
replacement renewal beyond the reuse window returned 400 `refresh_token_already_used`.
The run failed after 280.336 seconds with all 500 source bindings unchanged; five
processes were absent unforced and five containers stopped 0/noOOM. Fresh actual-App
regressions then reproduced stale restoration in all four same/different-account
desktop/mobile cases. An earlier four-case run failed its fixture rotation-count
precondition and remains separate. A named actual-auth test also observed swallowed
durable-observation failure before correction. The existing single auth callback
now awaits owner-verified exact-replacement rotation custody while cleanup holds UI
transitions; original-session notifications cannot supersede that pair. The narrow
cleanup-only verification error propagates instead of restoring stale custody.
Local actual-auth 8-case and TypeScript checks passed at that checkpoint;
subsequent focused/full results below preserve their later source bindings. No backend, migration or frozen bundle input changed.

The first corrected callback passed all four actual-App replacement-rotation cases
(3.7 seconds; 4.186 seconds driver). A separate partial-order test then exposed
a further propagation gap: confirmed original absence let `completeFileLogout`
discard a failed durable-replacement observation and restore stale custody. The
first test checked an already-visible alert too early and its two passes remain
non-proving. After waiting for actual verification 503 plus settled network work,
both desktop/mobile cases failed the missing retry alert (7.757 seconds driver).
Only the stable cleanup-specific observation error now propagates after both owner
attempts and final exact absence check; ordinary failed revocation with explicit
absence remains compatible. Local named logout 5-case and TypeScript checks passed.
Fresh root focused closure passed all six replacement-rotation/failure cases in
3.6 seconds (4.033 seconds driver), with source unchanged. Native closure was
still required then; cleanup5 subsequently passed as recorded above.

The third native cleanup run failed after 250.342 seconds with unchanged source;
all five processes were absent unforced and all five containers stopped 0/noOOM.
Its actual replacement refresh after reuse grace returned 200 and durable-pair
reload passed, but native Open failed. A popup-wait rejection during teardown
masked its primary error, so this run does not prove a specific readiness cause.
Later fixture corrections added an attachment wait for the exact hidden document
region before details expansion and consumed action, popup and response promises
together to retain primary errors. Original Open/status assertions remain. This
failed run retains its failed status; cleanup5 supplies later native closure.

A separate actual-App automatic-switch case then reproduced another loss of the
only newer SDK pair: after successful initial replacement verification, rotation
and verification 503, settled recovery retained its error but catch restored older
credentials. Both viewport cases failed the boolean latest-pair assertion in
3.331 seconds. Only this stable observation-error branch now preserves existing
SDK storage for owner verification on reload/retry; other partial-order restoration
remains. Pending state grants no replacement file authority. Earlier UI76 and
frontend21 checkpoint receipts predate this narrow correction; the refreshed
frontend21/UI78 and cleanup5/resources2/session-races1 results above supply later
qualification within their recorded boundaries.

The fourth native cleanup run failed after 251.049 seconds with unchanged source,
five processes absent unforced and five containers stopped 0/noOOM. Its strict
Open target now exposed two document regions with the same title: original
DOC-VELTEN and the actual successor uploader fixture copied its title/source. Only
the synthetic successor now has a unique explicit title; original metadata and
source relationship remain. A cheap AST-evaluated construction check tied to the
actual failed source hash proves the exact original-title render target changes
from two to one under SourcesView association rules. Both belong to VELTEN-1907;
an initial probe incorrectly assumed background scope and failed before recording
a receipt. The corrected cheap check does not establish UI or native closure.

After the automatic-catch correction, all eight focused replacement cases passed
in 4.7 seconds (5.035 seconds driver), with source unchanged. The refreshed second
final frontend run also passed all seven checks, including 21 individually named
TAP cases without skips, TypeScript/build and composition. The refreshed final
full UI passed 78/78 in 49.6 seconds (50.017 seconds driver), with all web source/test
bindings unchanged. Current native cleanup5/resources2/session-races1 also passed
as recorded above; coordinator audit and independent reviews remain pending.

The earlier frontend checkpoint passed seven checks with source unchanged: four
individual actual-module TAP invocations passed 21 named cases with zero skips
(file custody 4, auth custody 8, session revocation 4, logout 5); PtS TypeScript and
production build passed; composition `--check-only` passed without migration writes.
Its HTTPS UI-double suite passed 76/76 in 48.0 seconds (48.403 seconds driver), with
all source/test bindings unchanged. These checkpoint results retain their original
bindings; the final frontend21/UI78 results above supersede them for current source.
Exact arguments, named-case lists and log hashes remain in the manifest. Adapter/UI
checks retain their separate genuine-provider/native-image qualification boundary.

Current selected PtS regressions passed 84 tests in 2.61 seconds (3.174 seconds driver),
with one existing Starlette/httpx deprecation. The owning DTO generator `--check`
exited 0 in 0.668 seconds with no generated changes. Exact selected arguments/log hashes
are in `review-loopback-2/coordinator-regressions-current/receipt.json`; these
adapter tests do not replace native/provider/image qualification.

All five impact decisions remain in the PtS owner runbook: the proven shared HTTP
transport stays neutral and unchanged; session/corpus/expiry policy stays with the
owning app/services, no new scaffold engine or shared app-specific UI is introduced,
existing agent context suffices, owner/Leave docs retain exact evidence and limits,
and accepted ADR history remains unchanged. No hosted activation, human-device or
whole-E1 completion is implied. Historical successes/failures retain their own
source/image bindings; no retained fixture restart/reset or index/live change occurred.
