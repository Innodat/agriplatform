---
title: 'E1-A1: Construct authorized Leave entry locally'
type: feature
created: '2026-11-01'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: e16d441ff26cee838f81fe118f980c7971c1745f
story_key: 1-14-e1-a1-sign-in-and-enter-an-authorized-leave-organization
context:
  - '{project-root}/_bmad-output/implementation-artifacts/e1-a1-readiness.md'
---

<frozen-after-approval reason="human-owned delivery intent">

## Intent

Construct generated Leave sign-in, authorized organization selection and protected
shell with real local Auth/Access/persistence. Actual Entra/device qualification remains
required for full A1 acceptance; external inputs are unavailable.

## Boundaries & Constraints

Preserve unrelated work/retained fixtures. Fresh guarded synthetic targets only; no
commits, live/provider/DNS changes or retained resets. No drafts, submission, employment
administration or Reference records. Business calls use Leave's API; browser Supabase
is Auth only. Controlled migrations, restricted roles, compatibility/recovery and short
transactions apply; no external waits under write locks, startup migration or auto-downgrade.

Reuse neutral session/OAuth/return with SDK PKCE Microsoft entry; no password fallback
or bypass. Synthetic sign-in cannot prove Entra. Every protected request rechecks
authority. Entry requires no person/employment; employee actions retain setup checks.
Support both organizations' work accounts and the user's personal Microsoft account;
successful Microsoft sign-in never creates membership or Leave grants. Entra
registrations belong to the sagelift.co.za tenant.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Microsoft entry/callback | Validate provider, callback and one-use flow; unsafe/repeated/stale callbacks reveal no prior-user state. |
| Current Leave membership/entry grant | Discover all pages; one organization shows its name without switcher, multiple permit selection. |
| Empty/denied/expired/unavailable | Distinct no-access/sign-in/Retry; no fabricated eligibility. |
| Selection/concurrent retry/lost response | Existing wire: one immutable event/original scoped receipt after commit; audit failure cannot acknowledge, unresolved is not rollback. |
| Revoked admission/membership/grant | Fresh denial, no outcome disclosure; historical listing/receipt grants nothing. |
| Stay/transition/account/sign-out/tabs | Reject stale results, clear account state, independent tab contexts; same-user return rechecks scope and establishes audited selection. |
| Language/org/account switch | Immediate Identity preference with operation/revision safety; desired locale survives English fallback, accounts stay separate; canonical dates/timezone/authority unchanged. |
| Keyboard/long names/narrow/zoom | Platform tokens, accessible names/focus/status, reflow/growing controls; tokens alone prove no compliance. |

</frozen-after-approval>

## Code Map

- Builder recipe/generate/renderers and managed Auth template: bounded composition;
  preserve Reference restrictions and owner seeds.
- `apps/reference/api/{reference_entry,access_client,transaction_context}.py`: promote
  proven mechanisms via templates, preserve decision evidence; readiness maps Access gaps.

## Tasks & Acceptance

**Execution:**

- [x] `platform/builder-cli/tests/leave-generation.test.mjs`, `apps/leave/{api/tests,web/scripts/test-entry.mjs}`:
  observe acceptance RED; cover every matrix row.
- [x] `services/access/{organization_entry.py,current_session_http.py,tests}` and contracts/runtime
  examples: fixed Leave entry without person; separate current-session caller, excluding
  PtS cleanup. Preserve existing consumers; synchronize OpenAPI/generated types.
- [x] `platform/builder-cli/{src,schema,templates,examples}`: bounded Leave composition;
  reuse HTTP/migration/Auth/packaging; prove refusal/regeneration/preservation.
- [x] `apps/leave.scaffold.json`, `apps/leave/{api,web,deployment}`, root workspace/lock:
  generate owner; typed discovery/selection/recovery/preferences, immutable selection
  migration, Microsoft/session adapters and accessible shell/launcher. Independent
  Python lock; no hand-edited generated files.
