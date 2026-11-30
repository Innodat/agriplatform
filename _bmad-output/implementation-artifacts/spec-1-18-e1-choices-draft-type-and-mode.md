---
title: 'E1-CHOICES: Choose an offered leave type and duration mode'
type: feature
created: '2026-11-08'
status: done
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
route: dispatch
review_loop_iteration: 0
story_key: 1-18-e1-choices-choose-a-leave-type-and-its-permitted-duration-mo
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-choice-resolution.md'
  - '{project-root}/platform/docs/architecture/contracts/e1-controlled-provisioning-and-evidence.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
---

<frozen-after-approval reason="accepted contracts and user-authorized automatic local continuation">

## Intent

Let an employee choose an organization-configured leave type and permitted duration
mode while preserving unfinished input. Deliver the minimum configured catalogue,
controlled provisioning and reusable form controls; D1/D2 add real draft persistence.

## Boundaries & Constraints

Local construction only: preserve unrelated dirty work, reviewed Context, retained
fixtures and isolated activation packets; no commit/push, production/provider/grant
mutation. Hosted A1/VERIFY/device acceptance remains open. Runtime consumes Access over
HTTP, never another owner's tables/server imports. No public admin, policy engine,
calculation, submission, draft/save endpoint or Saved claim. Existing release safety,
attribution, bounded dependency waits and short transactions apply.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Current own-read; list/page/selected lookup | Only scoped published-pointer metadata;100-item UUID pages, explicit next cursor; selected outside page remains available in the same snapshot. No manage/People prerequisite. |
| Missing/archived/foreign/unconfigured selected type | Safe obsolete; no foreign label. Empty list alone clears nothing; broken/unpublished metadata or outage is unavailable. No today-based policy selection. |
| First eligible new-input type choice / later or restored choice | No automatic type; Full days only on first new choice if permitted, otherwise null. Restored/explicit null and repair never refill defaults. |
| Obsolete type or disallowed mode / read-only / lookup failure | Editable reset only affected type/mode with notice; preserve all independent/inactive text. Read-only explains without mutation; failure preserves input with Retry. |
| Delayed response after input/account/org/refresh change | Ignore stale result bound to requested identity/org/selection/input generation. Accessible keyboard, labels, focus and narrow layout. |
| Restricted operator create/archive/retry/revocation/failure | Exact current command/scope authority, atomic domain+event+outcome, same-operation replay once, changed input conflict, no raw runtime write or fabricated actor. |

</frozen-after-approval>

## Code Map

- `apps/leave/api/access_client.py:AccessClient.own`: extract reusable current own-read;
  preserve Context's manage-denial recheck. `main.py`, `contracts.py`, `transaction_context.py`:
  bounded private API and scoped local session patterns.
- `services/people/{people_operator,operator_cli}.py` and `migrations/versions/0002_employment.py`:
  proven restricted-login command/receipt patterns. Copy/adapt into Leave-owned seeds;
  do not import service implementation. Access `identity_operator.py:canonical_command`
  and `services/access/migrations/versions/0005_permission_register.py`: verify actual
  migration location and exact canonical-byte binding; People canonicalizer rejects arrays.
- `web/src/{DraftContext.tsx,context-controller.ts,api/leave.ts}`: current leased integration.
  Persistence contract input-v1 is the sole form shape; keep catalogue state separate.
- `platform/builder-cli/src/{recipe,leave-renderer,generate,scaffold-install}.ts` and
  `templates/application/leave/context`: optional composition/adoption precedent.

## Tasks & Acceptance

- [x] `apps/leave/api/tests/test_draft_choices.py`, web choice tests: observe RED for
  every matrix row; map Features§4/7 and E1-AC03/04/05/07/13/15/16/17.
- [x] `api/migrations/versions/0004_draft_choices.py`: implement contract's type/version
  columns, bounds, scoped pointer/publication integrity, immutable published values,
  stable code uniqueness, attribution/revision and RLS; runtime SELECT only.
