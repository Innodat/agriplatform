---
title: 'E1-D1: Create or resume my one application draft'
type: feature
created: '2026-11-08'
status: done
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
route: dispatch
review_loop_iteration: 0
story_key: 1-19-e1-d1-create-or-resume-my-application-draft
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/platform/docs/architecture/contracts/identity-access-employment-e1.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-work-timezone-configuration.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
---

<frozen-after-approval reason="accepted contracts; user-authorized automatic local continuation">

## Intent

Make Apply for leave create or reopen the employee's one organization-scoped draft,
preserving existing saved input. Deliver atomic start/resume, current reads and compact
operation recovery with minimal My Leave/opened-draft navigation. D2 supplies editing.

## Boundaries & Constraints

Preserve the dirty checkout, reviewed predecessors and fixtures. No commit/push,
production/provider/grant effects or old qualification replay. Use current Access/People
HTTP authority/ownership, Leave-owned persistence and controlled migrations. No save,
discard or submission endpoint, reservations, duplicate create/read audit or Drafts area.
Hosted/device/VERIFY/full-E1 gates remain separate. Existing closed-history fixtures prove
retry guards without a discard UI.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Eligible own-read/manage, current/future employment; explicit Apply | One empty active draft, revision1, atomic attribution/outcome; no request/reservation. Missing timezone alone does not block. |
| Existing draft; Apply or authorized read | Resume same saved input/revision unchanged; small unfinished note, no badge. Open read-only until D2. |
| Concurrent first starts, same scope | Same active identity; database uniqueness and first-scope coordination; no overwritten input. |
| Lost response, matching replay, changed payload or unseen old generation | Original operation resolves once, never attaches to replacement; mismatch/outdated safely rejected; unresolved never means failed. |
| Read-only/setup, revoked access, missing mapping or dependency outage | Distinct safe states; retain stored draft; no unauthorized identity/content disclosure or automatic setup repair. |
| Required attribution/outcome failure, closed history, delayed/account/org response | Atomic rollback or truthful uncertainty, no resurrection; current lifecycle read and lease-bound UI prevent stale disclosure/navigation. |

</frozen-after-approval>

## Code Map

- `api/draft_context.py:prepare`, `access_client.py:own`, `people_client.py:read`,
  `work_timezone.py`: retain internal verified authority and tagged discovery/effective
  evidence, projecting public DTOs separately. Never turn browser context into authority.
- `api/{repository,async_transaction_context,transaction_context}.py`: connection/deadline
  cleanup and verified transaction context. Generic caps are currently too broad; enforce
  D1's2s transaction/1s lock within10s execution without restamping observations.
- `templates/application/write-tools/command_fingerprint.py`: maintained JCS validation
  exists but HMAC-only. Add bounded plain SHA support without changing HMAC consumers;
  pin `rfc8785==0.1.4` in Leave/template/lock/package inputs, no fake key.
- `web/src/{DraftContext,App}.tsx` (`App:Workspace`), `context-controller.ts`, `leave-controller.ts`,
  `api/leave.ts`, `draft-input.ts`: leases/recovery/emptyInput. Old context validator rejects
  added fields; explicitly version the extended read and preserve the legacy default.
- `platform/builder-cli/src/{leave-renderer,recipe,generate,scaffold-install}.ts`:
  optional Choices adoption precedent; generated warnings require owner-template changes.
  Native Choices helpers show startup/custody only; D1 needs new acceptance evidence.

## Tasks & Acceptance

- [x] `api/tests/test_drafts.py`, web draft tests: matrix RED before implementation.
- [x] `api/migrations/versions/0005_drafts.py`: contract's scope/draft/receipt tables,
  local composite references, active partial uniqueness, closed-payload absence,
  structural input-v1 bounds, immutable attribution/evidence, FORCE RLS and least privilege.
- [x] `api/{draft_context,drafts,main}.py`: complete context snapshot, start/current-read/
  outcome routes and safe typed errors; fixed scope→receipt→draft lock order, generation
  guards, exact canonical fingerprint, compact atomic outcome and current authorization.
- [x] `web/src/{DraftContext,MyLeave}.tsx`, `web/src/draft-controller.ts`, owner client/navigation:
  explicit Apply, unfinished note, current read-only view, validated stable draft URL;
  bounded original-operation recovery. No auto start, input editors or saved feedback.
