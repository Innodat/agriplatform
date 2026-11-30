---
title: 'E1-D2-A: Save and read my draft input safely'
type: feature
created: '2026-11-08'
status: done
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
route: dispatch
review_loop_iteration: 0
story_key: 1-20-e1-d2-a-save-and-read-my-draft-input-safely
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-choice-resolution.md'
  - '{project-root}/platform/docs/architecture/contracts/identity-access-employment-e1.md'
  - '{project-root}/platform/docs/architecture/decisions/0044-bounded-shared-input-observations-for-draft-saves.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
---

<frozen-after-approval reason="approved D2-A acceptance; user-authorized automatic local continuation">

## Intent

Preserve the employee's complete unfinished input through the owning save/read API,
without losing acknowledged input or overwriting another save. Deliver D2-A independently
of D2-B's editing, autosave and Close UI.

## Boundaries & Constraints

Preserve dirty work, qualified predecessors and fixtures. No commit/push, publication,
provider/grant changes or completed qualification replay. Use existing Access/People
HTTP authority, Leave-owned drafts and ADR-0044's original bounded execution. No HTTP
under write locks, observation restamping, upsert, discard/submission or calculation.
No per-save choice lookup; obsolete clearing is ordinary explicit input, never a GET
mutation or outage inference. Full E1/hosted acceptance remains open.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Authorized active draft; PUT complete input-v1 with operation and expected revision | Exact Unicode/whitespace, invalid/incomplete/reversed dates/hours, inactive entries and nulls round-trip; one atomic revision/input/attribution/compact receipt. Intentional unchanged input also advances once. |
| Malformed, duplicate/unknown/missing keys, noninteger version, unsafe scalars or bounds | Safe declared field/rule errors; no partial replacement, echo, coercion or truncation; 32768 UTF8 bytes, 64/32 codepoint field and 4000 note limits. |
| Same operation, concurrent retry or committed response loss | Original compact save result once; changed payload/command/guard rejects operation_mismatch; unresolved never means rollback. No note/input stored in receipts or diagnostics. |
| Two operations at one revision; delayed save versus reopened read/write in either order | One winner; 409 current_revision only for loser. Coherent read includes earlier committed input; no automatic guard-changing retry. |
| Missing, foreign or discarded target, later replacement; old matching receipt | No resurrection/transfer/new draft; ownership-safe errors. Original committed result may replay after closure without claiming current editability. |
| Missing timezone, ended/no-period employment, access loss or dependency failure | Preserve lightweight saving with nonblocking timezone notices; enforce current authority and agreed setup/read-only rules. No unauthorized content or cross-scope pooled-state leak. |
| Receipt failure, timeout/cancellation, source/date boundary or process interruption | Atomic rollback or truthful uncertainty, original deadlines, fresh statement snapshots and bounded cleanup; no successful partial write. |

</frozen-after-approval>

## Code Map

- `apps/leave/api/drafts.py`: Input, connection/read/receipt/outcome/start,
  evidence and canonical fingerprint. Extend with closed Save/result and save transaction;
  reuse explicit READ COMMITTED, scope→operation→draft order and DatedWindow commit guard.
- `api/main.py:draft_action`, `draft_context.py:prepare`, `work_timezone.py`:
  bounded raw decoding, current authority and private observations. Migration0005 already
  models save receipts, revision triggers and active/discarded input; do not rewrite history.
- `web/src/api/leave.ts`, `draft-input.ts`: command-specific outcome validation,
  strict domain-error details and mutation timeout (currently POST-only). No editor changes.
- `platform/builder-cli/src/{leave-renderer,recipe,generate,scaffold-install}.ts`,
  schema/catalogue and `templates/application/leave/drafts`: additive adoption precedent.
  New optional layer preserves the D1-only API surface and its qualified template.
- `scripts/prove-leave-drafts.mjs`, native fixtures: reuse startup/custody techniques,
  not completed D1 acceptance runs. New mutable proof must exercise real HTTP/services/PG.

## Tasks & Acceptance

- [x] `api/tests/test_draft_input.py`, web client tests: observe matrix RED first.
  Characterization already shows Input accepts boolean true/float1.0 as version1;
  reject these explicitly, preserving valid integer1.
- [x] `api/{drafts,main}.py`: PUT `/v1/organizations/{org_id}/drafts/{draft_id}/input`,
  canonical full-payload fingerprint, guarded complete replacement and union save result.
  Closed details use declared paths/allowlisted rules; never arbitrary unknown field names
  or Pydantic input/ctx. Counter and UUID wire types follow the owning contract.
