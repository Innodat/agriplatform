---
title: 'E1-D2-B: Edit, autosave, close and reopen my draft'
type: feature
created: '2026-11-08'
status: done
baseline_commit: ab3d667a5b83c192750128d5a809bedc0f753641
route: dispatch
review_loop_iteration: 0
story_key: 1-21-e1-d2-b-edit-autosave-close-and-reopen-my-draft
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md'
  - '{project-root}/apps/leave/docs/architecture/contracts/e1-draft-choice-resolution.md'
  - '{project-root}/apps/leave/docs/testing/e1-environment-and-dependencies.md'
  - '{project-root}/platform/EXPERIENCE.md'
  - '{project-root}/platform/DESIGN.md'
  - '{project-root}/services/access/CURRENT-ACCESS.md'
  - '{project-root}/services/access/CHECK-READER-BRIDGE.md'
  - '{project-root}/services/people/README.md'
---

<frozen-after-approval reason="approved D2-B acceptance; automatic local continuation authorized in handoff">

## Intent

Make the existing persisted draft editable, with truthful autosave and safe Close/reopen.
Implement the owning contract's concrete D2-B browser section and approved story1.21.

## Boundaries & Constraints

Preserve dirty work/index and qualified D1/D2-A templates/proofs. No commit/push,
publication, provider/grant mutation or completed qualification replay. Keep input-v1,
backend contracts and deadlines. No calculation, submission, discard or custom durable
browser recovery. D3/D4/D5 retain their dedicated journeys; task presentation prevents
uncoordinated workspace navigation. Local proof never implies hosted/provider/device
or full-E1 acceptance.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Created/resumed/direct draft; edit all modes, dates/hours/note and choices | Exact incomplete/inactive/Unicode/null input persists; only newly created explicit start permits first-choice default; definitive obsolete repair saves normally, outages preserve input. Bounds explain without truncation; locale never reinterprets. |
| Idle1s / continuous5s; later typing during save | Latest coalesced snapshot, one sequence; acknowledgement advances base revision without overwriting typing or falsely marking it saved. |
| Lost response, bounded recovery exhausted, further typing / Retry | Original immutable command; lookup first, ≤3lookups/1identical retry/15additional seconds. Inline Changes not saved / Retry; no competing operation, endless loop or command/target mismatch acceptance. |
| Close/Escape/mobile Back, saved/pending/in-flight/newer typing | Saved closes immediately; pending flushes and waits, then newer typing flushes. Failed exit alone asks Stay / Close anyway. Stored draft survives, no rollback/unsent survival promise; reopen exact current saved input and useful focus. |
| Concurrent revision, closed draft, read-only/setup/auth/access change, late scoped response | Pause writes, retain authorized edits, explicit Review saved draft/current read or Back; no silent merge/revision retry/recreation. Denial removes protected content; stale response cannot cross scope. |
| Keyboard, calendar/typed range, multiple errors, responsive resize/zoom | Associated labels/errors, useful validation focus/summary, one-day equal dates, no swapping/zero; reachable actions, stable values/focus, desktop modal versus narrow page, meaningful announcements. |

</frozen-after-approval>

## Code Map

- `apps/leave/web/src/DraftContext.tsx`, `draft-controller.ts`, `MyLeave.tsx`:
  current read-only detail/start/navigation host; carry matching created disposition.
- `DraftChoices.tsx`, `draft-input.ts`, `choice-selection.ts`, `choices-controller.ts`:
  reuse controlled input and authoritative repair; codepoint bounds differ from maxlength.
- `src/api/leave.ts`, `leave-session.ts`, `auth/lifecycle.ts`: existing save/outcome/read,
  strict DTOs and execution leases; no backend/API expansion required.
- `platform/builder-cli/src/{leave-renderer,recipe,generate,scaffold-install}.ts`,
  schemas and `tests/leave-draft-input-generation.test.mjs`: additive seed adoption.
- `scripts/leave_drafts_native_fixture.py`, `leave_draft_input_native_fixture.py`:
  real isolated startup/custody patterns. Add D2-B proof without replaying their suites.
- `services/access/tests/qualify_current_session.py`: bounded optional synthetic
  provider CPU and DB-pool allocation for D2-B fixtures; preserve its
  existing one-CPU default and omitted pool settings. No provider/product authorization contract changes. Capture exact
  resource limits and current-machine observations in portable proof evidence. D2-B selects
  explicit20-open/20-idle Auth pooling at one CPU/256MiB; helper defaults remain unchanged.