- [x] `api/{draft_choices,leave_operator,operator_cli}.py`, owner role/packaging inputs:
  implement scoped read plus bounded create/archive commands and receipt lookup.
- [x] `web/src/{draft-input.ts,DraftChoices.tsx,choice-selection.ts,choices-controller.ts}`
  and owner client/host: controlled canonical input-v1, explicit transient first-choice
  eligibility, in-memory host only; no date/note editors or persistence claim. D1/D2 can
  replace the host without duplicating choice state. Synchronize OpenAPI/client types.
- [x] `platform/builder-cli/{src,schema,templates,tests}`, `apps/leave.scaffold.json`:
  optional Leave-only `api.leave-choices.v1` requires Context; exact additive
  `--adopt-leave-choices`, seed preservation and public regeneration. Entry-only and
  Context-only scope stays unchanged; package/migration guidance carries new ownership.
- [x] `platform/builder-cli/scripts/prove-leave-choices.mjs` and native/browser helpers:
  fresh/maintained actual Auth/Access/PostgreSQL, controlled upgrade/repeat/prior0003,
  restricted operators/runtime, pagination/selected resolution and rendered controls.
- [x] `apps/leave/docs/testing/e1-choices-evidence.md`, plan/handoff/tracker/READMEs:
  commands/results, requirement traceability and source/fixture/shutdown evidence; record
  independent review receipts in the following workflow stage.

Given synthetic configuration, when the full consuming proof runs, then both targets
use their actual API and rendered controls; configuration receipts alone prove no UI.
Given existing input, when selection changes, then unrelated input is byte-preserved;
actual guarded save/reopen remains explicitly D2's acceptance obligation.

## Implementation Notes

Pre-review consuming proof `platform/deployment/.local/e1-choices/proof-ZWowBW/proof.json`
passed20commands:26API and10web tests per maintained/fresh target,11native groups,
16rendered checks and both runtime/migration images.627captured source hashes match
before/after/current bytes,15owner/template source pairs match exactly.13shutdown
observations were unforced; three final stopped containers exited0/noOOM/noDead and
provider attachment exited0. Native supervisor reports no timeout and reported cleanup.
Coordinator separately passed143API and48builder tests; final client-size repair passed
39affected web cases/typecheck and final consuming proof. Composition check passed.
All six matrix rows map to actually run cases in `coordinator-matrix-audit.json`.

Retain every nonpass: function grant ordering, non-JCS1.0, shadowed FOUND lookup,
catalogue order, browser initial-enabled wait and fake-page cursor consistency, plus
valid67770-byte Unicode page rejection. Repairs have focused/source-bound receipts;
`coordinator-consuming-attempt01/02/03.json`, pre-size TALS7W and final ZWowBW remain.
Root scoped preimages preserve all prior dirty bytes and current HEAD/index. Existing
Context qualification is preserved; no old qualification was rerun for freshness.
Bytecode/cache parity-helper diagnostic was corrected without changing product behavior.

Three BMAD layers remain next; this is local consuming verification, not final review,
hosted/provider/device, guarded D2 save/reopen or full E1 acceptance. Continue D1/D2/D3/
D4/D5 after reviewed Choices. No commits/push or live configuration/grant effects.

## Spec Change Log

## Review Triage Log

All three independent layers completed2026-11-08. Nine layer findings and two additional
coordinator validation findings were classified separately before grouping. Two high,
nine medium; all verified, including the pre-verified regression gap. Seven distinct
root causes route to patch; none deferred, no intent/public-surface change required.

