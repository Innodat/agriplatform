# E1-REF evidence — 2026-10-29

E1-REF is complete: the maintained generated Reference app and fresh public-generated
output pass ordinary synthetic provider sign-in, current organization selection,
explicit exact-input create, authorized read and safe operation recovery. Three
independent reviews closed; all seven root causes repaired, none deferred. E1 remains
in progress. [Spec](../../../../_bmad-output/implementation-artifacts/spec-1-13-e1-ref-authenticated-reference.md),
[readiness](../../../../_bmad-output/implementation-artifacts/e1-ref-readiness.md),
[review record](../../../../_bmad-output/implementation-artifacts/e1-ref-review-round-1.md)
and [machine summary](evidence/e1-ref-20261029.json) retain scope and decisions.

## Current executed checks

All paths below are beneath `platform/deployment/.local/` unless stated otherwise.
The full proof stores exact command arguments, selected tool hashes, owner locks,
outputs and source custody. Coordinator `e1-ref-coordinator/root-final-commands.json`
records the outer invocation and nonsecret tool/cache selections.

| Verification | Actual result | Retained evidence |
| --- | --- | --- |
| Normal public check/generate/regenerate, two independent installs and real native journey |28commands passed; maintained and fresh output |`e1-ref/proof-pgayVe/proof.json`|
| API tests, each target |164passed plus50subtests; includes25entry checks |`maintained-api-tests.log`, `fresh-api-tests.log` within that proof |
| Neutral Auth tests, each target |118passed, none skipped/cancelled |`*-test-auth-lifecycle.mjs.log`|
| Reference client/controller tests, each target |14passed, none skipped/cancelled |`*-test-reference.mjs.log`|
| OpenAPI/client export and drift, frontend types/builds |Both targets passed |Per-command logs in full proof |
| Actual native Auth/API/Access/restricted PostgreSQL |21named checks passed |`reference-native-proof.json`|
| Actual generated browser runner |23checks per target at1280/390/320widths and200percent zoom |`browser-{0,1}.json`|
| Composed frontend presentation/error fixtures |18passed; explicitly mocked Auth/entry |`e1-ref-ui/proof-mYjPuF/result.json`|
| Current production API package and hardened images |13checks passed; stopped/exit0/noOOM/unforced |`e1-ref-packaging/proof-20261029-4/result.json`|
| Directory publication |68tests passed;4Reference subset; image8checks |`e1-ref-coordinator/directory-evidence.json`, `e1-launcher-image/proof-f8xl3ad6/result.json`|
| Shutdown failure/positive outcome gates |8native checks and1browser publication test passed |Coordinator `review-final-{native-shutdown,browser-outcome}.log`|
| Optional Reference compositions and browser expectation |3generation tests passed after observed RED |Coordinator `review-round2-6w8cvo26/{red,green}.json`|

Native DB is `ref_88a737ddad7b_6d578217`. Controlled migrations complete before API
startup; both consumers repeat compatible migration history. Real browser password
sign-in uses the local Auth provider, owner API, private Access HTTP and restricted
storage. No successful SDK session, Access decision or business response is injected.
The fault proxy drops a committed201response; recovery preserves its operation/input
and fresh restricted-role queries prove exactly one record/outcome. Browser business
traffic stays on the owner API; Supabase browser traffic is Auth only.

The generated declared `test:browser` now runs this actual Reference journey using an
explicit private fixture, rather than obsolete health-page assertions. Its launcher
expectation comes from the approved eight/nine-pattern composition. The focused test
executes both branches, requires current visibility/href/Escape/focus when composed,
and rejects a wrong destination. Normal public regeneration preserves75owned paths,
owner seeds and custom extensions; modified managed files are refused.

## Requirement traceability and source binding

Coordinator `matrix-audit-final.json` maps all nine frozen rows to named executed
checks: allowed/paged/empty entry; exact create/read/attribution; invalid/spoofed input;
lost-response original-operation recovery; changed-payload409; independent read/create,
revoke/disable; foreign organization/record/account; session/token/org/late-response
protection; and safe expiry/denial/outage/Retry. Current read-only and create-only grants,
actual Access outage and wrong service-key failures are separate native checks. One
organization is explicitly for-profit; no employment or fabricated membership is needed.

