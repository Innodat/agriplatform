
- source_spec: `platform/deployment/AUTOMATED_OPERATIONS.md`
  summary: Investigate daemon-level gateway mutation continuing after timed-out Compose client (medium, unverified).
  evidence: Client timeout cannot prove daemon operation stopped; demonstrate overlapping candidate/recovery operations with a fault-injection Docker integration before designing extra serialization. Current checks report failures, retain recovery intent and document operator reconciliation; no guaranteed recovery on daemon/host failure.

- source_spec: `platform/deployment/DUAL_STACK.md`
  summary: Add a durable migration reconciliation gate for interrupted or uncertain migration jobs before later release attempts.
  evidence: The existing coordinator stops timed-out jobs and records safe evidence but only activation/TLS uncertainty has persistent retry gates; operator reconciliation is documented. Include process interruption and orphan network handling.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-postgres-graceful-shutdown.md`
  summary: Investigate intermittent existing guarded-CLI descendant cleanup assertion failure during full deployment regression.
  evidence: First full run failed test_resources.Resources.test_integrated_private_handoff_adversaries_and_drip_deadline after its unchanged 0.5-second stopped-state observation; four focused repeats and a full 465-test rerun passed without production/assertion changes. Cause unobserved. Protected failed log is recorded in ENV_POSTGRES_SHUTDOWN_EVIDENCE.md. Capture failing adversary, PID start identity/process state and process group on recurrence to distinguish observation delay from escaping descendant; do not weaken the assertion on passing reruns.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-postgres-graceful-shutdown.md`
  summary: Investigate intermittent image-negative guarded-CLI matrix timeout in full regression.
  evidence: Pre-review-patch full run466 failed unchanged test_resources.Resources.test_integrated_owner_negative_matrix_never_replays_or_returns_proof with docker_timeout instead of image_identity_mismatch; focused exact test passed in13.012s. Protected deployment-tests-3.log SHA256 edec8b991802b7450ddcafec38d72506b7d88e78555e403383ff5690c096f672. The failing scenario is not retained because the assertion sits outside subTest. Capture scenario and bounded-phase timing on recurrence without relaxing the five-second owner deadline or expected refusal.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-cli-poststart-auth-boundary.md`
  summary: Investigate the existing nested toolchain refusal and preserve safe child failure metadata through the image-owner wrapper.
  evidence: Fresh608704a3 original first-start control exits2 images_cli/command_refused59.547s; protected proof.json SHA256 f33d0451c166862a3d3ccb95750840689791d4fbad3c2a432c29fc5d08b1fde0. Existing images.bounded_command discards nested toolchain safe stdout, so failing probe/stage and pre/post-runtime phase are unknown. Exact prerequisite repeat and targeted same-control diagnostic pass with unchanged limits/source/receipts; neither explains the failure. Retain safe nested stage/code/exit status and guard phase/cleanup evidence on recurrence; do not infer cause from duration, weaken assertions/deadlines, or treat passing reruns as resolution.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-auth-migration-job-execution.md`
  summary: Investigate bounded CLI descendant termination beyond the normal two-process oracle (medium, unverified).
  evidence: Review B6 notes production SIGKILLs the proven process group and reaps its leader before Auth dispatch. Root process tests verify both known PIDs stopped first, including a mutation oracle for skipped termination; no actual same-group non-zombie descendant surviving SIGKILL plus leader reap is demonstrated. Settle with PID start identities/group/state and a controlled adverse-scheduling kernel/process fixture, distinguishing dead zombies from live or uninterruptible work; do not infer escaping execution from leader-only wait or relax existing bounds.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-auth-migration-job-execution.md`
  summary: Investigate the existing bootstrap CLI create-response timeout and retained unstarted resource.
  evidence: Current-source ead2be18 bootstrap exits2 images_cli/command_deadline27.565s; bootstrap.json SHA256b1d626127699b8ac7c75d0757625f488ea3b1a067dde026113a889ff4ba2e684. Exact container621adc552f9b181be107986dd6ad3199bb81db06062243c8585ca8bd9cf9bf82 remains created/StartedAt zero, immutable approved PG config, matching run/proof labels, network none, no mounts. Existing run_bootstrap caps commands at10s and cannot adopt/delete after a lost create ID. Separate fresh5a192bdc bootstrap passes42.137s without source/limit changes; this does not explain original timeout or recover its resource. Retain selected command/daemon timing on recurrence and define explicit verified recovery separately; no blind replay/deletion or deadline relaxation.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-auth-migration-job-execution.md`
  summary: Investigate the unchanged guarded metadata-owner drip case stopping before its expected terminal-prefix event (medium, unverified cause).
  evidence: Patched-source full593 run fails Resources.test_integrated_private_handoff_adversaries_and_drip_deadline at defect drip,14.313s, with28 events versus expected29 (last volume GET absent), under its unchanged2s owner setting. Log SHA256058acbebc03ae4e53eb39e4e5bdab8e41d6c451ff5fd859e4dd8b184515098f3. This old non-executing metadata path does not enter Auth-job behavior; a direct unchanged repeat passes10.003s, which does not explain the failure or settle current-change/performance attribution. Capture acquisition/fixture/receive phase and per-request timing, PID start/group/state on recurrence, independently of the separate occupied-port failures; retain exact event and deadline assertions.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-cli-db-backend-lifetime.md`
  summary: Investigate fixture alarm expiry before a verified CLI parent handle is published (medium, unverified).
  evidence: Review B1/B2 identifies alarm armed before imports and parent_identity closing its local pidfd on interruption before fixture_main receives it. The current fix proves the held-handle Auth boundary only. Demonstrate import/acquisition/return-window expiry with exact CLI/helper PID start identities, bounded exit/signal evidence and any later CLI action; distinguish safely rejected CLI failure from continuation. Never signal an unverified parent or relax fixture5s/owner bounds merely to cover the window.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-cli-db-backend-lifetime.md`
  summary: Investigate the departure predicate's elapsed bound during a backward database wall-clock step (medium, unverified).
  evidence: Review B3 notes clock_timestamp deadlines can be affected by clock changes; existing statement5s and host operation bounds remain. No backward step was observed in qualified runs. Settle the inner3s claim with an isolated deterministic clock-source fixture and engine timer authority, without changing the host clock, extending limits or claiming monotonic elapsed proof from ordinary passing runs.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-cli-db-backend-lifetime.md`
  summary: Investigate the uncaptured bounded Docker exchange timeout during backend qualification (medium, unverified).
  evidence: ecc22e64 backend exits2 docker/docker_timeout31.748s; record SHA256f3f54b9e5a3d12cfe4b8f6f8de84301aed20d7b3ccad24005ae0a8dbfe973c8a. Exact original exchange/phase/cause and current-change attribution are unobserved. Volume supabase_db_agriplatform-kdg-7MIuZMsoScaLipFY_pTaQQ and empty bridge39d98fe06a6e9851da4cd5f7bf261b2403390f0e15f097f0f3cefbfe00b10fc6 remain preserved; no PG container or volume references observed. Later source-identical safely observed backend PASS does not explain the failure. Capture only safe method/category/status/elapsed/guard-phase/custody evidence on recurrence; no deadline relaxation, replay/adoption or lost-custody removal.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-cli-db-backend-lifetime.md`
  summary: Investigate the existing private-handoff no-eof case timing out without its request witness (medium, unverified).
  evidence: Reviewed-source full629 fails Resources.test_integrated_private_handoff_adversaries_and_drip_deadline at defect no-eof: timeout code, daemon prefix29, one connection and under4s elapsed assertions pass, then descendant count0 instead of1. Full log SHA256655221e6d8c99bb110c2d67ad54a79cafe39b0413faf199bab2bdeb406e4e741; original scenario admission/child identity/timing and current-change attribution are unobserved. Unchanged focused nine-case diagnostic PASS15.692s, with phase1/witness present and2s deadline enforcement for the final declared no-eof case; safe record SHA2562f9649a6bf0859ea645aed182af69527eeab8791ac0c1b2dd1a0aead4f6f451d. This does not explain the original failure. Capture exact scenario admission and per-phase timestamps plus CLI/helper PID start/group/state on recurrence; retain the witness/stopped-state assertions, deadline2s, external4s bound and event prefix rather than weakening them on a passing repeat.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-docker-failure-diagnostics.md`
  summary: Medium-unverified divergent Docker exception ancestry may select a later observation.
  evidence: A forged wrapper with distinct valid context/cause observations selects the cause last; current owner search finds no such divergent distinct-observation sequence. Establish a reachable lifecycle caller producing that graph before changing attribution semantics.
- source_spec: `_bmad-output/implementation-artifacts/spec-env-docker-failure-diagnostics.md`
  summary: Existing DockerSession.close failure can replace the original transport refusal.
  evidence: Baseline and current close invoke stream.close before timeout/OSError normalization; an OSError there can mask the original error while closed is already true. Characterize injected transport-plus-close failure before an owner-scoped change.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-api-default-privileges-owner.md`
  summary: Investigate the unchanged Auth-job cleanup path's actual catalog-control refusal and preserve its original diagnostic cause.
  evidence: Run4ab63792-4fc4-41f2-b837-51415a6b695b catalog exits2 execution_cleanup_unresolved61.766s, retaining healthy PostgreSQL and exited-zero Auth job before new privilege dispatch; exact selected metadata/references and13 unchanged receipts are retained under platform/deployment/.local/api-default-privileges-owner-qualification. The removal path is unchanged from baseline. Separately approved cleanup does not explain the failure; settle through safe original-cause/phase diagnostics or a reproducible unchanged-path failure.