| Finding | Verdict / route | Verified evidence |
| --- | --- | --- |
| Blind1 adoption recovery | medium / patch | restore validates only Context transition although prospectivePlan permits Choices. Its valid changed recipe/inventory therefore refuses rollback. Existing afterWrite reproduction retained lock/state. Add the exact Choices transition to recovery and prove caught/killed restoration. |
| Blind2 perpetual loading | medium / patch | Duration handler and generation effect invalidate an active request; load effect depends only on org/type. Same-type edits abort without settling state. Restore settled metadata feedback without applying stale results or fetching on every input edit. |
| Blind3 reset notice | medium / patch | changeType/obsolete repair sets guidance, then automatic selected-ID/null-ID load returns no further repair and unconditionally sets notice null. Preserve guidance until relevant user action resolves it. |
| Edge1 reset notice | medium / patch | Independently traced same unconditional notice overwrite after the selection is already cleared; required explanation becomes unreadable. |
| Edge2 perpetual loading | medium / patch | Independently traced invalidation with no replacement load/state on duration-only input generation; explicit Refresh is the only escape. |
| Edge3 U+FEFF boundary | medium / patch | Python strip/category validation preserves allowed U+FEFF; JS trim removes it. Coordinator client probe returns invalid_response for otherwise valid metadata. Align the exact boundary whitespace predicate with the owning validator. |
| Edge4 null typed scope | medium / patch | Fresh clone focused-58edfa9e accepted scope.kind:null and committed. SQL <> returns null, bypassing IF. Require the exact organization kind with null-safe comparison. |
| Edge5 authority after row wait | high / patch | The same focused probe observed archive waiting on the target lock, revoked authority in another committed transaction, released the lock, then observed archive committed. No trigger/caller rechecks current authority after this wait. Recheck exact executor/authority before the write; deny without effects. |
| Verification1 exact-type authority gap | medium / patch | Pre-verified: all native authorities use null type_id, leaving exact-type restriction untested. Add original-operator A success and same-org B execute/outcome denial with domain/evidence unchanged. |
| Coordinator1 SQL name boundary | medium / patch | Focused-58edfa9e committed raw SQL leading-NBSP name, then the actual API name validator rejected it. SQL btrim and Python strip differ. Align SQL validation with existing owner whitespace semantics; do not normalize unfinished input. |
| Coordinator2 fixed transaction snapshot | high / patch | After the default-isolation repair, actual restricted raw SQL at REPEATABLE READ still committed archive after an observed row-lock wait and committed authority deletion. Safe commit receipt retained in review-fixes-01/focused-9bbf32ab; clone dropped. Require read committed at SQL command/outcome boundaries, as existing owner commands do; refuse stale snapshots without effects. Earlier two probe attempts hit the Python connection guard and never observed a lock, so establish no commit. |

Grouping after individual verdicts: recovery(Blind1), loading(Blind2/Edge2),
notices(Blind3/Edge1), metadata whitespace(Edge3/Coordinator1), typed scope(Edge4),
post-lock authority(Edge5/Coordinator2), exact-type regression(Verification1). Each minimal patch
changes only an existing predicate/internal state or its meaningful regression coverage.
Layer finding records are retained in the private frame's `review01-final/`;
`focused-58edfa9e/result.json` retains actual SQL observations and clone removal.
The original raw diff remains `/tmp/leave-choices-review-_rend9jp.diff`.


### Verified patch closure — 2026-11-08

All eleven findings in the seven groups are repaired; none deferred. Exact Choices
transition recovery now restores prior owner bytes and removes all eleven additions
after both caught failure and SIGKILL, then permits retry. Cancelled refreshes settle
without per-input lookup or stale repair; guidance survives automatic observations.
Python/SQL/client agree on FEFF and boundary whitespace, and JSON-null scope is refused.
Command authority is rechecked after target/advisory waits. SQL command and outcome
functions refuse non-read-committed isolation before authority or receipt disclosure.
The restricted type-A/type-B regression proves exact-type scope without effects on denial.

Same implementation agent supplied focused RED/green and actual SQL receipts under
`review-fixes-01/` and `review-fixes-02/`. Additional confirmed repeatable-read RED is
`focused-9bbf32ab/repeatable-read-commit.json`; two earlier wrapper-guard probes observed
no lock and prove no committed bypass. All focused clones were dropped.