All193native,212wrapper,49production-package,15Directory-image and30frontend-fixture
source bindings match current files. Selected native tools also match. Exact results
and final122path implementation diff are retained in coordinator
`source-reconciliation-final.json`; its final diff has9338lines and SHA256
`479ef0dd10830b05360e2ae337291f65ca7c413f75edfcba1f2f8ee974bb9811`.
The frontend fixture binds the actual qualified Vite and shared sources it consumed;
its mocks establish presentation, never native authority.

Ten Python processes exited on SIGTERM without forced termination. Both browser pairs
confirm browser exit0, Vite143, closed proxy and no forced/unconfirmed shutdown.
Success is published only after cleanup. Failure-path tests reject forced, missing or
unexpected outcomes while allowing legitimate0/-15/143termination.

## Review repairs and acceptance failures

All three context-free review layers launched together. Eight findings received
individual verdicts before grouping the duplicate browser-command defect into one
root cause. Repairs preserve credential-failure feedback through checking/remount,
catch blocked browser storage during initialization, verify both request/body API
deadlines and Access's total streamed-response deadline, replace obsolete browser
verification, gate success on cleanup and correct Reference launcher guidance. No
agent-context file changed during the repair round. The final optional-launcher
correction is an integration follow-up to the same browser-command finding.

Incorrect-password and blocked-storage fixtures first failed in `proof-LSrGXP` and
`proof-XZHMSz`; focused GREENs and final18-case run are retained. Isolated removal of
the API timer now fails both deadline assertions (12other tests pass); removing Access's
total timeout makes the streamed entry return200instead of the required safe503. These
intentional mutants are retained under coordinator `review-round1-focused-b8ida6ar/`.
No expectation was weakened to dismiss a failure.

Initial composition acceptance failed before implementation. Directory publication
observed2failed/2passed before its change, then4focused and68total passed. Earlier
failed attempts remain: offline cache misses, generated type error, CORS/URL fixture
mismatch, filesystem interruption, helper probe mismatch and a correct source-drift
refusal during shutdown work. Later public qualification, adoption and corrected proofs
are separate immutable records; old hashes were never relabeled current. Earlier
combined generator failure is retained; final named generation/schema/type suites ran
individually. No broad repository/builder pass is claimed.

## Custody and impact decisions

Spec baseline is `5f995f437dc4bcc3d5de66dc5bd0db8a9479ed02`; concurrent owner commits
and dirty files were preserved. Coordinator retains533preimplementation byte preimages
and three qualified predecessor addenda for a REF-only diff. The approved local run is
`88a737dd-ad7b-429a-a83c-5d103716d659`, target `leave-local`, Auth55581/DB55582.
The native guard runs before cloning the positive People fixture into a new disposable
database. Source/WRITE/LAUNCHER databases and networks remain intact. Fixed Reference
role/fingerprint custody is retained; no source fixture is reset. The prohibited KDG
schema fixture was not read/run/copied/hashed.

Scaffold: exact bounded Reference composition, proven managed behavior and ignore seed.
Shared UI: reuse neutral Auth/launcher; Reference form/picker remain owner-local. Agent
context: generated owner guidance, no root policy change. Documentation: setup, commands,
release/evidence/handoff/tracker together. ADR: existing accepted decisions suffice;
none amended. Saving is explicit initial creation, without draft/autosave/Submit.

No root dev/build or repository-wide verification is claimed. The fresh generated
acceptance artifact ran on the approved local topology; no external CI, actual Leave
Entra/device or hosted activation is claimed. Those gates remain A1/VERIFY work. No
commit, live grant/provider/DNS/deployment operation or retained reset was performed.

Implementation/investigation used gpt-6.1-sol/high; reviewers inherited coordinator
capability. Actual model usage/model-only elapsed time is unavailable. Measured test,
build and provider waits remain in their command records; failed attempts are retained.