- `scripts/leave-draft-cadence.{mjs,d.mts,test.mjs}`, `leave_draft_editor_reuse_fixture.py`,
  `leave-editor-setup-browser.ts`, `leave_draft_editor_frontend.py`,
  `leave-draft-ack-observer.{mjs,test.mjs}`,
  `leave-draft-read-observer.{mjs,d.mts,test.mjs}`: production build/preview, guarded actual
  controller-acceptance witness, source-bound absolute phased workload and lean
  retained-fixture diagnostics, with no repeated selected-tool/image qualification.
- `platform/ui-business/src`: shared task/date/status/exit components absent;
  introduce proven neutral controls, keep Leave's save algorithm application-owned.
- Backend performance investigation: current owned Leave Access/People clients,
  People's Access client and Access provider/current-session adapters construct
  HTTPX clients per request. The profiled retained-fixture comparison is recorded in
  `.local/e1-d2-b/20261108T101906Z/joint-tls-matched-profile-observation.json` and its
  two independent terminal audits. Original verified client setup costs about15–19ms
  per construction versus0.15–0.21ms with the exact default verified TLS context reused.
  The original baseline hits genuine503s; the bounded reuse probe completes, without
  establishing full qualification. Its wrapper also optimizes the fixture-only Auth
  CORS proxy; distinguish that cost. Before selecting product changes, record exact
  owner/template impact, preserve predecessor templates and generated-file ownership,
  capture new shared-service preimages, and retain verification/current-authority,
  per-call credentials, response bounds, request/recovery deadlines and transaction
  boundaries. No global runtime monkeypatch, authority/session/result cache or
  broad connection-pooling refactor is authorized by this evidence.
  Selected narrow correction: module-owned exact HTTPX verified TLS contexts at
  Leave `api/access_client.py` and `api/people_client.py`, People `access_client.py`,
  Access `current_session_native.py` and `studies_identity.py`. Preserve existing
  trust-environment behavior: True at `studies_identity.live_account`, False at the
  other four sites. Keep a fresh bounded HTTP client per request and every existing
  header/current-provider/capability/response/error check. Add D2-B-only Leave API
  seed variants in the renderer; do not alter the22qualified predecessor templates
  or generated `outbound_http.py`. The fixture-only Auth CORS proxy gets its own
  exact False context, separately disclosed from product changes. Deployment reads
  trust configuration at process start; certificate/configuration updates require
  the normal controlled process replacement. No new runtime dependency or module.
  Shared-service preimages are preserved in `backend-context-preimages.json`; session
  source baseline now560files after owner-documentation preimages; the three shared
  implementation hashes match the earlier0YM proof.

## Tasks & Acceptance

- [x] Short development regression (latest user priority, 2026-11-08): implement a distinct
  `--short-regression` path through the D2-B driver/browser and retained-fixture helper,
  with focused executable policy/receipt guards. Default full qualification remains
  unchanged: both500/1000,120s warmup/600s measurement,2400save acknowledgements and
  at least100Open/Close samples per scale; no profiling or baseline sources allowed.
  Short path uses one500employee/100000outcome retained synthetic fixture,20distinct
  real freshly issued sessions, production assets from current maintained/fresh sources,
  all20contexts100ms/10Mbps shaped, absolute250ms phases and unchanged5s/editor offers.
  Candidate30s warmup/60s measurement yields120warmup offers/240measured offers and
  12Open/Close journeys at ordinary sampling; enforce complete unique memberships,
  no missed/coalesced/pending offers and existing save2s/Open3s/Close3s p95 targets.
  Declare12journeys a coarse screen, not a reliable p95/p99 or stability qualification.
  Report actual windows, setup/total wall time, distributions/sample counts, raw failures,
  source/assets/environment/provider identity and unforced terminal exit/OOM evidence.
  Reuse qualified dependencies/toolchain and prepared fixture without requalification;
  generate current fresh sources into new proof-owned output and reuse dependencies,
  never modify retained source targets or ordinary maintained source for calibration.
  Add an explicit short-only slow-baseline option overlaying exact preserved pre-TLS
  five owner modules (including both Leave owners) into isolated proof-owned copies,
  with expected hash validation and source manifest; preserve every current check,
  request lifetime/trust-env/deadline. Both current and baseline short runs are unprofiled.
  Reject incompatible flags rather than silently selecting another mode; short success
  always leaves performance_qualified=false. Run matched slow/current calibration using
  the same fixture/settings, at least two current attempts and one baseline attempt;
  keep real nonpasses and report variability/order/history limitations. Do not optimize
  the fixture-only proxy differently between comparison arms. Choose and document the
  tier policy using these observations, preserving focused checks on edits and full
  qualification at performance-sensitive/release checkpoints. Update evidence/handoff.
  Scaffold impact: proof tooling only, no new runtime pattern; shared UI/agent context/
  ADR impact none; document tier commands and remaining full/review gates.