Coordinator final post-review proof `platform/deployment/.local/e1-choices/proof-fj6X6h/proof.json`
passes20commands,28API and13web cases per target,16native groups and18rendered browser
checks. Twelve raw nondefault-isolation command/replay/outcome attempts are refused with
no domain/event/outcome effects; default-isolation observed-lock revocation is denied.
627before/after/current source hashes agree;15owner/template pairs match. Both runtime
and migration images pass.13shutdown observations are unforced, three retained stopped
containers exited0/noOOM/noDead, provider attachment exited0, and native supervision
reports no timeout and reported cleanup. Independently checked in
`coordinator-post-review-consuming-terminal.json`; root terminal75973 exited0.
Affected regression suites pass145API,165web,49builder; exact commands/results are in
`coordinator-post-review-tests.json`. Composition and browser-helper syntax checks pass.
No second review loop is needed for these patch routes; review_loop_iteration stays0.

## Design Notes

Use the choice contract's exact GET/query/cursor/metadata bounds and0004 after0003.
Configuration commands: `leave_type.create` takes explicit type/version IDs, code/name,
nonempty unique modes, applicability dates and expected_absent:true; atomically publishes
initial version1/pointer. `leave_type.archive` takes type_id/expected_revision; preserve
versions. No unarchive/edit/scheduling. Normalize only configuration entry; fixed mode order.

Reuse delivered schema1 closed envelope/reasons and versioned compact committed/unresolved
receipts. Restricted leave_operator LOGIN executes fixed-search-path SECURITY DEFINER
functions owned by leave_command_owner NOLOGIN. Protected principal maps session_user
to durable executor; command/org/optional-type authority is current on execute/lookup.
No operator membership in owner, raw writes, self-grant, or payload actor/time assertion.
Owner-local principal, authority, immutable configuration_change and operation_outcome
records retain executor/op fingerprint, versions, safe targets, event/revision/serverUTC.
Serialize executor/op before replay; lock archive target/revision. Mutation/event/outcome
commit together. Trusted bootstrap uses existing actor; no cross-owner FK or remote wait.

Pin Python RFC8785 if used; independently reconstruct/check exact closed command bytes
in SQL before SHA256. Test arrays/order and Unicode vectors; never trust caller-supplied
canonical bytes or copy People's array-rejecting implementation unchanged. No HMAC keys.
Fixture-only Annual/Sick/Family Responsibility examples initially allow all three modes.

Five impacts: prove scaffold first consumer; domain UI stays Leave; owner generated
agent guidance only as needed; source-linked docs; accepted ADRs unchanged. No human
intent gap; irreversible effects limited to disposable guarded fixtures. Coherent scope
includes schema/auth/API/UI/scaffold. Continue under the user's automatic local approvals.

## Verification

Use selected Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1 from Context receipts, not ambient.
Run focused RED/green first, affected API/web/generator/installer suites, generated types
check, tsc/build, composition check, then the new source-bound consuming proof. Verify
all modes subsets, cursor/repeated/unknown parameters, empty versus unavailable,
non-current-date metadata, selected beyond page1, published integrity/RLS, revoked command
and outcome authority, concurrency/replay, changed fingerprint, history-failure rollback,
wrong-target/runtime refusal, Unicode/array canonical binding and no sensitive diagnostics.
Reuse retained provider startup helpers only; no replay of old Context/A1/qualification.
Private preimages/baseline: `.local/e1-choices/20261108T052131Z/`.

Approval record — 2026-11-08: no unresolved intent questions. User authorization covers
this next coherent local story, automatic routine gates and preservation of the existing
dirty checkout. All900+words stay together for one consuming feature; exact tokenizer
count unavailable. New public read contract/schema and disposable migrations require
dispatch. No production effects authorized. Selected implementation gpt-6.1-sol/high.

Usage observation at local closure: delegated gpt-6.1-sol/high; actual model not independently
exposed. Available326requests under spec_start_marker,3unlinked subagent sessions remain
unattributed. Includes retries and tool waits; billing and elapsed model time unknown.