- [x] `platform/builder-cli/{src,schema,templates,tests}`, `apps/leave.scaffold.json`:
  optional Leave-only `api.leave-drafts.v1` requires Choices; exact additive adoption,
  owner-seed preservation and caught/killed recovery. Synchronize client/types/package.
- [x] `platform/builder-cli/scripts/prove-leave-drafts.mjs` and native/browser helpers:
  new maintained/fresh real Auth/HTTP/PG proof, migration compatibility/failure blocking,
  restricted runtime concurrency/rollback/RLS, closed-history replay, images and rendered UI.
- [x] `apps/leave/docs/testing/e1-d1-evidence.md`, owner guidance/plan/handoff/tracker:
  trace E1-D1 AC01–06, exact commands/source/cleanup; all five impact decisions.

Given the complete proof, when both targets are exercised, then API receipts, unchanged
saved input, genuine concurrent callers and actual rendered actions are verified;
configuration or mocks alone prove no database/browser acceptance.

## Implementation Notes

D1 implementation adds migration0005, private tagged preparation, explicit version1
context, start/current-read/outcome routes and bounded original-operation UI recovery.
Legacy context stays strict. Dated writes use a fixed owner configuration advisory guard;
all configuration writers acquire it before rows, including writers with no org selector.
D1 transactions are independently capped at2seconds with1second lock waits inside the
original execution budget, without restamping observations. The shared fingerprint
helper adds bounded SHA256-JCS while existing HMAC callers stay compatible.

Optional scaffold adoption and its caught/killed journal recovery are implemented;
existing owner seeds are preserved. My Leave and stable current-draft navigation have
no editors/save/submission claim. Source and midnight races have a new actual-owner
helper; the coordinator runs final maintained/fresh native/browser/image proof after
source freeze. Focused results and all five impact decisions are recorded in
`apps/leave/docs/testing/e1-d1-evidence.md`. Initial failed runs remain retained; no
production/provider/commit effect or old qualification replay occurred.

## Spec Change Log

## Review Triage Log

| Finding | Verdict | Evidence and route |
| --- | --- | --- |
| blind-1 | high | Coordinator controlled awaited-guard reproductions accept yesterday as_of_date after midnight and an expired applicable version; clock captured before waits and no commit-boundary protection. Can permit start after employment becomes ended. coordinator-review-reproductions.json. Route: patch (dated-boundary). |
| edge-1 | high | Independently verified same dated-boundary root cause as blind-1, including applicability expiry; existing two-second local deadline can extend past interpretation boundary. Route: patch (dated-boundary). |
| edge-2 | medium | Initial load validates bookmarked draft path and reads it, but unavailable Retry invokes load(org) with no draft; context view is shown while draft URL remains. Retrying the same validated path is a direct private UI correction. Route: patch (bookmarked-retry). |
| verification-gap-1 | medium | Filed pre-verified Regression gap: existing replay cases retain editability and ended tests use a different new operation; none proves original acknowledgement after own-manage loss with retained own-read. Route: patch (readonly-replay-test). |
| verification-other-1 | medium | SQL ->> converts numeric revision1 to text1 and predicate omits JSON string type; StartResult rejects numeric revision with ValidationError (coordinator reproduction). A structurally accepted receipt can become unreadable. Actual restricted PostgreSQL predicate confirms numeric acceptance in coordinator-numeric-revision-predicate.json. Route: patch (compact-revision-type). |
| coordinator-1 | high | Actual restricted REPEATABLE READ connection commits stale profile revision2 after current revision3; fixed snapshot defeats source guard. Frozen pre-review package reproduced; fresh clone dropped. `coordinator-repeatable-read.json`. Route: patch (explicit private READ COMMITTED before statements). |


## Design Notes

Use the persistence contract's exact tables/routes/wire/counters/input-v1 and stable
`leave.draft.command` SHA256-JCS envelope. Resume stores an outcome without advancing
draft revision. Resolve matching outcome before new-write guards; missing stays unresolved.
Retain compact receipt evidence indefinitely; no input snapshots or automatic expiry.
Observation evidence is discovery/effective tagged, with decision reference; dated paths
guard local timezone source/date through commit. Reprepare only outside locks within the
original budget. Undated ownership/period discovery adds no fake date or profile gate.