- source_spec: `_bmad-output/implementation-artifacts/spec-env-api-default-privileges-owner.md`
  summary: Determine the source of the full deployment discovery SIGTERM and whether accumulated process or order effects contributed (medium, unverified).
  evidence: Original full command exits143 after440 passing markers without a summary; isolated interrupted test and remaining231 tests all pass in serial partitions. No sender/cause or assertion failure is recorded. Retained deployment-tests.log, partition-plan.json and regression-coverage.json bind all672 IDs to unchanged source. Signal provenance or a reproducible order/supervisor failure would settle the claim; partitioned coverage alone does not.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-api-default-privileges-owner.md`
  summary: Investigate the initialized malformed-second-create process test's intermittent timeout-versus-invalid-response failure.
  evidence: Final partition37 initially fails docker_timeout != docker_response_invalid in test_initialized_unknown_second_create_is_never_adopted; original artifacts retained under platform/deployment/.local/api-default-privileges-owner-qualification/post-review-tests-37-first-failure. Exact unchanged test then passes reviewed source10.761s and isolated baseline38.150s; eight initialized lifecycle methods are AST-identical to baseline, and the create refusal precedes finish/new SQL. No assertion/deadline/source change is made. Settle through request/phase/deadline observations reproducing the first failure; isolated passes do not explain it.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-api-default-privileges-owner.md`
  summary: Investigate the actual backend-control Docker timeout leaving an unused volume and empty bridge before qualification.
  evidence: Reviewed run2958e313-15c6-4ef6-b607-d9712333e7d7 backend exits2 docker/docker_timeout28.952s after owner/matrix positives; no containers remain, only its run-labelled unused database volume and bridgeb3386f7333f0b6d5d1566be3c96f7744cc5966323ab374fd4476516acc049dc7. Source27/receipt13 hashes unchanged; resource acquisition code unchanged. Exact results/references are retained under platform/deployment/.local/api-default-privileges-owner-qualification; no recovery mutation/adoption/replay. Safe request/phase/deadline observations or reproduction would settle the cause; fresh-run success would not explain it.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-owner-timeout-diagnostics.md`
  summary: Cover the remaining direct acquisition handoff and fresh pre-constructor idle/budget timeout observations.
  evidence: Existing resources.acquire final idle/budget pairs and fresh_session pre-constructor pair remain outside selected current/guard observation boundaries; expiry there can still omit owner_failure. Preserve original order and deadlines with integrated boundary tests.
- source_spec: `_bmad-output/implementation-artifacts/spec-env-owner-timeout-diagnostics.md`
  summary: Investigate unverified medium timing sensitivity in the unchanged two-request network deadline control.
  evidence: Initial test_networks.NetworkAcceptance.test_one_operation_deadline_spans_version_and_network_requests observed one request instead of two; identical isolated current/baseline and complete network repeats pass. Initial failure retained under owner-timeout-diagnostics/initial-network-failure; cause/change contribution requires captured request/clock timing without weakening the expectation.
- source_spec: `_bmad-output/implementation-artifacts/spec-env-owner-timeout-diagnostics.md`
  summary: Investigate unverified medium CLI-liveness departure during the synthetic backend-positive process control.
  evidence: Initial selected process group's fourth test refused invalid_owner_handoff when CLI process.poll became non-None; original return code/signal timing was not captured. Exact unchanged current/baseline repeats pass. Retain initial-process-failure and capture process departure timing/return code to settle cause without relaxing liveness or cleanup checks.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-post-auth-setup-tail.md`
  summary: Investigate unverified medium hard blocking of local filesystem synchronization within cooperative ENV deadlines.
  evidence: Tail fsync and existing filesystem custody operations use deadline checks before/after, without a demonstrated selected-host indefinitely blocked syscall. Capture actual blocked-operation duration and cancellation/cleanup behavior before choosing any bounded execution change; no hard filesystem preemption proof is claimed.