- [x] `api/openapi.json`, `web/src/api/{leave.ts,generated}`: synchronized contracts,
  save result discrimination and 12s PUT mutation bound. Start cannot accept a save result;
  preserve strict shared error handling. Regenerate managed files through owning tools.
- [x] `platform/builder-cli/{src,schema,templates,tests}`, `apps/leave.scaffold.json`:
  optional `api.leave-draft-input.v1` requires D1, exact `--adopt-leave-draft-input`;
  new `leave/draft-input` seeds and explicit caught/killed recovery, preservation/parity.
- [x] `platform/builder-cli/scripts/prove-leave-draft-input.mjs` and native helper:
  maintained/fresh actual restricted mutable proof, both delayed-write orderings,
  concurrent replay/revisions, lost response, closure/replacement, atomic receipt failure,
  authorization/setup/scopes, real date/source/deadline races and cleanup. Build images
  and verify source custody; no browser acceptance claim or repeated old proof.
- [x] `apps/leave/docs/testing/e1-d2-a-evidence.md`, owner docs/guidance, scaffold
  catalogue, acceptance map and tracker: exact traceability/results, all five impacts.

Given both maintained and fresh owners, when the new proof runs, then the complete
matrix passes with actual restricted roles and current service responses; mocks alone
establish no database permission, rollback or concurrent-write acceptance.

## Implementation Notes

Implemented complete guarded save/read, exact integer1 validation, declared safe field
errors, compact discriminated save outcomes and command-bound client recovery. D1-only
scaffold templates are preserved; new optional input layer owns all changes and exact
adoption/journal recovery. A new negative start-recovery test exposed a generic-lookup
integration gap; D2's controller override rejects save results before reading a target.

Actual restricted-role0005 characterization accepted JSON1.0 in an alternate write;
`.local/e1-d2-a/version-native-characterization.json` records the newly created/dropped
clone. Compatible0006 adds a named exact-version check;0005 remains unchanged.
The maintained intermediate adoption was restored from exact preimages and reapplied
through the public generator with0006, retaining owner edits and archived output.

Initial source-bound proof `platform/deployment/.local/e1-d2-a/proof-ToYR9L/proof.json`
passes20commands/681unchanged source hashes,18native groups and8race groups, including
actual response loss, both delayed-save orders, current source/grant changes and explicit
post-update SIGKILL. Ten ordinary shutdown observations are unforced; deliberate fault
termination has a separate receipt. Current final additions cover64/32codepoint bounds,
nondefault-isolation save guards and the controller mismatch. Final consuming proof and
independent review remain pending at this checkpoint; see owner evidence.

## Spec Change Log

## Review Triage Log

All three layers completed. Blind: no supported findings (35focused API tests passed); edge: no findings.

| Finding | Verdict | Evidence | Route |
| --- | --- | --- | --- |
| V1 — populated0005 upgrade coverage | medium | Pre-verified regression gap: upgrading an empty predecessor and denying later writes does not detect a NOT VALID constraint, which could activate with incompatible historical input and make drafts unreadable. | patch — extend existing native fixture with actual incompatible-row refusal/blocked activation and valid-row preservation through0006; no product/public surface change. |

V1 is closed. Focused mutation RED demonstrated that NOT VALID wrongly permits activation;
the actual0006 GREEN proves incompatible-row refusal and valid-row preservation. Final
independent consuming proof below covers both cases. No findings were deferred.


## Design Notes

One server-side preservation goal; no unresolved human intent gaps. Existing0005 may
need no DDL; add a controlled compatible migration only for demonstrated missing safety.
Promote proven neutral helpers in the same item; domain input/lifecycle stays Leave-owned.
Shared UI has no new surface; update generated agent guidance/docs; existing ADRs suffice.
Source baseline and preimages: `.local/e1-d2-a/20261108T073619Z/root-before.json`.
Implementation model Sol/high; local coherent-spec approval is already authorized.
Exact token counting is unavailable locally. Retain this coherent server preservation
scope under the user's standing automatic local approval; authoritative details remain
in the referenced owner contracts rather than a duplicate specification.

## Verification

Current focused checks:26input tests;82affected input/D1/Context API tests;12D1/D2client
tests;8D2/D1adoption/recovery/schema tests pass. Independent earlier full current API
175and web176passes remain historical before final boundary/controller additions.
Initial API RED17failed/4passed, client RED4failed, scaffold RED3failed and controller
recovery RED1failed are retained in session evidence and documented in owner evidence.