- [x] `platform/builder-cli/scripts/{prove-leave-entry.mjs,leave_entry_native_fixture.py}`:
  prove maintained/fresh targets, paired Auth/database, restricted-role concurrency,
  lost-response/failure cases, source/shutdown custody.
- [x] `apps/leave/docs/testing/e1-a1-evidence.md`, readiness/handoff/tracker and guidance:
  exact commands, requirement bindings, five impacts, external limits and BMAD reviews.
  Local closure cannot mark full A1/E1 complete.

**Acceptance Criteria:**

- Given two synthetic organizations including for-profit, when both targets exercise
  browser → API → Access → PostgreSQL, then local matrix cases pass with current-session
  verification and durable selection, without person/employment prerequisites.
- Given controlled migrations/restricted runtime, when upgrade/repeat, scoped operations,
  forbidden mutation/DDL, cross-owner access and pooled reuse run, then ADR-0020
  compatibility/isolation/failure/recovery evidence passes.
- Given local proof, when reporting closure, then actual Entra/device, hosted VERIFY
  and downstream readiness remain open.

## Implementation Notes

2026-11-01: User approved the spec and requested continuation, suggesting a fresh
session. Re-read the approved disk version before transition; frozen intent remains
unchanged. Continue through the existing rendered BMAD step03 with one fresh-context
gpt-6.1-sol/high implementation agent; coordinator verifies actual evidence and retains
the agent for review repairs. All three fields in the ignored local registration file
are populated and its permissions are0600; no values were displayed. This observation
does not prove registration/callback correctness or authorize provider activation.

## Spec Change Log

2026-11-01 coordinator audit: all construction tasks and every local matrix row are
covered by executed passing tests; task6 documentation is prepared and its review
closure completes in the required step04. Sol High fresh-context implementation used
the preserved rendered workflow; no rerender, stage or commit. The diff is isolated
against1183 preimplementation custody entries because HEAD already contained unrelated
dirty work. Accepted frozen intent is unchanged. Generated neutral Vite access was
corrected after an actual synthetic private-file exposure; maintained/fresh HTTP proof
now refuses those files and preserves default `.env` denial. Reference regeneration
changed only its2 managed files and preserved all28 seeds.

## Review Triage Log

| Finding | Verdict / route | Verified evidence |
| --- | --- | --- |
| Blind1: Microsoft redirect loses selected organization | medium / patch | `leave-session.ts` navigates the whole document while `createEntryNavigation` retains the acknowledged account/org only in memory; callback scrubs to `/`. Existing same-document SDK return does not exercise this boundary. Preserve/consume the existing validated account-bound return intent across that demonstrated boundary and qualify the composed controlled redirect. |
| Blind2: abandoned OAuth prevents another sign-in | medium / patch | Neutral launch returns authentication_required for every stored pending flow, including expired records; the Leave sign-in action neither invalidates an abandoned attempt nor provides a restart. The existing controller already exposes invalidate; reuse it safely on a new explicit attempt while preserving concurrent-launch and one-use guards. |
| Edge1: expired pending OAuth blocks sign-in | medium / patch | Same verified pending-record condition as Blind2; grouped with that root cause after this individual verdict. |
| Edge2: full-page return loses organization | medium / patch | Same verified document replacement as Blind1; grouped with that root cause after this individual verdict. |
| Edge3: launcher-free Leave recipe builds broken App | medium / patch | Recipe validation permits absent launcher, shell emits no Launcher file, and the Leave App seed imports/renders Launcher unconditionally. Refuse this unsupported bounded composition before output and prove the refusal. |
| Verification1: Access decision mismatch tests absent | medium / patch | Pre-verified gap: only matching account/scope decisions reach the adapter in current tests/native owners. Add wrong account/authorization-org/resource-org response cases through the route, proving repository is not reached. Existing runtime guards are correct. |
| Verification2: browser receipt mismatch tests absent | medium / patch | Pre-verified gap: controller tests bypass the client; client tests cover discovery/preferences, not select/lookup response binding. Add wrong-operation/wrong-org committed and unresolved receipt cases with the real client, including no committed controller publication. Existing runtime guards are correct. |