- source_spec: `_bmad-output/implementation-artifacts/spec-env-post-auth-setup-tail.md`
  summary: Investigate unverified medium pre-tail acquisition/process timing failures from the first setup-tail synthetic process attempt.
  evidence: process-tail-initial-failure.log retains positive docker_timeout before tail and a replaced-artifact case that never reached verified defaults; source/unit work overlapped, with no stable single-source binding. One unchanged serial repeat and root five-case group pass without altered limits. Capture stable source and phase/clock observations to identify cause; later passes are not explanation.

- source_spec: `_bmad-output/implementation-artifacts/spec-env-kong-owned-lifecycle.md`
  summary: Medium-unverified pre-Kong Auth handoff timing failures remain unexplained despite unchanged isolated and serial process passes.
  evidence: Retain .local/kong-owned-lifecycle/process-final.log and process-negative-final.log; safe diagnostic runs pass without capturing the original escaping invalid_owner_handoff. The existing5s wrapper alarm covers repeated backend/custody observations; measure safe elapsed/count data and capture an original failing stack before attributing cause or optimizing. Preserve every custody boundary/deadline; no caching across observations or timeout enlargement.

- source_spec: `_bmad-output/implementation-artifacts/spec-id-b-membership-join-command.md`
  summary: Complete separately gated Access admission and exact membership-bound grants before activating join/rejoin with any real consumer.
  evidence: Independent review B1 confirms services/access/main.py currently joins access.grants by org_id/user_id, so retained grants can match a replacement membership. This pre-existing ACCESS-A/B transition is explicitly outside the bounded Identity delivery; current Access is incompatible with cutover and must stay stopped until coordinated migration/consumer verification. New member role/grant rows are not copied, but that alone does not prevent legacy Access reuse.

