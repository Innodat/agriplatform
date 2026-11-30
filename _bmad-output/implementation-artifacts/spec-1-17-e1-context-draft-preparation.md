---
title: 'E1-CONTEXT: Explain draft preparation scope and restrictions'
type: feature
created: '2026-11-07'
status: done
baseline_commit: 99d9cdc9a8ef48040f24b4057189eeffe7003ffe
route: dispatch
review_loop_iteration: 0
story_key: 1-17-e1-context-explain-whether-i-can-start-or-edit-a-leave-draft
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-work-timezone-configuration.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/platform/docs/architecture/contracts/identity-access-employment-e1.md'
---

<frozen-after-approval reason="approved E1 product contracts and user-authorized automatic local continuation">

## Intent

Resolve and display whether an authorized employee can prepare Leave input. Consume
current Access and People over HTTP, with Leave-owned timezone configuration and honest
setup/read-only/unavailable states. Deliver E1-CONTEXT only; D1 supplies draft persistence.

## Boundaries & Constraints

Preserve unrelated dirty work, retained fixtures, reviewed activation packets and isolated
c76b28e runtime source. Local construction only: no publication, commit/push, production
mutation or real account/grant effects. Consume reviewed local PEOPLE/A1 construction;
actual hosted/provider/device A1 and Reference VERIFY stay open, never falsely completed.

No employee master, administration API, draft/scope/receipt tables, start/save/submission,
balances, reservations or eligibility promise. No cross-owner SQL/imports in runtime.
Read-only context grants no future write authority. Use current own-read/manage checks,
verified person/employment scope, private/no-store responses, bounded ten-second execution
and three-second dependency waits outside DB transactions. Missing/invalid timezone is
nonblocking; never infer UTC or current/ended employment without a valid dated read.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Current own-read/manage, scoped relationship and periods | Resolve preparation context; valid timezone uses server clock/business date and validated People effective response; current/future editable, confirmed ended read-only. |
| Missing/invalid timezone with periods | Editable with typed setup notice; undated discovery establishes ownership without invented effective status. Explicit broken profile/override never falls back silently. |
| Missing actor/person/employment, no periods, manage denial | Distinct setup/read-only results; permission restriction takes precedence. Own-read denial discloses no employee/configuration scope; outage is never missing setup or confirmed denial. |
| Wrong scope/identity/date, malformed/oversized response, dependency failure/deadline | Safe typed failure, no guessed ownership, stale authorization or partial success; no private payload logs. |
| Explicit profile/default/override, archived/cross-org references, travelling browser | Approved precedence and coherent scoped local read; retained UTC applicability boundaries; browser timezone has no authority. |
| Organization/account change or delayed browser response | Execution leases discard stale results and clear prior scope; accessible loading, setup/read-only, denied and Retry states. No working draft action. |

</frozen-after-approval>

## Code Map

- `apps/leave/api/{main,contracts,access_client,repository}.py`: preserved seeds. Entry's
  organization Decision lacks person_id; canonical `/v2/check` OwnDecision must bind
  account/person/resource/organization/permission. Existing Access leave policy already
  permits both own capabilities; no new grants/policy widening.
- `services/people/{main,contracts,employment,repository}.py`: delivered discovery/effective
  HTTP source; reuse wire semantics, not server imports. `has_periods` is not eligibility.
- `platform/builder-cli/src/{recipe,leave-renderer}.ts`, pattern catalogue/schema:
  current extensions cannot evolve managed composition. Add optional Leave-only
  `api.leave-context.v1`, requiring entry; keep entry-only output unchanged. New domain
  modules/migration/UI are owner seeds; managed files change through owning templates.
- `apps/leave/api/migrate.py` is managed and pins0002; evolve its template using ordinary
  Alembic head interpretation, not another ledger parser/object whitelist. Packaging,
  fixed People compose origin, route/env declarations and generated guidance need adoption.