- [x] `web/scripts/test-draft-editor.mjs`: record focused RED; test every matrix row's
  controller/scheduling branch with controllable clock/leases/deferred responses.
- [x] `web/src/{draft-editor-controller.ts,DraftEditor.tsx,DraftContext.tsx,draft-controller.ts}`:
  implement immutable save/recovery, explicit current-state review, first-choice provenance
  and editor integration; preserve scoped start semantics. Repair the demonstrated
  first-catalogue cancellation hole: coalesce unrelated early edits into one fresh
  latest-generation read after250ms idle, keep stale response guards, preserve established
  catalogue without per-edit reads, and leave actual outages on explicit Retry.
  Prove the actual mounted component RED/GREEN and both real owner browser journeys.
  Reset the first-dirty scheduling window when input returns exactly to acknowledged
  state with no immutable pending command; later edits must receive a fresh1second idle
  window. Prove RED/GREEN under a controlled clock. Known editor denial must clear
  retained MyLeave draft metadata/actions as well as form input; opened.background
  must not repopulate it. Keep denial task/Back and restore background only after a
  fresh authorized context succeeds. Prove actual mounted stale-response/rerender and
  pending/fresh-context transitions, plus actual403metadata browser evidence.
- [x] `platform/ui-business/src`, `web/src/styles.css`: prove neutral task/date/status/exit
  presentation and integrate all fields, accessible validation, focus and viewport behavior.
  Keep shared close/back labels neutral by default with app-owned accessible overrides.
- [x] `platform/builder-cli/{src,schema,templates,tests}`, `apps/leave.scaffold.json`:
  optional editor pattern/exact `--adopt-leave-draft-editor`, managed-output adoption,
  preserved owner seeds, caught/killed recovery and maintained/fresh parity. Review
  predecessor recipe derivations to avoid invalid later-pattern dependencies.