- source_spec: `_bmad-output/implementation-artifacts/spec-id-b-account-actor-ensure.md`
  summary: Make the existing root-prepared Identity synthetic owner fixture provisioning reproducible for other checkouts/CI through its existing owner tooling.
  evidence: Review B7 identified a pre-existing private bootstrap prerequisite shared by older qualifications; remove the new hardcoded frame dependency now, document explicit protected fixture input, and do not claim portable CI bootstrap is delivered.

- source_spec: `_bmad-output/implementation-artifacts/spec-access-a-staged-membership-binding.md`
  summary: Investigate intermittent existing optimized-Python qualifier subprocess10s timeouts without weakening guard assertions or runtime deadlines.
  evidence: Earlier final regression attempts timed out in unchanged membership-retention, active-membership-index and token-hook subprocess imports/probes; later unchanged focused and final1050-test runs passed. Original failing child phase was not captured, so host-load causality is unproven. Capture bounded import/guard phase observations on an original failure before optimization. Separately, repeated operator-target4s outer-budget failures had a measured equivalent3.249s import and0.001s no-network guard; only that test process allowance became60s, preserving its assertions and all runtime/database deadlines. Final native59-stage/retained evidence remains independently passed.

- source_spec: `_bmad-output/implementation-artifacts/spec-access-a-permission-register.md`
  summary: Make the existing synthetic Identity/Access qualification bootstrap reproducible from a fresh checkout using the established environment owner tooling.
  evidence: Both prior application and current permission qualifiers rely on private native/Auth/role preparation scripts and source witnesses. Current local proof is executed and source-bound, but the published qualification commands alone cannot recreate the fixture in a fresh checkout; bootstrap portability was already an explicit prerequisite before this item.

