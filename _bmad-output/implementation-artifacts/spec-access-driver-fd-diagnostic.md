---
title: 'Bounded driver-import descriptor diagnostic'
type: 'chore'
created: '2026-11-19'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '.local/e1-access-driver-fd-diagnostic/20261119T053643Z/readiness.md'
---

<frozen-after-approval reason="normal-readiness implementation authorized; new native diagnostic needs separate explicit approval">

## Intent

R49 failed before connection acquisition because its FD maps differed, but the receipt omitted the difference. Implement a new isolated diagnostic-only candidate in `.local/e1-access-driver-fd-diagnostic/20261119T053643Z` that retains bounded safe before/after evidence before the same raw equality guard. Prepare a reviewed source-bound one-shot proposal; execute no native code now.

## Boundaries & Constraints

**Always:** preserve baseline location, initial0/1/2 contract, inventory/driver construction, one raw sampling call at each existing boundary and original raw equality guard. Emit scope explicitly as driver-FD eligibility observation only. Mismatch remains selected_context_mismatch/nonpass. Record FD numbers and recognized kernel identities; common receipt-local tokens identify opaque targets without raw paths or hashes. Cap each map16 entries, retain total counts and explicit overflow. Host validates the paired schema/source/nonce/context independently. Preserve fixed safe diagnostics, stop handling, custody/security/atomic single-use approval,180s whole-attempt and receipt/exit/elapsed reconciliation.

**Never:** selector/fixture/process/TCP/connect_start/caller-close/SQL or connection-row entry in diagnostic mode, even on equal maps. Never shift baseline, close unknown descriptors, relax equality, infer a library cause, native timing or full connection acceptance. No actual driver/native import or OS proof resources during tests. No old proof/test/qualification replay, source mutation or packet retry. No app/runtime/deployment/schema/sharedUI/scaffold/agent-context/ADR changes.

## I/O & Edge-Case Matrix

| Input/state | Expected evidence/control |
| --- | --- |
| Equal baseline/post maps | Two bounded observations, exact raw equality, diagnostic-only pass; no selector/fixture/connection admission. |
| Added/removed/remapped descriptor | Exact FD difference retained before original nonpass; no later admission or hidden new sample. |
| Opaque sensitive target, repeated target or changed target | No raw path/error/hash in output; stable common opaque IDs preserve cross-map identity. |
| More than16 entries, malformed projection input or receipt | Bounded explicit overflow or fixed nonpass, never truncated evidence presented as complete. |
| Interrupted setup, missing context/observation, unrelated full-matrix receipt or contradictory diagnostic outcome | Refuse diagnostic credit, preserve original fault and safe evidence; no native effect in portable tests. |

</frozen-after-approval>

## Code Map

- Frame `readiness.md` and copied `source-readiness.md`: actual R49 source screen, limits and new diagnostic scope.
- Copied R48 `partial_native.py`: `native_result`, two `ops.descriptors()` boundaries, selected_context/driver inventory/PsycopgDriver; preserve import/environment and raw guard.
- Copied `partial_launch.py`: source packet, SourceNames/mount, one-shot supervision/cleanup and receipt verifier. Replace connection-matrix acceptance with strict diagnostic-only acceptance; no old executable entry.
- Copied controller/wire/inventory/emptyconfig stay byte-identical; selected runtime/image reused.

## Tasks & Acceptance

- [x] `partial_native.py` — bounded paired projection before unchanged guard, diagnostic scope, return before all downstream acquisition and remove fixture CLI entry.
- [x] `partial_launch.py` — bind diagnostic source and accept only complete safe diagnostic observations; keep source/nonce/runtime/profile/180s guards.
- [x] `test_fd_diagnostic.py` — new inert acceptance RED and focused TDD for every matrix row; preserve exact preimages/logs and first-pass distinctions. No old test discovery.
- [x] `verification.md` — requirement-to-test map, exact source hashes/commands/chronology, both system3.12 and selected3.15 `-I -B` results.