- `App.tsx:Workspace`, `src/api/leave.ts`, Auth execution leases: integrate protected
  context after acknowledged selection; preserve entry, language and launcher behavior.

## Tasks & Acceptance

- [x] `apps/leave/api/tests/test_draft_context.py` and focused web tests: observe acceptance
  RED first; map E1-CONTEXT/AC01–05 and every matrix row (write clauses remain D1/D2).
- [x] `platform/builder-cli/{src/recipe.ts,src/leave-renderer.ts,schema,templates/application/leave}`:
  implement bounded opt-in composition and tests; regenerate managed output through the
  public generator. Preserve maintained owner seeds and prove explicit owner adoption.
- [x] `apps/leave/api/{draft_context,people_client,work_timezone}.py`, existing seeds and
  `migrations/versions/0003_draft_context.py`: implement scoped configuration/HTTP reads.
  Minimum owned records: organization settings, stable profile, attributed immutable
  timezone version with UTC applicability, employment assignment/override history.
  Enforce organization-preserving references, attribution/revisions, nonoverlap and RLS.
  Controlled initial provisioning only; no E2 edits/scheduling. Any extension prerequisite
  is explicit protected fixture setup, never runtime/startup bootstrap.
- [x] `apps/leave.scaffold.json`, `apps/leave/web/src/{App.tsx,api/leave.ts}` and owner context
  component/controller: opt in, display states, synchronize OpenAPI/generated types and
  preserve stale-response protection. Context ready omits D1-owned scope_generation and
  active_draft until actual persistence exists; no synthetic null-draft claim.
- [x] `platform/builder-cli/scripts/prove-leave-context.mjs`, context native/browser helper
  and focused generator tests: qualify maintained and fresh opted-in targets with real
  Auth/Access/People/PostgreSQL, original restricted logins, cross-org denial, controlled
  upgrade/repeat/previous0002 compatibility, config integrity and actual rendered UI.
  Reuse startup/setup mechanics only; do not rerun old adoption/profile/240-test proofs.
- [x] `apps/leave/docs/testing/e1-context-evidence.md`, owner READMEs, handoff/plan/tracker:
  bind sources, exact commands/results and matrix coverage. Record the three BMAD
  reviews/repairs during the following review step.

Given maintained/fresh opted-in targets, when the new proof runs, then actual HTTP,
restricted PostgreSQL and browser evidence establish context without draft writes.
Given an entry-only recipe or unrelated existing source, when regeneration/check runs,
then its previous scope and owner customizations survive. Given local success, when
reported, then actual hosted A1, full E1 and device acceptance remain open.

## Implementation Notes

Coordinator complete proofS9vSlz passed20commands,67API/entry and28web tests per target,
10native groups and12rendered browser checks. Both runtime/migration images passed;
597source hashes matched before/after and current bytes at closure. All13shutdown
observations were unforced; three containers and provider attachment exited0.
Exact commands, outputs and hashes: `.local/e1-context/20261107T202857Z/coordinator-consuming-terminal.json`.
Root HEAD advanced externally toab3d667 in PtS/Scribeswell during interruption. Scoped
review uses verified original raw/reconstructed preimages, preserving that commit and
the current index rather than including prior dirty work in this increment's diff.
Earlier interrupted attempts remain nonpasses with explicit process/cleanup uncertainty.

## Spec Change Log

## Review Triage Log

Three independent layers completed2026-11-08: blind found no supported defect; edge
filed four findings; verification filed two pre-verified regression gaps. Each finding
was classified before grouping; all six have separate root causes, route to patch,
and none is deferred. No intent change or public API addition is needed.