- source_spec: `_bmad-output/implementation-artifacts/spec-access-b-organization-check.md`
  summary: Qualify and bound established PostgreSQL transport failure, including pool pre-ping, before deployed Access operation.
  evidence: Existing main.py pool_pre_ping precedes transaction-local timeouts; connection establishment and pool acquisition bounds do not bound an already-established unresponsive transport. This synthetic delivery makes no total transport deadline claim.
- source_spec: `_bmad-output/implementation-artifacts/spec-access-b-organization-check.md`
  summary: Bound the existing authentication provider adapter's whole operation before deployed Access operation.
  evidence: Existing httpx timeout bounds individual I/O waits; a slowly trickling provider can exceed a total operation deadline. Provider deployment qualification is not claimed by this synthetic check delivery.

- source_spec: `spec-scribeswell-host-validation-profiles.md`
  summary: Bound migration supervisor stdout buffering before allocation rather than checking wire size after communicate.
  evidence: Blind B2 verified against original7d1cd2b adapter; existing communicate buffers before4096 rejection. New fixed worker shapes remain small and deadlines/activation denials remain, but a hard memory ceiling requires separate supervisor transport work.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-collected-passages.md`
  summary: Execute prepared collected-passage native SQL and actual-owner browser/independent SQL qualification in the final integration phase authorized by direction266.
  evidence: Review V2 confirms SQL migration, forced-RLS roles, races, rollback, previous consumers and maximum200-entry execution cannot be established by current mocked/component checks;16 native tests were only collected. User explicitly deferred integration until implementation sequence ends. Do not claim database/release readiness before actual runs; this is timing deferral, not a pre-existing issue.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-workspace-tabs.md`
  summary: Bound eviction of acknowledged unassociated Scribeswell note-cache lanes without disturbing live edits or operation recovery.
  evidence: Review B5 confirms baseline05e4b70 already retains every opened note body in lanes.current until account/denial/delete/conflict discard; repeated ordinary note visits can grow account-lifetime memory. This predates workspace tabs; characterize resource-owned recovery and current-read behavior before choosing an eviction bound.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-own-capture-readback.md`
  summary: Qualify the KDG own-detail joined original questionnaire read against actual PostgreSQL during separately authorized native qualification.
  evidence: Blind B9 and verification VG1 show SQL-string doubles return prepared rows even if the original-version predicate is removed. Use two versions and an older owned capture plus restricted runtime role; current synthetic-only delivery explicitly excludes native/DB qualification and activation.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-own-history-pages.md`
  summary: Qualify actual PostgreSQL own-history selection, original versions, keyset continuation and retained read after child deactivation or assignment removal during separately authorized native work.
  evidence: Verification VG1 shows SQL-string doubles independently filter rows and would not detect an unintended active-child/assignment predicate. Current delivery explicitly excludes native/DB qualification and activation; current authority and owner/date predicates still apply.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-workspace-restoration.md`
  summary: Validate malformed note documents consistently at the existing Studies response boundary before preview/editor consumption.
  evidence: Existing personal-notes request<T> casts parsed JSON; ordinary openStudy/moreNotes and the restored-outline consumer pass note.value to StudiesPanel.preview, which dereferences document.blocks. A success response with valid ownership IDs but missing/malformed blocks can throw. Qualify shared adapter behavior with malformed response tests across ordinary and restored consumers rather than adding a second restoration-only document schema.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-own-edit-context.md`
  summary: Qualify actual PostgreSQL protected own-edit context joins, runtime permissions and absence of durable mutations during separately authorized native work.
  evidence: Blind B4 confirms current context HTTP/loopback proof uses synthetic storage and does not establish actual role permissions, transaction behavior or read-only effects. User excludes PostgreSQL/native qualification now; this remains required before activation under the existing release safeguards.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-note-response-boundary.md`
  summary: Investigate the existing mobile public-scroll checkpoint failure; underlying product defect is medium severity if confirmed and currently unverified.
  evidence: Frozen affected run02 had743passes/2expected native skips/1failure16.4m: after the existing synthetic scroll gesture, native history anchor stayed verse3 instead of advancing. Source166-file SHA1b10e1a3fcd202a38f2c803949b5a4d7e9fdcffe155a732c82bada7736fe07a4. The anonymous scenario does not execute the changed Notes read/URL guards. Twelve geometry-instrumented repeats passed; diagnostics were removed without changing original gesture/assertions, then48focused repeats passed on exactly the same166-source manifest. This does not establish the original cause. Retain log/failure context; capture bootstrap completion, painted geometry, gesture delivery and entry ownership during a failing occurrence before attributing it to fixture timing or runtime. Broader suite qualification remains open.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-fenced-importer.md`
  summary: Investigate stalled optional API reader-integrity regression (medium if confirmed; cause unverified).
  evidence: Initial temporary-env collection failed for missing jose; after offline dependency restoration the unchanged reader-integrity suite stalled with no result. Exact owned pytest PID86902 did not exit on SIGINT and required SIGTERM (exit143). No reader behavior or assertions changed. Capture a bounded lifecycle/thread diagnostic under a qualified test environment before attributing the cause; importer250-pass suite does not qualify this reader check. Actual owner/native integration remains deferred.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-e1-env-leave-foundation.md`
  summary: Qualify the full Scribeswell browser suite in its complete owner test environment after root-workspace adoption.
  evidence: The frontend-only1012-case attempt exceeded the600s harness deadline and reported failures, including missing backend parity modules. Scoped30-case tabs/reader/launcher/privacy checks and54 PtS cases passed, but do not establish whole-app equivalence. Two callback cases passed under both previous/adopted locks; this does not explain every broad-run failure. Preserve the original bounded-run logs and reproduce remaining failures with the complete backend fixture before attributing them to dependencies or declaring whole-suite readiness.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-e1-env-leave-foundation.md`
  summary: Diagnose the Scribeswell twelve-tab keyboard setup timeout if it recurs under the complete owner browser fixture.
  evidence: Ordinary-install scoped run had29passes/one30s timeout waiting for New workspace tab while creating eleven tabs. The unchanged focused desktop/mobile scenario then passed2cases and the unchanged complete scoped suite passed30cases. Cause is unverified; do not classify as a dependency regression or a proven host-load issue. Original failure log is retained in the ENV normal-install capsule; no assertion/timeout was weakened.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-e1-p1-application-foundation.md`
  summary: Diagnose the incomplete broad builder regression separately from the focused P1 qualification.
  evidence: The existing all-files builder command with --test-isolation=none was interrupted with exit130 after only the first two browser-proof tests emitted. Cause is unverified; generated-output runtime proof and51 focused recipe/reference/schema/renderer/preservation/public-generation tests passed independently before review patches. Preserve interrupted fixture directories and original outcomes; obtain a bounded per-file/child-phase result before claiming the broad suite or attributing the stall to this change.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-durable-publication.md`
  summary: Qualify maximum supported durable manifest within PostgreSQL completion budgets.
  evidence: Blind8 unverified: no SQL executed; actual maximum inventory/digest reconstruction timing must pass before activation.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-durable-publication.md`
  summary: Qualify prepared corpus audit RLS visibility for operator and all public/application roles.
  evidence: Blind9 unverified: preservation permits policy additions; final native tests must prove read policies do not broaden other identities.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-durable-publication.md`
  summary: Prove controlled publication operation retention and hard transport containment.
  evidence: Blind10 unverified: internal adapter owns neither durable caller journal nor arbitrary transport supervisor; executable final integration must prove both before activation.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-provision-contract.md`
  summary: Qualify native protected setup issuance and latest published-version selection before activation.
  evidence: Synthetic result dispatch cannot prove actual PostgreSQL organization/account isolation, least-privilege eligibility INSERT, atomic batch rollback, multiple-version DESC selection or native batch latency. Controlled narrow grants and native qualification remain prerequisites; this delivery explicitly excludes native/live work.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-3-e1-service-foundation.md`
  summary: Investigate the unqualified whole-builder run's undiagnosed concurrent file failures and cancellation (unverified medium).
  evidence: Broad session46562/chunk675b88 reported14 pass/4 failed files/1 cancellation without inner diagnostics; all four failed files pass focused reruns. Run the configured combined suite uninterrupted with retained per-child failure output and inspect shared proof-directory ordering before claiming whole-suite acceptance. The original result is retained and is not considered a pass.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-own-copies.md`
  summary: Existing private HTTP response reader buffers before checking its cap; bounded streaming remains a separate improvement.
  evidence: personal-notes.ts request used response.text before the4M check prior to this delivery; the compatible larger page allowance does not establish a streaming memory bound. Actual declared page/value guards remain.
- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-own-copies.md`
  summary: Execute the authored provenance-failure rollback and exact-retry native case in final restricted PostgreSQL qualification.
  evidence: test_native_provenance_failure_rolls_back_complete_copy_and_exact_retry is prepared only; the component transaction cursor records SQL without persistent rollback behavior, and current phase explicitly forbids native execution.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-study-details-discovery.md`
  summary: Qualify realistic-volume contextual discovery query plan and deadline (medium, unverified).
  evidence: B8; current bounded SQL has no actual representative-volume timing evidence. Final isolated PostgreSQL execution must settle usability; no readiness claim from string tests.
- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-study-details-discovery.md`
  summary: Execute authored native contextual discovery filtering, metadata migration and permission cases in final qualification.
  evidence: V2; SQL-string/component/browser doubles cannot establish actual PostgreSQL overlap, isolation, pre-limit visibility or keyset behavior; phase explicitly defers execution until remaining implementation completes.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-supervised-publication.md`
  summary: Measure supervised publication qualification cost on actual source and supported capacity before optimizing repeated qualification (medium, unverified).
  evidence: B1; preconnection and public publisher source checks repeat within fixed58/60second containment, but idle connection holds no business transaction and no concrete supported deadline failure is demonstrated. Final native timing must settle it; do not create a trusted prepared-input bypass on speculation.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-final-native-qualification.md`
  summary: Correct pre-existing private Studies migration success reporting before release activation.
  evidence: apps/scribeswell/deployment/studies_migrate.py upgrades actual head but returns after scribeswell_studies_0001; deployment/migrate.py expects that hard-coded marker. Native qualification inspects the actual ledger; coordinate both app-owned report consumers and compatibility tests rather than treating the marker as actual head evidence.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-final-native-qualification.md`
  summary: Coordinate private Studies migration report semantics with the platform release consumer.
  evidence: Follow-up trace found platform/deployment/host-release.py:206 also requires exact after scribeswell_studies_0001, alongside both app wrappers. Changing only Scribeswell would break activation qualification; owner-coordinated release contract adoption is required. This is not permission to change the separate platform implementation or claim actual head0001.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-online-admin-read.md`
  summary: Qualify actual administrator history SQL with tied timestamps and multiple pages before activation.
  evidence: New synthetic collaborators independently filter and sort, so native PostgreSQL must prove organization/date predicates, descending tuple keyset traversal and restricted all_read permissions; current user scope excludes native database work.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-final-native-qualification.md`
  summary: Diagnose startup script transport failure on a real recurrence (unverified cause).
  evidence: Final desktop/mobile matrix1174passed/2expected native skips; preserved interrupted startup contexts include six failed source-module downloads/root0 but no established underlying network cause or equivalence with earlier blanks. Bounded safe failure-only diagnostics are installed; no runtime fix or root cause is claimed.

- source_spec: `_bmad-output/implementation-artifacts/spec-scribeswell-final-native-qualification.md`
  summary: Restore owning frontend lint tooling before claiming lint qualification.
  evidence: npm run lint --workspace=apps/scribeswell/web exited2 in1.22s because system ESLint6.4.0 found no project configuration; no checks executed. TypeScript build passed separately. No foreign root dependency/configuration was changed.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-online-admin-edit-context.md`
  summary: Clarify shared KDG handler ownership for explicitly injected closing HTTP transports.
  evidence: Synthetic transport-characterization.py reproduces closure on the existing all-read handler second call and on the current pair; existing own pairs share the pattern. Default transport=None is unaffected. Qualify a shared owner fix with closing-transport reuse tests before adopting a pooled custom transport.