Given parent checks and3 BMAD reviews close, parent prepares final packet/proposal before requesting explicit native approval. No actual native success is claimed. Parent owns packet/native-source/current docs/usage/custody; implementer owns new code/tests/evidence and appended implementation notes only. Do not touch copied controller/wire/inventory, R48/R49 or git HEAD/index.

## Implementation Notes

Source-ready isolated observation correction; no intent gaps/irreversible actions. Dispatch for coupled native/host diagnostic contract and eligibility ownership. Retained user settings GPT6.2Sol/High implementer and Astra/High reviews; routing unknown. No separate implementation permission checkpoint. No commit/push.

Implementation handoff, 2026-11-19. The native entry now emits bounded paired FD evidence before the original raw comparison and ends at diagnostic eligibility. The host validates source, nonce, selected context and observation before persisting the pair, and marks overflow as incomplete. The 23 inert cases passed on system Python 3.12.3 and retained Python 3.15.0 with `-I -B`. R49's descriptor difference remains unknown and Leave acquisition stays held. [Implementation verification](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/verification.md).

Implementer selection was GPT-6.2 Sol/High. Provider routing and token usage were unavailable to the implementer. Observed source work covered 05:39:02–05:45:36 UTC, before handoff evidence writing. Each final inert suite reported 0.010 s. One host edit-script parse error was corrected before its first behavioral pass. Human time and billing are unknown.

## Verification

Run only `test_fd_diagnostic.py` in the new frame on both interpreters with bytecode disabled. All adapters/inventory/driver/descriptor/signal operations are inert doubles. Parent checks exact sampling and no admission after either outcome, strict redaction/bounds and receipt consistency. Native record remains a separately approved future action.

Parent23 inert cases pass on both interpreters; all matrix rows executed. Read complete new native diagnostic, host changes/typed validator and new tests; copied non-owned files unchanged. Actual diagnostic imports/FD maps remain unobserved. Independent review open.

## Review Triage Log

- FD-B1 — medium / patch — Expected descriptor mismatch is credited complete before post-run source custody check; mismatch raises first and skips verify_after.
- FD-B2 — medium / patch — Lost Docker start reply plus observed exited nonpass causes force removal/false forced termination instead of retaining stopped failed fixture.
- FD-E1 — medium / patch — Same demonstrated post-execution custody root as FD-B1.
- FD-E2 — medium / patch — Arbitrary malformed Docker timestamp text is persisted before syntax validation; allow valid zero metadata only for unstarted cases.
- FD-E3 — medium / patch — Malformed partial bindings/extra fields can be attributed as native fault although full schema validation rejects the receipt.
- FD-V1 — medium / patch — Preverified: no native opaque-pair JSON roundtrip through actual host logs; reset common identity set can regress unnoticed.
- FD-V2 — medium / patch — Preverified: CLI mismatch exit1 not tested; unconditional return0 can pass current native and host tests.
- FD-V3 — medium / patch — log_bytes set before assessment makes interruption skip recovery reread, losing still-available paired receipt.

All3 layers returned before triage.8 findings/7 roots,0 deferred. Source confirms mismatch custody/terminal retention/assessment gaps; malformed timestamp and receipt cases violate safe evidence contract. Verification gaps accepted as filed. Direct corrections to private controls/tests; frozen intent unchanged.

User pause checkpoint: user instructed “please pause when you find a gap”. Paused after first review repair source freeze, before parent full verification/closure. Implementer reports12 focused passes both interpreters; parent has not verified new sources. R49 descriptor cause remains unknown. See local user-pause-checkpoint.json. Preserve in-review status; resume only on user direction and pause before repairing newly found gaps.

User resumed with “ok, please resume”. Frozen repair identities matched checkpoint. Parent31 new-frame inert cases pass on both interpreters; no new gap in these checks. Closure reviews next; pause on newly found gaps before repair/progression. No native authority.

User-directed pause after resumed closure review: all3 layers reported new gaps FD-C1 (created→running recovery race), FD-C2 (timestamp validation blocks diagnostic logs), FD-C3 (lost kill reply omits attempted/unresolved termination). Reports preserved in local closure-review-reported-gaps.json. Parent31 inert tests pass both interpreters. Source unchanged; no repairs or native work. Closure remains open and triage/repair awaits user direction.