All three independent context-free review layers completed before triage. Five root
causes remain after grouping the two duplicate edge findings. Each fix reuses existing
surfaces and demonstrates the affected state; no frozen intent or accepted ADR changes
are needed. The original current-source proof remains historical once repairs begin.

Resolution: all five groups are repaired, none deferred. Controlled retained-source
browser replay reproduces both redirect/abandonment defects. Focused nonpasses are
retained; synthetic diagnostics identified StrictMode duplicate callback completion
clearing restored intent. Owner startup is now idempotent, and lease/observation guards
protect replacement work. Focused `e1-a1-review/focused-green-e3dc8a52` passes5 commands
(23 controller/client,12 API entry,3 generator,4 full-document browser, type-check).
Post-repair regressions pass9 commands/33 builder tests; packaging passes13 checks.
Final `e1-a1/proof-09v1YW` passes22 commands/native49 with657 outer/573 native inputs
independently matched to current bytes and verified shutdown. All paths are under
`platform/deployment/.local/` unless the owner evidence gives the retained replay path.
No stage/commit/live activation: the user's explicit boundary overrides the generic
workflow commit instruction. Full A1 tracker remains in progress for actual Entra/device
acceptance; this done status applies only to the approved local increment.

## Verification

Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1. Order: RED/focused; builder schema and
Leave/Reference/WRITE generation; owner `uv run --frozen pytest`;
Leave workspace `api:check`, `test:entry`, `type-check`, `build`;
`node platform/builder-cli/scripts/prove-leave-entry.mjs`; affected shared regressions,
packaging and source/shutdown audit; `python3 tools/py/run_compose_supabase.py --check-only`.
New commands belong to their task; none is executed evidence. Auth changes require
sync/parity, neutral lifecycle and affected KDG SDK/browser proofs. Preserve fixtures.

Executed coordinator verification: focused Access151/release6, builder32 and9 remaining
registered workspace/parity/schema/type/composition commands; packaging13 with43 current
inputs; final `platform/deployment/.local/e1-a1/proof-hJV3UU/proof.json`22 commands,
52API/14entry/118Auth per target and49 native checks. Native includes30 protected browser
executions,6 separately controlled OAuth cases and6 actual private-file denials.
Independent hash audit matched656 outer/573 native inputs; all7 PIDs absent, owned
provider stopped0/noOOM/unforced. Earlier failures/replays retain their original scope.
Requirement bindings and external limits are recorded in
[owner evidence](../../apps/leave/docs/testing/e1-a1-evidence.md).

## Verification reconciliation — 2026-11-01

The approved local increment remains done; no frozen intent, task or review verdict
changed. The [current owner evidence matrix](../../apps/leave/docs/testing/e1-a1-evidence.md#reconciled-verification-state--2026-11-01)
supersedes earlier pending operator requests and then-current source wording. Real
Microsoft entry/switch/tab/sign-out smoke is complete. Same-user provider return,
explicit cancellation where offered, physical-device/assistive qualification and the
unexplained original-session preservation nonpass remain open; hosted VERIFY is separate.

Archival reconciliation `.local/e1-a1-reconciliation/20261101T121239Z/result.json`
finds20latest repair paths matching their evidence. Original integrated/native proof
bindings differ on13/8paths respectively, all within those later repairs. Preserve
each proof's source version; no full repaired-frontend replay is claimed or requested
solely for documentation reconciliation. No passed check was repeated, fixture changed,
production contacted or commit made. Five impacts: docs/evidence only; scaffold,
sharedUI, agent context and ADRs unchanged. Full A1/E1 remain open.