| Finding | Verdict / route | Evidence and required correction |
| --- | --- | --- |
| Edge1: client enum coercion | medium / patch | New context guards use String(value), accepting single-element arrays. The retained array fails the component's strict reason comparison and displays editable wording. Require actual strings for the new context enums and reject malformed values. |
| Edge2: comma-joined file inventories | medium / patch | Installer compares sorted inventories with join(), so supported names a,b + c collide with a + b,c. The subsequent write loop creates the new paths and replaces the manifest without retaining ownership of the old paths. Restore collision-free exact array comparison in the changed checks and prove pre-effect refusal. |
| Edge3: admission loss during checks | high / patch | own-read can succeed before application disable, then own-manage returns access_denied. The catch currently returns the older read decision. People subsequently verifies current organization membership, not Leave admission, so it cannot repair the known denial. Recheck own-read before returning permission-only read-only context; denial/outage must disclose no employment scope. |
| Edge4: native supervisor timeout | medium / patch | spawnSync's default SIGTERM bypasses Python's cleanup finally. A selected-tool disposable-child reproduction records ETIMEDOUT with finally absent; SIGINT reaches finally. Use cleanup-preserving native interruption, retain explicit supervisor timeout/termination evidence and verify the short timeout path without a ten-minute wait. |
| Verification1: employment RLS gap | medium / patch | Pre-verified: native restricted-login checks query only profiles, after removing the assignment. Removing employment_settings' employment predicate would pass. Populate two same-org assignments and assert exact runtime visibility for correct/other/missing/malformed employment scope. |
| Verification2: UTC history SQL gap | medium / patch | Pre-verified: resolver tests receive preselected rows; native data has only open-ended versions. Missing SQL end predicates would pass and later produce multiple rows. Exercise the actual repository query against adjacent retained versions/assignments immediately before and at boundaries. |

Layer finding records and timeout reproduction are retained under the private frame's
`review01/`; full review diff is `/tmp/leave-context-review-mbajg7cs.diff`.

## Design Notes

Approved contracts/adoption annexes settle product choices; no open human intent gap.
Physical names/module split are technical decisions within those contracts. Profile
selection uses accepted noncircular retained UTC boundaries. Read config coherently,
release its transaction, then request any dated People interpretation; context is an
observation, not a write grant. Keep identity/date/response binding and total deadline.

Scaffold impact: optional bounded consuming pattern, proven through maintained/fresh
outputs. Shared UI: reuse existing primitives/status, domain messages stay in Leave.
Agent context: generated guidance only if required by actual commands. Documentation:
source-linked evidence/runbooks. ADRs: existing accepted decisions unchanged.

## Verification

Use selected Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1, not ambient tools. Known Node:
`platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node`;
Python: `.local/leave-content-read-20261027/owner-env/bin/python`.
Run smallest RED/focused API/client tests; affected owner and opt-in/entry-only generator
suites; OpenAPI/type generation check, Leave type-check/build; new two-target context
native/browser/package proof; `python3 tools/py/run_compose_supabase.py --check-only`.
Read actual receipts/source and cleanup; no root build/test pass or physical-device claim.
Private frame: `.local/e1-context/20261107T202857Z/`; preimages preserve prior closure.

Approval record — 2026-11-07: user explicitly requested all remaining E1 stories with
automatic local approvals. This coherent cross-layer context increment is approved under
that instruction; product choices come from the accepted contracts, no open intent gap.
Selected fresh-context implementation gpt-6.1-sol/high. Footprint includes a new read API,
optional bounded scaffold pattern, owned schema and UI; local migrations use fresh fixtures
only. No real deployment or irreversible production effect is authorized here.


## Historical pre-review implementation handback — 2026-11-08

Source is stable for coordinator qualification and three BMAD reviews. The full
native/browser/package task stays unchecked. Detailed source/coverage/results and the
remaining exact command are in `apps/leave/docs/testing/e1-context-evidence.md`.
No further qualification process was started after coordinator ownership of the final run.

Canonical current own checks, bounded validated People HTTP and coherent Leave timezone
reads are implemented. Leave0003 enforces scoped references/nonoverlap/attribution/RLS;
protected fixture setup installs btree_gist. No draft or administration surface exists.
The optional api.leave-context.v1 requires entry; `--regenerate --adopt-leave-context`
permits only its exact additive pattern/contracts, preserves seeds and uses the existing
journal. Caught/killed recovery restores the exact entry owner. Owner UI uses current
execution leases and closed scoped variants, with no D1 existence/generation claim.