User “next” authorizes repair of the three already disclosed closure gaps. All3 review layers had returned. Triage: FD-C1 medium/patch (created→running transition bypasses both stop and pending-start fence); FD-C2 medium/patch (timestamp parser prevents independent safe log assessment); FD-C3 medium/patch (termination outcome recorded only after effect reply, losing attempted/unresolved state).3 findings/3 roots,0 deferred. Preserve first failure, exact container identity and original deadlines. Pause on new gaps before further repair; native remains unapproved.

Paused again under user pause-on-gap instruction after authorized FD-C1/C2/C3 repairs and parent35 passes on both interpreters. Closure reported FD-D1 (final pre-removal inspection observes exit but result is discarded) and FD-D2 (missing exit/OOM metadata raises KeyError and skips receipt recovery). No repair of these reports. Verification reviewer interrupted; closure incomplete and findings not fully triaged. See local closure-review-round-3-reported-gaps.json/user-pause-checkpoint.json. No native authority or new native execution.

User next resumed FD-D1/FD-D2. Source matched35-test checkpoint; interrupted verification layer was completed before triage/repair and reported FD-D3: lost force-remove reply with same container still present/running lacks inert coverage. Paused at that additional gap before repairing any of FD-D1/D2/D3. All3 layers now returned. No new test/native execution; source unchanged. See current user-pause-checkpoint.json and closure-review-round-3-reported-gaps.json.

User resume authorizes FD-D1/D2/D3 repair after all3 layers returned. Triage: FD-D1 medium/patch (final identity inspection result discarded before force removal); FD-D2 medium/patch (missing stopped-state exit/OOM fields throw KeyError instead of typed metadata nonpass and bypass receipt recovery); FD-D3 medium/patch (preverified missing retained/running branch coverage after lost force-remove reply).3 findings/3 roots,0 deferred. Private controls/tests only; frozen intent unchanged. Pause on new gaps before further repair.

Parent verification after FD-D1/D2/D3 repair:38 current-frame inert tests pass on both interpreters; source/copy identities verified, no new gap in these checks. Closure next. No native execution/approval.

Paused after FD-D1/D2/D3 repair and parent38 passes: closure reported FD-R4-1 (final inspection running still force-removes without terminal/receipt recovery) and FD-R4-2 (missing final lifecycle fields fall through to removal). No repair; verification reviewer interrupted under user pause-on-gap preference. Closure incomplete; reports not fully triaged. See local closure-review-round-4-reported-gaps.json/user-pause-checkpoint.json. Source frozen; no native execution.

User next resumed FD-R4-1/R4-2. Before triage/repair, interrupted verification completed and reported FD-R4-3: actual acknowledged force-remove with same-ID still listed lacks coverage of the existing absence assertion. Paused before any repair of these3 reports. All3 layers now returned. Source unchanged at38-case parent checkpoint; no new test/native execution. Current reports/pause checkpoint retained.

Fresh session authorized FD-R4-1/2/3 repairs after all3 layers returned. Triage: FD-R4-1 medium/patch (final running lifecycle must enter existing stop and receipt recovery), FD-R4-2 medium/patch (missing final lifecycle must be explicitly unresolved and cannot authorize removal), FD-R4-3 medium/patch (preverified missing acknowledged-removal/still-present coverage).3 findings/3 roots,0 deferred. Focused RED has4 behavioral failures; R4-3 adds first-pass coverage. Parent41 R50 inert tests pass on both interpreters. Native source unchanged, no native authority/execution or old replay. Closure reviews next; pause immediately on a new gap. Evidence: local continuations/20261119T085532Z/verification.json.

Fresh-session closure paused immediately on NEW FD-R5-1 (stale created terminal evidence after failed stop and running reinspection) and FD-R5-2 (bound driver-identity fault without required inventory/context). Blind and Edge returned; Verification interrupted and incomplete. No triage/repair or further tests after notification. Source frozen at41 parent inert passes each interpreter. Native remains unapproved; Leave acquisition held. See continuations/20261119T085532Z/closure-review-round-5-reported-gaps.json and current user-pause-checkpoint.json. Usage metadata reports the inline coordinator fallback as gpt-6.1-sol/high, differing from retained requested GPT-6.2 Sol/High implementation. Reviewers report configured gpt-6.2-astra/high as requested. No verified provider-routing claim. This deviation was identified at completion reporting; do not claim the requested implementation model ran in this continuation.

