---
title: 'Leave: open my draft with its editing choices'
type: feature
created: '2026-11-08'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-editor-opening.md'
  - '{project-root}/platform/docs/architecture/decisions/0066-composed-form-opening-data.md'
---

<frozen-after-approval reason="approved form-opening direction; concrete delivery scope awaits BMAD checkpoint">

## Intent

Compose draft/options opening and seed choices, removing repeated bookmarked
preparation. Prove actual editing readiness separately from automation overhead.

## Boundaries & Constraints

Preserve dirty work/index, preimages and D2-B evidence. Follow the owning contract and
ADR-0066; retain current authorization, ownership,
People/timezone meaning, input/default provenance, autosave and deadlines. Initial
failure uses whole-operation Retry; no partial editor or speculative fallback machinery.
No Access/People contract, pooling, migration, PtS, D3, submission or cache changes in
this first slice. No commit, push, publication or completed qualification freshness replay.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Open/start/resume/bookmarked active draft | One opening GET; prepare once; complete draft/context/options; no mount catalogue fetch; exact input and first-choice provenance. |
| Options outside first page, obsolete selection or missing timezone | Existing bounded/selected resolution and safe repair notices; preserve independent input; no GET mutation. |
| Initial required read fails / Retry | Safe whole-open failure; retry same authorized target; no partial response, replacement draft or start replay. |
| Denial, discarded/read-only/setup, stale account/scope/open | Existing guarded states; no leaked or resurrected metadata/input. |
| Refresh/pagination while edited / later save | Preserve unsaved edits; save independent of options retrieval; explicit Review alone deliberately replaces input. |
| Short/full load | Report browser readiness and runner time separately; retain original targets/windows and every nonpass. |

</frozen-after-approval>

## Code Map

- `apps/leave/api/{main,drafts,draft_choices,draft_context}.py`: compose authorized queries. RLS requires employment before draft lookup.
- `apps/leave/web/src/{api/leave,draft-controller,DraftContext,DraftEditor,DraftChoices,choices-controller}.ts*`: typed opening and seeded options; retain refresh/Review guards.
- `platform/builder-cli/{src,schema,templates/application/leave,tests}`: new opt-in layer; preserve predecessor templates/seeds.
- `platform/builder-cli/scripts/{leave-editor-browser.ts,leave-draft-read-observer*,prove-leave-draft-editor.mjs,leave_draft_editor_*}`: reuse tiered consumer and exact-source observations.

## Tasks & Acceptance

- [x] Contract/ADR0066/index: record convention and concrete design; preserve accepted predecessors.
- [x] API/tests/OpenAPI: RED/GREEN additive composed read, background summary, one preparation, strict bindings/errors and previous API compatibility.
- [x] Frontend/controller/component tests: RED/GREEN typed opening, seeded choices and matrix behavior; regenerate managed types.
- [x] Builder source/schema/new templates/tests: opt-in pattern/adoption; fresh/maintained parity, recovery and predecessor preservation.
- [x] Browser observer/helper/policy tests: actual DOM readiness versus delayed runner receipt; binding/rejection and route counts; no payload logging.
- [x] Harness/evidence: one declared preimage baseline/current/current short comparison, then ordinary full checkpoint; audit samples/sources/assets/exit/OOM and scoped successful cleanup. Full1000is a retained nonpass; qualification remains open.
- [x] Owner/builder docs and `apps/leave/docs/{activation-next-session.md,testing/e1-editor-opening-evidence.md}`: exact commands/results, requirement traces, five impact decisions and three BMAD reviews.

Given a customized editor recipe, when the new pattern is adopted, then regeneration
preserves owner seeds and qualified predecessor compositions.
Given matched load settings, when baseline/current are compared, then retain all outcomes
and demonstrate whether actual opening improves; fewer calls alone do not prove speed.

## Verification

Focused failures precede implementation; then affected owner/generation/type/build/API
checks and real maintained/fresh correctness. Use retained qualified tools/dependencies.
Keep short240/12/12 and full500/1000,120s/600s,2400saves/>=100Open/Close with existing
ceilings. Browser-native timing supplements runner acceptance; never subtract overhead
or pool percentiles. Record observer overhead, small-sample and stability limits.

Frame `.local/e1-editor-open/20261108T190348Z/`:1074preimages plus HEAD/index/dirty state.
No runtime edit/workload yet. Sol/high context-free dispatch; three reviews at coordinator
capability. Begin usage once after approval, report at completion. No root-test claim.

## Implementation Notes

Session boundary after user approval: implementation agent has not launched and runtime
source is unchanged. Resume existing step03 directly, preserving the frozen block,
1074preimages/index and prior D2-B evidence. Usage begin already ran once at
2026-11-08T19:45:47Z; no completion report yet. A new thread must disclose attribution
limits, not reset the marker or restart planning/approval.