- [x] `platform/builder-cli/scripts/{prove-leave-draft-editor.mjs,leave_draft_editor_native_fixture.py,leave-editor-browser.ts}`:
  source-bound real maintained/fresh TypeScript browser matrix and performance qualification.
  Implement the five-site verified TLS-context correction selected in the Code Map
  after focused RED evidence. Prove exact default CA/protocol/hostname verification,
  existing True/False trust-environment semantics, fresh per-request clients and
  credentials/current-authority calls, redirect/response bounds, deadlines and
  cancellation. Include real local HTTPS trust/hostname rejection cases and imports
  of exact changed source with retained qualified production dependencies; record
  payload/source identities rather than repeating completed packaging for freshness.
  Reconcile D2-B-only API template parity, unchanged predecessor templates, shared
  service/scaffold/docs impacts and current normal (unprofiled) full qualification.
  Characterize observed latency with probe-only HTTP spans, exact verified TLS-context
  reuse, isolated provider-resource comparison and observed Auth DB-connection churn
  before choosing any product fix. Prove the explicit bounded pool20 consumer setting;
  record actual warmup/cadence and retain unchanged qualification ceilings.
  Offer each editor input every5seconds at absolute250ms-separated phases (about4/s),
  with120-second minimum warmup and600-second measurement at both scales. Record
  offered/actual starts, late/missed slots, unique operation/offer membership, in-window
  acknowledgements and separate drain/completion throughput. Use ceil/rechecked monotonic
  waits so early/fractional timer wakeups cannot dispatch early or shorten minimum
  windows; retain a focused early-wakeup RED/GREEN characterization. Refuse full qualification
  for missing/duplicate offers/operations/acknowledgements or cadence failures. Preserve
  synchronized-burst degradation as a separate observed load shape.
  Time browser setup steps separately. Workload-only contexts may reuse their own
  freshly issued real fixture sessions to avoid duplicate password sign-ins/reloads;
  preserve current protected API checks, distinct accounts and fresh browser sign-in
  correctness/auth journeys. Use bounded parallel setup and shared prepared diagnostic
  phases where appropriate; no mocked authority or shortened qualification windows.
  Build exact maintained/fresh production assets once per owner and current public
  fixture configuration; serve through qualified Vite preview with real same-origin
  API proxy, actual Auth/Directory origins and four-origin CORS. Verify absence of
  public source maps and retain asset hashes/build time. Prepare all20 genuine-session
  workload contexts unshaped, four at a time, and apply100ms/10Mbps to all20 before
  warmup. Record a separate shaped cold production load and actual20-context setup
  walltime; retained real password/correctness journeys remain separate. Never add a
  synthetic startup delay to measured Open/Save/Close. Causal setup evidence must
  distinguish warmed server/fresh browser cache/warm reload and resource bytes.
  Measure save acceptance at the unchanged controller's frozen acknowledged snapshot
  clone after operation/target/revision/current-lease guards, including newer typing
  while Saving remains visible. Characterize source binding, rejected responses and
  disposal/stale lease, and preserve native clone behavior/options. Do not treat body
  EOS alone or a settled Saved label as proof of current-operation acceptance.
  Classify Open superseding a pending background context read only from actual completed
  click capture/handler/bubble intent, synchronous same-intent abort and replacement
  read200/EOS/new-task UI. Retain raw events; all incomplete/unconfirmed cases fail.
  Characterize actual browser event order plus disposal/propagation-timeout rejection.
  For completed background context cleanup, bind the actual unchanged controller call
  to its exact fetch attempt and require its validated/current guarded publication.
  Use an exact-site fail-closed proof-only transform, synchronous exception-isolated
  observation with no Promise/signal/result or scheduling changes. Record original
  input/output/transform hashes and raw attempts. Reject prebody, non200, invalid DTO,
  wrong organization, stale lease and disposed/unconfirmed completion in actual client/
  controller and Chromium characterization. Disclose production-mode observation
  instrumentation and included/unmeasured overhead; do not claim byte-identical release
  assets or retrospectively promote an earlier unconfirmed failure.
  Reuse selected tools; retain failures; inspect exit/OOM/images and clean successful
  synthetic fixtures/duplicate bundles after independent verification.
- [x] `apps/leave/docs/testing/e1-d2-b-evidence.md`, acceptance map, owner/scaffold docs,
  generated guidance and tracker: exact commands/results/traceability and all five impacts.

Given maintained/fresh owners and real isolated services, when the new proof executes,
then all six matrix rows have passing executed cases and source custody agrees. Given
both agreed scale fixtures, when measured under the environment contract, then report
actual distributions/throughput/failures against open≤3s/save≤2s/Close≤3s p95 targets;
investigate misses. Actual device/human/provider qualification stays explicitly separate.

## Implementation Notes


Full-proof continuation observation,2026-11-08: proof-HC0sjm passes18preliminaries,
41tests/owner and16current browser groups;500warmup480 and measurement2400unique
operations/acknowledgements complete over120.0203/601.9295s. No full pass: one raw
GETdraft_context200completed-body cleanup abort occurs about22ms BEFORE the next
Open, without an active Open intent. The existing post-body read witness only marks
reads dispatched during Open; the same-intent pre-body classifier correctly refuses
this different case. Preserve full nonpass/source/terminal evidence in
`short-regression/full-1-nonpass-audit.json`;1000scale did not run. Before another
full attempt, characterize the actual unchanged controller/client/background read
completion in Chromium and implement the narrow evidence correction with focused
RED/GREEN. Require source-bound validated/current authorized context completion or
an equally strong demonstrated lifecycle witness;200/EOS alone, retained background
heading, elapsed waits or a later unrelated success are insufficient. Keep every raw
event and fail pre-body, non200, malformed/rejected, stale/disposed/unconfirmed cases.
No product/backend change or timing/target/window/sample relaxation is authorized by
this observer evidence. Return after focused proof/readiness; coordinator audits then
runs short regression before deciding the next full checkpoint. Three formal reviews
remain pending until step03acceptance evidence is complete.

Continuation division, 2026-11-08: the implementation handoff prepares and verifies
the new short path with focused failing/passing cases, then returns for coordinator
inspection before heavy execution. The coordinator runs matched calibration and any
full qualification after a source freeze, updates the handoff/evidence and performs
independent consuming audit. No concurrent workload runs or source edits during frozen
measurements. The existing full workload and three story reviews remain separate gates.