- Selected Python3.15: focused `pytest tests/test_draft_input.py`, then affected API suite.
- Selected Node26.11.1: affected builder tests; Leave client tests, api:check, type-check/build.
- Selected tools: new `prove-leave-draft-input.mjs` maintained/fresh proof after source freeze.
- Record real failures and terminal supervisor/container states, source/template hashes
  and no provider effects. Preserve D1 final `proof-LtE4Y7`; do not replay it for freshness.

### Native observer repair checkpoint

Independent `proof-mRwQ2w` retained a cancellation-observer nonpass after18native groups.
The prior fixture did not retain task phase. Read-only retained database inspection
finds revision7/six prior save receipts/no additional cancellation-phase commit.
New actual-owner focused RED reproduces a premature2s observer while valid current
preparation is still pending; the same2.25s preparation with corrected asynchronous
polling observes the receipt wait at2.946s and passes cancellation/SIGKILL recovery.
Both observer failure paths now cancel/await their request tasks and write safe status/
phase receipts. Original product10s/2s deadlines, API/client and migrations are unchanged.
Evidence roots: `platform/deployment/.local/e1-d2-a/interruption-poll-{red,green}/`;
owner evidence records exact results. Independent affected180API/177web/44builder pass.
Final consuming proof and review remain pending after this narrowly scoped repair.

Independent final pre-review proof `proof-hFkB7L` passes20commands/682before-after-current
hashes,82API/12client per maintained/fresh owner,20native groups/14save matrix groups/
9race groups. Ten ordinary shutdowns unforced;3retained containers exit0/noOOM/noDead,
provider0, no supervisor timeout. Original deadline10.050s; explicit SIGKILL separately
verified. All7frozen matrix rows audited in `coordinator-matrix-audit-02.json`; consuming
receipt `coordinator-consuming-terminal-02.json`. Broader180API/177web/44builder pass.
At that pre-review checkpoint, formal review remained pending; no source/provider/commit
effects beyond local delivery. Final post-review closure follows.

### Final post-review closure — 2026-11-08

All three review layers completed; V1 is repaired and independently verified, none
deferred. After the user-reported disk/EROFS interruption, `proof-DVEMDx` remains
incomplete at image-build-0. Its original receipt and partial results are unchanged.
The resume source check confirms all682captured hashes and the exact review-patch hash;
only the native migration fixture differs from the completed pre-review proof.

Final `platform/deployment/.local/e1-d2-a/proof-1C1m0r/proof.json` passes20commands,
682before/after/current source hashes,82API/12client per maintained/fresh target,
22native groups including14save-matrix and9race groups, and both runtime/migration
image compositions. Both populated0005 cases execute actual0006: integer1 preserves
exact input/revision/attribution and activates; float1.0 preserves data and predecessor
revision while refusing activation. Eight D2 template pairs match;14D1 templates and
migration0005remain unchanged. Ten ordinary shutdown observations are unforced,
three containers were independently inspected exit0/noOOM/noDead, provider attachment
exited0 and the supervisor reported no timeout. Deliberate SIGKILL remains separately
forced with verified rollback/retry; original-deadline observation is10.037seconds.

Independent receipt: `.local/e1-d2-a/20261108T073619Z/coordinator-post-review-consuming-terminal.json`.
Actual commands: selected Node26.11.1 ran `platform/builder-cli/scripts/prove-leave-draft-input.mjs`
(exit0), then selected Python3.15 ran the frame's `verify_consuming_post_review.py` with
that proof, the independent receipt destination and tool session67342(exit0).
Existing broader180API/177web/44builder results are retained rather than replayed;
the only review repair changes the native fixture, exercised by this final proof.

After consuming verification, cleanup removed this run's3stopped containers, its
inactive nonce database and custody-verified provider role, and2duplicate runtime
bundles. Source template/shared-role custody, all682source hashes, images, generated
sources and receipts remain. Cleanup: `coordinator-success-cleanup-result.json` in the
same frame. This supersedes the consuming receipt's historical stopped/retained state.

Implementation selection remains Sol/high; actual routed-model identity and separate
model-compute time are unavailable. The original usage marker is preserved. Completion
collection ran once(exit0):53requests with thread_window_only attribution; this is not
full-story usage or billing, and77unlinked sessions are not assigned to this story.
Spec:done; Leave tracker:review. D2-B readiness
is next; this is a useful fresh-session boundary. No publication, commit/push, hosted
provider/device acceptance or full-E1 closure is claimed.