User resumed the interrupted Verification review at the frozen 41-test checkpoint. The reviewer reported FD-R5-3, a gap in inert coverage of the top-level source check deadline during recovery. Paused immediately before triage, test execution, or repair. FD-R5-1, FD-R5-2 and FD-R5-3 await user direction. [Review reports](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T115251Z/closure-review-round-5-reported-gaps.json).

User resumed all three Round 5 findings. FD-R5-1 medium/patch: stale terminal evidence survives confirmed running state. FD-R5-2 medium/patch: incomplete bound inventory evidence allows misattribution. FD-R5-3 medium/patch: missing top-level cleanup reserve deadline coverage. Both behavior faults reproduced before repair. FD-R5-3 rejects the wrong deadline in an isolated mutation. Parent verification passed 44 R50 inert tests on each interpreter. Closure pending. Native descriptor contract unchanged. Evidence in local continuations/20261119T115707Z.

Closure paused on FD-R6-1 after the 44-test verification. A delayed start can remain unresolved after failed force removal and reinspection as created. Blind Hunter reported the finding. Edge and Verification were interrupted. No triage, repair, or tests after the report. [Review findings](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T115707Z/closure-review-round-6-reported-gaps.json).

The user resumed the two interrupted Round 6 closure layers. Edge Case Hunter reported FD-R6-2, conflicting removal evidence when an acknowledged force removal is followed by inventory that still lists the same ID. Paused before triage, repair, or tests. Verification was interrupted. Both Round 6 findings await user direction at the frozen 44-test checkpoint. [Review findings](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T120159Z/closure-review-round-6-reported-gaps.json).

The user resumed Round 6 Verification. It reported FD-R6-3, stale terminal evidence when the final identity-verified snapshot explicitly says running but omits Status. Paused before triage, repairs, or tests. All three Round 6 layers have reported findings. FD-R6-1 through FD-R6-3 await direction at the frozen 44-test checkpoint. [Round 6 findings](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T120619Z/closure-review-round-6-reported-gaps.json).

The user authorized focused repair of all three Round 6 findings. The retained workflow and source matched the 44-test checkpoint. The earlier implementation agent was unavailable in this fresh agent tree, so a fresh GPT-6.2 Sol/High implementation agent was selected.

- FD-R6-1, medium / patch. After a failed force removal, the exact ID can still report `created`. Reconciliation currently records that snapshot as terminal and returns while the earlier start remains unresolved.
- FD-R6-2, medium / patch. The launcher assigns `removed=True` before exact-name inventory verifies absence. The existing still-present test catches the discrepancy and needs to assert the removal field as well.
- FD-R6-3, medium / patch. The final exact-ID inspection can report `Running=True` with missing `Status`. The verification report establishes that the recognition gate records an unresolved lifecycle but leaves the superseded `created` snapshot in terminal evidence.

Three findings and three repair roots. The selected descriptor contract and native authority are unchanged. [D00 continuation](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T123821Z/continuation-segment.json).

The three repairs each passed on Python 3.12.3 and 3.15.0 after reproducing all three focused inert failures. Parent diff inspection surfaced FD-R7-1. An exception in inventory after an acknowledged removal can leave `removed=True`, which also suppresses reconciliation in `run`. Paused before reproducing or repairing the new gap, running the full suite, or starting closure. Leave acquisition remains held. [Verification](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T123821Z/verification.json) · [Finding](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T123821Z/new-gap-before-closure.json).

## Proposed launcher recovery design

The host invocation uses system `python3`, which resolved to 3.12.3 for the recorded tests. The container runs the retained, qualified `/opt/python/bin/python3.15` at 3.15.0. The inert suite exercises the host and diagnostic source with doubles. The proposal keeps both interpreter checks for this candidate. One version would cover both execution roles if a later source-bound proposal pins both invocations to that interpreter. [Host invocation](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/native-launch-command.json) · [Selected runtime](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/readiness.md).