- source_spec: `_bmad-output/implementation-artifacts/spec-access-driver-fd-diagnostic.md`
  summary: Revisit diagnostic log custody across the inherited Docker inspection and forced-removal race.
  evidence: A pending start can complete between exact-ID inspection and the forced-removal fence. Reopen if a follow-on proof requires log retention across that race or an actual run loses evidence in that interval. Any change needs a separate bounded lifecycle or receipt-retention design.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-first-production-package.md`
  summary: Verify service-worker installation and cache routing on the hosted KDG origin.
  evidence: Local proof runs the shell offline in Chromium. The production-target proof verifies the emitted public precache and intercepts HTTP with service workers disabled. The hosted verifier should exercise worker installation, offline root and network-only protected API responses on the selected release.

- source_spec: `_bmad-output/implementation-artifacts/spec-kdg-restricted-api-package.md`
  summary: Bind the frozen KDG API to the production restricted database and private HTTPS service trust.
  evidence: The packaged runtime passed synthetic process, image and bearer checks. Its existing engines accept numeric test URLs, and the hosted-owner fixture injected an explicit CA-bound transport. The release binding must qualify verified PostgreSQL TLS and both private HTTPS caller paths with their distinct credentials.

- source_spec: spec-kdg-shared-gateway-retention.md
  summary: Restrict pre-retention production release replays before first KDG activation.
  evidence: The production workflow runs the host coordinator from its original archived SHA. A compatible predecessor coordinator can still replace the gateway with a shared-only configuration and drop KDG from the current release record.

- source_spec: `spec-kdg-current-shared-gateway-rebinding.md`
  summary: Verify shared certificate adoption for a current Compose directory with separate APISIX mounts.
  evidence: The installed coordinator reads APISIX files beside Compose. The November 29 production pointer has neither sibling file. Its gateway has both files mounted read-only from the previous directory. Recovering KDG must restore this exact pointer and a shared TLS successor needs to verify and use its actual mounts.

## Production email delivery

**Open, independent of KDG pilot entry.** The shared Supabase project uses
the built-in sender. It permits project-team recipients and two emails per
hour across the project. The KDG pilot encountered the provider rate limit.
The KDG resend timer can obscure a rejected request before a code is issued.

Configure a verified Machon sending domain and branded sender for shared
Auth. Mailgun SMTP is the proposed provider. Verify an existing account
outside the Supabase project team can receive and use its KDG code, and
that an existing shared Auth flow still delivers its expected message.
Verify that KDG explains a failed send without exposing account existence.
Keep credentials in deployment custody.

Use the [shared notification design](../../platform/docs/architecture/contracts/notification-delivery-and-account-inbox.md)
when the first application workflow needs notification delivery. Evaluate
a separate sending subdomain for future bulk CRM campaigns when that work
begins. [KDG pilot acceptance](../../apps/kdg-capture/docs/implementation-readiness.md#public-khula-pilot-acceptance--2026-11-30)