Readiness reconciled against approved story1.21, reviewed D1/D2-A and the new owning
contract section. No product intent gaps or irreversible local effects. Broad cohesive
browser/shared-UI/scaffold/proof footprint uses dispatch. Existing automatic local
approval covers this concrete spec; preserve scope and all acceptance gates. Coordinator
loaded valid Epic1 cache and completed predecessor continuity. Selected implementation:
`gpt-6.1-sol`, effort `high`; actual/usage observations pending.

Coordinator observed focused RED before the controller existed, then independently
verified159 affected Leave tests,18generation/schema/adoption cases and shared UI
type-check. Maintained public generator `--check` passes. Maintained/fresh actual
browser correctness passes14groups; full performance remains pending. Two fixture/
observer issues are characterized: People correctly rejects direct protected fixture
INSERTs, repaired through owned commands; Chromium post-body cleanup can emit a raw
ERR_ABORTED after a valid200 and same-operation Draft saved. Strict same-attempt
observation preserves these separately and still fails unconfirmed operations.
No product deadline or performance target changed. See owning D2-B evidence and the
frame's independent receipts; original nonpasses remain. Three verified successful
disposable fixtures have been cleaned explicitly; all23original services remain.

## Spec Change Log

2026-11-08 continuation: user prioritizes tiered feedback. Added a distinct short
regression and matched calibration task outside frozen acceptance. Full both-scale
windows, sample floors, latency/authority/deadline requirements remain unchanged.
Focused RED/GREEN fixes observation arithmetic at fractional monotonic starts and
excludes unused hidden production-package payload copies from short setup. Existing
source preimages and every nonpass remain. BMAD dispatch continues with Sol/high;
implementation focus results are21harness and6helper tests, with consuming calibration
owned by the coordinator. No new scaffold runtime/shared UI/agent-context/ADR change.

## Review Triage Log


Review round1 (all three inherited-capability context-free layers completed before triage).
Blind hunter reports no supported findings; exact reports are retained under the session
`short-regression/reviews/`. Every finding is individually classified below; no grouping
or omission. All four have distinct root causes and route to patch.

| Finding | Verdict | Evidence and consequence | Route |
| --- | --- | --- | --- |
| V1 forward Tab regression gap | medium | Pre-verified gap: actual TaskSurface forward-wrap branch is unexercised; the matrix tests only reverse Tab/pointer confirmation. Removing the branch would leave current assertions passing while ordinary keyboard containment regresses. Add exact editor/confirmation boundary assertions. | patch — fixed and verified |
| E1 Review remains busy after invalidation | medium | Actual controller characterization starts Review, receives local protected authentication failure (which keeps the editor mounted), then the current-response guard returns without clearing reviewing. A second explicit Review issues no read and stays disabled. Global Auth transitions normally remount Workspace, but this local protected-failure path does not. Clear review-busy state when that bounded execution settles; retain current/scope publication guards. | patch — fixed and verified |
| E2 native calendar clear discarded | medium | Actual compiled DateEntry handler receives an empty native date value and never calls the controlled onChange callback, so the prior saved date is restored. This is an ordinary reachable clear action; propagate empty input without parsing/reinterpreting it. | patch — fixed and verified |
| E3 context cleanup bypasses required source witness | medium | Read observer has a generic EOS/abort/UI fallback that admits draft_context and its UI marker loop includes that route without requiring accepted current context. Newly opened task UI is insufficient proof for that background read. Restrict generic UI cleanup to its demonstrated draft_read/choices routes; context must use exact completed acceptance or same-intent prebody supersession. Retained full2has zero generic context exemptions: all3completed contexts already have dedicated witnesses, so no retrospective promotion/invalidation is inferred. | patch — fixed and verified |

[Coordinator characterization](../../.local/e1-d2-b/20261108T101906Z/short-regression/reviews/triage-characterization.json)
records E1's stuck reviewing/read count and E2's missing callback. Existing full2raw
classifications independently show1791save,234superseded context,129choices/125draft
UI-cleanup and3dedicated context cleanups. No deferred or intent/spec-gap finding.

## Verification