Preserve unversioned `/me/draft-context` for previous strict clients; D1 explicitly requests
`?draft_context_version=1` for the extended response. Reject other/repeated parameters.
Document both schemas in OpenAPI and test previous clients against the new API and the
previous0004 runtime after0005. Owner-specific typed draft errors may extend the response
contract without relaxing generated common error validation or leaking arbitrary details.

Scaffold: prove first consumer and exact adoption. Shared UI: retain domain UI in Leave;
neutral transaction/fingerprint changes keep existing consumers/tests. Agent context:
owner-generated guidance. Documentation: source-linked evidence. ADR: existing decisions
suffice. No human intent gap; irreversible work limited to guarded disposable fixtures.
One coherent schema/API/UI/scaffold feature stays together under automatic local approval;
exact tokenizer count unavailable. Selected implementation: gpt-6.1-sol/high.

## Verification

Selected Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1 paths are in the predecessor Choices
proof and `.local/e1-d1/20261108T061812Z/root-before.json` preserves5962existing files.
Run narrow RED/green, affected API/web/builder/neutral-helper suites, OpenAPI/generated
types, typecheck/build and composition. Coordinator runs the final source-bound D1 proof;
implementation owns its new proof helpers and focused native checks, retaining nonpasses.
No production effects, old Context/Choices qualification replay, staging or commit.

Approval record — 2026-11-08: repository investigation found no unresolved user choice.
The existing user instruction authorizes automatic local checkpoint approval, the full
coherent spec, dirty-work preservation and continuation through all remaining E1 stories.
No live/provider/publication/commit/push effect is included.

Coordinator verification — pre-review proof `proof-gQp04r` passes20commands,56API/7web per
maintained/fresh target,17native groups (including10D1 groups and2source/date race cases)
and10browser checks.665captured hashes agree before/after/current;15owner/template pairs
match. Both runtime/migration images pass.13shutdown observations unforced,3retained
containers exited0/noOOM/noDead; provider attachment0 and no supervisor timeout.
The six matrix rows pass in `coordinator-matrix-audit.json`. Affected coordinator suites:
154API/171web/121neutral-helper;52of54builder cases initially passed, both failures
repaired and all6affected integration cases passed;3D1generation cases passed after RLS
repair. Prior harness omissions/nonpasses remain retained. Formal BMAD reviews were pending at that pre-review checkpoint.

Review routing — all three layers completed before triage. Six individual findings
form five patch groups; each is a minimal private correction to demonstrated existing
state/guards or its missing regression. No public contract or frozen intent changes.
Retain pre-review proof and every nonpass. Same implementation agent handles patches;
coordinator verifies final source and rewrites diff without a second review replay.

Closure — 2026-11-08:

Final post-review proof `proof-LtE4Y7` passes20commands,56API/7web per maintained/fresh
target,20native groups and10genuine-session browser checks.667captured source hashes
agree before/after/current;15owner/template pairs match. Both runtime/migration image
compositions pass.13native shutdown observations are unforced;3retained containers
exited0/noOOM/noDead, provider attachment0, supervisor no timeout/reported cleanup.
The separate bookmarked component regression passes2reads/0starts with its path retained;
its browser exit0 and requested-SIGTERM Vite exit143 are confirmed, unforced and bounded.
Four actual boundary cases and the nondefault-isolation/numeric-revision cases pass;
their disposable clone was dropped. Genuine own-manage removal preserves original
replay/current saved input and rejects a new operation.

All3BMAD review layers completed;6individual findings in5patch groups are repaired,
none deferred. Coordinator affected suites pass154API/172web/54builder. The unchanged
neutral helper retains121passing cases from its configured run. Exact commands/results:
`coordinator-post-review-affected-tests.json` and `coordinator-post-review-consuming-terminal.json`
in `.local/e1-d1/20261108T061812Z/`. Pre-review proof, product REDs, harness nonpasses,
preimages and original review diff remain retained. HEAD/index unchanged; no staging,
commit, push, production or provider mutation. Hosted A1/VERIFY/device/full-E1 gates
remain open. Continue D2-A, D2-B, D3, D4 and D5 under the existing local authorization.

Usage observation: selected implementation gpt-6.1-sol/high; actual model if not exposed
unknown.3consuming attempts (1nonpass,pre-review and post-review passes), focused repairs
retained separately;430observed requests attributed by spec_start_marker,5unlinked
subagent sessions. Model compute, actual billing and separately measured elapsed time
remain unknown. Completion report ran once after statusdone.