Use one private recovery model inside the R50 launcher. It records the immutable container ID, whether a start reply is unresolved, the latest trusted lifecycle observation, and the attempt and reply for each bounded cleanup command. Keep verified inventory and terminal metadata as separate evidence. The Docker adapter performs effects using the existing deadline. The model selects the next action and derives the existing receipt fields for checkpoints and final publication.

| Event | Model and receipt behavior |
| --- | --- |
| A start reply is lost and the exact ID still reports `created` after an unsuccessful force removal | Keep the start unresolved and exclude `created` from terminal evidence while the start may still take effect. |
| The final exact-ID inspection reports `Running=True` with missing `Status` | Invalidate earlier terminal evidence and record the incomplete lifecycle observation. Require the existing lifecycle and identity checks before selecting a cleanup action. |
| Removal is acknowledged and verified inventory still lists the same ID | Record the acknowledgement and the presence discrepancy. Removal remains unconfirmed. |
| Removal is acknowledged and inventory raises or runs out of time | Record acknowledgement and an unavailable observation. Leave removal unconfirmed and use the remaining recovery budget for safe reconciliation. At the deadline, persist the unresolved outcome. |
| Bounded exact-name inventory verifies absence after a removal attempt | Confirm absence and derive the removal outcome from the evidence. Preserve any lost command reply in the failure record. |
| The exact container is observed exited or dead on a failure path | Retain the stopped failure and recover the bounded diagnostic receipt where possible. Validate terminal metadata and receipt evidence independently so a metadata error preserves an available receipt. |

Preserve the first nonpass and safe diagnostics, exact-ID checks before destructive effects, source and receipt custody, single-use approval, the 180-second whole-attempt deadline and its existing cleanup reserve. The redesign is private to the host launcher. It carries forward both native sampling points, the initial 0/1/2 descriptor contract, the exact raw equality guard and the diagnostic-only exit.

The implementation proposal carries FD-R6-1 through FD-R6-3 as regression cases and starts by reproducing FD-R7-1 with an inert test through the top-level launcher. Cover running evidence superseding `created` and removal acknowledgement followed by present, absent or unavailable inventory. Use the current R50 suite on both interpreters and the retained independent closure layers. Compare the resulting receipt claims against the table and the original failure-retention and custody tests. Native execution still requires separate approval.

### Authorized R50 design continuation

The user approved the redesign. Implementation scope is the private host recovery model above and the disclosed FD-R7-1 path. Read the [frozen checkpoint](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/user-pause-checkpoint.json), the [Round 6 reports](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T120619Z/closure-review-round-6-reported-gaps.json), and the [FD-R7-1 report](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T123821Z/new-gap-before-closure.json). The user requires an immediate pause on any new gap. Report it to the coordinator and stop before further test, triage or repair. System Python 3.12.3 and retained Python 3.15.0 are still the inert check matrix. Host interpreter alignment is being considered separately.

- [x] Edit only `partial_launch.py` and `test_fd_diagnostic.py` in `.local/e1-access-driver-fd-diagnostic/20261119T053643Z`. Keep adapter effects bounded and source/approval/identity/retention behavior intact. Preserve existing public-facing host receipt fields and the native receipt contract. Keep the model private and specific to R50.
- [x] Preserve the exact paused launcher and test preimages and record the focused RED and GREEN commands and logs in [the fresh D00 segment](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T181422Z). Given a removal acknowledgement and an inventory error, the top-level inert R50 test must reproduce the old false `removed=True` outcome on unchanged launcher source. After repair, it must verify unconfirmed removal, bounded reconciliation or explicitly unresolved outcome, and first failure attribution. The coordinator runs the full R50 suite after implementation.
- [x] Run only R50 inert tests with `-I -B` and existing doubles. The retained interpreter relative to the frame is `../../e1-access-b-feasibility/20261116T171821Z/runtime-bundle/python/bin/python3.15`. No actual driver import, Docker, native execution, old test/proof/qualification replay, or packet refresh. Preserve the native source, descriptor baseline, initial 0/1/2 contract, exact raw equality guard, prior evidence, and Git HEAD/index.