2026-11-08: user approved and continued after re-reading the concrete spec. Frozen
block hash and exact approved preimage are retained in the delivery frame. Baseline
HEAD remains unchanged. Dispatch selects gpt-6.1-sol/high, context-free; actual model
metadata and duration/usage remain observations, not acceptance or billing evidence.
Usage begin ran once for this spec. No runtime changes before the handoff.

## Spec Change Log

## Review Triage Log

2026-11-08 implementation checkpoint: composed opening source, opt-in template/adoption,
managed schema/types and browser-native observer are implemented. Focused API17, web50,
observer13 and generation24 cases pass; owner/builder type checks pass. The unchanged
pre-change baseline short is proof-aOrW0p, with source-preimage and terminal observer
custody retained. Correctness setup nonpasses proof-FhVUfi (stale managed types after
sandboxed upstream generation failure) and proof-yo94AB (three-subject fixture versus
new twenty-subject assumption) are retained with causes. Corrected correctness, declared
current/current short arms, ordinary full checkpoint and coordinator reviews remain open.

2026-11-08 step03 closure: construction and behavioral verification recorded. Declared
baseline/current/current arms passed their short screens without consistent latency
improvement; all retained. Ordinary full proof-rZosb7 failed1000cadence/workload integrity
after a passing500window; exact1000phase511.501s/2025saves/102Open/Close, no rerun or
changed criteria, current both-scale qualification open. Independent source/raw/asset/
resource/exit audits pass. Post-full correctness proof-LLiMNK passes744source custody,
26native/18browser groups, including explicit Refresh-obsolete and actual restricted
concurrent-save snapshot positive/negative cases. Final seeded pagination coverage passes
8focused opening cases in maintained and fresh owners; no runtime delta after full.
Successful exact fixtures cleaned with receipts, failed/borrowed resources preserved.
Final evidence/matrix and five impact decisions are in the owning evidence document.
Three parent-owned formal BMAD reviews and final usage reporting remain pending.


2026-11-08 formal review triage (all three layers returned before triage):

| Finding | Verdict | Evidence and route |
| --- | --- | --- |
| Edge E1 — shell-test Chromium launch cleanup | medium | Verified Vite is spawned before Chromium launch outside try/finally; launch rejection leaves a live child and can hang verification. Route patch: enter cleanup before launch and always terminate Vite even if browser close fails. |
| Edge E2 — DOM-observer Chromium launch cleanup | medium | Verified HTTP server listens before Chromium launch outside try/finally; rejection leaves the listening handle open. Route patch: enter cleanup before launch and always close the server even if browser close fails. |
| Verification V1 — composed-response byte allowance | medium | Pre-verified regression gap:64KiB mutation passes52focused tests but rejects a valid82857-byte Unicode opening. Route patch: maximum-Unicode opening and exact192KiB-boundary tests in owning template, regenerate owner. |

Blind hunter returned no supported findings. Edge findings have independent reachable
resource-cleanup roots; all three findings are separate trivial patches, with no public
surface or spec change. No loopback, replan or qualification replay is required.


2026-11-08 review closure: E1/E2/V1 patched by retained Sol/high implementer. Parent
inspected the actual five-file test/manifest delta. Browser/observer14and maintained/
fresh opening10each pass; parent combined affected24pass0skip plus maintained
generation currency. Forced Chromium launch rejection produces expected2fail/exit1
in0.365s with no retained live server handle. Exact receipts/log hashes are retained.
All three findings resolved; no defer or loopback. Runtime source stays identical to
the audited full/correctness freeze, and no qualification arm was replayed. All tasks
and frozen matrix coverage complete for local implementation; current1000/both-scale
performance qualification remains open after the retained full nonpass. Original index,
HEAD, approval/preimages, failed/borrowed fixtures and23original services preserved.


2026-11-08 step05: local implementation/review complete; status done does not qualify
the failed1000/both-scale checkpoint. No deferred review findings; all three were
patched and targeted checks passed. User prohibition overrides generic staging/commit
steps: no staging, commit, push or publication. Original baseline/index remain exact.
Implementation dispatch used gpt-6.1-sol/high with no inherited context; reviews retained
coordinator capability. Actual model/effort metadata, billing and separate model-versus-
tool wait duration are not independently available here. The original begin marker
2026-11-08T19:45:47Z was never reset. Completion runs the existing local usage reader
once, without another begin; this resumed root thread cannot claim complete task
attribution across the handoff. Its generated observation records available coverage
and token/time metadata only, separate from acceptance and full invocation times.