New OpenAPI discriminator tags are required and synchronized with generated types;
response preparation stays inside the ten-second budget. Host-dependent localtime and
posixrules are rejected. Explicit child umask022 fixes credential-free package root-mode
transfer while the fixture parent stays private0700. Generated ignore files were not
hand-edited; isolated packaging owns their rewrite. Additional rendered setup/denial
checks are included in the final helper and remain to be run by the coordinator.

The private frame retains `atdd-observations.json`, two host-timezone RED failures and
one schema RED failure, `context-schema-green.log` (67 passes), `context-client-final.log`
(5 passes), `generator-context.log` (4 passes), and `coordinator-final-tests.json`
(112 API/42 builder passes before the discriminator repair). The later focused67-test
boundary verifies that repair. Leave type-check and public regeneration passed after
synchronization. Coordinator composition verification passed separately.

`attempt-outcomes.json` indexes all retained nonpass/interruption/cleanup receipts.
Individual native HTTP/configuration/RLS/constraint and maintained/fresh browser results
passed. Retry5 local target0 package verification/imports passed before interruption.
9IC completed both targets' then-current API/web/types/build and native checks before
interruption in browser phase. Exact providers stopped255; incomplete carriers and
host process/shutdown uncertainty are explicit. Sandbox-local process absence and an
unknown handle do not prove cleanup. No full proof or graceful interruption recovery is
claimed. Coordinator owns the remaining complete source-bound run and three reviews.

Generic builder reconstructed preimages match root-before hashes. External HEADab3d667
is preserved PtS/Scribeswell user work. The c76b28e/Leave0002 packet stays unchanged;
a real Context rollout needs its own People/service/source/configuration/Leave0003
migration/recovery plan. Actual hosted/provider/device A1, Reference VERIFY, D1/D2 and
full E1 remain open. Scaffold: optional bounded composition; shared UI unchanged;
agent context: generated owner guidance; documentation updated; accepted ADRs unchanged.
Selected model/effort gpt-6.1-sol/high; actual backend model/usage unknown.

## Final review closure — 2026-11-08

All six separately triaged patches are repaired; no finding was deferred. Strict client
string enums, exact installer inventories and renewed own-read after manage denial have
focused regression coverage. Selected-Python timeout coverage proves SIGINT reaches
finally while the timeout remains a failure. Populated original-runtime employment RLS
and actual adjacent UTC repository reads passed on fresh PostgreSQL.

Coordinator post-repair suites:117 API and46 builder tests passed. Complete proof
`platform/deployment/.local/e1-context/proof-8cLqQD/proof.json` passed20commands,
71 API/entry and29 web tests per target,12native groups and12rendered browser checks.
All599captured source hashes match before/after/current bytes; runtime/migration images
passed for both targets.13shutdown observations are unforced; three stopped containers
exited0 without OOM/dead state and provider attachment exited0. Native supervisor records
no timeout, exit0 and reported cleanup. Stopped fixtures are retained, not deleted.
Exact receipts: private frame `coordinator-post-repair-tests.json`,
`coordinator-post-repair-consuming-terminal.json`, and
`coordinator-post-repair-container-states.json`. Earlier nonpass/interruption receipts
remain intact with their original cleanup uncertainty. The additional focused native
pytest source is bound separately in the coordinator receipt.

Context local implementation/review is complete; tracker moves to review. No commit,
push, production effect, hosted A1/provider/device or full-E1 acceptance is claimed.
Continue Choices then D1/D2/D3/D4/D5 under the existing automatic local authorization.
Selected implementation gpt-6.1-sol/high; actual backend model/cost and elapsed model
compute are unknown; local usage collection is observational only.