FD-R7-1 reproduced on the frozen launcher in both interpreters. The authorized redesign centralizes recovery evidence and verifies absence before reporting removal. It preserves the original failure through bounded reconciliation. The GPT-6.2 Sol/High implementation passed seven focused cases on each interpreter. Parent verification passed all 47 inert cases on Python 3.12.3 and 3.15.0. The configured model selection and exact source/test custody are in the evidence. Independent closure is pending. [Full verification](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T181422Z/verification.json).

### Host interpreter alignment option

Bind the launcher command to an explicit, managed Python 3.15 executable when the designated host account can execute it and the path and version can be captured in the source-bound proposal. Leave the Linux distribution's `python3` in place for system tooling. The retained build already runs the inert suite under the local owner account, and the Leave and Access packages target Python 3.15. Retain the qualified container runtime identity for R50.

Once both R50 roles are pinned to the same Python version, one complete R50 inert suite run covers that version. Preserve the test cases, both execution roles and independent closure checks. The prior duplicate full suite took approximately 0.035 seconds, so the benefit is a simpler support and reproducibility contract. A host launch command change is separate from the current recovery redesign.

Closure paused on FD-R8-1 after Blind Hunter reported that a failed kill followed by an exact-ID `Running=True` observation without `Status` drops the `running_after_cleanup` field while recording unresolved lifecycle. Edge Case and Verification reviews were interrupted. No repair, triage or test followed the new report. Resume the remaining layers on the frozen 47-test source before triage. [Closure report](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T181422Z/closure-review-redesign-reported-gaps.json).

### Round 8 triage and continuation

All three Round 8 layers reported on the frozen redesign diff. The user authorized continued repair and closure without further review pauses and approved native execution once the reviewed one-shot packet is bound. The host interpreter alignment proposal remains separate.

- FD-R8-1 — medium / patch. Post-kill exact-ID `Running=True` is observable even when missing `Status` keeps lifecycle unresolved. Preserve the positive Boolean independently of the accepted lifecycle state.
- FD-R8-2 — medium / patch. After the create reply is lost, the exact nonce lookup can be empty while create remains unresolved. Record that state alongside the original failure without issuing an effect for an unverified ID.
- FD-R8-3 — medium / patch. A well-formed receipt with one different source digest reaches the verifier's equality guard. Add focused inert coverage through `Supervisor.logs` for rejection before receipt retention or observation credit.

Three findings and three repair roots. The frozen descriptor and custody contracts govern the repairs. [D00 continuation](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/continuation-segment.json) · [Triage](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/triage.json).

Round 8 passed 50 inert tests on each interpreter. Independent closure on the repaired diff reported 16 findings. Fourteen reports grouped into 12 repair or coverage items. The inherited forced-removal race was deferred and the work-deadline custody retry was rejected under the existing deadline contract. The triage receipt records evidence and a verdict for every report. [Round 8 verification](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/verification.json) · [Round 9 triage](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/round-9/review-triage.json).

### R50 completion

The final launcher allocates cleanup time from the remaining deadline, confirms removal against the original immutable ID, and keeps receipt validation independent of terminal metadata. The final inert suite passed all 62 cases on system Python 3.12.3 and retained Python 3.15.0. All three independent review layers signed off after the last deadline-boundary repair. The inherited final-inspection and force-removal race remains deferred. Changes are confined to the private launcher, inert tests, packet binding, and delivery evidence. [Final verification](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/round-11/verification.json) · [Review closure](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/round-11/closure-result.json).

The authorized one-shot R50 run ended with `selected_context_mismatch` and exit 1 in 3.7476 seconds. Both bounded descriptor maps are complete. FD 3 appears only in the after sample as opaque identity 1. FDs 0–2 preserve their identities. The target, lifetime, and cause of FD 3 remain unknown. The exact container independently matched the receipt and was retained stopped, with no OOM or forced termination. The R50 approval is spent. Leave acquisition remains held, and R49’s descriptor difference remains unknown. [Native reconciliation](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/native-reconciliation.json) · [Terminal custody](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/terminal-custody.json).