Use selected Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1. Selected tools remain at
`platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload`;
Python owner environment `apps/leave/api/.venv`. No qualification freshness replay.
Run focused editor tests, affected choices/drafts/input/auth suites, generator tests,
shared UI type-check, owner type-check/build/API check, then new consuming proof.
Session frame/preimages: `.local/e1-d2-b/20261108T101906Z/` (560 files including the
hidden managed generation manifest, provider-helper and new shared-owner preimages, baseline
`ab3d667a5b83c192750128d5a809bedc0f753641`). Preserve unrelated source/index; build review
diff against these preimages, including new files. Initial free Linux849.6GB/Windows31.3GB;
recheck before disk-intensive proof. Do not modify embedded NULs in unrelated ENV history.


Focused five-site transport correction readiness — 2026-11-08: actual HTTPS15/15,
Leave121/121, People21/21 and Access191/191 affected tests pass. Retained production
interpreter/dependency imports pass for exact current sources at all five sites;
this is read-only current-source overlay evidence, not a retained-image freshness
claim. Generation/adoption/recovery/schema5/5 and maintained generator --check pass;
all71 inventoried predecessor template files remain unchanged. Exact commands/logs,
source identities and pending consuming gates are in the D2-B evidence and session
`verified-tls-source-freeze.json`. No workload started during this bounded correction;
full both-scale performance, independent review and cleanup remain pending.


Coordinator step03closure checkpoint,2026-11-08: final corrected short A/B/A has two
current240/12/12passes(134.09/140.37s) and one slow41/2/2partial NONPASS(95.12s).
Actual observer RED/GREEN and two-owner production-mode smoke pass26harness/6helper
cases and strict TS. Ordinary full proof-sch8Fd passes19commands/18browser groups,
41focused cases per owner, both500/1000windows with2400saves/120Open/120Close each,
602.1839/602.9071s measurement and120.0013/120.2591s warmup. Independent full/context/
resource/matrix audits verify726before/after/current source hashes, exact memberships,
raw1791postack/234superseded/254UI-read/3current-context cleanup witnesses, unforced
exit/provider0/noOOM and original23services/index unchanged. p95save/Open/Close=
1416/2554/1733ms and1550/2975/2066ms;1000Open only25ms below ceiling. All6frozen
matrix rows have executed focused/browser witnesses. No long-soak/headroom claim.
Final instrumented production-mode assets disclose transform/input/output hashes and
included unmeasured overhead, not byte-identical release assets. Earlier full failure
is retained, with exact next-edit preimages, never retrospectively promoted. Evidence
and handoff record all samples/limits and remaining three reviews/cleanup. Full command
1834.38monotonic seconds is not the complete development cycle. No toolchain/predecessor
freshness qualification, commit/push/publication. Short tier impacts remain proof tools/
docs only; existing full-story scaffold/shared UI/generated context impacts are updated;
existing ADRs suffice. All implementation tasks are verified, formal reviews next.


Final local closure — 2026-11-08: all three reviews completed; V1/E1/E2/E3 each
fixed and verified, none deferred. Immediate source preimages and seven targeted
RED/GREEN cases are in `short-regression/review-fixes/readiness.json`. Current consuming
correctness passes 19 commands, 44 web tests each and 16 browser groups. Two current
short attempts retain all 240/12/12 samples: NONPASS Close p95 3436 ms, then one
predeclared repeat PASS with Open p95 2993 ms. No threshold relaxation, excluded sample,
pooled percentile or further retry. These show the limits of 12=max tail screening.
The separately passed full TLS checkpoint has exact historical custody through eight
immediate review preimages; two new UI tests were absent before. Full raw witnesses
also pass the stricter context rule. Backend/load/windows/ceilings are unchanged;
current-source full qualification is not silently asserted. Full500had one3321msClose
among120withp95=1733;1000Openp95=2975, so no headroom/soak claim. Evidence top-level
closure records all distributions, invocation costs, limitations, exact commands and
receipts. Catalogue metadata is qualified only for the local editor scope; final
catalogue/generation checks pass in two files. Successful full2/current-correctness
resources are scoped-cleaned after audits; all failed evidence, source/images/preimages
and unrelated services/index remain. Finalization-only changes have terminal preimages.
Frozen acceptance block is unchanged. Five impact decisions are recorded: owner seeds/
managed tests and neutral shared UI updated; agent context/ADRs unchanged; docs updated.
Spec done and Leave tracker review are local delivery states, not hosted/full-E1
acceptance. Step05 commit instruction is overridden by the explicit user prohibition:
no commit, push or publication. Usage reports once after normal closure.
