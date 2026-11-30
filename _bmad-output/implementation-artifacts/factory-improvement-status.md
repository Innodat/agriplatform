# Factory improvement — current investigation and results

Updated: 2026-11-30. User-authorized agent-driven study alongside Leave.
Protocol: [study instructions](../../platform/docs/development/factory-improvement-study.md).
Queue: [adoption decisions](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/adoption-decisions.md).
This tracks experiments/evidence; existing Leave specs and tracker own product delivery.

**2026-11-30 — Corrected the scope of Studio progress.** The developer read the
pilot's green release indicators as whole-Leave verification. A failing portfolio
check reproduced the mismatch. Leave now appears under In progress with an
In development badge. E1 and the app both show partial story testing. The
Sagelift pilot's verified rollout remains accessible inside E1. Twenty-two
Studio tests passed, and Chromium exercised both the live and exported
views. The product tracker and release state are unaffected. At the next
delivery checkpoint, observe whether the developer can distinguish pilot
availability from epic and application completion directly in the portfolio.
[Scope correction and verification](spec-builder-studio-scope-progress.md).

**2026-11-30 — Leave epic and story inspection.** The developer liked the portfolio
view and wanted visibility beyond the E1 pilot. Leave now opens to eight epics and
310 delivery stories from the existing source map and tracker. The pilot retains
its own timeline. Checks and timings have story-specific scope, including D3's
103.610-second passing native invocation. Twenty Studio tests passed and Chromium
exercised drill-down and refresh on the live page and navigation in the local
snapshot. This adds visibility across Leave's backlog without changing the tracker.
At the next epic checkpoint, observe whether the developer can distinguish review
from completion and identify the next actionable story in this view. Comparative
time savings remain unmeasured. [Delivery and review](spec-builder-studio-epic-drilldown.md).

**2026-11-30 — Builder Studio application lifecycle investigation.** The local
workspace now puts seven scoped app deliveries on one interactive timeline.
Leave's Sagelift pilot and its wider E1 tracker remain separately identifiable.
The PtS receipt records 49m 13s from image publication start to hosted readback,
including an individually timed 39.98s publication. The intervening wait
categories are unknown. The Studio suite passed 17 tests and Chromium verified
the live and exported investigation paths. At the next delivery checkpoint,
observe whether the developer can locate the current dependency and explain
the recorded duration using the overview and one expansion. Human effort and
comparative savings have yet to be measured. [Studio](../../platform/builder-studio/README.md) ·
[Verification and review](spec-builder-studio-lifecycle.md).

**2026-11-30 — Time from release-ready change to verified production.** The
developer reports several days of elapsed time and repeated approval requests
across Leave, KDG and PtS. The repository records separate Leave owner setup,
migration and activation handoffs. When its cutover timed out, the coordinator
used its journal to repeat just the serving checks. KDG already has deployment
authority and needs compatibility evidence against the gateway now serving
Leave. PtS's reader release used a separate publication sequence. These cases
include first-time integration work. Human waiting time and repeat-release
lead time have yet to be measured. [Leave cutover](../../apps/leave/docs/activation-next-session.md) ·
[KDG rollout](../../apps/kdg-capture/docs/next-session.md) ·
[PtS publication](../../apps/pts/docs/evidence/reader-cache-publication-20261105.json).

The existing main workflow and generated manifests provide a starting point.
Local checks passed with `python3 platform/deployment/release.py check`,
`python3 -I -B platform/deployment/tests/test_app_domain.py` (10 tests) and
`python3 -m unittest discover -s platform/deployment/tests -p test_host.py -k failure`
(4 tests). At the next supported app onboarding, exercise the generated
app through the maintained release path, then ship a small update. Record
first onboarding and repeat delivery separately. Measure elapsed time from
release-ready revision to hosted behavior verification, machine runtime,
time waiting for decisions, number and reason for prompts, and any recovery
or regressions. Target zero routine prompts inside an authorized release.
Use a failed migration and interrupted verification to check that the
pipeline blocks activation and resumes safely. This observation adds no
dependency to the running pilots.

**2026-11-30 — Django for small workflow applications.** Advisory comparison only.
Django's [model forms](https://docs.djangoproject.com/en/6.1/topics/forms/modelforms/)
and [staff admin](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/) could reduce the code
an agent maintains for form-heavy apps. Development and maintenance savings are unmeasured.
At the next small form-and-approval comparison, use the existing scaffold as control
and an isolated Django application with server-rendered forms as candidate. Time first
usable workflow, then add a conditional approval reason with existing records present.
Match AI tooling, delivery criteria, Identity/Access contracts, organization isolation
and recovery checks. Report one-time platform integration separately from recurring
change effort. This candidate leaves D00 and current Leave delivery in place.

Follow-up discussion narrowed the reopening condition to a real workflow that can use
Django model forms or admin end to end. Keeping SQLAlchemy, Alembic and the React/TypeScript
interface removes much of the proposed saving. Defer the comparison until that condition
holds. A packaged CRM for the developer's website is a separate product-fit question.

**2026-11-30 — Application subdomain automation.** The earlier KDG check
used a read-only CLI profile. Live checks with the existing Machon DNS
credential verified write authority and found the exact KDG name available.
One release command now validates a registered app target, selects the
credential by operation and reconciles DNS-only publication. Ten focused
checks covered idempotency, conflicts, permission selection and recovery.
Leave's existing Worker publication owns attachment. The shared command
validated its package and observed the live DNS signal and Worker inventory.
A separate unattended trigger can override another route, so the factory
checks the Worker package and leaves its app-owned publication in scope.
The authorized KDG launch used the command to create the live record.
Both authoritative servers and two public resolvers verified the result,
and repeat apply made zero writes. This establishes a live first consumer.
Comparative savings still need repeated use. [Delivery evidence](spec-factory-cloudflare-app-domains.md) ·
[KDG launch evidence](../../apps/kdg-capture/docs/implementation-readiness.md#public-dns-and-tls-material-verified--2026-11-30).

**2026-11-27 — Criteria for future investigations.** The developer recorded the
[Machon software delivery values](../../platform/docs/development/software-delivery-values.md)
to guide improvement decisions. The next workflow proposal can use them to explain
how it would get a usable slice to a person sooner and what evidence would support it.

**Machon Builder Studio pilot, 2026-11-22.** [Venture brief, local viewer and roadmap](../../platform/builder-studio/README.md).
Leave E1 is its first customer. The read-only slice connects the current checkpoint, intended behavior, architecture decisions, agent review, test results and build investigation. At the next natural Leave checkpoints, observe whether the developer can explain the result and locate the evidence with fewer routine prompts. Human benefit and time savings are still unmeasured.

**Studio verification update, 2026-11-22.** The local viewer now links each indexed strategy to its work item, findings and repair evidence. Its delivery journey preserves the failed short performance check, the passing repeat and the later incomplete full workload in order. Chromium checks exercised the strategy links and performance filter at desktop and phone widths. These are viewer checks. Product acceptance continues from the Leave handoff below. The next Studio increment can add newly recorded attempts to the journey as the roadmap gains structured inputs. [Local Studio and evidence index](../../platform/builder-studio/README.md)

**Studio roadmap and quality signals, 2026-11-22.** The local landing page joins all 310 mapped Leave stories to their sprint state across E1–E8. A focused four-module draft API run passed 97 cases. Branch coverage and Ruff identified two complex repository methods bypassed by these tests' doubles. Broader database evidence remains with its owner. The result establishes a viewer signal for this suite and leaves the ongoing opening qualification open. For a future model comparison, follow confirmed repairs and accepted outcomes across comparable work. [Studio measurement and scope](../../platform/builder-studio/README.md) · [Focused sample](../../platform/builder-studio/draft-quality.json)

## Resume here

| Field | Current state |
| --- | --- |
| Active experiment | **D00 baseline collection alongside Leave.** Carry the verified live-data recovery plan into the staged production cutover. |
| Question | Can the reviewed local results be carried into an exact successor release with the retained topology, owner migrations and compatible recovery preserved? |
| Fixed conditions | Preserve current authorization, Save recovery and fixture custody. Reuse the accepted D3/D4/D5 evidence. Keep provider, device, hosted VERIFY and release authority with their owners. |
| Latest result | The guarded cutover passed 196 private checks and independent production readback. Cloudflare publication passed HTTPS, application artifact, deep-link and signed-out API verification. The first browser attempt reached Scribeswell. The fresh attempt reused the Microsoft session, reached Leave, and admitted exactly Sagelift. Directory publication passed host readback and signed-in browser verification. [Cutover evidence](spec-e1-live-production-cutover-adapter.md) · [Pilot completion](../../apps/leave/docs/activation-next-session.md#sagelift-hosted-sign-in-and-directory-listing-verified--2026-11-29). |
| Leave dependency | The user accepted integrated local review and Chrome DevTools for pre-production mobile verification. The restricted Sagelift rollout passed and Epic 1 is closed for that pilot. Ordinary opening passed both local scales. The resolved Studies fixtures were disposed of with evidence retained. Physical mobile, assistive and hosted draft checks remain follow-up. Hosted Reference VERIFY has a separate backlog. Epic 2 has its own readiness checks. [Current continuation](../../apps/leave/docs/implementation-handoff.md#current-continuation). |
| Coordinator/handoff | The live adapter marker observed 814 attributable requests and three unlinked subagent sessions. The Sagelift owner marker observed 402 attributable requests and two unlinked sessions in an overlapping window. These counts remain separate. Human effort and billing remain unknown. [Live adapter report](../../.local/factory-usage/reports/e81f6ba7b65a90cbefe39487.json) · [Sagelift owner report](../../.local/factory-usage/reports/b8f4317a9e1c05e02810ed0a.json). |
| Next action | Follow up with the agreed physical mobile checks and separate assistive and hosted draft re-authentication evidence. Reopen D08 when a comparable consumer and isolated comparison are available. [Current activation](../../apps/leave/docs/activation-next-session.md#sagelift-hosted-sign-in-and-directory-listing-verified--2026-11-29). |
| Diagnostic next action | Keep production pooling deferred. The retained matched arms do not isolate their different background loads. Keep the 250 ms acquisition hold, 2 s SQL and 20 s shutdown ceilings. [Timing evidence](../../.local/e1-editor-open-tail-followup/20261122/findings.md). |
| Completion/stop | One prospective delivery segment with a valid boundary, usage/coverage and independent outcome establishes collection feasibility. Missing evidence stays unknown; product work continues. Several comparable changes inform economics, not a new product gate. |
| Next candidate | D08 seed execution deferred until a real consumer and isolated task/common comparison exist. D04/D05 live route/project/data/spend conditions, D01/D02 reopening conditions and D06/D07 real-consumer prerequisites remain. No D09 run selected. |

**2026-11-30 — Epic 1 closed and source custody verified.** The D00 baseline
now records a completed pilot and the exact deployed commit was confirmed in
GitHub. The local `leave/e1-source-checkpoint-20261130` branch descends from
that commit and captures the remaining Leave application files and Epic 1 story
records. All 357 Leave app and scaffold files matched the branch byte for byte.
The focused Leave API suite for entry, discard and editor opening passed 53
tests. For the next delivery segment, record the owning branch and commit at
the verified story checkpoint. Reopen D08 when a comparable consumer and
isolated comparison are available.
[Epic 1 closure](../../apps/leave/docs/implementation-handoff.md#current-continuation).

**2026-11-30 — Epic 1 Git integration rehearsed.** The Leave checkpoint
`a6abf6f` merged cleanly with the locally recorded `origin/main` at `023fe5e`
in isolated commit `99388e8`. The merged snapshot kept the KDG paths and
production workflow at the main versions. It passed 53 focused Leave API
tests, three web test files, frontend type-check and the local release build.
The complete import surfaced one inherited blank line at the end of the
Leave Access client. Remaining Leave-owned builder changes, proof fixtures
and pilot tooling need an ownership and dependency review before their own
commits. Keep the production release hold separate from Git integration.
This D00 observation adds no D08 comparison.

**2026-11-29 — Protected staging and frontend readiness.** The user
authorized the remaining staging and production work in one reply
sequence. Independent review reproduced an interrupted local receipt
that could hide a successful host result. The repair passed the focused
checks and separate production file verification. The original
bounded verifier confirmed live staged logins. The frontend package
hashes and both Cloudflare dry runs passed in parallel. Provider and
owner rereads established the remaining prerequisites. Human time and
comparative savings remain unmeasured.
[Activation checkpoint](../../apps/leave/docs/activation-next-session.md#protected-production-configuration-staged-and-verified--2026-11-29).

**2026-11-29 — Private serving comparison.** Independent review
reproduced permissive response framing, note shape and anonymous file
metadata checks, with corrections verified by the focused suite. A
scoped production read found a current creation receipt for the
existing Studies note and the probe was qualified for that operation.
The actual signed-out responses passed while protected comparison
awaits the operator's browser. [Serving work item](spec-e1-retained-production-serving-probes.md).

**2026-11-29 — Callback staging and graceful stop selection.** One
approved Supabase update added the exact Leave callback with independent
readback. A production dry-run selected the gateway alone for graceful
stop, preserving the observed topology. Both steps proceeded while
live authenticated smoke checks remained open. Human effort and
comparative savings remain unknown.
[Production checkpoint](../../apps/leave/docs/activation-next-session.md#production-callback-staged-and-gateway-drain-selection-verified--2026-11-29).

**2026-11-29 — Interruption and recovery review.** Independent review
found that a candidate gateway could have handled traffic before exiting,
and that interruption during pointer publication could leave a partial
release record. Repairs passed the complete synthetic cutover suite.
Separate production readback confirmed the input and service scopes.
Live effect verification awaits the production adapter and authenticated
probes. Human effort and comparative savings remain unknown.
[Review and verification](spec-e1-guarded-production-cutover.md#verification).

**2026-11-29 — Production inspection and authenticated baseline.**
Review reproduced policy byte drift and network alias drift that the
original observer missed. The installed production Compose parser
verified the raw environment round trip. The first read refused the
historical PtS Compose label. An independent label read and a focused
red/green repair were followed by a successful production rerun. The
operator's sign-in enabled the exact Studies and PtS checks in parallel.
Live dispatch and accepted-work settlement remain open. Human effort,
billing and comparative savings remain unknown.
[Review, live result and scope](spec-e1-production-host-inspection.md#verification) ·
[Authenticated baseline](../../apps/leave/docs/activation-next-session.md#production-host-preflight-passed--2026-11-29).

## Current scorecard

| Measure | Observation | Interpretation |
| --- | --- | --- |
| Whole-story inference cost | Unknown | Resumed-root reports; billing null. |
| Human review/repair time | Unknown; manual timing optional | R16: missing time stays unknown, never zero; report coverage. Other measures remain usable; proxies are separate and human-inclusive totals remain incomplete. |
| Workflow/model savings | Not tested; D01/D02/live D04 deferred; D03 one mutation verified | D02 local mechanism remains historical; deadline stop, controls and setup rework establish no portability or savings. |
| Product opening performance | Both ordinary workloads and all 185 witnessed intervals passed in `proof-WT1gNk`. All Save receipts reconciled. | The current local opening workload qualifies at both scales. Earlier unstable-window results retain their evidence and scope. |
| Measurement readiness | B0-marker147requests/5sessions; earlier A155/5 and readiness212/6 retained, configured Sol High | B0 marker isolates its window but includes D02 desk/setup/review. Earlier windows overlap; never sum/subtract. No whole-story, billing or human-inclusive total. |
| Evidence-discovery rework | Current drivers duplicated known November9 investigation/setup repairs | Concrete baseline failure, not tool/model savings; reconcile canonical linked evidence before a future probe. |

## Evidence and next inspection paths

**2026-11-29 — Grant cleanup and production parser.** The cleanup
reused the exact native-qualified SQL and narrow host login. It
compared the starting and expected final ACLs before commit. A
separate read verified the result. The installed production Compose
version differs from the local version. Both models parsed there
directly without resolving environment files. Installation and
service activation remain pending.
[Grant and file-staging checkpoint](../../apps/leave/docs/activation-next-session.md#temporary-grant-revoked-and-candidate-staging-proposed--2026-11-29).

**2026-11-29 — Start-on-approval production migration.** Approval
opened the internal execution window and one operation completed 38.6
seconds after binding. Read-only reconciliation confirmed the original
terminal report, both owner heads and clear release markers. The
retained six-service topology matched preflight. A scoped original-login
read bound the remaining temporary grant to the locally qualified
cleanup. This observes one successful flexible dispatch. Human time,
billing and comparative savings remain unknown.
[Verified operation](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-leave-migration-completion.json) ·
[Cleanup proposal](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-command-owner-grant-cleanup-proposal.json).

**2026-11-29 — Removed the fixed approval slot.** The proposed
clock-bound Leave migration expired before the operator's reply.
Readback confirmed unchanged preflight and absent invocation.
The user reported being the sole production user, so the next
migration proposal starts on approval and preserves the launcher's
execution budget. This records coordination rework. Timing benefit
remains unmeasured.
[Start-on-approval proposal](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/migration-launch-on-approval-proposal.json).

**2026-11-29 — Candidate cache and temporary grant cleanup verified.**
The production staging successor imported only the two remaining
images. A separate read verified both exact OCI digests for each of the
three imported images and the existing retained service configuration.
The local successor reused the original managed fixture and its
standing authority, added restricted-role and rollback controls, and
disposed of its eight containers and two volumes. The result closes
the synthetic cleanup qualification and leaves production migration
and the separate revoke pending authority.
[Readiness and migration window](../../apps/leave/docs/activation-next-session.md#candidate-cache-complete-and-migration-window-proposed--2026-11-29).

**2026-11-29 — Partial cache import and dispatcher review.** The cache
import's Access postcheck compared Docker's manifest ID with the config
digest. A read from the production content store confirmed both
expected bytes. The same read distinguishes them in the two-image
successor. The launcher review reproduced an unreconciled connection
loss and a window expiring after host preflight. The repaired command
used the real adapter and coordinator in synthetic tests and the
reviewed diff survived workstation interruptions. Compilation, review,
and local verification closed with 44 passes. Leave and People staging
and actual production dispatch retain their separate authority.
[Cache and launcher checkpoint](../../apps/leave/docs/activation-next-session.md#access-cache-verified-and-two-image-staging-prepared--2026-11-29).

**2026-11-29 — Scoped recovery and cache readiness.** The user asked
why routine cutover depended on a provider-wide write freeze. The
existing scope approval and the rehearsed six-service recovery let
the release reuse current data, with bounded drain for affected
services. Fresh cache inspection identified only Access, Leave and
People as missing. The first cache check flagged Docker's tagged APISIX
reference spelling. The successor verified its exact descriptor and
platform. The existing migration coordinator passed all 17 checks.
The initial batch deadline stopped the third archive. The bounded
successor reused verified blobs from completed archives and produced
the same expected People manifest and config. An independent read
verified all descriptors. The sealed cache-only invocation refused
before transport without explicit approval.
[Runbook](../../platform/deployment/LEAVE_PILOT.md#compatible-release-recovery-for-leave-epic-1) ·
[Cache evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/candidate-cache-diagnostics.json) ·
[Staging offline verification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/cache-stage-offline-verification.json).

**2026-11-29 — Production preflight resumed.** The stale Compose hash
refusal surfaced a real overnight certificate change. The independent
public TLS observation and read-only migration checks agreed with the
fresh topology. The archived local qualification was reused with the
verified current mount bindings. The current-data recovery gate remains
open while the provider's write-drain procedure is unqualified. This
segment adds evidence on rework and handoff, with no measured savings.
[Reconnected readiness](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-readiness-20261129/reconnected-readiness.json).

**2026-11-29 — People runtime publication verified.** The single-image
push and independent immutable registry read matched the exact local
image exercised through recovery. The same Compose parser accepted the
updated archived models. Fresh production topology and owner observations
stopped at the SSH transport. Provider backup metadata was current.
The controlled release and validated recovery remain open.
[Publication and read-only preflight](spec-e1-integrated-owner-cutover.md#registry-verification-and-controlled-release-preflight).

**2026-11-29 — Gateway-first recovery completed.** The two gateway
startup receipts, exact phase observations and independent disposal
closed the integrated local proof. The change in startup order got past
the earlier interruptions on this run. The WSL restart trigger, human
time, billing and comparative savings remain unknown. The exact People
runtime now has a separate digest-bound publication proposal.
[Integrated result and next release step](spec-e1-integrated-owner-cutover.md#integrated-local-recovery-passed).

**2026-11-29 — Second WSL restart.** The retry reached migration and
entry-discovery acceptance again. Docker created the candidate gateway.
WSL restarted before the running gateway witness or final result. The
next packet changes startup order and preserves an early gateway receipt
before starting the remaining owners. Both phases retain the full
checks. Thirty offline tests passed. Native recovery remains open.
[Interruption and gateway-first packet](spec-e1-integrated-owner-cutover.md#second-wsl-restart-and-gateway-first-packet).

**2026-11-29 — Corrected discovery qualified before a local restart.**
Both restricted SQL discovery projections passed. All eight candidate
processes started. The Linux environment restarted before the gateway
health and retained recovery results. Independent inspection verified
the 20 stopped containers, expired relay process and empty retained bridge.
The next nonce carries the same workload and limits into disjoint private
bridge ranges. All 29 offline checks passed. The fresh native approval
and integrated recovery result remain open.
[Interruption and retry](spec-e1-integrated-owner-cutover.md#local-restart-and-sealed-retry).

**2026-11-27 — Candidate startup after the relay correction.** The larger
PostgreSQL relay budget carried the frozen constructor and all seven
owner migration ledgers. The candidate produced genuine Save and file
finalization receipts. Directory rejected the prepared fixture's missing
entry permission through the exact protected discovery assertion. The
next packet uses the owner command and witnesses the restricted SQL
projection before startup. It also leaves bounded receipts if a later
check fails. Independent inspection recorded the 21 clean stops and
empty bridge. The correction passed 29 offline checks and the Directory
suite passed 19. Same-data recovery and comparative savings remain open.
[Candidate evidence and correction](spec-e1-integrated-owner-cutover.md#candidate-directory-fixture-correction).

**2026-11-27 — First integrated native run.** The approved invocation
ended in database setup. Independent readback confirmed two clean stops,
an empty retained private bridge and relay termination. The constructor
connection reset after successful authentication. A revised byte limit
and closure counters provide a controlled follow-up for the suspected
transport limit. The correction passed 25 offline checks and awaits
one-use approval. The native outcome and fixture custody are measured.
The review and repair elapsed effort and comparative savings remain open.
[Native attempt and correction](spec-e1-integrated-owner-cutover.md#native-attempt-and-relay-correction).

**2026-11-27 — Integrated owner rehearsal prepared.** The local packet
binds one synthetic PostgreSQL, GoTrue and Storage fixture to eight
candidate and six retained services. Docker's internal bridge behavior
required two bounded host loopback listeners for owner bootstrap. Review
repaired People module order, Directory discovery, original Save
comparisons, the file checks and invocation custody. Nineteen offline
checks passed and all 16 cached image configurations matched. The freshly
sealed invocation refused absent authority before recording the claim.
This result prepares the next Leave activation prerequisite. Native
behavior and cleanup require the separate approved invocation. The marked
usage covers preparation through sealing. Billing, human effort and
comparative savings remain unknown.
[Build and review](spec-e1-integrated-owner-cutover.md) ·
[Usage window](../../.local/factory-usage/reports/7b182f6b1cc258758b568890.json).

**2026-11-27 — People startup with the projected cutover inputs.** The
pre-start Compose evidence could pass with an origin the default
People process would refuse. The earlier packaged HTTP proof used a
loopback relay. The regenerated validator now accepts the exact private
alias and a shared People validator accepts the hosted TLS settings.
Both RED controls, the first stopped native probe and the corrected
terminal proof are retained. The final local build accepted startup and
sent the exact scoped request to the synthetic Access peer. The PtS and
Content integration inputs are bound for the next packet. The marked
usage includes repairs, local builds and reconciliation. Final recording,
human effort, billing and comparative savings are outside its coverage.
[Build and startup evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/people-access-cutover-origin-20261127/people-runtime-startup-verified.json) ·
[Usage window](../../.local/factory-usage/reports/b8cf7e0d0d4623c6f029b914.json).

**2026-11-27 — Served candidate and retained APISIX routes.** The
archived static config matched the live fingerprint. The first packet
served both route sets and stopped at the synthetic peers' exit check.
The corrected packet added PID 1 signal handling, verified real browser
preflight responses and the HEAD wire body, and distinguished gateway
denials from upstream responses. The corrected native run passed in
9.241 seconds. Independent readback confirmed both fixture removals.
The next PtS and Content test can use the exact cached images and one
synthetic PDF. Continue D00 at the integrated owner cutover. The usage
report covers the marked segment through reconciliation. Final recording,
human effort, billing and comparative savings are outside its coverage.
[Gateway evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/running-cutover-gateway-20261127/running-cutover-gateway-verified.json) ·
[Usage window](../../.local/factory-usage/reports/8febc79f6bc1ee64ffb965da.json).

**2026-11-27 — Exact retained Studies recovery.** The retained validator
rejected the candidate's exact source map. Using the archived retained
qualification let two restricted read-only owner sessions prepare the
correct artifact on the same synthetic PostgreSQL fixture. The corrected
native run passed real Save, retained startup, exact note and receipt
reload, owner and public data preservation, TLS and the current PtS
authorization decision. A blind review improved the original
acknowledgement comparison, snapshot coverage, input binding and denial
checks. The fixture and local scratch checkout were disposed of with
receipts and source preimages retained. Continue D00 at the integrated
running cutover. The usage report covers the marked segment through
reconciliation. Final documentation is outside that sample. Billing,
human effort and comparative savings remain unknown.
[Recovery receipt](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/retained-studies-recovery-20261127/retained-studies-recovery-verified.json) ·
[Usage window](../../.local/factory-usage/reports/e34ef124c6e4d3418cb4a3c4.json).

**2026-11-27 — Eight-service cutover configuration.** D00 observed
the live read-only configuration binding, both Compose models and
the exact eight-to-six local container transition. The configuration
scope passed. Same-data serving and recovery remain open.
[Independent qualification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/eight-service-cutover-20261127/cutover-configuration-verified.json).

**2026-11-27 — Leave hosted coordinator.** D00 recorded the local
protocol tests, blind review repairs, production image staging and
read-only owner preflight. The exact service inventory is ready for the
next cutover and recovery qualification. [Coordinator evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-coordinator-20261127/coordinator-readiness.json).

**2026-11-27 — Leave-only job qualification.** D00 recorded a setup
failure, the corrected package run, and a final run after three blind
review repairs. Its production effect is evidence for the hosted
coordinator, with activation and recovery still to qualify.
[Independent receipt](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-migration-qualification-20261127/qualification-completion.json).

**R44 guarded resolver fixture.** [Design](../../.local/e1-access-resolver-fixture-design/20261118T164858Z/design.md) and
[independent source screen](../../.local/e1-access-resolver-fixture-design/20261118T164858Z/independent-screen.md) record the prospective
per-lease target adapter, isolated DNS witness, sole reaper and separate shutdown
cohort. Source-only; no native or old qualification replay.

**R42 system resolver ownership.** [Candidate and isolated proof proposal](../../.local/e1-access-resolver-readiness/20261118T154653Z/findings.md) define expiry, individual child reaping and independent progress evidence.

**R41 resolver candidate.** [Findings](../../.local/e1-access-resolver-readiness/20261118T153139Z/findings.md) record the candidate’s channel ownership, binding limits and missing deployment policy.

**Latest R40 source-only readiness.** [Findings](../../.local/e1-access-acquisition-readiness/20261118T152134Z/findings.md)
and [independent HTTP subdesign](../../.local/e1-access-acquisition-readiness/20261118T152134Z/http-boundary-design.md)
record the unchanged acquisition prerequisite, deadline handoff and entry-oracle gap.
No code, runtime proof, native/resource operation or qualification ran. The retained
BMAD workflow and every earlier reopening condition remain authoritative.

**Latest R39 native result.** [Parent reconciliation](../../.local/e1-access-b6/20261118T150600Z/parent-native-reconciliation.json)
and [terminal outcome](../../.local/e1-access-b6/20261118T150600Z/terminal-outcome.json) cover the single
approved pass and guarded cleanup. This closes the acquired-lease and confirmed
queue-waiter mechanism proof within its stated scope.

**Previous R38 approval and restoration.** [Relocation](../../.local/e1-access-runtime-restoration/20261118T145309Z/relocation-receipt.json)
and [portable result](../../.local/e1-access-runtime-restoration/20261118T145309Z/portable-result.json) establish exact runtime custody
after the approved file move and prospective two-line correction. The fresh native
checkpoint awaits separate approval.

**Previous R37 custody investigation.** [Isolated bootstrap](../../.local/e1-access-runtime-custody/20261118T144209Z/bytecode-provenance.json)
and [historical correlation](../../.local/e1-access-runtime-custody/20261118T144209Z/historical-correlation.json) establish
the missing `-B` mechanism and match B5 timing. Exact three-file relocation
is proposed. The retained bundle and original receipts remain in place.

**Previous R36 execution stop.** The approved launcher stopped before setup on exact
runtime inventory. The [terminal receipt](../../.local/e1-access-b6/20261118T143554Z/terminal-outcome.json)
and [inventory diagnostic](../../.local/e1-access-b6/20261118T143554Z/bundle-inventory-diagnostic.json)
record one launch, zero native matrix invocations and matching provider state.

**Previous R35 portable completion:** [verification](../../.local/e1-access-b6-implementation/20261118T133110Z/verification.md),
[source-bound native proposal](../../.local/e1-access-b6-implementation/20261118T133110Z/native-approval.md)
and final reviews/source/test/usage/custody receipts in the same frame. No native
frame/window or fixture exists. Model switch is adoption at a declared boundary,
not a controlled comparison. R30 and all wider Leave gates remain open.

**Previous R34 design** is [complete for the narrow mechanism](../../.local/e1-access-terminal-ownership-design/20261118T131823Z/design.md).
The same frame owns source/custody/cross-check/usage records. B6 is a proposal only;
R30 and all broader Leave gates remain open.

**Previous R33 readiness** is in [the findings](../../.local/e1-access-reborrow-shutdown-design/20261118T130616Z/findings.md)
with source reconciliation, usage and custody receipts in the same frame. B5 is
terminal and its native archives remain in `.local/e1-access-b5/20261118T115143Z/`.
The R31 design and B5 checkpoint preparation remain historical.

**Latest R30 continuation:** `.local/e1-access-acquisition-design/20261117T065940Z/`
contains `findings.md`, source identities/excerpts, continuation custody, completion
usage/outcome and terminal preservation audit. No complete acquisition mechanism or
new checkpoint; preserve the B4 narrow pass and prospective-repair distinction.

**Current continuation:** `.local/e1-editor-open/20261115-cadence-followup/` contains
`continuation-segment.json`, `factory-configuration.json`, `factory-segment-outcome.json`,
`retained-cadence-attribution.json`, `diagnostic-attribution.json`, `db-attribution.json`
and `historical-diagnostic-reconciliation.json`. Usage snapshot:
`.local/factory-usage/reports/afcef0746ddf0f75193ef5dd.json`.
**Do not miss the completed November9 diagnostic:**
`.local/e1-cadence-diagnostic/20261109T061228Z-repair2/results.md` and
`parent-terminal-audit.json`; connection/query/hop spans already exist there.
Canonical proposed follow-up:
[Access](../../platform/docs/architecture/contracts/access-pooling-and-own-decisions.md),
[shared work](../../platform/docs/architecture/contracts/shared-work-configuration.md),
[delivery proposal](spec-shared-work-profiles-and-access-performance.md).
They remain proposed/draft, with shared-work Q1/Q2 open. Do not duplicate them or
convert them into implicit implementation authority.

**Latest planning/study continuation:** `.local/e1-access-readiness/20261115T184531Z/`
preserves `continuation-segment.json`, all prior usage/report hashes, working-file
inventory/preimages, actual `factory-configuration.json`, `performance-reconciliation.md`
and D01 plan/pinned sources. [D01 desk result and next bounds](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d01-canonical-spec-feasibility.md).
The current root's boundary usage/outcome is in `factory-segment-outcome.json`; do not
rerun or add overlapping snapshots. Existing D00 whole-story attribution limits remain.

Preserve original markers:

- D2-B: `.local/factory-usage/bindings/0f38cc3228f23f1cddfab63f.json`, root
  `01a1baa9-2f39-7741-a3b8-8149440d4a0f`, start `2026-11-08T10:21:51.599024+00:00`.
- Opening: `.local/factory-usage/bindings/c1b66695c3aae3cfd881df68.json`, root
  `01a1bbbc-a231-74e2-b716-8629b7101a21`, start `2026-11-08T19:45:47.393556+00:00`.

Historical partial reports, not study outcomes:

- D2-B: `.local/factory-usage/reports/a6fdc0cbe8af12248f8bf259.json`, root
  `01a1bbbc-a231-74e2-b716-8629b7101a21`, observed `2026-11-08T18:02:24.935352+00:00`;
  632 requests, `thread_window_only`. This root is also the later opening start root:
  blanket addition of root totals is unsafe without checking time boundaries.
- Opening: `.local/factory-usage/reports/8933d255b41ae82d40ea0e3d.json`, root
  `01a1bcb2-fd9b-7d82-9c91-118f8d7777cc`, observed `2026-11-08T21:22:23.599698+00:00`;
  582 requests, `thread_window_only`. Its 96 unlinked sessions are observation-window
  counts, not established members of this delivery.

Product truth: [opening evidence](../../apps/leave/docs/testing/e1-editor-opening-evidence.md).
Inspect `.local/e1-editor-open/20261108T190348Z/coordinator-full-nonpass-audit.json`
and `platform/deployment/.local/e1-d2-b/proof-rZosb7/native/editor-browser-result.json`.
Start with editor19/tick100, editor0/tick101 and editor1/tick102; their previous actions
overran their slots. Preserve raw timing and membership, use clock-local attribution,
and inspect retained observations before adding instrumentation. Do not copy private
fixture contents or whole logs into reports.

## Results log

**2026-11-15 — R03, Leave continuation and retained-failure attribution.** Current
root/configuration and boundary are in
`.local/e1-editor-open/20261115-cadence-followup/continuation-segment.json`.
Observed turn metadata is `gpt-6.1-sol` / `high`; it is not independently verified
provider routing. Frozen delivery forbids resetting begin; this timestamp records a
continuation after initial read-only reconciliation, not a replacement story start.
Original two bindings and two completion reports have preservation hashes.
TokenEconomizer configuration is unchanged: global disabled, repository enabled with
loopguard nudge, microskills/repomap off and toolprune propose. Effective hook execution
and session-specific overhead are not yet established. No challenger installed/run.

Independent retained-data analysis:
`.local/e1-editor-open/20261115-cadence-followup/retained-cadence-attribution.json`
and its executable `audit_retained.py` bind the raw result hash and all 222 completed
Open journeys. The overrun-causing actions are editor19/tick99 (6934 ms), editor0/tick100
(8194 ms), editor1/tick101 (5003 ms); the subsequent missed ticks are 100/101/102.
Browser save acknowledgement is 2197/2104/2171 ms; browser Open-to-ready is
3084/3154/878 ms. Node ready-receipt-to-asserted-read adds 816/1950/267 ms; these are
separate clock-local intervals, not additive allocations of the whole action.
Five retained service logs are empty. HTTP waits and automation delays coexist;
service/network/host causes and fill/Close/assertion step attribution remain unknown.
No new application performance run, fix or qualification is claimed. Both-scale
qualification remains open and precedes D3. Next: one bounded, separately labeled
instrumented diagnosis with unchanged runtime/security and workload acceptance policy.
Host observation is about 11 GiB available on Windows versus 785 GiB Linux virtual
capacity; reuse qualified dependencies and retained synthetic resources, avoid payload
copies. Factory cost/time is still unmeasured for this unfinished segment.

**2026-11-15 — R04, diagnostic setup correction.** The predeclared one-workload
diagnostic is isolated under the continuation frame; `diagnostic-plan.json` records
1000-only, 20 editors, original cadence, 120s warmup/600s measurement and no qualification
credit. Setup attempt1 failed before browser traffic because raw provider-custody URLs
use `postgresql`, whereas People requires the `postgresql+psycopg` configuration
normally produced by native provisioning. The local driver now performs that same
URL-driver normalization. Attempt1 and exact source/plan preimages are retained;
its 42.39s supervised elapsed time is diagnostic setup/rework, not application latency.
Provider exit0/noOOM, no timeout/forced termination, source custody and all23original
services independently preserved. Exited People process1 remains a recorded failure.
Attempt2 is the first workload attempt and is active; no repeat-until-pass or full
qualification replay. Current-session TokenEconomizer state exists; its presence and
configuration do not measure hook coverage/overhead. See `factory-configuration.json`.
Next: inspect instrumented outcome, separate product performance from factory effort,
and keep both-scale qualification open until its own actual evidence passes.

**2026-11-15 — R05, instrumented workload nonpass and narrower attribution.**
`diagnostic-attribution.json` / `audit_diagnostic.py` under the continuation frame
independently audit the first workload attempt:480warmup offers but465operations/acks
(coalescing/integrity nonpass), then66offered/acknowledged saves and4Open/Close in
25.782s measurement before three cadence overruns. Two slow Leave opening server
spans are6158/5546ms, with5498/4698ms in five awaited owner HTTP-to-headers calls;
659/845ms remains local/body/scheduling time, not measured SQL. Runner steps and
browser measurements separately witness slow confirmed saves and Opens. Current
host samples plus safe process metadata establish CPU-heavy tests in another
repository; those processes are preserved. Historical interference is unknown.
No runtime fix, isolated comparison, stability or both-scale acceptance is inferred.

Terminal supervision records211.858s diagnostic invocation time, source equality,
all23original services preserved, ordinary/requested termination of all children and
provider exit0/noOOM/noDead/stopped. Failed attempts and borrowed resources remain;
no disposable successful fixture exists to delete. No study-owned service remains
from that attempt. A distinct narrow probe (`db-probe-plan.json`) now captures actual
Psycopg acquisition/execute elapsed time without SQL/payloads:1000/20editors,30s/20s,
240s cap. This is an attribution probe, not another qualification attempt or a
repeat-until-pass. Do not choose a speculative application correction or another
full run from contended/unattributed data. Factory setup/rework/tool waits and
application milliseconds remain separate; usage completion still pending.

**2026-11-15 — R06, DB probe and historical-evidence reconciliation.** The connection/
query microprobe retains its own setup nonpass (Directory's qualified environment
has no Psycopg) and corrected first workload. Observation was restricted to actual
PostgreSQL owner services, with no dependency change. Warmup120offers/operations/acks
passes;19.751s measurement stops at62offers/operations/acks,3Open/Close and one
cadence overrun. `db-attribution.json` records per-trace elapsed waits; Access ordinary
capability/context median connection waits about58/57ms and People about51ms coexist
with provider/query/other waits. This does not show pooling alone fixes the original
tail. Terminal setup/workload invocations30.569/105.484s preserve sources/original23
services, provider exit0/noOOM/stopped and no timeout/forced termination.

During canonical follow-up inspection, the coordinator discovered the already completed
November9 isolated diagnostic **after preparing new drivers**, including the same
URL-driver and optional-Psycopg setup failures already documented there. Its2400saves/
120Open/Close non-reproduction and nested connection/query/hop evidence were missed by
the older continuation pointers. This is avoidable evidence-discovery/setup rework;
do not omit it from the factory baseline or call it a saving. The canonical Access
proposal references that evidence and remains proposed, not ready implementation.
`historical-diagnostic-reconciliation.json` binds the prior receipt hashes.

The new probes refreshed synthetic sessions and wrote new autosaves into the borrowed
original proof-rZosb7 database. Historical raw files remain unchanged, but its old105445
outcome/data observation is no longer current. Do not claim original fixture data was
byte-preserved. No rollback/deletion attempted; failed/borrowed resources retained.
No further load selected; next resolve existing proposal/readiness and disclose host
conditions before any new checkpoint. Product qualification and D3 priority unchanged.

**2026-11-15 — R07, D00 continuation usage and decision.** Existing reader snapshot
`.local/factory-usage/reports/afcef0746ddf0f75193ef5dd.json` observes71requests from one
Sol/High root through18:26:04.866888Z:185219uncached +10544000cached input tokens,
47822output tokens (15879reasoning included in output). It is `thread_window_only`,
not whole-story cost. One unlinked session in the window is not attributed. Actual
provider routing, billing, human time and unfinished-turn duration remain unknown;
zero completed-turn observations do not mean zero elapsed effort. Original two start
bindings and two historical reports are hash-unchanged. No inherited usage was added.

An initial invocation supplied an ISO timestamp, but the existing CLI accepts only a
date and returned `factory_usage_unavailable` without a report. One corrective date-only
invocation succeeded; no begin/reset or retry loop. Its window includes the initial
same-root reconciliation before the manual timestamp, and excludes subsequent report
maintenance/final response. `factory-segment-outcome.json` records these exact limits,
independent outcomes and four diagnostic invocation durations totaling390.30s. Those
durations include setup/load/shutdown waits, not model compute or whole delivery time.

Decision: **continue D00 collection with these limits** at the next naturally new
delivery boundary; no new telemetry utility or acceptance gate. Root-window collection
is feasible, exact cross-session accepted-story economics remains unproven. D01's
bounded canonical-spec feasibility check stays next at a clean task boundary; no
challenger installed/run and no savings/adoption decision. Include evidence-discovery
and setup rework when comparing workflows. Current setup stays Sol/High/BMAD and the
recorded TokenEconomizer configuration; neither product nor factory claims a speedup.

**2026-11-15 — R01, baseline coverage audit.** Directly read the two start bindings,
two completion reports and retained independent full-run audit. Both reports are partial
thread windows; billing, human effort and report-level repair counts are unknown.
The retained product audit confirms 500-scale qualification and a 1000-scale nonpass:
511.501 seconds, 2025 offered/acknowledged saves, 102 Open/Close and three overruns.
This establishes evidence availability/limits, not the overrun cause, savings or a new
performance result. Decision: historical context only; begin prospective segment
tracking on the next active delivery root. No runtime, toolchain, model/review policy,
usage-marker, commit or deployment change. Next: Resume here.

**2026-11-15 — R02, continuity setup verified.** Added root instruction routing,
the scoped study protocol, this state record, Leave handoff routing and Build/Build Auto
activation/completion instructions. The real customization resolver confirms only
`activation_steps_append` and `on_complete` changed in the effective workflow; model
handoff, review layers and single usage-report invocation are preserved. Relative links,
whitespace and preservation of earlier root/Leave handoff content pass. Receipts and
preimages: `.local/factory-improvement-study/20261115-continuity-setup/`.
This is configuration validation, not proof of a future session's execution or a product
performance test. User requests a fresh Sol/High session for the implementation work;
no application implementation or load test was started in this setup session.

**2026-11-15 — R08, terminal handoff validation.** Current owning evidence and Leave
handoff now link the November9 completed diagnostic, current failed probes, proposed
contracts and coverage/provenance limits. `handoff-validation.json` verifies relative
links, original usage/raw receipt hashes, November9 raw hash, HEAD/index and all four
terminal source/service/provider checks. `terminal-resource-validation.json` at
18:30:45Z independently finds no surviving member of any owned diagnostic process
group, all23original containers still running and no additional running container.
Windows available11712860160bytes and Linux841744187392bytes are separate observations;
no host reclamation is claimed. Failed artifacts and borrowed synthetic resources
remain retained. No runtime, dependency, commit, push, production or deployment effect.
The synthetic fixture writes described in R06 remain explicitly disclosed.
Next owner action and unresolved product/readiness boundaries are in Resume here and
the updated Leave handoff; no process, scheduled run or permission request is pending.

**2026-11-15 — R09, reconciled evidence and independent Access A readiness.** Current
frame `.local/e1-access-readiness/20261115T184531Z/` preserves root/source/index and
every prior usage binding/report. Turn metadata confirms configured Sol/High, not
verified provider routing. No usage begin/reset. TokenEconomizer global/repository
configuration hashes match R03, with actual hook overhead still unknown. Read-only
BMAD Sol/High investigation mapped A's adapter/cancellation/source-custody risks;
the coordinator checked the relevant source and existing tests. The new A spec stays
draft at checkpoint1; canonical proposals and shared-work Q1/Q2 remain unchanged.

Original500pass/1000nonpass, completed November9 isolated non-reproduction and both
November15 contended nonpasses are reconciled before any new run. November9 raw hash
matches its terminal audit. No historical cause or pooling fix follows; all timing
boundaries and original acceptance stay binding. No load, synthetic write, cleanup,
runtime/dependency change or D3 advance occurred. Include evidence discovery, planning,
workflow render, investigation, output truncation/retrieval, rejected patch/correction
and handoff/validation in factory effort; none establishes a saving. Current shell
Python3.12/uv0.12.9/Node24/npm11 differ from qualified delivery versions; no runtime test
used those defaults.

**2026-11-15 — R10, bounded D01 desk checkpoint.** Predeclared20minutes/6primary reads/
zero installs/paid API calls/tasks. Pinned upstream identity and four source contents
are retained in the current frame. Default deltas duplicate modified requirements;
custom artifact graphs can omit specs, while output paths must stay inside the change
directory. A canonical-read/input plus task/evidence graph is plausible, but actual
instructions/status/validation/archive and behavior-changing feature compatibility
remain untested. Decision: **continue one isolated mechanism test**, under the linked
30minute/zero-paid-inference bounds; no policy adoption, challenger task or savings.
D00 keeps collecting normal-boundary observations without a new accepted-feature gate.

**2026-11-15 — R11, D00 continuation boundary and handoff verification.** Existing
reader ran once with date-only `--since 2026-11-15`, no begin/reset and no overwrite.
Report `.local/factory-usage/reports/3bf0184ac6980904424bc7ce.json` observes52requests
from2linked sessions, all configured Sol/High, through18:56:29.306Z:213177uncached
and5124608cached input,31906output including6039reasoning tokens. One unlinked
session in the observation window is not attributed. This is `thread_window_only`,
including initial discovery before the manual timestamp and mixed readiness/study
work. Do not sum it with prior reports. Billing, human time, hook overhead and total
tool waiting remain unknown. The657.423calendar seconds since the continuation
stamp is neither whole delivery time nor model compute. Completed-turn durations
can overlap and exclude the unfinished root turn; post-snapshot maintenance/final
response also falls outside this snapshot. No accepted-feature sample or saving.

`factory-segment-outcome.json` records outcome/effort/coverage; D01's desk decision
continues only to isolated mechanism proof. `handoff-validation.json` checks6099
working files with changes limited to7declared documentation/planning files, unchanged
HEAD/index, all prior usage/raw hashes, preserved parent frozen intent/Q1/Q2, retained
Leave history/factory log and current relative links. No runtime tests/load/service
processes, fixture mutation/cleanup or deployment were performed. Resource state was
not freshly inventoried; earlier23service/provider observations stay historical.
Next product action: actual checkpoint decision on the prepared Access A draft;
next independent study action: one bounded isolated D01 mechanism test.

**2026-11-16 — R12, approved Access A implementation baseline.** The user approved
and continued only the concrete extraction spec; retained BMAD step03 now dispatches
Sol/High implementation without prior conversation context. New-item marker starts
04:48:04.774510Z on root01a1e085-fc38-7b91-88dd-a7cf58ab6b86. Original opening/D2-B
starts and all prior reports remain preserved. Frame
`.local/e1-access-a/20261116T044803Z/` holds approval/frozen hash, full immediate source
inventory/preimages and resource observations. Characterization is first; formal reviews
and actual native/consuming verification remain pending. B/C/Q1/Q2 are not approved.

Read-only host inventory finds23original running containers, Windows available
11708194816bytes and Linux841706500096bytes; no reclamation claim. Initial sandbox
Docker/WSL observation failures and successful read-only host corrections count as
setup effort. Selected Access interpreter reports Python3.15.0; no qualification replay.
D00 observation continues; D01's isolated mechanism test waits for a natural sequential
checkpoint, with no active Leave methodology/plugin/toolchain change or competitor run.

**2026-11-16 — R13, Access A consuming correctness and retained adapter limitation.**
Final affected390checks pass; actual maintained/fresh `proof-b2RvoT` passes19commands,
26native/18browser groups with747source hashes matching before/after/current at its
freeze. Invocation170.113s includes setup/build/browser/shutdown waiting, not model
compute or latency acceptance. A direct low-level adapter probe then fails55P03 after
local0.152s cancellation and1s row-lock wait; it omitted caller SQL bounds, and no
server lock/backend witness or eventual rollback was collected. Failure/script/schema
are retained. Source parity and the explicit adapter limitation prevent calling it an
extraction regression or guaranteed immediate rollback. A separately declared new-
schema configured-helper probe passes6checks with actual row-lock witness, SQL-bound
cancellation, rollback/lock reacquisition and clean current context. No latency load,
threshold change or historical-incident cause inference. Include probe design/rework.

**2026-11-16 — R14, actual offline package and setup/verification rework.** Offline
Access package succeeds in17.590s. The coordinator's standalone verifier then fails
because it omitted -B: exactly35addedbytecode files, no missing/changed sealed files
and equal input hashes. Failed command, original result and bytecode preimages remain.
Only those generated additions were removed; the same bundle verifies with -B, then
actual Docker context/unprivileged health/identity passes. No dependency packaging
replay. One audit failed on an owner-relative path treated as repository-relative;
its source/failure is preserved and corrected. These are factory setup/repair costs,
not product defects or savings. Actual image/source identities and terminal exit0/
noOOM/noDead,747source custody and23original services are independently verified in
`coordinator-verification.json`. Formal reviews follow, with successful package cleanup
still due; the consuming clone/provider remain retained for the raw-adapter failure.
Opening both-scale qualification and D3 readiness are unchanged.

**2026-11-16 — R15, Access A completion, D00 snapshot and D01 provenance stop.**
Access A's approved frozen intent remains unchanged; BMAD spec is done. Final affected
390tests pass, OpenAPI is current, source-bound correctness passes19commands/
26native/18browser groups, configured-helper actual-role probe6checks and offline
Access bundle/image smoke pass. All three independent Sol/High BMAD layers report
no supported findings or verification gaps; no review patch/deferral. The raw direct-
adapter55P03 probe failure remains evidence of an unproved immediate-rollback property,
not an extraction regression or historical performance cause. Failure/schema/provider/
clone stay retained. No latency workload, threshold change or qualification credit.

Frame `.local/e1-access-a/20261116T044803Z/` retains `reviews/results.json`,
`cleanup-result.json`, `terminal-preservation-audit.json`, `factory-configuration.json`
and `factory-segment-outcome.json`. Successful stopped smoke container and2exclusive
package payloads were removed after exact custody; image/source/logs/preimages retained.
Linux free observation rose165707776bytes, Windows fell196608bytes; physical host
reclamation attribution unknown. All23original services remain running, zero additional
owned services. HEAD/index,6099pre-existing regular files outside the authorized scope,
all60earlier usage files, frozen intent and runtime freeze are preserved.747proof
sources matched before/after; terminal current delta is solely Access documentation.
Terminal-audit setup initially followed4pre-existing fixture symlinks unlike the
baseline inventory; original script/error retained and regular-file comparison passes.
Earlier setup failures, sandbox stall, verifier bytecode mistake/repair, source-prefix
repair and failed raw probe remain part of factory work, with no product fix inferred.

One normal completion reader invocation used date-only `--since 2026-11-16` and the
A spec. Snapshot `.local/factory-usage/reports/fbbca0246a3b58ba2be5ed98.json` observes
155requests/5linked sessions, all configured `gpt-6.1-sol/high`, from A marker
04:48:04.774510Z to05:23:25.136081Z:2120.362seconds of observed factory segment,
including waits/study/setup/review, not whole Leave time or model compute. Tokens:
22408102input, of which21997312cached and410790uncached;88292output includes31594
reasoning. Do not add those subsets. Completed-turn sum747235ms spans5turns and can
overlap; current root's full duration and post-snapshot final writes are absent.
Three unlinked window sessions are not attributed. Billing, human effort, effective
plugin/hook overhead and verified provider routing remain unknown. No prior report
was overwritten or summed; earlier planning and original story starts remain intact.
This demonstrates partial collection at a completed bounded refactor, not savings.
Actual settings remain Sol/High; TokenEconomizer global off, repo on/nudge with
microskills/repomap off/toolprune propose. Selected Node26.11.1/npm12.2.0/Python3.15.0/
uv0.13.1 were used; shell defaults differ. GitHub read-only fetch and registry HTTPS
reads were used for D01; no Cloudflare/production interaction.

D01's predeclared isolated checkpoint stopped before install: exact published
OpenSpec2.0.0 has no gitHead and its decoded registry provenance names
`d12c2817776779e06891d68230773b3bb673b106`, different from the retained desk source
`ea635dd255f8686dcf48626bbcbe0e3fd59b6067`. Cryptographic provenance was not verified;
source/CLI equivalence remains unestablished. No install, schema/status/instructions/
validation/archive execution, paid inference API or comparison task occurred. This is
not semantic rejection or a savings result. [Updated D01 evidence/reopening condition](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d01-canonical-spec-feasibility.md).
Reopen with a separately bounded pinned-source build or verified published-source
pin plus schema/docs reconciliation. D02 is next: pins/manifests/entry points and one
eligible TS/Python pair are inspected/prepared; mise absent, no installation/execution.

Effect on Leave: neutral Access owner boundary is delivered locally; opening historical
cause and both-scale qualification stay open. B/C/People Q1/Q2 remain proposed. Next
product action is B's separate readiness/verification map, never inferred runtime
approval. Next factory action is the bounded isolated D02 checkpoint from the retained
preparation record. Active Leave BMAD/model/plugin/toolchain/assurance stays fixed.

**2026-11-16 — R16, optional human timing and missing-data rule.** The user wants
useful calculations even when manual timing is forgotten. The study protocol now
makes timing optional, records activity scope/source/coverage, and distinguishes
timer measurements, retrospective estimates and interaction-burden proxies. No
human minutes are inferred from characters, interventions, response gaps or tool
waits; missing is unknown, not zero. Sparse timed subsets are not silently extrapolated
or assumed representative. Presented text does not establish that it was read.
No conversation-content collection or usage-reader extension is introduced.

This is a method clarification, not a new timed sample or changed historical result.
Existing usage/elapsed/correctness/rework observations remain useful; full human-
inclusive cost/savings stays incomplete without that component. Use explicitly
hypothetical sensitivity/break-even analysis when a decision depends on the missing
component. No routine manual-timing prompts, experiment, workload or usage-report
replay. Leave gates and D02/B-readiness next actions remain unchanged.

**2026-11-16 — R17, B technical readiness and D02 local entry-point mechanism.**
Continuation `.local/e1-access-b-readiness/20261116T163044Z/` records the same root,
HEAD/index,6102regular working files and all62previous usage files before changes.
No new begin marker or reset. [B readiness](e1-access-b-readiness.md) identifies two
unproved mechanisms: selected Python3.15 asyncio/greenlet compatibility and actual
bounded checkout/cancellation/cleanup/reborrow/shutdown. Sol/High read-only deep
investigation and parent inspection of pinned installed code show SQLAlchemy cleanup
can wait through cancellation and dispose excludes active checkouts. Capability5s,
discovery3s and SQL2s stay distinct. Active B is not ready; [B0](spec-access-pool-feasibility.md)
is a concrete proof-only draft at BMAD checkpoint1, with no runtime/fixture approval
inferred. No application tests/load/dependency change/DB write ran in this continuation.

[D02 result](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d02-retained-toolchain-mechanism.md):
mise2026.11.9 pinned release/archive/binary digests verified; no signer/SLSA verification
claimed. Isolated tasks have no tools table, offline/auto-install-disabled operation,
empty explicit global/system configs and retained Node26.11.1/Python3.15.0. Same TS
schema check and11synthetic Python unit tests pass directly and through mise; deliberate
copied schema drift fails both. No actual usage collection within unit tests. No runtime
download, global install, hooks, active configuration or Docker mutation.

Two coordinator setup failures remain: checksum parser rejected `./filename` despite
matching digests; normalizing the spelling reused the download. First baseline copied
root Zod3.25.76 instead of workspace4.6.7 and stopped with missing `z.toJSONSchema`.
A declared repair restored the intended dependency, preserving first trial/copy/logs.
Large unfiltered release output also added avoidable context overhead. Direct/candidate
TS0.106/0.120s and Python0.171/0.085s are one ordered pair each, confounded by caches,
order and host conditions; they establish no savings. Successful exact archive/binary/
project duplicates cleaned after custody: Linux observed+223928320bytes, Windows0;
physical host reclaim attribution unknown. Failures/scripts/source preimages retained.

One date-only completion report correlated the readiness document, not a new B0
implementation marker: `.local/factory-usage/reports/bd90b83bfa1d07f3731bea22.json`.
It observes212requests/6linked sessions, configured Sol/High, current-day
`thread_window_only` coverage, explicitly overlapping A and human-time discussion.
Readiness has no status frontmatter, so observed status unknown is expected. Do not
sum or subtract snapshots into B/D02 cost or attribute4unlinked day-window sessions.
Input30514696 includes29647744cached/866952uncached; output134486 includes45589
reasoning. Completed-turn3349023ms spans9turns with overlap/waits and lacks the ongoing
root's full duration. Billing, human minutes, hook overhead and provider routing unknown;
manual timing was optional and no observation supplied. Configuration remains unchanged.
Current frame's `factory-segment-outcome.json` holds coverage and source/report custody.

Effect on Leave: no performance credit, historical cause/qualification and D3 gates
unchanged; A remains done, B/C/People/Q1/Q2 proposed/open. Next product action is B0's
real checkpoint decision; subsequent active B integration requires its own readiness.
Next factory action is portable adapter/CI-like preparation under a new bounded plan,
preserving existing pin/provisioning authority. D01 remains deferred with its existing
provenance reopening condition. No commit/push/deployment/production action.

**2026-11-16 — R18, B0 stopped feasibility, review repairs and portable preparation.**
Approved proof-only B0 has its own17:18:21.908164Z marker on the same root; original
delivery starts and63prior usage files remain preserved. The missing-module guard
RED, eager-import setup error, sandbox DNS failure and separately declared network
repair are retained. Selected Python3.15.0/uv0.13.1, SQLAlchemy2.1.4/Psycopg3.3.6 with
only isolated greenlet3.5.6 added pass import, actual driver and frozen offline package.
Active dependency/runtime/wire sources remain unchanged. No toolchain qualification
replay. The lock repair's989851-byte nonexclusive host RX upper bound and wheel size
are not full continuation download accounting; historical download/cache-growth
compliance remains unknown. Repaired monitors cannot backfill it.

One new nonce-bound restricted synthetic clone passes reuse/context/read-only, pool
exhaustion/full and smaller remaining checkout, connect-path cancellation, query
cancellation and interrupted rollback stages. Declared2.2s public-hook exit cleanup
fault yields2.211476758s total/2.193938052s cancel-to-cleanup-end against SQL2s. This
is the first genuine nonpass: matrix stops and active-lease shutdown is unexecuted.
Eventual rollback/value0/lock release and final idle-engine disposal were witnessed;
no ordinary rollback latency, handshake-stall, HTTP/current-grant, historical cause
or full B acceptance follows. Active B deferred; next supported bounded-cleanup
integration design/readiness must precede any new declared focused checkpoint.

All three Sol/High BMAD reviews completed before triage. Ten medium/patch findings
resolved as six proof-control repairs: primary failure persistence/finalization,
original deadline, frame/shared-cache/receive bounds, rollback values, owned query
task cleanup and source staleness. Coordinator also separated ignored-frame tests
from portable repository tests after a60-check pass exposed a checkout dependency
in code inspection. Final44portable checks0.22s and16local controls0.06s pass; no
native/dependency replay. Exact5429-file bundle verifies and original executed source
is archived separately from patched harness. `reviews/results.json`, original and
patched diffs/manifests, fault tests, setup/repair and custody receipts are retained
in `.local/e1-access-b-feasibility/20261116T171821Z/`. Include investigation, setup
failures/repairs, duplicated tool checks, review repairs, test split, source/audit/path
lookup mistakes, truncated output/retrieval, verification and reporting in factory
effort; none establishes savings.

Successful two duplicate environments removed after hash/inventory custody; failed
clone/exact runtime bundle and every original receipt/source preimage remain retained.
Logical removed file bytes106989212; Linux available+1728512bytes and Windows0bytes
are separate observations, physical host reclaim attribution unknown. No Docker
container/volume/prune/trim operation. Earlier host-wide23-service inventory remains
historical; current clone runtime-backend/value observation is in the prior read-only
`coordinator-verification.json`, not a fresh whole-host inventory.

D02 desk preparation now binds current pins and existing13655-entry payload receipts
and specifies explicit toolchain/project roots, same argv, relocated project including
spaces and fail-before-dispatch checks. Prepared limits30minutes/256MiB new disk/
100MiB downloads/90s process/zero external inference calls; actual start/resources
must be declared before execution. No adapter or CI-like run occurred. Existing
provisioning/version authority is preserved; toolchain-ready is not runtime-ready.
[Updated D02 preparation](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d02-retained-toolchain-mechanism.md).

Effect on Leave: proof-only B0 done with deferred active B; no historical performance
cause/fix/latency credit, both-scale qualification or subsequent E1 readiness advance.
Human timing stayed optional and no minutes supplied: unknown, never zero. Billing,
actual provider routing, session plugin overhead and complete tool-wait total unknown.
BMAD/Sol High/review policy and active configuration remain fixed. Completion usage
snapshot and terminal preservation receipt follow at this normal boundary; never
sum overlapping reports or attribute unlinked sessions.

B0 completion snapshot ran once with date-only `--since 2026-11-16` after spec done:
`.local/factory-usage/reports/265669a3197cbd00f264c797.json`. It observes147requests/
5linked sessions, configured Sol High, from marker17:18:21.908164Z to17:45:36.059366Z
(1634.151calendar seconds). Input18206824includes17844992cached/361832uncached;
output82885includes23901reasoning. These subsets are not additional totals.
Seven completed turns sum1194787ms with overlap/waits and exclude the ongoing root's
full duration. Three unlinked window sessions are not attributed. Marker attribution
includes B0 investigation/setup/repairs/review/verification and D02 desk preparation;
it is neither pure implementation cost nor whole Leave duration. Post-snapshot
maintenance/final response is outside coverage. No previous report overwritten,
marker reset, overlapping sum, billing/human-time inference or savings claim.
`factory-segment-outcome.json` preserves this boundary and next actions.

**2026-11-16 — R19, public cleanup candidate and portable deadline stop.** Fresh root
`01a1e591-1790-7393-b521-5f039da84eb0` records6108regular working files/65prior usage
identities in `.local/e1-b-cleanup-d02/20261116T181605Z/`. Existing dirty main/index,
original starts and B0 evidence remain protected. No B0 matrix, dependency/package/
qualification replay, workload, DB or Docker action. Read-only Sol/High investigation
and coordinator installed-code inspection support a public acquired-lease cleanup
candidate in the existing proposed Access contract. Explicit lifecycle, driver-close-
before-cancel, synchronous checkin lease retirement and tracked shutdown need actual
witnesses. [B1](spec-access-bounded-cleanup-checkpoint.md) is a proof-only draft at
checkpoint1. Stalled acquisition before a driver remains unresolved even if it passes.
Active B stays deferred; historical cause/both-scale qualification and D3 do not advance.

D02 declared30minutes/256MiB-new-disk/100MiB-download/90s-process/zero external inference
calls. Sandbox DNS failed before bytes; exact host continuation was requested under the
same limits. When available after the original18:47:58.602648Z deadline, its guard
refused before HTTP bytes (receipt mtime18:59:44.034735Z). No binary, tasks config,
direct/candidate, relocation or CI-like task ran. No silent deadline extension or retry.
Missing-adapter RED and ten fake-payload permission setup errors remain retained.

A separately declared post-stop synthetic-control repair corrected0700fixture modes.
BMAD oneshot Blind Hunter then found missing helper-source identity and subtree-only
disk accounting. Both medium/patch findings were repaired, with helper-drift and
whole-frame/exact-cap cases. Final14synthetic controls pass0.221s; reviewer confirms
repairs and no further supported findings. This is control verification, not real
retained-payload or portable-task feasibility. Original failures/executed sources and
patched preimages remain separate. No measured cap breach is inferred. No successful
download/runtime payload exists to clean; temporary synthetic unit fixtures removed
themselves. Linux/Windows free observations and logical frame size are separate;
no host reclaim claim. No new container/volume was created or inventoried.

**Decision: defer D02**, reopening under a new bounded plan with pinned mise available
within the execution window and repaired controls. D01 keeps its provenance condition.
Next independent item is D03, prepared only: one mutation removes organization-row
binding rejection in an isolated owner copy; existing HTTP tests must detect that
specific wrong decision while valid own decisions pass. No mutation or new active rule
ran. Exact source site/hashes, tests, expected10controlpasses/one specific mutantfailure
and20minute/64MiB/zero-download/30s-process limits are in
`d03-preparation/mutation-checkpoint-preparation.json`; declare actual start/resources
before execution. Authorization/native/RLS/release assurance is not replaced.

Count reconciliation/planning, BMAD rendering, large/truncated reads (including the
avoidable release-metadata dump), incorrect guessed paths, WSL observation refusal,
sandbox DNS, permission waiting, synthetic-mode setup error, proof-control review/
repairs, timestamp correction, checks and reporting as factory effort. Nothing proves
savings. Human timing optional/no minutes supplied: unknown. Billing, routing, hook
overhead and complete tool-wait accounting remain unknown. Active configuration is
hash-recorded without changes. New D02-only marker18:17:58.640660Z excludes early
setup and includes later mixed B1/D03/review work; normal-boundary usage coverage is
recorded in `factory-segment-outcome.json`, with no overlap sums or original resets.

R19 completion reader ran once after the D02 boundary status update, date-only
`--since 2026-11-16`: `.local/factory-usage/reports/452ef63d09bf166d02de83de.json`. Observes38requests/3linked
sessions configured Sol High from18:17:58.640660Z to19:09:19.192155Z
(3080.551calendar seconds), with0unlinked window sessions.
Input4431279includes4374272cached/57007uncached; output29407includes7894reasoning.
Three completed turns sum203022ms with overlap/waits and omit the ongoing root's
full duration; the large permission wait belongs to the calendar segment, not model
compute. Marker coverage excludes early reconciliation/design setup and includes later
mixed B1/D03/review work. Post-snapshot maintenance/final response is outside coverage.
No prior marker/report overwrite, overlap sum, billing/human-time or savings inference.
Terminal preservation audit and resource/coverage details are in the new frame.

**2026-11-17 — R20, B1 native stop, recovered reviews and control repairs.**
User `next` approved the concrete proof-only B1/D03 proposal. B1 began
19:40:30.774351Z with original start/resources/deadline and6110regular source/
67prior usage identities. One native invocation reused the existing5429-entry B0
bundle read-only without qualification/dependency/package replay. Exit-fault caller/
disposition1.828153s has independent original0/lock/backend witnesses. Driver-wait
caller1.801028s precedes a still-live server/lock observation;300ms lock reacquisition
fails, stage2.141638s. Executed10s server statement-timeout override violated frozen
scope: retain only nonconforming fault evidence, never unchanged-conditions acceptance/
failure or ordinary latency. Reborrow and active-checkout shutdown remain unexecuted.
Later read-only19:48:33.572795Z observation shows eventual recovery only. Failed clone
and exact executed code/results remain retained; no further native run.

All three Sol/High BMAD layers returned before triage. Original Blind Hunter retained;
only missing edge/verification layers recovered after session recovery. Eleven medium
findings in eight root groups repaired in proof controls, plus two followups. Final
60portable checks pass0.25s; an isolated exact10s-override mutant fails the targeted
regression. Corrected code refuses the ineligible driver-wait stage before lease/
task/SQL: unchanged1500ms server timeout precedes1800ms lease alarm. Eligible fault
and pre-driver acquisition designs remain unresolved. Reviewers confirm source-control
repairs; synthetic verification supplies no native result. Original7failed/16passed
regression RED and sandbox thread-offload stall/exit130 are retained; the stalled
run's supervisor-bound coverage is unknown. Subsequent host checks use28s plus2s
kill grace. Original and patched sources remain separate.

Frame `.local/e1-access-b-cleanup/20261116T194029Z/` retains native plan, executed
sources and result. Resume frame `.local/e1-b1-resume/20261117T022744Z/` holds recovery,
review/control repairs and custody. Setup symlink-verifier error, excessive output,
extra workflow render, sandbox/host repair timing, missing first source preimage,
recovery/path reconciliation, interrupted sandbox checks, review followups and final
reporting count as factory effort. Full first setup-source preimage was not captured;
reconstructed transcript is labelled. No reconstructed evidence is presented as raw.

**Decision: B1 proof done, defer active B.** Next product action is a supported fault
under unchanged bounds and pre-driver acquisition readiness before a new bounded
checkpoint. Access A remains done; C/People Q1/Q2, historical cause, both-scale
qualification and D3 stay open. BMAD/Sol High/plugin/toolchain and assurance unchanged.
Human timing optional/no observation: unknown. Billing, routing, hook overhead and
complete tool-wait total unknown. Overnight permission/recovery gaps are calendar
coverage, not model compute or active human work. No savings claim or overlap sums.

**2026-11-17 — R21, D03 verified retry and D04 desk deferral.**
Recovered original D03 has surviving exit codes but50empty artifact files, including
logs/XML/copied sources. Cause unknown; exit codes alone do not verify the intended
mutant. Original evidence remains untouched. User `retry` authorized a new20minute/
64MiB/zero-download/30s-process isolated plan. Selected existing interpreter, identical
argv/cwd/env/dependencies and inspected synthetic provider/DB doubles yield10control
passes and mutant9passes/one expected failure: foreign-org row200instead503. Parent
independently verified sources, origins, XML, restoration and receipt hashes. Python
socket/DNS/subprocess audit events are not a firewall or C-library bypass proof.
This demonstrates adequacy for one concrete guard, not full authorization/RLS/native/
release assurance, a new global structural rule, runner adoption or factory savings.

Retry `.local/e1-b1-resume/20261117T022744Z/d03-retry/` retains durable atomic/fsynced
receipts/logs, source hashes and38-entry executed-source archive. Successful duplicate
project/tmp removed after custody:272708logical bytes; Linux available observation
rose372736bytes; Windows physical reclaim attribution unknown. Original incomplete
attempt and failed B1 clone remain retained. No Docker/volume/prune/trim operation.

[D04 model desk checkpoint](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d04-model-trial-readiness.md)
uses four official pages under a15minute/zero-install/inference/upload plan. Public
model identity/pricing and data prerequisites are pinned; no actual API availability,
project terms, credentials, route or spend authority was established. No Gemini tool
is exposed; `gemini`/`opencode` commands absent. **Defer live D04** until an explicit
route, authorized project/data/spend cap and common harness exist. Next independent
factory action is bounded D05 no-install desk feasibility and common synthetic task
pack preparation. Model and harness effects must be compared separately. D01/D02
retain their reopening conditions. No active Leave configuration change.

B1 normal-boundary usage reader ran once after spec done, date-only
`--since 2026-11-16`: `.local/factory-usage/reports/8f9aa4d90f7dbc400dd52c0f.json`. Marker attribution
19:40:30.774351Z to02:49:43.222319Z spans25752.448calendar seconds across the
overnight recovery gap;155requests/7linked sessions, all configured Sol High. Includes
original B1 work, failed/nonconforming evidence, reviews, D03 attempts/retry, control
repairs and D04 desk work. Input20074646 includes19728512cached/346134uncached;
output87577 includes28553reasoning. Subsets are not added totals. Nine completed
turns sum1029554ms with overlapping work/tools and omit the ongoing root's full
duration. Three unlinked window sessions are not attributed. Post-snapshot writes/
final response are outside coverage. No prior marker/report overwrite, overlapping
sum, billing/human-time inference or savings claim. Resume-frame
`factory-segment-outcome.json` and `terminal-preservation-audit.json` retain scope,
coverage,6110baseline files/67prior usage hashes, unchanged HEAD/index/frozen intent/
active inputs and5429-entry read-only bundle custody. Only the four authorized
baseline documents differ; two new proof files and the D04 desk note are recorded.

**2026-11-17 — R22, B next design and D05 source-bound desk feasibility.**
User `next` continues recorded design/preparation. Frame
`.local/e1-next-design/20261117T030052Z/` captures6113regular files and all existing
usage JSON identities; same root, no implementation begin/reset. Canonical proposed
Access contract now describes a finite short-statement fault candidate under unchanged
SQL2s/1500ms server/200ms reserve, with actual near-alarm backend/lock/rollback and
observer timing required. No proof source or frozen intent changed. Pinned Psycopg3.3.6
source shows a minimum2s positive connect timeout, pre-attempt address resolution and
multiple attempts; async waiting cancellation removes event-loop registrations but
establishes no explicit native-socket/auth lifetime bound. Optional compiled generator
routing prevents attributing its behavior from Python excerpts alone. Public async-
creator ownership remains hypothetical; an actual partial handshake/auth/resolution
witness and safe late completion are needed before B readiness. No native/test replay.

D05's nine-primary-resource/25minute desk plan uses official GitHub release/tag and
pinned permission/CLI/config sources plus live documentation. Selected release1.19.5
resolves810c0eba1a7348036f8bdf61e6632d0c36c6876c; prospective Linux x64 asset metadata
retained, no download or signature/source-to-binary verification. Live V2 permission
arrays differ from the pinned singular tool-rule schema; custom config path alone
also does not isolate merged sources. [D05 desk result](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d05-harness-readiness.md)
records sources, exact pin, limits and next offline checkpoint. Synthetic closed-fact
task/input and independent coordinator-only oracle are prepared, no model/harness run.
They test plumbing only, not code quality or economics. No secret read, credential
creation, upload, install, paid/inference call or active config change.

**Decision: continue D05 to a separately bounded offline mechanism checkpoint; defer
live D04/D05 pending prerequisites.** First model comparison holds harness constant;
later harness comparison holds exact provider/model/effort constant or is explicitly
combined-system. D01/D02 retain reopening conditions; D03 keeps its narrow verified
mutation result. D06/D07 remain conditional on real consumers. B0/B1 are complete
proof boundaries with active B deferred; A done, C/People Q1/Q2 proposed/open. Current
both-scale performance qualification and D3/fullE1 gates unchanged. No savings.

Count repeated large/truncated local reads and the avoidable unfiltered release-assets
output, source-path lookup, source reconciliation, task/oracle preparation, docs/custody
and reporting as factory effort. No extra workflow render, agent delegation, runtime
or database work occurred. Human timing optional/no observation: unknown; billing,
actual routing and hook overhead unknown. Completion report is a new current-day
thread-window correlation to D05 desk notes, not a reset or incremental D05 cost;
prior B1 snapshot is preserved and overlapping snapshots are never summed.

R22 normal-boundary reader ran once against the D05 desk note, date-only
`--since 2026-11-17`: `.local/factory-usage/reports/c1d1cdee691b52d3d81c6fb8.json`. It observes
96requests/3linked sessions, configured Sol High, **thread_window_only**;
no start marker exists for this read-only note and observed status unknown is expected.
One unlinked window session is not attributed. The current-day window includes earlier
B1 recovery/D03/D04 work and overlaps B1's retained report; it is not incremental D05
cost and is never summed/subtracted. Post-snapshot writes/final response absent.
Frame `factory-segment-outcome.json` records token subsets, completed-turn overlap and
coverage; billing/human minutes/routing/hook overhead unknown. `terminal-audit.json`
verifies6113baseline files outside the four authorized documents, all289prior usage
JSON identities, unchanged HEAD/index and scoped links/whitespace. No runtime fixture
or payload created, no resource reclamation claimed.

**2026-11-17 — R23, D05 offline stop, reviewed control repair and B2 draft.**
User `ok next` continues the recorded offline/preparation scope. No workflow rerender;
existing BMAD snapshot reused. Default bubblewrap capability probe failed on netlink;
exact host capability-only check exits0 with namespaces/network isolated. Linux free
840914776064bytes and Windows16201191424bytes observed; no host reclaim claim. Frame
`.local/factory-d05-offline/20261117T031149Z/` captures immediate working files, HEAD/
index and all prior usage JSON identities. D05 begin03:12:55.369559Z excludes earlier
frame/capability setup; no original marker reset. Selected model/tool/plugin unchanged.

Initial missing-helper RED, then8synthetic guard checks pass. One exact pinned transfer
starts03:15:31.236441Z and stops03:16:01.421985Z, exit1, worker TimeoutExpired. Partial
49479680file bytes retained; full network/protocol-byte accounting unknown. **Actual
process-bound nonpass:** whole orchestration >=30.185544s exceeds declared30s; outer
152s supervisor did not enforce the parent bound. Original overall deadline was not
exceeded. No release-checksum acceptance, extraction, executable/CLI/config/instruction/
permission/resume test or provider/model call occurred. No retry or alternate download.

BMAD oneshot Blind Hunter independently identifies that actual bound failure:
medium/patch. Post-stop plan preserves exact original helper/tests and result, then
adds remaining original deadline/process child bounds, inner25s alarm/2s reserve and
required external28s group supervision plus2s kill grace. Three regression errors
RED, final11synthetic checks pass0.016s. Reviewer confirms source-control resolution
and archived hashes; actual patched execution remains unverified. Separate scope
controls/frame inspection do not backfill original cap compliance. Failed partial
archive retained for investigation; no successful disposable runtime fixture exists.
No Docker/volume/prune/trim action or byte/host reclamation claim.

**Decision: D05 checkpoint done, defer offline execution.** Reopen only in a new bounded
plan with corrected whole-process supervision and verified complete pinned payload
available within its limits; no implicit partial-file retry or stopped-plan extension.
Live D04/D05 still need route/project/data/spend/shared-harness conditions. No adoption,
quality comparison or savings. Continue D00; next independent D08 preparation can use
the retained D03 mutation case/oracle without rerunning it or installing an eval runner.

Read-only Sol/High product investigation recommends keeping pre-driver acquisition
separate because its resource-lifetime mechanism remains unresolved. The concrete
[B2 acquired-lease draft](spec-access-short-statement-cleanup-checkpoint.md) covers a
finite short-statement fault, timestamped near-alarm/server evidence by original SQL2s,
then reborrow/active-checkout shutdown only after pass. At BMAD checkpoint1: no B2
begin, fixture or implementation. B0/B1 stay complete/deferred, active B unchanged;
C/People Q1/Q2, historical cause/current both-scale qualification, D3/fullE1 gates open.
Scaffold/shared UI/agent context/ADRs: no change. No commit/push/production action.

Include capability/setup repair, helper implementation, timed-out transfer, actual cap
breach, review/control repair, source custody, planning and reporting as factory effort.
Human minutes optional/no observation: unknown; billing/routing/hook overhead unknown.
A fresh session is appropriate after this terminal review/handoff before B2 approval
and any new proof. Completion snapshot follows once; no sums or previous overwrite.

D05 completion reader ran once after spec done, date-only `--since 2026-11-17`:
`.local/factory-usage/reports/90d3c756d62a2f54ba8f535f.json`. Marker-scoped2026-11-17T03:12:55.369559+00:00 to2026-11-17T03:22:13.632667+00:00,
29requests/3linked sessions, configured Sol High. Excludes earlier
frame/capability setup and includes mixed D05/B2/review/repair/handoff work. Token
subsets and completed-turn overlap retained in frame `factory-segment-outcome.json`;
1unlinked window sessions not attributed. Ongoing root duration/post-snapshot
writes/final response absent; no pure D05/wholeE1/human-inclusive/billing total or
savings. Prior reports preserved, no sums. Terminal custody verifies6114baseline
files outside four authorized docs, two new specs,290prior usage JSON identities,
unchanged HEAD/index/runtime/config and original failure/executed sources/partial
payload. No successful disposable resources or reclamation claim.


**2026-11-17 — R24, B2 approved start and D08 retained-case preparation.**
User explicitly approved B2 and continued Leave/study. Concrete checkpoint1
approve-and-continue / approve-and-stop / review-spec choices were presented before
implementation; approve-and-continue applies only to the existing proof-only spec.
Retained BMAD snapshot reused, no rerender. New B2 frame
`.local/e1-access-b2/20261117T032655Z/` records6116immediate regular files,294prior
usage JSON identities, HEAD/index and114retained failure/source/payload identities.
Original start03:26:55.970580Z/deadline03:56:55.970580Z pins30minutes/256MiB/zero
downloads/inference and90sper stage. Windows host read after sandbox WSL vsock refusal
observes16155254784bytes free, distinct from Linux840857747456initial observation;
no reclaim claim. New marker03:26:56.878368Z excludes initial reconciliation and
resource/custody setup. Sol High implementation dispatch; coordinator owns reviews.

[D08 desk preparation](../planning-artifacts/research/technical-thoughtworks-radar-for-a-solo-agentic-software-factory-2026-11-15/d08-retained-regression-seed.md)
uses a separate15minute/32MiB/zero-install/download/inference/replay plan in this
frame's `d08/`. Read-only metadata/archive reconciliation passes:16retained evidence
digests,38source members, exact mutation and retained10controlpasses/9mutantpasses/
one expected foreign-org200instead503failure; two valid own decisions remain positive.
One case index and coordinator-only oracle are prepared; no candidate pack/evaluation
run, model quality or economics result. Current coordinator has seen the solution;
future candidates must be context-free with oracle/results/labels excluded.

**Decision: continue D08 as one seed; defer evaluation and runner adoption** until a
real bounded consumer and route/project/data/spend/common comparison exist. Continue
D00 through B2's natural boundary. D05's partial payload/original source and actual
process-bound failure remain retained;11synthetic controls are not patched native
acceptance. D01/D02/live D04/D05 reopening conditions and D06/D07 consumer conditions
stay unchanged. No unattended D09 run or active Leave change selected.

Count initial large/truncated reads, path lookup, custody/space-permission wait,
workflow reconciliation, implementation/review and D08 preparation/reporting as
factory effort. Human minutes/billing/routing/hook overhead unknown; no savings.
B2 is still executing; native and review results/completion usage follow at boundary.


**2026-11-17 — R25, B2 execution stop and terminal review.**
B2's original03:56:55.970580Z deadline expired while host access was pending after
sandbox `network_unavailable` refusal in1.739670s. The host call was interrupted after
1335.6s without execution result; no automatic approval rejection is asserted. Parent
checks immediately before/after expiry find no fixture/private selector, native plan,
attempt marker, matrix or result. All three native stages are unexecuted; no retry or
deadline extension. Current32portable controls pass0.16s. Combined B1/B2 controls
interrupted130and supervised B1 controls timeout124remain incomplete, never passes.

All three BMAD Sol High layers returned before triage. Three independently identify
outer90s/inner89s detached-child lifetime risk. Edge finds receipt-write failure can
skip cleanup. Parent verifies actual-role and pre-setup source-capture gaps. Four
repair groups are control-only under a separate20minute/32MiB/30s-process terminal
plan; no native action. Edge's asynchronous observer-close stall is rejected against
pinned Psycopg3.3.6 direct-unpooled close (no awaited pool-return route); elapsed bound
still applies. `review-triage.json` retains every verdict separately.

Original setup sources were not archived before the refused invocation. Current raw
preflight/terminal snapshots are explicitly observations, not retroactive raw executed
preimages. Original logs/failures/partial D05 payload remain retained. No consuming
fixture/container/volume was created; current provider image/exit/OOM state was not
independently inventoried because access refused. Do not claim unrelated services or
host space were reverified/reclaimed. Selected B0 runtime remains read-only.

D08 preparation is done as one retained seed; evaluation/runner adoption deferred.
D00 includes all reconciliation, interrupted checks, permission calendar wait, reviews,
repairs, source custody and reporting; no active human-time inference from the wait.
Human minutes/billing/routing/hook overhead unknown. Completion controls/usage follow.


R25 terminal control result: all four repair groups and actual-end-time followup
are fixed;45parent checks pass1.36s (1.609737s supervised wall),0failures/errors/skips.
All three original reviewers confirm source-control repairs/no supported residual
finding. Edge withdraws the unpooled observer-close claim. Actual-role flags and
pre-launch capture are prospective controls, not native evidence or historical
custody repair. Import-safety test mistake reached the expired guard before any
fixture/native action; original sandbox logs and the separate new refusal are retained.
Original-defect synthetic counterexamples retain expected failures and confirmed
owned child cleanup. No native fixture was created; no old proof or qualification
replayed. Read-only sealed-bundle custody matches5429entries/pinned provenance.

**Decision: B2 checkpoint done/deferred, native unexecuted.** Do not reissue the
expired plan or interpret45synthetic passes as acquired-lease/active B acceptance.
Next product action is a new bounded proposal after host access is established.
Continue D00; D08 is one prepared seed pending a real consumer, not a runner/model/
harness adoption. Original D05 partial/source/failure and all older reopening
conditions remain. B1 incomplete portable runs remain incomplete. Review/source
inspection, interrupted/import-side-effect setup, control repairs, counterexamples,
permission wait, custody and reporting all count as factory effort. Human minutes,
billing/routing/hook overhead unknown; no savings or host reclamation claim.


B2 completion usage reader ran once after spec done, date-only `--since 2026-11-17`:
`.local/factory-usage/reports/2ed875dfd040ff248020932d.json`. Marker-scoped
03:26:56.878368Z–04:13:34.023964Z:163requests/5linked sessions, configured Sol High,
0unlinked window sessions; 2797.146calendar seconds. Input17015791 includes
16744064cached/271727uncached; output95089 includes49016reasoning. Nine completed
turns sum750882ms with overlap/tool waits and omit the ongoing root's full duration.
The1335.6s permission wait is calendar/tool waiting, never model compute or measured
human-active time. Coverage excludes initial resource/custody/setup and includes
mixed B2/D08/reviews/repairs/handoff; post-snapshot writes/final response absent.
No prior marker/report overwrite or overlap sums; billing/human minutes/routing/hook
overhead unknown. `factory-segment-outcome.json` retains exact coverage. Successful
parent-control scratch alone was removed after source/log custody and child reaping;
logical bytes are in `successful-control-scratch-cleanup.json`, host reclaim unknown.

R25 terminal custody checks6116baseline files: only four authorized baseline
documents differ; HEAD/index,294prior usage JSON files,114prior failure/source/
payload identities, frozen B2 intent, old B1 source and tested control hashes match.
Read-only B0 bundle identity is preserved. Successful parent-control scratch cleanup
removed351logical bytes; Linux available-space observations are separate and Windows
physical reclaim unknown. No Docker/volume/prune/trim operation. Next preparation:
short read-only provider binding guard with proper host permission; only after access
succeeds prepare a new bounded proof proposal and concrete checkpoint1 choices. No
expired B2 reissue or implicit native approval.

**2026-11-17 — R26, read-only host guard and B3 checkpoint1 preparation.**
User continued the recorded next preparation. Fresh root
`01a1e7d1-c727-71a1-a1ff-9bbb3b0640d9`, frame
`.local/e1-access-host-guard/20261117T044528Z/`, captures immediate source/index/usage
custody under a15minute/32MiB/zero-download/inference preparation plan. No new
implementation begin marker; preserve every original marker/window. Retained BMAD
snapshot reused, no rerender or active configuration/tool/model change.

Provider `identity_native_guard.guard()` runs under external20s cap/2s kill grace.
Sandbox refuses `network_unavailable` in0.033154s. Identical host escalation returns
exit0, binding pass0.065969s. Source preimages were captured before either call.
No SQL, clone, proof stage, expired entrypoint or qualification replay. Host binding
is established at observation time, not general runtime readiness or native evidence.

Read-only reconciliation matches nine reviewed B2 sources, parent tested-source
hashes, retained XML45tests/0failures/errors/skips, retained log and sealed-runtime
provenance. No tests rerun; all old native receipts remain absent. No new both-scale,
rollback, acquisition or E1 acceptance. Failed B0/B1/D05 evidence stays retained.

**Decision: continue D00; new B3 draft at checkpoint1, no implementation approval.**
[B3 proposal](spec-access-fresh-acquired-lease-checkpoint.md) covers only the three
unexecuted acquired-lease rows with reviewed repairs and original limits. Next:
approve-and-continue / approve-and-stop / review-spec; only after approval create a
fresh bounded frame/start/deadline. B2 stays stopped, never extended/reissued.
D08 is still one retained seed awaiting a real consumer/common comparison. Other
factory reopening conditions unchanged. No savings or active Leave change.

Normal-boundary usage reader ran once against the new draft, date-only
`--since 2026-11-17`: `.local/factory-usage/reports/ae607de5d8413394b2bda2d9.json`.
It observes18requests/one linked root, configured Sol High, `thread_window_only`
through04:49:14.813862Z. Three unlinked window sessions remain unattributed; no
implementation marker exists. Input1105386 includes1042304cached/63082uncached;
output11410 includes2587reasoning. Subsets are not added totals. No completed root
turn yet; post-snapshot revisions/audit/final response excluded. Prior reports are
preserved without overlapping sums. Billing/human minutes/routing/hook overhead
unknown. Repeated/truncated reads, source lookup/reconciliation, host permission
wait, planning/custody/reporting count as factory effort. No runtime fixture or
cleanup/reclamation; Windows free space was not re-observed during this small
preparation. B3 must capture both Linux and Windows space before disk-intensive work.


**2026-11-17 — R27, approved B3 native nonpass and terminal control review.**
User selected approve-and-continue for the unchanged B3 proposal. New frame
`.local/e1-access-b3/20261117T052755Z/` records immediate custody,12original source
preimages, original05:27:55.725784Z–05:57:55.725784Z native window and fixed limits.
Windows free15,989,121,024bytes/Linux840,824,520,704observed before implementation;
these are free-space observations, not reclamation. Begin05:27:57.913059Z excludes
initial custody/setup; no earlier marker reset. Dispatch configured Sol High.

New binding RED4expected failures, combined49portable passes1.36s. Setup clone
process exits0 in1.763062s; one native attempt exits1 without forced termination,
inner4.148437s/outer5.297065s. Short statements establish a valid unchanged1500ms
near-alarm fault11.981497ms before alarm. Caller/owner/timer/driver finish1.804124315s;
server still observed with backend/open transaction/lock/PgSleep at SQL+1.995110060s.
Original2s expires without disappearance/lock-reacquisition evidence; TimeoutError,
stage2.000779438s. Reborrow/shutdown unexecuted. Parent independently reconciles
XML, receipts, role flags, actual clone binding and archived setup/native sources.

User continuation and reported Codex restart require review recovery. Temporary
diff is found missing twice; cause unknown. Durable scope/hash survives and is used
for resumed review. All three Sol High layers return before triage: Blind none,
Edge2findings, Gap1finding. Three medium/patch repairs: terminate/reap before slow
failure persistence, stopped clone nonce/database binding, actual guard refusal test
with bypass mutation. Former slow-callback defect observed RED; initial old-assessor
imports hit source guards after test changes without receipt writes. Focused23passes;
parent full affected55passes2.08s, zero failures/errors/skips. Exact originally
executed sources/receipts are retained; current repairs are prospective only.
Separate20minute/32MiB/30s-process terminal plan permits no SQL/fixture/native retry
or extension of original window. No patched native result or active pooling change.

Terminal read-only observation records container running/no OOM/exit0/image identities,
clone11,318,963bytes plus then-frame1,416,747bytes, eventual original0/no restricted
backends. Eventual recovery has no SQL2s credit. Failed clone retained. Successful
parent scratch alone archived/verified21files then29,687logical bytes removed;
6,776-byte archive retained. Initial cleanup inventory refuses12pytest current
aliases before deletion; corrected inventory verifies aliases stay inside exclusive
scratch. Linux free-space observations are separate; Windows physical reclaim unknown.
No runtime removal, volume/prune/trim, commit/push/deployment or qualification replay.

**Decision: B3 done/deferred; continue D00.** Next product action: bounded read-only
standard server-cancellation mechanism investigation from retained fault/driver/lease
sources before proposing another native checkpoint. Pre-driver acquisition remains
separate. Historical cause/current both-scale qualification/D3/full E1 stay open.
D08 still awaits a real consumer/common comparison; other reopening conditions unchanged.

Normal completion reader ran once after status done, using absolute spec argument
to preserve the existing relative-argument preparation snapshot. New report
`.local/factory-usage/reports/31fb42a27972b04b1a63f111.json` records122requests/5linked
sessions, all configured Sol High, marker-scoped05:27:57.913059Z–06:00:23.077124Z.
One unlinked window session is unattributed. Input12,134,935includes11,906,816cached/
228,119uncached; output56,730includes23,970reasoning. Subsets are not added totals.
Six completed turns sum790,460ms with overlap/tool waits; ongoing root duration and
post-snapshot writes/final response excluded. Include native failure, interrupted/
resumed reviews, diff recovery, repairs, source custody, cleanup-inventory correction
and reporting as effort. Human minutes/billing/routing/hook overhead unknown. Earlier
markers/reports preserved without sums; no whole-E1/pure-code cost or savings claim.


**2026-11-17 — R28, read-only cancellation investigation and B4 checkpoint1.**
Fresh root01a1e81b-dcc5-70d2-933e-4b0c76188c43 resumes the terminal B3 handoff.
Preparation frame `.local/e1-access-cancel-design/20261117T060842Z/` records6120
working-file identities,309prior usage JSON identities,132B3 retained files,
HEAD/index and seven driver files matching B0 sealed provenance. Initial reading
precedes custody; no implementation begin/reset. The existing rendered BMAD snapshot
is reused for proposal preparation, not rerendered. One read-only planning subagent
returns a supported narrow candidate, not a formal code review or acceptance.

Pinned close does not dispatch cancellation. High-level cancel_safe has a legacy
thread fallback and hidden handle lifetime; the public PGcancelConn API permits
explicit finish under an absolute cutoff. QueryCanceled/checkin must not cancel an
already-claimed expiry worker. SQLAlchemy implicit disconnect checkin is accounted
for; explicit disposition follows owner/worker quiescence. Actual libpq build/runtime
capability remains unknown; proposed preflight refuses before SQL if unsupported.

[B4](spec-access-explicit-cancel-checkpoint.md) is draft at checkpoint1: one new
active-query witness, at most50ms cancellation inside the unchanged200ms reserve,
original SQL2s server/lock evidence, no retry/tuning. Native acquisition/normal-exit/
reborrow/shutdown and integration are excluded. All B3 results/failures remain intact.
No test, driver import, SQL, fixture, runtime/resource inspection, tool acquisition,
qualification replay or cleanup ran. Only source/custody/documentation checks apply.

**Decision: continue D00; await concrete B4 checkpoint approval.** No native approval
is inferred. D08/common-consumer conditions and all older deferrals stay unchanged;
historical cause, current both-scale qualification/D3/full E1 remain open. Report
source investigation, planning delegation and reporting as effort; no savings claim.
Completion reader runs once at this preparation boundary; its path/coverage and
terminal preservation results are recorded in the frame. No prior snapshots are
summed. Human minutes, billing, routing and hook overhead stay unknown.

Completion usage `.local/factory-usage/reports/abc51574e9838d02bc7f1310.json` observes23requests/
2linked sessions, only1with usage, configured Sol High;
`thread_window_only` through2026-11-17T06:15:40.347576+00:00. Linked planning-agent usage is
not present;4unlinked window sessions remain unattributed. Initial
reads/setup are included; post-snapshot writes/final response excluded. No sums,
whole-story/billing/human-time or savings claim. Exact coverage/custody: preparation
frame `factory-segment-outcome.json` and `terminal-preservation-audit.json`.


**2026-11-17 — R29 coordination, approved B4.** User selected approve-and-continue.
Fresh execution frame `.local/e1-access-b4/20261117T061822Z/` captures6121working-file
identities, prior usage/B3/preparation custody and the unchanged frozen intent.
One actual30minute window starts06:18:22.217884Z, deadline06:48:22.217884Z; original
limits remain. Begin06:18:23.086529Z excludes initial capture. Windows sandbox read
refused its WSL socket; identical escalated read exits0,16,506,261,504bytes available.
Linux availability is separately recorded. Sol High dispatch implements the approved
new proof; no runtime result yet. Parent owns review/reconciliation/tracking. D00
continues with all previous markers preserved; D08 and older reopening conditions
stay unchanged. This coordination grants no retry or window extension.


**2026-11-17 — R29 terminal, B4 single mechanism pass and source review.**
One approved attempt passes with actual libpq build/runtime180006/binary capability
before fixture SQL. Caller1.805744926s, server disappearance/original0 bySQL+1.807217116s,
original0 lock reacquisition by1.811215622s under unchanged original SQL2s/1500ms
statement cap/200ms reserve. Four callbacks removed; handle finished; owner/worker/
observer done, checkouts0, FD8→8. Both setup/native process groups exit0/unforced/reaped.
Parent independently reconciles exact10-source manifests and pre-launch archives.

Portable pre-native27passes0.68s follows a preserved sandbox synthetic socket refusal
(26passes/1PermissionError); exact argv passes after host escalation. Parent59passes
before review. All three Sol High BMAD layers return before triage: Blind1/Edge1
same cancellation race, Gap1negative DBAPI coverage. Parent adds actual terminal
observer self-lock/persistence defect. Three groups repaired prospectively, no frozen
intent change: actual caller-cancellation RED9pass/1fail, focused13passes0.25s;
parent affected67passes0.80s, no failures/errors/skips, unforced/reaped. Six real DBAPI
wrappers and broad-classifier mutation close the gap; all reviewers confirm repairs.
No patched native or terminal-observer run. Original native pass and failed terminal
source/log are immutable evidence, not overwritten by repaired controls.

Parent Docker inspection captures existing container running/exit0/noOOM/restarts0 and
image/digests. Reviewed success cleanup verifies nonce/database comment/original0/no
other sessions and actual clone11,318,963bytes, removes only that clone and verifies
absence. Shared provider/images/volumes and all failed clones remain. Successful
parent scratch2,134logical bytes archived/verified then removed;1,960-byte archive
retained. Host physical reclaim unknown; Linux free observations separate; no prune/trim.

**Decision: B4 done for the narrow mechanism; continue D00; defer active B.** Next
bounded read-only readiness resumes retained connect/async_creator250ms acquisition
ownership and normal-exit/reborrow/shutdown gaps before any new concrete checkpoint.
No native approval or replay. Historical cause/current both-scale qualification/D3/
full E1 stay open. D08/common-consumer and older factory reopening conditions unchanged.
Include source exploration, sandbox/setup, review/repair, failed terminal diagnostic,
cleanup and reporting as effort; no savings claim. Completion usage follows once,
marker-scoped from06:18:23.086529Z with initial custody excluded; earlier preparation
report remains separate. Never sum snapshots. Human minutes/billing/routing/hooks unknown.

Completion usage `.local/factory-usage/reports/800e33846ba496ce0c5faf15.json` records155requests/5linked sessions, all with usage, configured
Sol High; `spec_start_marker` through2026-11-17T06:43:54.208856+00:00. Two unlinked window sessions
remain unattributed. Initial custody and post-snapshot writes/final excluded; prior
preparation report preserved separately. No sums/whole-E1/pure-code/billing/human-time/
savings claim. Exact coverage/preservation: frame factory-segment-outcome.json and
terminal-preservation-audit.json.


**2026-11-17 — R30, read-only acquisition ownership and fresh-root coverage.**
Fresh root01a1e84b-d36f-7861-80a0-89348c700da9 resumes terminal B4 using the retained
BMAD workflow snapshot, without rerender or begin/reset. Frame
`.local/e1-access-acquisition-design/20261117T065940Z/` captures6127working-file,
318prior usage and128B4 retained-file identities after initial reconciliation.
Six earlier acquisition observations match;22 source/binary/stdlib identities match
B0 sealed provenance. One Sol High source-only planning cross-check agrees; it is
not a formal review. Current online documentation is newer; pinned source owns the
implementation reasoning.

Pinned DNS resolution uses ThreadPoolExecutor; a running lookup cannot be cancelled
by cancelling its awaiter. Public PGconn start/poll/finish plus AsyncConnection(pgconn)
is a partial foreground-handle candidate, but does not supply bounded DNS cleanup.
async_creator controls completed-driver handover, not all physical creation or later
checkout initialization. No authoritative hostaddr/TLS/freshness profile or supported
cancellable resolver is established in the inspected Access inputs. No complete250ms
mechanism; no new checkpoint/spec/approval request. This is source evidence, not a
new native failure or proof of impossibility for all future resolver designs.

Normal-exit design also remains incomplete: current repaired B4 source retires its
unclaimed lease/timer before close. B4's exact archived active-query pass and67portable
prospective repairs remain distinct. No tests, driver imports, SQL, fixtures, resource
operations, new tools/dependencies, qualification, cleanup, commit/push/deployment ran.
All old windows stay terminal; no missing row was filled. Active B/HTTP authority,
native reborrow/shutdown, historical cause, both-scale qualification/D3/full E1 stay open.

**Decision: continue D00; defer acquisition; no checkpoint yet.** Next bounded read-only
normal-exit ownership design begins at probe_pool_cancel.py:175–213 and pinned public
SQLAlchemy close/rollback/checkin. Acquisition reopens only with supported cancellable
resolution ownership or an explicitly accepted endpoint contract, not repeated source
discovery. D08 and older reopening conditions stay unchanged. Include initial reads,
truncated-output/navigation rework, source/provenance investigation, delegation and
reporting as effort; no savings claim. One completion usage snapshot records fresh-root
coverage without adding earlier overlapping snapshots; post-snapshot writes/final are
excluded. Human minutes, billing, routing and hook overhead remain unknown. See frame
factory-segment-outcome.json and terminal-preservation-audit.json for exact coverage.

Completion usage `.local/factory-usage/reports/097aa72df03327dcc2a4dd8f.json` records37requests/
2linked sessions, both with usage, configured Sol High; thread_window_only through
2026-11-17T07:05:56.708467+00:00. Six unlinked window sessions are unattributed.
Initial reconciliation before custody is included; post-snapshot edits/audit/final
are excluded. No sums, whole-story, billing, human-time or savings claim.


**2026-11-18 — R31, normal-exit ownership design and B5 checkpoint1.**
Same root01a1e84b-d36f-7861-80a0-89348c700da9 continues R30; no fresh-root claim or
begin/reset. Frame `.local/e1-access-normal-exit-design/20261118T105726Z/` records6127
baseline files,8symlinks,321prior usage JSONs and146B4/R30 retained files after initial
reads. Nine pinned source files match B0 sealed provenance. One retained Sol High
planning agent provides a read-only cross-check, not formal review or new inference
comparison. Current online docs support public hooks; hashed pins own implementation.

Default reset can roll back after its event, and explicit rollback then close can
roll back again. Selected public custom-reset candidate disables only default reset,
retains ordinary rollback/bookkeeping and alarm ownership, gates after rollback, and
retires synchronously at checkin before return. Missing identity fails closed; claimed
worker finish/driver-close precedes owner cancellation, with independent lifetime and
record/driver/token protection. Supported design only; all bounded native behavior
remains unproved. [B5 draft](spec-access-normal-exit-checkpoint.md) covers clean return
and a declared post-rollback return barrier under unchanged original bounds, separate
case engines. It does not witness a rollback-network stall or fill/replay old rows.

**Decision: continue D00; await B5 checkpoint1 approval.** No tests, driver imports,
SQL, fixtures, resource operations, installs, qualification or cleanup ran. No active
runtime/dependency/accepted ADR change. B0–B4 stay terminal; B4 original native pass
and67portable prospective repairs remain distinct. Acquisition/active B, native reborrow/
active-checkout shutdown/HTTP authority/historical cause/both-scale/D3/full E1 stay open.
D08 and older reopening conditions unchanged. Include source reading/provenance,
planning cross-check, proposal drafting and reporting as effort; no savings claim.
One completion report gets a new spec identity, preserving earlier same-root snapshots;
never sum them. Manual timestamp follows initial reads, no exact phase/whole-story
attribution. Human minutes, billing/routing/hook overhead remain unknown. See frame
factory-segment-outcome.json and terminal-preservation-audit.json for exact coverage.

Completion usage `.local/factory-usage/reports/019d46495fe708e44cd2fc32.json` records26requests/
2linked sessions, 2with usage; thread_window_only through
2026-11-18T11:05:29.275719+00:00. Configured model/effort: gpt-6.1-sol/high;
0unlinked window sessions. Same-root18November date window, initial reads included;
post-snapshot writes/audit/final excluded. Earlier reports preserved without sums;
no whole-story/billing/human-time/savings claim.


**2026-11-18 — R32 coordination, approved B5.**
User approved-and-continued the unchanged B5 frozen intent. Frame
`.local/e1-access-b5/20261118T115143Z/` fixes one actual30minute window beginning
11:51:43.058190Z, deadline12:21:43.058190Z;256MiB/zero downloads or external inference/
90s setup-native process caps. Prior custody includes6128baseline files,8symlinks,
322usage JSONs and164B4/R30/R31 retained files. Linux836269998080bytes and Windows
13090160640bytes available; sandbox WSL socket refused, exact host read passed exit0.
No reclaim claim. Begin11:52:05.723944Z excludes initial custody/setup; old reports
remain preserved. Sol High implementation dispatched through retained BMAD snapshot.
Parent owns tracking/verification/reviews. Clean return then post-rollback barrier
only; no result yet. Stop first nonpass, no retry/extension/old-row filling. D00 continues;
D08 and older reopening conditions unchanged. All broader Leave/Access gates remain.

R32 dispatch recovery: initial implementation child remained pending_init across user
cont; at12:03:05UTC no new proof sources/setup/native artifacts existed. Parent
interrupted pending initialization and delivered the identical handoff to the retained
agent; source investigation reported12:03:47UTC. Original12:21:43deadline unchanged.
Include elapsed coordination/recovery in effort; no execution result or savings claim.

**2026-11-18 — R32 terminal, B5 narrow pass and prospective reviewed repairs.**
One invocation passes clean25.623ms and post-rollback barrier caller1.846007s/backend
gone1.849051s/original0 lock1.852245s within SQL2s; role/capability/source archives,
handle/callback/task/observer/FD8→8/checkouts0 and unforced exit/reap reconcile.
Initial two pytest-import failures and prototype-before-RED gap remain recorded.
Later actual cleanup/checkin and repair RED/GREEN are separate evidence. All three
reviews returned before triage: four findings/three groups fixed prospectively; parent
28passes, zero failures/errors/skips, unchanged sources; all reviewers confirm. No
patched native run. Source/control/post-native guard-interference and fake-checkin
harness correction remain effort, not hidden acceptance changes. Native arrays' later
admin cleanup events earn no original bound credit. Successful11,318,963-byte clone
removed/absence verified after reviews/custody; successful parent scratch archived/
verified then removed. Failed/shared resources and all previous evidence preserved;
host reclaim unknown. No prune/trim/commit/push/deployment/qualification replay.
Decision: B5 done narrowly; active B deferred; D00 continues without savings claim.
Next bounded read-only remaining B readiness reconciles acquisition hold and inspects
reborrow/shutdown ownership. No new native approval. All later gates/D08/older
reopening conditions unchanged. Completion report runs once from11:52:05.723944Z
marker, initial custody excluded; prior preparation reports overlap and are not summed.
Human time/billing/routing/hook overhead unknown; post-snapshot work excluded.

Completion usage `.local/factory-usage/reports/fb19404c7a73090842267c01.json` records154requests/
5linked sessions, 5with usage, configured gpt-6.1-sol/high;
spec_start_marker through2026-11-18T12:21:14.165677+00:00. 2unlinked window sessions remain
unattributed. Initial custody/post-snapshot recovery/audit/final excluded; no sums,
whole-story/billing/human-time/savings claim. Completion writer reused the preparation
key; new report preserved separately and prior preparation report restored byte-exact
against its captured SHA256. Record recovery as reporting effort. Before any future
same-root/spec report, archive an existing output key before invoking the writer.
Original execution window was not extended; post-window work is reporting/custody only.

**2026-11-18 — R33, reborrow and shutdown readiness.** D00 continues in fresh root
`01a1eec2-5b5b-7891-bd25-ce80c5a07095`. Source reconciliation verifies six sealed
runtime files, 22 retained R30 identities, both B5 source archives and eight B5
reviewed source identities. The pinned return path exposes a stale-wrapper
invalidation race on concurrent replacement; current cleanup omits admission
closure and final disposition. The [read-only findings](../../.local/e1-access-reborrow-shutdown-design/20261118T130616Z/findings.md)
record the next ownership design step. Preserve R30's acquisition hold. Active B
and all broader Leave gates remain open. No checkpoint, implementation, native or
portable tests, fixture operations or replay. D08 and earlier reopening conditions
still apply.

[Completion usage](../../.local/factory-usage/reports/311c623c9c289241e00c916c.json)
records 15 requests, one linked session with usage, configured gpt-6.2-sol/high,
`thread_window_only` through 2026-11-18T13:09:11.906283Z. Three unlinked window
sessions remain unattributed. Initial reconciliation is included. Subsequent
documentation, audit and final response fall outside the snapshot. This segment
provides desk-work coverage. Human time, billing and savings remain unknown.
Prior reports and markers are preserved without summing snapshots.


**2026-11-18 — R34, terminal lease and shutdown source design complete.** D00
continues in fresh root `01a1eecd-8802-7793-bd0f-e0f9a73bfe5c`. The linked design
makes checkin permanently terminal before pool publication, serializes fallback
through public run_sync ownership guards, and tracks admission/confirmed waiters/
late grants/final disposition/worker joins under original SQL2s and shutdown20s.
Eight sealed source files,22R30 identities and B5's17/12source archives reconcile.
One independent planning cross-check supports narrow feasibility, not formal review
or native acceptance. Failed path lookups, source/API corroboration, custody and
reporting are overhead. Implementation/native/tests/fixtures/qualification did not
run; no old proof/window/row reopened. B6 is draft at checkpoint1; implementation
approval then a separate native decision after portable verification are next.
R30 acquisition hold and active B/all broader Leave gates remain. No scaffold/UI/
agent-context/ADR impact now. D08 and earlier reopening conditions unchanged.
Initial reconciliation precedes custody; no begin/reset/snapshot sums or savings.
Human time/billing/provider routing unknown. Completion usage and terminal preservation
are recorded in `.local/e1-access-terminal-ownership-design/20261118T131823Z/`.

Completion usage [c333b3d53ffd6436cb6f861b.json](../../.local/factory-usage/reports/c333b3d53ffd6436cb6f861b.json)
records 24 requests/2 linked sessions, 1 with usage, thread_window_only
through 2026-11-18T13:25:50.095429+00:00. Three unlinked window sessions remain
unattributed; the linked planning session without usage is a coverage gap. Initial
reconciliation is included; post-snapshot coverage writes/link/custody audit/final
are excluded. Prior reports/markers preserved without sums; human time/billing/
savings unknown. Exact configured model groups are in the frame outcome.


**2026-11-18 — R35, B6 implementation approval and model boundary.** User approved
and continued B6 implementation and requested GPT-6.2. The delegated implementer
uses gpt-6.2-sol/high, explicitly overriding retained BMAD's gpt-6.1-sol/high default
for this task. The running coordinator has not been switched by a tool; actual
configured metadata will be reported separately. This is a clean B6 implementation
boundary within the same root, not a new experiment, controlled model comparison or
savings result. Preserve workload/toolchain/acceptance and all original bounds.
Custody and segment metadata: `.local/e1-access-b6-implementation/20261118T133110Z/`.
Spec begin marker is2026-11-18T13:31:10.712959Z; earlier preparation/model advice is
outside its scope. No native approval, native window, SQL/fixtures or qualification.
Next: meaningful failing B6 controls, implementation and independent portable checks;
then source-bound native proposal. R30 and all broader Leave gates remain open.


**2026-11-18 — R35 portable completion, model adoption without a comparison.**
User approved B6 implementation and requested GPT-6.2. Sol/High implementer and
Astra/High reviewers used retained BMAD; coordinator was not tool-switched. Initial
implementation turn ended with a platform content flag before its report. Sources
and receipts remained, parent verified39passes, same implementer resumed repairs.
Three review layers returned before triage. Source-bound repairs address transaction-
aware claimed-close attribution, identity/admission faults, gate-time drain ownership,
final shutdown bounds, independent writer evidence, and first-failure/row custody.
Parent final64passes9.61s, zero failures/errors/skips; all reviewers confirm closure.
Meaningful REDs, setup import/dialect diagnostics, all intermediate source/result
versions and repair effort remain visible. Exact argv/log/XML/source hashes and
native bindings are in `.local/e1-access-b6-implementation/20261118T133110Z/`.

Leave effect: portable proof code only; native acceptance and active B remain open.
The concrete native proposal awaits separate approval; no native frame/window/nonce/
clone/fixture SQL or old-proof/qualification replay. R30 acquisition250ms hold,
original SQL2s and shutdown20s, all broader gates and D08/older reopening conditions
remain. Scaffold/shared UI/agent context/ADR impact none; no active runtime or pin
change. D00 keeps prior reports/markers without sums or whole-story/economics claims.
The13:31:10.712959Z marker excludes earlier preparation/model advice. Human time,
billing and provider routing remain unknown. Completion coverage follows below.

Completion usage `.local/factory-usage/reports/0d052d3194781f8fd9e89b1c.json` records239requests/
5linked sessions/5with usage, spec_start_marker
2026-11-18T13:31:10.712959+00:00 through2026-11-18T14:27:48.174168+00:00;0unlinked/0unreadable.
Configured groups: gpt-6.2-sol/high62requests, gpt-6.2-astra/high77,
gpt-6.1-sol/high100 (coordinator). These are configured metadata, not verified
provider routing. Initial preparation/model advice and post-snapshot coverage writes/
audit/final are excluded. No overlapping sums/whole-story/billing/human-time/savings
claim. Ten successful synthetic scratch directories archived/verified/removed; failed
scratch and all prior evidence retained. Host-space reclaim unknown.


**2026-11-18 — R36 B6 approval and terminal setup nonpass.** The same-root D00
segment records the approved 30 minute window 14:35:54.737822Z–15:05:54.737822Z.
The launcher exited 1 after 2.567 s and closed the window at 14:36:16.461417Z.
The exact manifest comparison found three additional encodings bytecode files
dated 12:16:48Z. All expected 5,429 entries match. The particular cache writer
remains unestablished. The parent checked the manifest hash before launch and
left the directory comparison to the launcher. Host and Linux space passed
before launch. All 21 source bindings and provider identity/state reconcile.

No setup child, fixture, SQL, native row, qualification or replay occurred. This
is a setup and custody result. Active B and all broader Leave gates remain open.
Keep prior receipts, manifest and extras. Before a fresh proposal, establish
cache provenance and prepare evidence-preserving restoration followed by a full
inventory comparison before opening a window. The approved attempt is closed.

D00 observed nine configured GPT-6.2 Sol/High requests in one linked session
from window declaration through 14:38:54.173844Z. This is a same-root
thread-window segment and excludes preparation and the final custody audit.
Prior snapshots and markers stay intact. Provider routing, human time, billing
and savings remain unknown. [Coverage](../../.local/e1-access-b6/20261118T143554Z/factory-segment-outcome.json).


**2026-11-18 — R37 retained runtime custody.** A B5 portable review call
spans the three cache timestamps and launches two Python grandchildren without
`-B`. The isolated reproduction redirects the sealed interpreter's bytecode,
matches all three hashes without `-B`, and produces no files with `-I -B`.
B6 portable controls repeat the omission. The projected inventory exactly
matches 5,429 entries after excluding the three identified extras. Archive
preimages are byte-exact and the live bundle remains untouched. Successful
reproduction scratch was removed after comparison. Host reclaim is unknown.

Native B6 rows, active B and wider Leave gates remain open. The next approval
covers only exact relocation and prospective portable control correction.
D00 observed 9 requests across 1 linked
session with usage from custody capture. Initial reading and final audit are
outside the snapshot. Prior reports and markers remain preserved.
[Segment receipt](../../.local/e1-access-runtime-custody/20261118T144209Z/factory-segment-outcome.json).


**2026-11-18 — R38 exact runtime restoration.** User approved the three-file
relocation and prospective flag correction. File hashes, modes and mtimes match
in quarantine. All 5,429 manifest entries match exactly before and after the
35 portable harness controls. Original B6 implementation sources, launch and
review evidence remain retained. Successful portable scratch was archived and
removed. Host reclaim is unknown. Wider Leave readiness and R30 remain open.

Next is separate native approval of the fresh checkpoint, followed by exact
inventory before its window. D00 observed 5 requests across
1 linked session with usage from custody capture through
2026-11-18T14:55:47.319109+00:00. Initial reads and final recording fall outside
this window. Earlier reports and markers are preserved. Human time, billing and
savings remain unknown. [Coverage](../../.local/e1-access-runtime-restoration/20261118T145309Z/factory-segment-outcome.json).


**2026-11-18 — R39 restored-runtime native proof.** Exact inventory matched 5,429
entries before declaring the single window. All 21 inputs matched both archives.
The native matrix passed healthy same-driver reuse, interrupted replacement and
live shutdown with a confirmed waiter. All original deadlines held. Provider
identity and state matched after a transient terminal lookup failure. The
successful clone was removed under nonce, comment, original-value and zero-other-
session guards. Logical database size was 11,318,963 bytes. Host reclaim is unknown.

D00 sampled 10 requests in one linked session from window declaration through
15:09:58.436171Z. Earlier preflight and later final writes are outside the
snapshot. Prior reports remain preserved. Billing, human time and savings are
unknown. Leave's active B, R30, HTTP/current authority and broader readiness
remain open. [Segment receipt](../../.local/e1-access-b6/20261118T150600Z/factory-segment-outcome.json).


**2026-11-18 — R40 fresh-root R30 acquisition/HTTP readiness.** Root
`01a1ef3e-68d4-70c2-948e-8bf20e9e4347` reused the retained BMAD snapshot. Test:
source-only prerequisite delta and independent current-authority readiness after R39.
Result: 22 R30 identities and five Access inputs match; neither resolver ownership nor
accepted endpoint contract is ready. Pinned default-executor/process-shutdown paths
provide no complete bounded resolver. The HTTP subdesign records an absolute-deadline
operation boundary and explicit entry response oracle, without changing runtime code.
Leave effect: better specified remaining integration; active B, HTTP authority,
historical cause, both-scale qualification, D3/full E1 remain open. Next: concrete
supported resolver evidence or authoritative endpoint inputs for explicit contract
acceptance; no new execution is ready. R39 pass and earlier B6 setup stop are distinct.

D00 remains baseline collection. Source navigation failures and the retained excerpt
capture error/correction count as overhead. No begin/reset, proof/qualification
replay, code/native/SQL/resource/dependency work or savings inference. Configured
model/usage, coverage and preservation are in the [segment receipt](../../.local/e1-access-acquisition-readiness/20261118T152134Z/factory-segment-outcome.json).
Initial reads precede custody; post-snapshot recording/audit/final are excluded.
Human active time, billing and provider routing are unknown; earlier reports/markers
remain preserved without overlapping sums. All prior study reopening conditions stay.

R40 completion snapshot [usage](../../.local/factory-usage/reports/526a404356ebb67f3ad1890f.json) records
24 requests/one linked session with usage, `thread_window_only` through
2026-11-18T15:28:34.768812+00:00. Configured GPT-6.1 Sol/High differs from
requested GPT-6.2 Sol/High; no current-coordinator switch tool was available. Four
unlinked window sessions are unattributed. Initial reads included; post-snapshot
recording/audit/final excluded. Nine static checks and 15 new local links pass;
7,168 captured files preserve HEAD/index, prior evidence/reports/markers and all
unrelated contents, with only three intended documentation changes. No new resource
exists to clean. No billing, active human-time, routing or savings inference.

**2026-11-18 — R41 resolver candidate screen.** D00 tested documented channel
cancellation, destruction and compatibility against the retained Access deployment
contract. Direct c-ares supplies candidate APIs. pycares has deferred destruction
and the deployment resolution policy and eligible binding remain unresolved. Leave
keeps the 250 ms acquisition hold. Next intake is a sanitized resolver profile and
supported binding, or authoritative inputs for an explicit address/TLS/freshness
contract decision. Independent R40 HTTP design carries forward. [Segment](../../.local/e1-access-resolver-readiness/20261118T153139Z/factory-segment-outcome.json).

**2026-11-18 — R42 system resolver ownership design.** D00 tested the read-only
hypothesis that a prestarted child can retain system resolver semantics and expose
individual life-cycle ownership. Public process-descriptor APIs supply candidate
primitives. Selected-container support, a real withheld lookup and production worker
recovery are unresolved. Leave keeps the acquisition hold and existing gates. Next
is a decision on the isolated portable controls, with native approval separate.
[Segment](../../.local/e1-access-resolver-readiness/20261118T154653Z/factory-segment-outcome.json).

**2026-11-18 — R43 portable resolver controls and approval update.** D00 tested
synthetic message validation and individual helper ownership under the original
acquisition, cleanup and shutdown clocks. Thirteen checks pass on system Python 3.12
and the retained Python 3.15. Three pre-review mutations reached expected behavioral
failures. Independent review identified admission restarting the clock and an
unexpectedly reaped helper staying eligible. Regression cases and focused review
confirm both repairs. No product acceptance follows. Acquisition remains held at 250 ms.

The user withdrew the separate gate for in-scope implementation. Applicable BMAD
readiness governs that scope. Native execution still needs explicit approval. Next
prepare the guarded name-service stimulus and selected-container process-descriptor
preflight. [Evidence and coverage](../../.local/e1-access-resolver-controls/20261118T161044Z/factory-segment-outcome.json).


**2026-11-18 — R44, fresh-root guarded resolver fixture/preflight design.**
User resumed R43, retained the BMAD snapshot and requested a fresh D00 segment.
Root `01a1ef8e-7e88-7ad3-9c0e-db6860a3e5a6`; custody opens after initial reading at
2026-11-18T16:48:58.051923+00:00. [Design and coverage](../../.local/e1-access-resolver-fixture-design/20261118T164858Z/factory-segment-outcome.json).
Nine independent source-screen findings are incorporated, including R43's single-host
mismatch, result projection, sole reaper, real DNS attribution, bounded parent IPC,
second shutdown cohort, observed overlap, deployment-equivalence limits and unique
per-generation DNS names rejecting delayed prior receipts.
No tests/imports/native/container/SQL/dependency or qualification operations. Old proofs,
markers/reports and R43 sources retained. Next implement/review the isolated proof-only
harness under normal readiness; explicit native approval follows a concrete source-bound
packet. D00 baseline only, no workflow/model savings conclusion. Human time and billing
unknown. Scaffold/shared UI/agent context/accepted ADR impact none; documentation/local
evidence only. No disposable runtime fixture created or cleanup/reclaimed-space claim.

R44 completion observation [`completion-usage.json`](../../.local/e1-access-resolver-fixture-design/20261118T164858Z/completion-usage.json):
18 requests, 2 linked sessions, only 1 with usage; configured GPT-6.1 Sol/High, requested
prior GPT-6.2 selection not established. Exact custody window through
2026-11-18T16:54:45.849968+00:00, `thread_window_only`; initial reading and post-snapshot
recording/audit/final excluded. No sums or whole-story/model/billing/savings claim.
Static custody/link checks pass after removing an arbitrary heading-count assertion.
The CLI rejected timestamp `--since` before reporting; the unchanged reader API made
the single successful exact-boundary snapshot. Both setup repairs remain study overhead.


**2026-11-18 — R45, isolated resolver harness implementation through review closure.**
User corrected the premature R44 stopping point and explicitly directed continued
implementation. Same root, retained BMAD snapshot, new harness spec marker before work.
Parent54 portable cases pass on system and selected Python; three review layers plus
closure repaired25 findings across17 roots. One unsupported competing-writer conditional
is rejected on the private atomic single-use/sole-writer contract; no deferred issues.
Test-first sequencing was partial before review, with actual REDs, missing-module setup
failure and post-implementation first passes distinguished. Review REDs/preimages retained.
Read-only source archives resolved host0700 runtime ineligibility using an existing image
with4155 identical Python entries owned/readable by65532; no payload copy or mode change.
Carrier NSS is derived exactly and WSL backing drive C confirmed. Source-capture sandbox
failures/corrections and all review/repair are included as study overhead.
[Proposal](../../.local/e1-access-resolver-harness/20261118T170232Z/native-approval.md) and
[completion/coverage](../../.local/e1-access-resolver-harness/20261118T170232Z/factory-segment-outcome.json) bind the next action.
No native/SQL/container mutation, old proof or qualification replay. Acquisition stays
held and all wider Leave gates remain open. D00 baseline only; no model/workflow savings
conclusion. Human minutes and billing unknown. Scaffold/shared UI/agent context/accepted
ADRs unchanged; local proof/spec/current documentation only.

R45 completion usage: [cd910f74dc07b9810a847264.json](../../.local/factory-usage/reports/cd910f74dc07b9810a847264.json) records285 requests in5 linked sessions,
all5 with usage, marker-scoped through2026-11-18T17:52:32.891024+00:00.
Configured root GPT-6.1 Sol/High, implementer GPT-6.2 Sol/High and reviewers GPT-6.2
Astra/High are observed metadata, not verified routing. One unlinked window session
remains unattributed. Initial setup precedes the marker; final recording/audit/final
are excluded. No sums, whole-story/billing/human-time or savings claim.


**2026-11-19 — R46, approved native resolver proof and next readiness.**
User explicit approve authorized the frozen one-shot R45 packet; no source changes or
portable/qualification replay. One invocation passed in3.977s independent elapsed.
All5429 runtime identities matched; selected security/runtime/UID/source bound. Actual
DNS12/8answered/4withheld; seven reaped children, exact3-to3FD identity and no pending
callbacks/buffers/selector work. Healthy progress7.67ms; blocked signal250.69ms/disposal
253.19ms inside original SQL2s; shutdown1.93ms inside20s and earlier SQL deadline.
Exit0/noOOM/no forced termination; exact successful container removed and absence
independently verified. No volume/image prune or host/Linux reclaimed-space claim.
[Reconciliation](../../.local/e1-access-resolver-native/20261119T030821Z/parent-reconciliation.json).
[Source-only follow-on](../../.local/e1-access-resolver-native/20261119T030821Z/next-readiness.md) narrows the next candidate to
finite startup cohorts/exhaustion/controlled generation replacement, with no serving-loop
spawn. Ordinary resolver context, production recovery and complete acquisition remain
open; no full integration/native checkpoint inferred.250ms hold and wider Leave gates
remain. Original R45 marker/report retained; R46 uses a fresh continuation timestamp
and one metadata-only completion observation without sums. Human time/billing/savings
unknown; native success is not factory savings. No scaffold/shared UI/agent context/ADR
impact; current docs/proof evidence only.

R46 D00 completion observation: [completion-usage.json](../../.local/e1-access-resolver-native/20261119T030821Z/completion-usage.json)
records10 requests/1 linked session with usage, thread-window-only from
2026-11-19T03:08:21.337872+00:00 through2026-11-19T03:15:57.866497+00:00. Configured GPT-6.1 Sol/High;
provider routing unverified. One unlinked window session remains unattributed.
Initial reading and final recording/audit/final excluded; no previous report/marker
reset or overlapping sums. No billing/human-time/model/workflow savings inference.


**2026-11-19 — R47, portable partial-PGconn owner and production readiness.**
The isolated [portable partial-PGconn owner](../../_bmad-output/implementation-artifacts/spec-access-partial-connection-controls.md) is complete. Parent40 cases pass on system3.12.3 and retained3.15.0; all three BMAD layers closed13 patched findings across7 roots,0 deferred. It fences stale readiness, preserves original250ms/SQL2s bounds, owns finish or same-handle wrapper transfer, and records cleanup outcomes even when operations/clocks fail or are interrupted. [Verification](../../.local/e1-access-resolver-recovery/20261119T034612Z/verification.md).

**Next:** implement the separately source-ready synthetic native witness under normal BMAD readiness: default plaintext constructor/handoff, actual withheld startup and partial TLS disposal with independent peer closure. [Source design](../../.local/e1-access-resolver-recovery/20261119T034612Z/native-witness-readiness.md) and [closed profile](../../.local/e1-access-resolver-recovery/20261119T034612Z/native-profile-readiness.md). No runnable packet or native approval exists yet. Preserve selected runtime/image custody; no replay of R46 or prior proofs/qualification.

Production shutdown remains unready: Uvicorn request-drain20s excludes lifespan cleanup, so a first-stop owner must include all drain under one original20s. Resolver equivalence, production TLS/GSS/auth profile and full SQLAlchemy checkout remain open. Acquisition stays held250ms; active B, HTTP/current authority, historical cause, both-scale qualification, D3/full E1 remain open. No application/runtime/scaffold/UI/agent-context/accepted-ADR changes.

D00 usage records195 marker-scoped requests across6 linked sessions with usage; one unlinked session remains unattributed. Initial source work and post-report recording are excluded; source-screen/setup/review/repair are overhead, no workflow/model savings claim. [Segment and coverage](../../.local/e1-access-resolver-recovery/20261119T034612Z/factory-segment-outcome.json).



**2026-11-19 — R48, isolated partial-PGconn native harness implementation through review closure.**
The [R48 harness implementation](../../_bmad-output/implementation-artifacts/spec-access-partial-connection-native-harness.md) is complete. Parent53 inert cases pass on system3.12.3 and retained3.15.0; all three BMAD layers closed24 patched findings across20 roots,0 deferred. Behavioral RED/preimages, setup-error/first-pass distinctions and exact commands remain in [verification](../../.local/e1-access-partial-harness/20261119T042152Z/verification.md) and [parent completion](../../.local/e1-access-partial-harness/20261119T042152Z/parent-completion.md). R47 controller remains byte-identical; no native outcome is inferred.

**Next needs explicit native approval:** [concrete one-shot proposal](../../.local/e1-access-partial-harness/20261119T042152Z/native-approval.md), [packet](../../.local/e1-access-partial-harness/20261119T042152Z/native-packet.json) and [exact command](../../.local/e1-access-partial-harness/20261119T042152Z/native-launch-command.json) are ready. Final SHA256 `6c9689a3cab26596404532622951498590e9d0cb39b5602aadb3f1511ebb34ba`, nonce `8b6dbd6265b53ad11d6830b9`. Approval file and consumed nonce do not exist; zero native/container invocations. After an explicit decision, open a fresh execution segment, bind current UTC approval to this exact hash/nonce and run once. Stop on first nonpass; no automatic retry/window refresh or source change. One180s ceiling includes eligibility/evidence/cleanup; keep original250ms, SQL2s/earlier shared fixture bounds and shutdown20s. Reconcile return/exit/independent elapsed/native evidence/receipt together; receipt alone is insufficient.

The three rows are synthetic plaintext default constructor/handoff, actual startup response withholding and partial TLS cancellation with independent peer EOF. Selected image/runtime is reused; no SQL, application API, provider attachment, build/download/payload copy or qualification. Fresh Linux/WSL C space checks belong to approved preflight. No proof resources exist to clean up now. R46 and every old proof/qualification stay terminal and closed to replay; previous approval is spent.

Leave acquisition stays held. Production first-stop20s/recovery, ordinary resolver equivalence, actual native mechanisms, TLS/GSS/auth profile and full SQLAlchemy checkout remain open. Active B, HTTP/current authority, historical cause, both-scale qualification, D3/full E1 remain open. No app/runtime/deployment/schema/scaffold/shared UI/agent-context/accepted ADR change.

D00 captures236 marker-scoped requests across5 linked sessions, all with usage and0 unlinked sessions. Initial source setup and final recording are excluded; no prior marker/report reset, sums or savings inference. Human time and billing remain unknown. [Segment/coverage](../../.local/e1-access-partial-harness/20261119T042152Z/factory-segment-outcome.json).



**2026-11-19 — R49, approved native eligibility nonpass.**
One explicitly approved R48 invocation stopped **nonpass** in2.444835887s independent elapsed, exit1/no stderr/noOOM/no forced termination. All5429 runtime and110 driver identities matched; the initial context and driver construction checks completed, then raw descriptor-map equality failed across inventory/import. No physical connection row, fixture or SQL entered. [Reconciliation](../../.local/e1-access-partial-native/20261119T052600Z/parent-reconciliation.json), [native receipt](../../.local/e1-access-partial-native/20261119T052600Z/native-receipt.json) and [independent terminal state](../../.local/e1-access-partial-native/20261119T052600Z/independent-container-terminal.json).

The exact failed container `1def83eefb06842af81e6f255400a3d0730022e4706bbc15cb2f3e4ff4b0bd69` is stopped and retained while the descriptor investigation remains unresolved. R48 nonce/approval is spent; all prior proofs and qualification remain closed to replay. No new native window is authorized.

**Continue authorized source implementation:** [next-readiness](../../.local/e1-access-partial-native/20261119T052600Z/next-readiness.md) selects a diagnostic-only safe projection of the two existing FD snapshots, before the unchanged equality guard. Actual FD numbers/classes and persistence were not retained; source does not establish a library cause. Keep baseline/0–2 contract and fail-closed behavior. Always stop before any selector/fixture/connection entry. New source/frame/nonce, inert acceptance/review and concrete packet must precede separate native approval. Never shift baseline merely to dismiss this failure.

Leave acquisition stays held250ms and all wider gates remain open. D00 captures21 continuation-window requests in2 linked sessions with usage;1 unlinked session is unattributed. No prior report/marker reset, sums or savings conclusion. Human time/billing unknown. [D00 result and coverage](../../.local/e1-access-partial-native/20261119T052600Z/factory-segment-outcome.json).


**2026-11-19 — R50 fresh D00 continuation paused on new closure reports.** Disclosed FD-R4-1/2/3 repaired; focused RED4 failures, focused GREEN3 cases; parent41 R50 inert cases pass on system3.12.3/retained3.15.0. Closure reports FD-R5-1 stale terminal lifecycle evidence and FD-R5-2 impossible bound fault attribution. Paused before repair; remaining Verification reviewer interrupted. Leave acquisition remains held250ms, R49 descriptor difference unknown; no native approval/execution or old replay. [Segment/results/usage](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T085532Z/factory-segment-outcome.json).46 marker-scoped requests/4 linked sessions with usage/0 unlinked; initial reconciliation and final recording excluded. No sums/savings; human time and billing unknown. Usage metadata reports the inline coordinator fallback as gpt-6.1-sol/high, differing from retained requested GPT-6.2 Sol/High implementation. Reviewers report configured gpt-6.2-astra/high as requested. No verified provider-routing claim. This deviation was identified at completion reporting; do not claim the requested implementation model ran in this continuation. Next: await user direction; complete interrupted layer before triage/repair if resumed. HEAD/index and unrelated work preserved; native source unchanged.

**2026-11-19 — Model-default correction, separate from paused R50.** The inline repair fallback is retained BMAD review logic; it has no separate model setting. User directed6.2Sol/High. Updated project coordinator/default-subagent config, owning installer template and Build/Build Auto overrides/documentation;6 focused installer tests pass and both override resolutions select6.2Sol/High. Exact older installer-owned configs upgrade; unrelated global defaults and foreign project configs remain protected. [Maintenance evidence](../../.local/factory-model-defaults/20261119T111538Z/result.json). No model/workflow savings claim or additional D00 report; earlier46-request report remains its original boundary. R50 source/checkpoint/snapshot and HEAD/index unchanged; no native or proof replay. Leave acquisition stays held. Next: fresh defaults apply at a new session; R50 still awaits user direction onFD-R5-1/2 and completion of interrupted Verification.

**2026-11-19 — R50 verification resumed and paused.** FD-R5-3 identifies missing coverage for the top-level launcher forwarding the cleanup deadline to the source custody check. The reviewer stopped at the finding. The existing 41 inert passes per interpreter still identify the frozen source. FD-R5-1, FD-R5-2 and FD-R5-3 await user direction. There were no new tests or native execution. Leave acquisition stays held and R49’s descriptor difference remains unknown. The D00 continuation window covers 11 observed requests across 2 linked sessions with usage. Human time and billing remain unknown. [Factory record](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T115251Z/factory-segment-outcome.json).

**2026-11-19 — R50 Round 5 repairs verified and paused on FD-R6-1.** All 44 inert tests passed on system Python 3.12.3 and retained Python 3.15.0. An isolated deadline mutation failed as expected after correcting its temporary import layout. Closure found that an unsuccessful force-removal fence can leave a delayed start unresolved while an earlier created snapshot stays marked terminal. Blind Hunter returned the finding and two reviewers were interrupted. FD-R6-1 awaits user direction, with no repair or further testing after discovery. R50 native execution remains unapproved. R49 descriptor difference remains unknown and Leave acquisition stays held. D00 observed 33 observed requests across 4 linked sessions with usage. Human time and billing remain unknown. [Factory record](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T115707Z/factory-segment-outcome.json).

**2026-11-19 — R50 closure resumed and paused on FD-R6-2.** Edge Case Hunter reported that acknowledged force removal can yield `removed=True` while the same container remains listed. Verification was interrupted. Both Round 6 findings await user direction. The 44 inert passes per interpreter still identify the frozen source. There were no repairs, test executions, or native executions in this continuation. Leave acquisition stays held and R49’s descriptor difference remains unknown. D00 observed 7 observed requests across 2 linked sessions with usage. Human time and billing remain unknown. [Factory record](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T120159Z/factory-segment-outcome.json).

**2026-11-19 — R50 Verification resumed and paused on FD-R6-3.** The latest exact-ID observation can say running without Status while the prior created terminal snapshot remains in the receipt. All three Round 6 layers have reported findings. The source remains at the 44-test checkpoint. The three findings await user direction. There were no repairs, test executions, or native executions in this continuation. Leave acquisition stays held and R49’s descriptor difference remains unknown. D00 observed 5 observed requests across 2 linked sessions with usage. Human time and billing remain unknown. [Factory record](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T120619Z/factory-segment-outcome.json).

**2026-11-19 — R50 Round 6 focused repairs and pause on FD-R7-1.** GPT-6.2 Sol/High reproduced three inert failures before the authorized patches and verified three passes afterward on Python 3.12.3 and 3.15.0. Parent diff inspection surfaced an inventory-exception path that can leave `removed=True` and suppress reconciliation. The source is frozen. Full suite and Astra/High closure await direction. The coordinator recommended revisiting launcher recovery design before native work. Leave acquisition stays held and R49’s descriptor difference remains unknown. D00 captured 27 observed requests across two linked sessions with usage in the fresh thread window. Provider routing, human time and billing are unknown. [Verification and factory outcome](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T123821Z/factory-segment-outcome.json).

**2026-11-19 — R50 recovery design reassessment.** The user asked to revisit the design and dual-interpreter testing. The host uses system `python3` and the diagnostic uses the qualified runtime. The proposal derives lifecycle and removal claims from one host model and retains the existing inert test matrix. This was a design-only handoff with no new implementation marker, test run, native action or code change. Leave acquisition remains held. Next is a decision on adopting the proposal for FD-R7-1 and closure. [Design proposal](spec-access-driver-fd-diagnostic.md#proposed-launcher-recovery-design).

**2026-11-19 — R50 recovery redesign verified and paused on FD-R8-1.** The top-level inert RED reproduced FD-R7-1 on both interpreters. Seven focused cases and the full 47-case suite then passed on system Python 3.12.3 and retained 3.15.0. Blind Hunter reported that a failed kill followed by an explicit running observation without Status drops running-after-cleanup evidence. Paused before triage, repair, or further tests. Edge Case and Verification were interrupted. R50 native authority remains unapproved, R49’s descriptor difference remains unknown, and Leave acquisition stays held. D00 recorded 75 observed requests across five linked sessions with usage. Provider routing, human time and billing remain unknown. Next action is to complete the interrupted layers on the frozen source when the user resumes. [Factory outcome](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T181422Z/factory-segment-outcome.json).

**2026-11-19 — R50 resumed closure and paused on FD-R8-2.** The fresh segment verified the frozen sources, closure diff, and retained workflow. GPT-6.2 Astra/High Edge Case Hunter reported that a lost create reply followed by an empty first nonce lookup can omit `lifecycle_unresolved` even though the create may still complete. Verification was interrupted immediately. No triage, repairs, tests, native execution, or replay followed. The 47 inert passes per interpreter remain the baseline. Leave acquisition stays held, R50 native execution remains unapproved, and R49’s approval is spent and its descriptor difference unknown. On user resumption, complete Verification on the frozen diff before triage or repair. The D00 window captured 17 observed requests across three linked sessions with usage, with zero unlinked sessions observed. Interrupted reviewer usage may be incomplete. Provider routing, human time, and billing remain unknown. [Factory outcome and coverage](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T184743Z/factory-segment-outcome.json).

**2026-11-19 — R50 Verification resumed and paused on FD-R8-3.** GPT-6.2 Astra/High reported missing coverage for an otherwise valid receipt with one source digest different from the approved packet. The source and closure diff hashes matched the retained 47-test baseline. All three layers have reported, and all three findings await direction on triage and focused inert repairs. No repair, test, native execution, or replay followed the report. Leave acquisition stays held and R49’s descriptor difference remains unknown. D00 observed 10 requests across two linked sessions with usage and zero unlinked sessions in the continuation window. Provider routing, human time, and billing remain unknown. [Factory outcome and coverage](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185354Z/factory-segment-outcome.json).

**2026-11-20 — R50 diagnostic complete.** The user authorized continuous triage and repair and the one-shot native run. The final 62-case inert suite passed on each interpreter, and all three GPT-6.2 Astra/High layers signed off. The inherited Docker final-inspection and force-removal race was deferred. The approved attempt exited 1 with `selected_context_mismatch` in 3.7476 seconds. A complete paired observation showed opaque FD 3 added after driver construction, with the original three descriptors unchanged. The exact stopped container was independently verified and retained, with no OOM or forced termination. The descriptor target, lifetime and source remain unknown. R49’s descriptor difference remains unknown and Leave acquisition stays held. D00 captured 222 observed requests across eight linked sessions with usage and zero unlinked sessions in the window. The server restart was included in the window. Human time, billing and provider routing remain unknown. [Factory outcome and coverage](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/factory-segment-outcome.json).

**2026-11-20 — D00 source-only FD follow-up.** Continue the bounded diagnostic design through a fresh-frame inert acceptance fixture in the next implementation continuation. The source trace found that inventory and the full driver constructor are inside the original pair. Path-based `listdir` closes its own handle before link resolution. A stale listed name alone cannot explain R50’s successfully resolved FD 3 entry. The proposal brackets inventory, construction and the after census with four direct FD 3 checks and records listing versus resolution at both original censuses. This can distinguish census-only visibility from observed occupancy outside the census, with close/reopen and opener attribution still unresolved. It cannot recover R50’s historical target, lifetime or cause, or R49’s unknown difference. Source, command, packet, qualified runtime and retained evidence hashes matched their custody records. No code change, behavioral test, native diagnostic or replay took place. The 250 ms Leave acquisition hold continues, as do the original baseline, initial 0/1/2 contract and exact raw equality requirement. Host Python alignment remains separate. R49 and R50 approvals remain spent. No new implementation marker was created. The source-only root snapshot records 17 observed requests in one session with usage and zero unlinked sessions, with thread-window coverage through the snapshot and no whole-story attribution. Human time, billing and provider routing remain unknown. [Design and evidence limits](../../apps/leave/docs/activation-next-session.md#fd-3-source-investigation-and-follow-up-design--2026-11-20) · [Thread-window usage snapshot](../../.local/factory-usage/reports/61c4fc740e746090b6da4301.json).

**2026-11-20 — D00 FD 3 fixture completed on Astra.** Two scripted histories produced identical raw after maps and the same guard failure. The four additional probes distinguished census-only visibility from FD 3 being open at both post-construction checks. All eight final inert tests passed on each interpreter after three review findings were repaired. No native invocation or database acquisition occurred. The 250 ms Leave hold continues. R50 is closed and its terminal result stands. R49's descriptor difference and the historical target, lifetime and cause of R50's FD 3 remain unknown. Next, exercise a fresh host verifier with these exact JSON histories before preparing a separately approved native proposal. The marker-scoped snapshot observed 31 requests across three sessions with usage and zero unlinked sessions in the window. The marker starts after initial planning. Final recording falls outside the snapshot. Human time, billing and provider routing remain unknown. [Fixture and test evidence](spec-access-fd3-inert-fixture.md) · [Usage coverage](../../.local/factory-usage/reports/17882aa366b108c32a71dec2.json).

**2026-11-20 — D00 FD 3 host verification and proposal.** Adopt the reviewed verifier for the exact proposed candidate and continue baseline study collection. The fixture's two actual JSON histories initially failed on the copied verifier. The repaired verifier distinguishes their occupancy evidence and preserves their common raw failure. Review reproduced five related contradictory interruption receipts before the repair, and the final 22 inert tests passed on both interpreters. The proposal preserves R50's lifecycle, command shape, runtime pin and historical custody. There was no native or Docker invocation or database acquisition. Leave stays held at 250 ms. The next decision is explicit approval of this packet. An inconclusive future approved observation returns to the acquisition-proof decision. [Verification and review](spec-access-fd3-host-verification.md) · [Proposal custody](../../.local/e1-access-fd3-host/20261120T052613Z/proposal-custody.json).

D00 observed 93 requests across three linked sessions with usage and zero unlinked sessions in the observation window. The new spec marker begins after planning and ends at the completion snapshot. Final handoff recording falls outside the snapshot. The configured model metadata shows Astra/High for implementation and review and Sol/High for coordination, with provider routing unknown. Earlier snapshots retain their own windows. Human effort, billing and savings remain unknown. [Usage coverage](../../.local/factory-usage/reports/a49fb80cda2c17fd78200018.json).

**2026-11-20 — D00 FD 3 follow-up native attempt closed.** The user separately approved the source-bound packet. One invocation consumed the nonce and stopped before acquisition in 2.9512 seconds with exit 1 and `selected_context_mismatch`. The complete observation reproduces the raw R50 map pattern and shows FD 3 absent before construction and open with matching stat identity on both sides of the after census. This narrows the first observed appearance to construction in this attempt and leaves the opener, target, continuous lifetime and cause unknown. R49 and historical R50 remain unresolved. The retained container was independently verified exited, with no OOM or forced termination. The initial observer expected the full receipt on stdout. Corrected read-only reconciliation compares the actual CLI summary and separately matches the full native log to the durable receipt. No replay or cleanup removal occurred. Leave remains held at 250 ms. Next, use the bounded constructor interval for source analysis before the acquisition-proof decision. [Final reconciliation](../../.local/e1-access-fd3-host/20261120T052613Z/executions/20261120T055136Z/native-reconciliation-final.json) · [Terminal custody](../../.local/e1-access-fd3-host/20261120T052613Z/executions/20261120T055136Z/terminal-custody.json).

The continuation window starts at the preflight capture at 05:51:36 UTC. D00 observed 13 requests in one linked session with usage and one unlinked session in the local observation window. It excludes earlier proposal work and final recording. This is thread-window coverage without a new spec marker. The coordinator was configured as Sol/High. Human time, billing, savings and provider routing remain unknown. [Usage window](../../.local/e1-access-fd3-host/20261120T052613Z/executions/20261120T055136Z/usage-window.json).

**2026-11-20 — D00 FD 3 constructor source analysis.** The bound source loads asyncio through the controller before the baseline. The later version call returns a constant and the bundled libpq SSL setup function returns immediately. The recorded probes bracket Psycopg initialization but supply no opener or target attribution. Fourteen pinned runtime and driver files, seven packet source bindings and eight linked terminal artifacts matched their digests. Zero native or database attempts ran. The current acquisition witness remains ineligible and Leave acquisition stays held at 250 ms. Return to the proof design decision on startup ownership and per-row disposal. No new diagnostic, baseline exception or replay was scheduled. [Trace and decision](../../apps/leave/docs/activation-next-session.md#constructor-source-trace--2026-11-20) · [Static commands and bindings](../../.local/e1-access-fd3-constructor-source/20261120T060357Z/source-screen.json).

The source-only snapshot contains 14 observed requests in one linked session with usage, with zero unlinked sessions observed. Its thread window starts at 06:03:57 UTC, after the initial source reads, and excludes final recording. The older execution and implementation windows remain separate. Human effort, billing and savings are unknown. [Usage coverage](../../.local/e1-access-fd3-constructor-source/20261120T060357Z/usage-window.json).

**2026-11-20 — D00 acquisition witness design decision.** Source review compared Access startup and acquisition with the sealed three-row harness and the completed FD 3 receipt. Three harness source digests and eight terminal evidence digests matched. The current case fails the original raw guard, and its receipt supplies no independent evidence of startup ownership, release or row cleanup. A separate witness can admit a declared startup resource only with evidence of its lifecycle. Each row must independently reconcile its expected live descriptor map, handle, watchers, peer closure and original deadline. Defer the startup-delta path pending concrete ownership evidence. No native invocation, acquisition row or behavioral test ran in this design step. Leave remains held at 250 ms. [Handoff and decision](../../apps/leave/docs/activation-next-session.md#startup-and-acquisition-witness-decision--2026-11-20) · [Evidence bindings](../../.local/e1-access-acquisition-witness-design/20261120T060956Z/decision-evidence.json).

The continuation window beginning at 06:09:56 UTC observed 13 requests in one linked session with usage and zero unlinked sessions in the window. It excludes initial setup and final recording. Human effort, billing and savings are unknown. [Usage coverage](../../.local/e1-access-acquisition-witness-design/20261120T060956Z/usage-window.json).

**2026-11-20 — D00 startup owner source check and inert comparison.** The qualified executable has a libffi path that retains the backing file for its trampoline table during ctypes initialization. On system Python 3.12.3, the sealed fixture emitted identical JSON for a simulated interpreter-file descriptor and an unrelated regular file with a different stat identity. Both sets of observations matched the retained failure. This closes attribution from that receipt. A new design needs an independent binding to the actual owner and evidence of confinement. Zero native diagnostics or acquisition rows ran. Leave remains held at 250 ms. [Handoff](../../apps/leave/docs/activation-next-session.md#startup-owner-evidence--2026-11-20) · [Check and bindings](../../.local/e1-access-fd3-owner-source/20261120T062036Z/result.json).

The continuation window starts at 06:20:36 UTC and covers 25 observed requests in one linked session with usage and zero unlinked sessions in the window. Initial reading and final recording fall outside the snapshot. Human effort, billing and savings remain unknown. [Coverage](../../.local/e1-access-fd3-owner-source/20261120T062036Z/usage-window.json).

**2026-11-20 — D00 same-file control and import comparison.** The sealed verifier accepted complete diagnostic evidence for two opposite modeled ownership histories with identical file, flags and slot. Both stopped on the same raw mismatch. A third control closed the slot and preserved the acquisition stop on raw equality. An in-memory comparison of qualified Psycopg's lookup module deferred its eager ctypes import and preserved found, missing and cached scripted Linux results. The complete driver was never imported by the experiment. Both comparisons agreed on Python 3.12.3 and 3.15.0. The sealed driver inventory stands, no native diagnostic or acquisition ran, and Leave remains held at 250 ms. A separate package candidate requires a scope decision. [Handoff and scope](../../apps/leave/docs/activation-next-session.md#same-file-ownership-control-and-acquisition-decision--2026-11-20) · [System control](../../.local/e1-access-fd3-owner-controls/20261120T063434Z/result.json) · [System import result](../../.local/e1-access-fd3-owner-controls/20261120T063434Z/import-system.json).

The thread window from 06:34:34 UTC observed 15 requests in one linked session with usage and zero unlinked sessions. The initial reads and final recording are outside the snapshot. No human effort, billing or savings estimate is available. [Coverage](../../.local/e1-access-fd3-owner-controls/20261120T063434Z/usage-window.json).


**2026-11-20 — D00 initialized-worker acquisition proof and proposal.** The cold-baseline control stopped before acquisition on a stable simulated post-import descriptor. The fresh worker witness recorded that difference, used the initialized set plus the identified selector and fixture IPC socket as the live comparison, and checked disposal by the original deadline. A leaked socket, changed between-row target, late disposal and impossible receipt each prevented credit. The final coordinator suites passed 68 inert tests per interpreter. Three independent Astra review layers rechecked six repairs spanning four-second admission, graceful-stop reserve, original request deadline, impossible census overflow, command dispatch and failed-receipt redaction. Offline checks bound the qualified pin, exact command and unused nonce. No native evidence or production timing was collected. Keep Leave acquisition held at 250 ms. D00 continues observation. The product decision is separate approval for exactly one synthetic matrix or leaving it held. Inconclusive evidence returns to the acquisition-proof decision. [Spec](spec-access-initialized-worker-acquisition.md) · [Review](../../.local/e1-access-initialized-worker/20261120T065219Z/review-closure.json) · [Proposal](../../.local/e1-access-initialized-worker/20261120T065219Z/native-approval.md).

The spec marker covers 06:54:35 through 07:10:58 UTC, with 166 observed requests across six linked sessions with usage, and zero unlinked sessions in the window. Initial planning and final recording fall outside that window. Provider routing, billing and human effort are unknown. This segment supplies no factory-savings estimate. [Usage snapshot](../../.local/factory-usage/reports/6a81da2a7bc848a552cc6bb8.json).


**2026-11-20 — D00 one approved initialized-worker native run.** The healthy, withheld-startup and partial TLS cancellation mechanisms all passed in an isolated loopback fixture on qualified Psycopg. FD 3 was observed at the same opaque identity after import throughout the samples. Every attempt disposed of its own handle or handed it to the caller for explicit close. The peer observed EOF and watcher registrations were cleared before each original deadline. The whole attempt took 2.901 s externally. The host recorded exit 0, no OOM and no forced termination before exact removal. Post-removal inventory confirmed absence by name and ID. It yielded no independent event history. No real database, production pool checkout or Leave request ran. The single observation per case cannot establish latency percentiles. Nonce `56f23fd9125057d186bb1668` is spent. Keep the qualified driver and the 250 ms hold. Return to the end-to-end checkout decision with the real endpoint requirements. [Reconciliation](../../.local/e1-access-initialized-worker/20261120T065219Z/executions/20261120T071734Z/native-reconciliation.json) · [Terminal custody](../../.local/e1-access-initialized-worker/20261120T065219Z/executions/20261120T071734Z/terminal-custody.json).

The execution window starts at 07:17:34 UTC and contains 13 observed requests across one linked session, with usage for 1 and 1 unlinked sessions in the window. Initial reading and final recording fall outside the snapshot. It is separate from the earlier inert implementation and review window. Human effort, billing, provider routing and savings remain unknown. [Usage coverage](../../.local/e1-access-initialized-worker/20261120T065219Z/executions/20261120T071734Z/usage-window.json).


**2026-11-20 — D00 direct endpoint and first-checkout decision.** Four synthetic profiles exercised the hosted URL validator and ordinary Access role check. Only the two direct-host profiles passed both. Three scripted deadline cases exercised the existing final admission check on system Python 3.12.3 and qualified Python 3.15.0. The public start return at 249 ms admitted work. Returns at 250 and 251 ms rejected it even after a driver return at 5 ms and a checkout callback at 248 ms. The qualified SQLAlchemy pool closed a failed fake connection once and subsequently lent the replacement twice. The first pool-control setup needed the async greenlet bridge. The selected bridge supports Python 3.15 only in this bundle. Human time and billing are unmeasured. This source/inert work supplies no deployed configuration, actual driver cleanup or latency result. No native proof ran. Leave acquisition remains held at 250 ms. Next is the cold direct-host case with authenticated driver return and a stalled first dialect query. [Trace](../../.local/e1-access-checkout-readiness/20261120T072711Z/readiness.md) · [Controls](../../.local/e1-access-checkout-readiness/20261120T072711Z/qualified-controls.json).

The segment window from 07:27:11 UTC covers 23 observed requests across 1 linked session, with usage for 1 and 0 unlinked sessions in the window. Opening reads and final recording fall outside it. Provider routing and savings remain unknown. [Coverage](../../.local/e1-access-checkout-readiness/20261120T072711Z/usage-window.json).

**2026-11-20 — D00 authenticated cold-checkout preparation complete.** The focused behavioral RED reached the pinned SQLAlchemy initialization after scripted driver return. It intercepted Psycopg's five-second cancellation routine when the version response remained pending. The candidate passed 41 focused cases on qualified Python and 29 on system Python with 12 qualified-only skips. Inert evidence covers the absolute cutoff, refusal at equality, exact disposal, pool release and protected replacement. TLS MemoryBIO, receipt and launcher controls established the fixture oracles without starting a live listener or reaching a database. Astra review closed the in-scope findings. The 250 ms Leave hold and active Access adapter continue. Live driver interoperability, attributed TCP EOF, real backend disappearance, deployed endpoint policy and product performance remain open. Next is the separately approved one-shot decision. An inconclusive result returns to the acquisition decision with no scheduled follow-up. [Verification](../../.local/e1-access-cold-checkout/20261120T080130Z/verification.md) · [Unused packet](../../.local/e1-access-cold-checkout/20261120T080130Z/native-approval.md).

The marker window began at 08:02:43 UTC for root `01a1f7f8-155d-7b21-9b0f-b4eeb1e1892b`. It observed 213 requests across 6 linked sessions with usage for all 6 and 0 unlinked in-window sessions. The opening reads and final handoff writes fall outside the snapshot. Observed configurations were GPT-6.2 Sol/High for the coordinator and GPT-6.2 Astra/High for implementation and review agents. Provider routing, human effort, billing and savings are unmeasured. No whole-story aggregate is implied. [Coverage](../../.local/factory-usage/reports/bbbce89627335a341909a607.json).

**2026-11-20 — D00 approved authenticated cold-checkout run complete.** One approved invocation passed healthy cold checkout, withheld first dialect reply after login, and replacement from the original pool in 4.079 s externally. The expired attempt received zero version replies and offered no handoff. Its driver closed, the checkout count returned to zero, and the attributed peer observed TCP EOF by 253.15 ms inside the original 2 s deadline. The replacement declined the expired owner's action. The terminal receipt recorded exit 0, no OOM and no forced stop before exact removal. Independent inventory verified absence by name and ID. The first Docker event query showed create, start, die and destroy. Later queries returned no event rows. Host space reclaimed was not measured. One observation per case establishes the narrow synthetic mechanism. Leave acquisition stays held at 250 ms. The source check found that the R39 observer can inform the next design, and that its write/lock rollback witness needs to remain distinct from the read-only first dialect statement. This continuation affects proof evidence and handoff documentation only. [Execution and cleanup](../../.local/e1-access-cold-checkout/20261120T080130Z/executions/20261120T083230Z/native-reconciliation.json) · [Next Leave action](../../apps/leave/docs/activation-next-session.md#resume-here--ordinary-access-checkout-2026-11-20).

The execution thread window from 08:30:25 to 08:35:45 UTC observed 26 requests in one linked session with usage, and one unlinked session in the window. It includes the approval and native execution, and excludes the initial reads and final recording. The configured coordinator was GPT-6.2 Sol/High. Provider routing, human effort, billing and savings remain unknown. [Execution coverage](../../.local/e1-access-cold-checkout/20261120T080130Z/executions/20261120T083230Z/usage-window.json).

**2026-11-20 — D00 real PostgreSQL cold-checkout design.** Adopt the post-read activity observation for the fixture implementation. With a scripted transport, the pinned generators stopped at implicit `BEGIN` when the relay held immediately after login. The candidate forwarded the complete prelude and held at the version query for whole and fragmented replies. Fourteen controls passed on each of Python 3.12.3 and qualified 3.15.0, including a counterexample where a query filter hid a live PID. The design uses a direct, same-role autocommit observer and an absence check bounded by the original SQL deadline. Actual backend disappearance, live relay behavior and Leave latency still require evidence. Leave acquisition stays held at 250 ms. [Design](../../services/access/docs/testing/ordinary-checkout-postgresql-witness.md) · [Control and source receipts](../../.local/e1-access-pg-checkout-design/20261120T145220Z/result.json).

The design thread window from 14:50:02 through 14:57:33 UTC observed 16 requests in one linked session with usage and zero unlinked sessions in the window. It excludes opening reads and final recording. The usage report measures neither human effort nor billing or savings. [Coverage](../../.local/e1-access-pg-checkout-design/20261120T145220Z/usage-window.json).

**2026-11-22 — D00 fixture implementation opened.** The checkout witness design and its twelve bound inputs matched the retained digests. Both selected linux/amd64 images are locally present. The fresh usage marker starts after this session’s initial planning. The previous execution approvals are spent. This segment prepares the PostgreSQL witness with in-memory streams and simulated host actions. Leave acquisition stays held at 250 ms. [Spec](spec-access-postgresql-checkout-fixture.md) · [Input and image identities](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/coordinator-start.json).


**2026-11-22 — D00 PostgreSQL checkout fixture preparation complete.** The pending-read negative control lost the first BEGIN observation. The implemented relay and same-role observer distinguish authenticated login, the held first dialect query, caller EOF propagation, PID disappearance, and safe same-pool replacement. Reviews repaired transport closure, independent confirmation, diagnostics, receipt custody and terminal deadline coverage. Sixty-two inert cases passed on each of Python 3.12.3 and qualified 3.15.0. The unchanged checkout-owner suite passed 12. The source-bound PostgreSQL 17 and qualified worker command awaits explicit approval. Real database behavior and Leave opening performance remain open. Keep the 250 ms acquisition hold. [Evidence](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/verification.md) · [Proposal](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-approval-proposal.md).

The initial marker window observed 284 requests across six linked sessions with usage for five and one unattributed session in the window. It exposed a review-model mismatch. The three final review layers used the configured coordinator setting. The follow-up thread window begins at the first snapshot's UTC observation time and observed 168 requests in eight linked sessions with usage for eight, zero unlinked in that window. It includes the interrupted review attempts, the resumed review and repairs. Initial planning and terminal recording are outside these snapshots. The usage CLI accepts a date for its start argument, so the follow-up used the same reader's report function to retain the precise UTC boundary. Human effort, billing and savings remain unknown. [Initial marker snapshot](../../.local/factory-usage/reports/c9df70b655fb0105a5614411.json) · [Follow-up coverage](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/final-review-usage-window.json).


**2026-11-22 — D00 approved PostgreSQL setup nonpass.** The launcher exited 1 at database readiness. The database container ran for about 93 ms by Docker timestamps and exited 1 without OOM or restart. The pinned BusyBox checksum utility rejected the long-option form covered by the host GNU coreutils test. PostgreSQL initialization did not start and the worker was never created. Independent inventory and lifecycle events support the stopped-retained custody. Leave acquisition stays held at 250 ms. The fixture portability check is the next bounded preparation. The approval is spent. [Reconciliation](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-receipts/e94937330e34ed629d8fc61a/native-reconciliation.json).

The execution thread window began at the approval record at 06:53:58 UTC and observed 10 requests in one linked session with usage. One other session in that window is unattributed. Opening checks and final recording are outside the window. Human effort, billing and savings remain unknown. [Window](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-receipts/e94937330e34ed629d8fc61a/usage-window.json).

**2026-11-22 — D00 checksum portability repair complete.** The recovered BusyBox applet rejected the original options on matching synthetic inputs. `-cs` allowed the verified private bootstrap to run and rejected changes to the bootstrap, certificate and key independently. Removing the check made all three altered-copy controls fail. Both inert suites passed 63 tests. The Blind Hunter found a stale D00 continuation and confirmed the launcher and source bindings. The handoff now points to the sealed successor. No new fixture started. The stopped predecessor remains in custody. The next step requires explicit approval for nonce `53984db46c062bd36068fdc9`. Leave acquisition stays held at 250 ms. [Spec and review](spec-access-postgresql-checksum-portability.md) · [Verification](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/verification.json) · [Proposal](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-approval-proposal.md).

The repair marker covers 07:13:15 through 07:24:59 UTC for root `01a20218-5772-75e3-87d9-31a7bed054ef`. It observed 38 requests across two linked sessions with usage for both and zero unlinked in the window. The configured coordinator and Blind Hunter used GPT-6.2 Sol/high. Initial reads and final recording fall outside the snapshot. Provider routing, billing, human effort and savings remain unknown. [Coverage](../../.local/factory-usage/reports/fba10350030740f2c09a1cae.json).

**2026-11-22 — D00 corrected PostgreSQL proof passed.** The one approved run consumed nonce `53984db46c062bd36068fdc9` and exited 0 in 4.43 s with a matching durable receipt. The independent observer saw the matching open transaction and confirmed the backend was gone at 255.91 ms after the row began. The original pool admitted a replacement before the inherited 2 s deadline. The worker and database exited 0 without OOM or forced stop and were removed. Independent inventory and lifecycle events confirmed removal. Host space reclaimed was not measured. One observation per case closes the fixture mechanism. Leave acquisition stays held at 250 ms. Next is the non-secret deployed endpoint policy comparison. [Run reconciliation](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-receipts/53984db46c062bd36068fdc9/native-reconciliation.json) · [Terminal custody](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-receipts/53984db46c062bd36068fdc9/outer-and-custody.json).

The execution thread window began at 07:31:19 UTC and was observed at 07:34:14 UTC. It recorded 12 requests in one linked GPT-6.2 Sol/high session with usage and one unattributed session. Preflight reads and final recording fall outside this window. Provider routing, human effort, billing and savings remain unknown. [Execution coverage](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-receipts/53984db46c062bd36068fdc9/usage-window.json).

**2026-11-22 — D00 deployed endpoint comparison.** The digest-bound November 5 export confirmed a direct project endpoint, bare restricted role and `sslmode=require`. The local PostgreSQL fixture used `verify-full`, a separate fixture CA and fixed IPv4 loopback. Seven synthetic collector controls passed. The running configuration could not be reached because the verified SSH route timed out before any remote command. Current resolver, TLS and login policy remain open. Keep Leave acquisition held at 250 ms and resume the read-only check once the route is reachable. [Comparison and resume command](../../.local/e1-access-deployed-endpoint/20261122T073904Z/findings.md) · [Verification](../../.local/e1-access-deployed-endpoint/20261122T073904Z/verification.json).

The endpoint comparison thread window from 07:39:04 to 07:42:19 UTC observed 15 requests in one linked GPT-6.2 Sol/high session with usage and one unattributed session. Initial reads and final recording fall outside the window. Human effort, billing and savings remain unknown. [Coverage](../../.local/e1-access-deployed-endpoint/20261122T073904Z/usage-window.json).

**2026-11-22 — D00 running endpoint comparison completed after WireGuard resumed.** Strict-host-key SSH reached the host. The first collector refused the differing Compose label. The final collector verified equivalent Access and network definitions and the running image's immutable identity. Production uses the direct project endpoint and `sslmode=require`. Passive files show NSS files then DNS and an IPv4 loopback nameserver. Ten release-binding controls and five resolver projection controls passed. The observation opened zero production database connections. Effective address order, CA trust and negotiated TLS and login remain open. Keep Leave acquisition held at 250 ms and collect authoritative effective policy evidence before proposing integration. [Running policy and next checkpoint](../../.local/e1-access-deployed-endpoint/20261122T080642Z-wireguard/findings.md) · [Verification](../../.local/e1-access-deployed-endpoint/20261122T080642Z-wireguard/verification.json).

The WireGuard continuation window from 08:06:42 to 08:13:31 UTC observed 34 requests in one linked GPT-6.2 Sol/high session with usage and one unattributed session. It excludes opening reads and final recording. Human effort, billing, provider routing and savings remain unknown. [Continuation coverage](../../.local/e1-access-deployed-endpoint/20261122T080642Z-wireguard/usage-window.json).

**2026-11-22 — D00 effective production endpoint observation prepared.** The CA lookup regression exposed a wrong home-directory precedence for a numeric UID. The repaired collector follows libpq's `HOME` then account lookup and distinguishes a present file from verification enabled on the TLS connection. Twelve offline controls passed on each interpreter. The qualified binary check resolved the libpq and OpenSSL symbols without a connection. The source-bound packet awaits one explicit approval. The preparation ran no production DNS lookup, login or container process. Leave acquisition stays held at 250 ms and both-scale qualification remains open. [Verification](../../.local/e1-access-deployed-endpoint/20261122-effective-policy/verification.json) · [Approval proposal](../../.local/e1-access-deployed-endpoint/20261122-effective-policy/native-approval-proposal.md).

The preparation thread window from 08:21:22 to 08:28:08 UTC observed 19 requests in one linked GPT-6.2 Sol/high session with usage and zero unattributed sessions. Opening source reads and terminal recording fall outside the window. Human effort, billing, provider routing and savings remain unknown. [Coverage](../../.local/e1-access-deployed-endpoint/20261122-effective-policy/usage-window.json).

**2026-11-22 — D00 approved production endpoint observation succeeded.** The single run consumed nonce `a78b51ab9dcf0cd016e5327b` and exited 0. It observed IPv6, TLS 1.3 with both certificate checks off, and password authentication with no GSSAPI. Resolution through close took 247.749 ms, and the outer launcher took 4.689330 s. The exact password method and channel binding remain open. Keep the 250 ms Leave acquisition hold. Next, reconcile the intended trust and authentication profile before proposing integration. [Result and receipt](../../.local/e1-access-deployed-endpoint/20261122-effective-policy/execution/findings.md).

The execution window from 11:05:50 to 11:06:48 UTC observed four requests in one linked GPT-6.2 Sol/high session with usage and one unattributed session. It excludes work before approval and final recording. Human effort, billing, provider routing and savings remain unknown. [Execution coverage](../../.local/e1-access-deployed-endpoint/20261122-effective-policy/execution/usage-window.json).

**2026-11-22 — D00 short pooling comparison defined.** The current Access source exposes an ordinary database injection seam and the retained qualified bundle contains the required greenlet dependency. The existing short runner supports 500 employees and requires a separate candidate startup binding. Its policy test and the in-memory configuration assertions passed. No browser, native run, fixture or production action occurred. The preparation observed 11 requests in one linked GPT-6.2 Sol/high session with no unattributed sessions. Opening reads, final recording, actual billing and human time are outside that coverage. This segment changes readiness and evidence only. Scaffold, shared UI, agent context, dependencies and ADRs require no edits. [Planning evidence](../../.local/e1-access-pooling-comparison-20261122/planning.json) · [Coverage](../../.local/e1-access-pooling-comparison-20261122/usage-window.json).


**2026-11-22 — D00 short pooling pair sealed.** The comparison uses dedicated
driver connect and SQLAlchemy engine connect as the acquisition observations.
Each Open and Close is linked to ordinary Access by request hops. The candidate
copies the untouched control database before either workload. Eleven controls
passed on each Python interpreter, the prior 29 proof and observer checks passed,
and the source/runtime seal verified offline. The current 500-employee database
contents and role behavior remain live preflight checks. Leave acquisition stays
held at 250 ms. Both-scale opening qualification and production trust and
authentication remain open. Scaffold, shared UI, agent context, product
documentation requirements and ADRs need no change for this proof preparation.
[Verification](../../.local/e1-access-pooling-comparison-20261122/verification.md) ·
[Approval proposal](../../.local/e1-access-pooling-comparison-20261122/native-approval-proposal.md).

The preparation marker observed 76 requests across 2 linked
sessions with usage for 2 and 1
unattributed session in the window. Opening discovery and final recording are outside
this boundary. Human effort and actual billing remain unknown. [Coverage](../../.local/factory-usage/reports/ca1acc2573655d0cecf3a398.json).


**2026-11-22 — D00 short pooling setup nonpass and repair.** The approved launcher
exited 1 after copying the 500-employee control database. It rejected the existing
synthetic Auth DB URL query options before creating a provider. The exact clone
and its ownership label were independently verified and retained. The candidate
and both providers were absent. The successor preserves the verified URL options,
checks them before cloning, and uses an allowed staging path for fresh source
generation. Twelve controls passed on each interpreter, and the selected generator,
OpenAPI exporter and TypeScript generator passed. There is no new application,
scaffold, shared UI, agent-context or ADR change. Leave acquisition stays held
at 250 ms. The next action is approval of `2e4e6aa31ad89bee89b3ac81`.
[Nonpass reconciliation](../../.local/e1-access-pooling-comparison-20261122/native-reconciliation.json) ·
[Successor verification](../../.local/e1-access-pooling-comparison-20261122-auth-binding/verification.md) ·
[Usage window](../../.local/e1-access-pooling-comparison-20261122-auth-binding/execution-and-repair-usage-window.json).


**2026-11-22 — D00 approved successor short pooling control nonpass.** The control
warmup passed. Measurement committed 222 of 240 offers and completed 11 of 12
Open/Close journeys. Two actions overran monotonically at 8.452 s and 7.787 s.
Five wall-clock offset steps were observed across the service traces. The pooled
provider stayed created, both database copies were retained, and independent
custody checks confirmed no control OOM or forced termination and exactly 342
matching receipts confined to the control. The successor nonce is spent. Defer
pooling pending a valid paired comparison. Keep Leave acquisition held at 250 ms.
This segment changes proof and handoff evidence. Product source, scaffold, shared
UI, agent context and ADR decisions remain as recorded. The study observed 19
requests in one linked session, with one unattributed session in the window.
[Native outcome](../../.local/e1-access-pooling-comparison-20261122-auth-binding/native-outcome.md) ·
[Receipt membership](../../.local/e1-access-pooling-comparison-20261122-auth-binding/database-membership-and-custody.json) ·
[Usage](../../.local/e1-access-pooling-comparison-20261122-auth-binding/native-execution-usage-window.json).

**2026-11-22 — D00 retained trace reconciliation and monotonic runner.** The Linux
journal matches five clock steps seen by all four service streams. One step
inflated the wall-clock Open result. The browser still took 4.450 s to become
editable. Editor 10's Save took 5.441 s on its service monotonic clock without
an offset change. Across the control, the median Save grew from 1.233 s to
4.834 s between ticks 8 and 10. Scheduling remains unresolved because the
run retained only a setup resource snapshot. The private runner's four tests
passed after four failures against the retained source. Twenty-six existing
inert controls passed. Two review gaps closed with tests that reject clock
mixing. Chromium integration hit sandbox restrictions and remains unverified
for this continuation. No native workload ran.

The runner-fix marker from 12:13:39 to 12:19:49 UTC observes 43 requests across
two linked sessions with usage, with no unattributed session in the window.
It covers implementation and one independent review, including test repairs.
The prior trace discovery, final recording, human time and actual billing are
outside the reported coverage. This establishes one prospective D00 collection
segment. It supplies no savings evidence. Scoped documentation carries the
handoff, with no product, scaffold, UI, agent-context or ADR change. Leave
acquisition stays held at 250 ms. Both-scale acceptance remains open and pooling
stays deferred pending an interpretable control. The next preparation binds one
dedicated control to the verified clock correction and an independently sampled
host timeline.
[Findings](../../.local/e1-opening-clock-audit/20261122T121026Z/findings.md) ·
[Verification](../../.local/e1-opening-clock-audit/20261122T121026Z/verification.md) ·
[Usage window](../../.local/factory-usage/reports/45210348a3dc35d481d2414a.json).


**2026-11-22 — D00 dedicated-control host diagnostic sealed.** The sampler and corrected
runner passed offline timing, missing-data, first-failure and custody checks. Replay
accepted all 353 retained Open and Save owner trees. Synthetic projection aligned
all 372 expected requests, and interrupted measurements preserved independently
witnessed actions. Review identified disjoint browser/service times, truncated phase
evidence, missing checkout checks and cleanup ordering among the defects and test gaps.
All three review layers' findings closed. Earlier concurrent synthetic overhead reached
42.46 ms, while final qualified-Python verification measured a maximum of 3.717 ms.
The native preflight must establish the 25 ms budget on the run itself. The packet
has no approval or invocation. Pooling stays deferred, the 250 ms hold continues,
and both-scale opening qualification remains open. The next action is explicit approval
for this control. [Verification](../../.local/e1-opening-dedicated-host-20261122/verification.md) · [Proposal](../../.local/e1-opening-dedicated-host-20261122/native-approval-proposal.md).

The preparation marker recorded 244 requests in 5 linked sessions, with usage in 5 and 0 unattributed sessions in the window. Opening discovery and final recording are outside this segment. Human time,
billing and savings remain unknown. [Usage window](../../.local/factory-usage/reports/813a126f991305f87e86c83d.json).


**2026-11-22 — D00 dedicated control stopped before warmup.** The one approved
invocation consumed `d06c55364c632ade1f108f02`. The Access wrapper rejected an
`e1_open_` name at startup. Host sampling recorded 29 setup observations.
The browser produced zero workload offers or journeys. The clone and verified
stopped provider are retained. Independent checks confirmed 105,545 organization
receipts in each database. No new host/latency comparison or qualification is
available. [Run reconciliation](../../.local/e1-opening-dedicated-host-20261122/native-outcome.md).

The successor reuses the inherited control database name and passed the isolated
Access observer startup regression. Both Python suites passed 23 tests, four
Node controls and 12 fixture preparation controls passed, and offline seal
verification completed. Await explicit approval for the fresh nonce. Keep pooling
deferred, acquisition held at 250 ms, and both-scale qualification open.
The repair marker recorded 34 requests across 2 linked sessions, with usage in 2 and 0 unattributed sessions in the window. The execution-only usage query rejected the sub-day timestamp, so the
separate native execution window remains unmeasured. The repair window excludes
opening diagnosis and final recording. Actual billing and human effort remain
unknown. [Repair evidence](../../.local/e1-opening-dedicated-host-20261122-db-name/verification.md) · [Coverage](../../.local/factory-usage/reports/d81ea8d96c5010f600018b4c.json).

**2026-11-22 — D00 corrected native control passed.** The 500-employee control
acknowledged 120 warmup saves and all 240 measured saves, with 12 of 12 journeys
complete. All 372 requests matched service traces. Across two wall-clock steps,
all actions met cadence. The earlier late Save slowdown remains unexplained.
Independent custody verified source counts and removal of the owned clone and
provider. The result supports preparing a matched comparison. Production pooling
remains deferred and full opening qualification at both scales remains open.
[Diagnostic](../../.local/e1-opening-dedicated-host-20261122-db-name/native-outcome.md).

The execution window recorded 24 requests in one attributable session from the
approval timestamp through reconciliation. One unlinked subagent session in the
window could not be attributed and is excluded from the count. Earlier preparation
and final reporting are outside the snapshot. Human effort, billing and savings
remain unknown. Continue D00 at the next delivery boundary.
[Usage snapshot](../../.local/e1-opening-dedicated-host-20261122-db-name/native-execution-usage-window.json).

**2026-11-22 — D00 matched pooling successor prepared.** Both arms use the
completed control's monotonic runner and host sampler. Independent review closed
the isolated startup import, mixed cadence receipt parsing and arm-stage
reporting findings. Nine checks passed on each interpreter. The earlier alignment,
runner and preparation checks passed, and the matched packet verified offline.
The live fixture and workload await explicit approval of
`a1be5d5eeec444134a3dec1f`. The 250 ms acquisition hold, production pooling
deferral and full both-scale opening gate remain in effect. This segment changes
proof tooling and documentation only. The 14:56:24–15:04:36 UTC start-marker
window recorded 59 requests in two linked sessions with usage and zero unlinked
subagent sessions. Opening discovery and final recording fall outside the
window. Human effort, billing and savings remain unknown.
[Verification](../../.local/e1-access-pooling-matched-20261122/verification.md) ·
[Approval proposal](../../.local/e1-access-pooling-matched-20261122/native-approval-proposal.md) ·
[Usage](../../.local/factory-usage/reports/dc37e0472bcdb82a25984912.json).

**2026-11-22 — D00 first matched native execution.** The approved packet
exited 1 after 177.846 s. The 500-employee dedicated control completed 120
warmup saves, 240 measured saves and 12 journeys. All 372 workload requests
aligned. The candidate stopped before its browser started because its first
eligible preflight admitted a 34.872 ms sample that occurred during the second
frontend build. Both labeled databases and both exited Auth providers remain
in verified custody. All 360 browser Save receipts were present only in the
control. The successor attempts the same 25 ms preflight after each arm's
frontend setup and retains setup observations. Standing approval now covers
both local synthetic diagnostics and their corrected successors. Leave
acquisition and production pooling stay held at their prior decisions. The
15:10:20–15:15:53 UTC execution window recorded 20 requests in one attributable
session, with one unattributed session excluded.
[Result](../../.local/e1-access-pooling-matched-20261122/native-outcome.md) ·
[Usage](../../.local/e1-access-pooling-matched-20261122/native-execution-usage-window.json).

**2026-11-22 — D00 corrected matched pair passed.** One standing-approved
run finished in 308.143 s. Each arm completed 120 warmup saves, 240 measured
saves and 12 journeys, with 372 trace matches and no cadence failures.
Save and most Open timings improved. The slowest runner Open increased
from 2.370 s to 2.473 s with submillisecond pooled checkout on the affected
request. Follow the linked Current Session and People spans before
reopening pooling. Both-scale qualification stays open and acquisition
stays held at 250 ms. Both owned clones and Auth providers were removed.
Independent checks verified source preservation and the pre-removal
receipt matrix. Earlier failed fixtures remain in custody.

The 15:16:20–15:27:21 UTC start-marker window covered correction, 11 passing
checks per interpreter, independent review, execution and reconciliation.
It recorded 46 requests across two attributable sessions with usage and
one unattributed session excluded. Opening discovery and final recording
fall outside that coverage. Human effort, billing and savings remain
unknown. Work affected proof tooling, documentation and the user's standing
approval in agent context. Scaffold, shared UI and ADR impacts require no
changes.
[Native evidence](../../.local/e1-access-pooling-matched-settled-20261122/native-outcome.md) ·
[Usage](../../.local/factory-usage/reports/a15df96860af9b496b5e056e.json).

**2026-11-22 — D00 editor 10 replay and ordinary clock correction.** The
same-position runner Open increased by 720 ms, with 569 ms inside the
runner-observed request interval. Current Session, People and Leave owner
spans widened while ordinary checkout stayed below 0.25 ms. CPU pressure
was higher in the sampled pooled window. The offline audit reproduced both
372-request alignments on two interpreters. The ordinary proof's four clock
controls then went from four failures to four passes. The focused suite
passed 30 checks, and three independent review findings hardened the tests.
Browser and both-scale native qualification remain open. No new fixture ran.
The working-tree change concerns proof tooling and documentation. Scaffold,
shared UI, agent context and ADRs require no edits for this change.
[Replay](../../.local/e1-editor-open-tail-followup/20261122/findings.md) ·
[Clock verification](spec-leave-ordinary-proof-monotonic-clock.md).

Continue D00 with the ordinary dedicated qualification preparation. The
15:37:54–15:44:01 UTC marker recorded 35 requests in two attributable
GPT-6.2 Sol/high sessions with usage and zero unattributed sessions.
Opening trace discovery and final recording fall outside the marker.
Human effort, actual billing and savings remain unknown.
[Coverage](../../.local/factory-usage/reports/768c3d38197057c8323f5053.json).

**2026-11-22 — D00 approved ordinary both-scale invocation stopped at 500.**
The 734.056-second invocation passed 18 setup commands and 18 browser
correctness checks. Warmup acknowledged all 480 saves. At 310.251 seconds
of measurement, 1,220 saves and 62 journeys were complete before the first
two cadence overruns stopped the workload. Both focal Opens spent more than
2.3 seconds before response headers on their browser clocks. Their precise
cause is unresolved. Independent system and SQL custody verified normal
provider exit and all 1,700 acknowledgements confined to the clone. The
failed fixture remains retained. Keep the 250 ms acquisition hold and
pooling deferral. Both-scale opening qualification is open. The next bounded
diagnostic needs full-window service and host evidence, with new native
authority. This segment changes verification evidence and handoff records.
[Native result](../../.local/e1-opening-both-scale-20261122/native-outcome.md) ·
[Diagnostic readiness](../../.local/e1-opening-both-scale-20261122/attribution-readiness.md).

The 15:47:06–16:04:22 UTC continuation captured 34 requests in one
attributable GPT-6.2 Sol/high session. One unattributed session was excluded.
Opening discovery and final recording were outside the window. Human time,
billing and factory savings remain unknown. Continue D00 at the next
authorized delivery boundary.
[Coverage](../../.local/e1-opening-both-scale-20261122/usage-window.json).

**2026-11-22 — D00 full-window 500-employee diagnostic sealed.**
The retained ordinary comparison found Save acknowledgement p95 increased from
1.472 s in the first four minutes to 2.337 s at ticks 50–60. Open click-to-headers
p95 increased from 1.709 s to 2.574 s. Their cause remains open. Complete offline
replay mapped 3,000 controlled requests. The partial replay preserved focal
actions and the prior 372-request short result reproduced. Thirty-two Python
checks passed on each interpreter, seven derived Node checks passed, and the
33 inherited Node regressions included Chromium. Three review layers filed 15
findings and the coordinator verified their repairs. The new packet refused
unapproved execution before live preflight. Keep acquisition held at 250 ms,
pooling deferred and both-scale qualification open. Await explicit authorization
of the full-window diagnostic. This segment affects proof tooling and evidence.
The scaffold, shared UI, agent context and ADR decisions need no edits.
[Verification](../../.local/e1-opening-full-window-20261122/offline-verification.md) ·
[Native proposal](../../.local/e1-opening-full-window-20261122/native-approval-proposal.md).

The 16:09:30–16:39:02 UTC marker observed 291 requests across five attributable
configured GPT-6.2 Sol/high sessions with usage. Two unattributed sessions were
excluded. Opening discovery and final recording fall outside the marker.
Human effort, actual billing and savings remain unknown.
[Coverage](../../.local/factory-usage/reports/f3c30682bab2e73cb85070ae.json).

**2026-11-22 — D00 approved full-window diagnostic stopped early.**
The user renewed standing native authority for guarded local Leave opening
proofs. The verified invocation consumed `209f5d7df339105d36dbbf61173023b4`.
All 480 warmup saves passed. Two cadence overruns ended measurement at
18.533 s with 54 saves and three journeys. All 537 requests matched owner
and host evidence. Save acknowledgement p95 increased from 1.092 to 3.811 s.
Current Session, Access, People and Linux CPU pressure increased together.
Three measured host samples exceeded the preflight's 25 ms cost limit.
The run never reached the prior late window and cannot isolate observer
interference. Independent custody verified 534 clone-only Save receipts
and normal provider exit. The failed fixture remains retained.
[Native outcome](../../.local/e1-opening-full-window-20261122/native-outcome.md).

A serial replay of 70,352 exact owner events per trial compared six alternating
trials of line buffering and 16-row flushing. Median elapsed time fell from
218 to 174 ms. An abrupt exit lost five pending rows. Defer the buffered
writer. Continue with a matched observation of concurrent owner cost and
scheduler pressure that protects interruption evidence. Acquisition stays
held at 250 ms, pooling stays deferred and ordinary both-scale qualification
remains open. This segment updates proof evidence, documentation and the
user's standing authority in agent context. Scaffold, shared UI and ADR
decisions need no edits.
[Observer replay](../../.local/e1-opening-full-window-20261122/observer-replay.json) ·
[Next observation](../../.local/e1-opening-full-window-20261122/observer-comparison-readiness.md).

The 17:40:19–17:54:05 UTC continuation recorded 34 requests in one attributable
configured GPT-6.2 Sol/high session with usage. One unattributed session was
excluded. The window includes execution, terminal reconciliation and the
serial replay. Opening discovery and final recording fall outside its bounds.
Human effort, billing and factory savings remain unknown.
[Usage coverage](../../.local/e1-opening-full-window-20261122/native-execution-usage-window.json).

**2026-11-22 — D00 concurrent observer cost replay completed.**
Four concurrent synchronous writers reproduced 372 short and 537 full-window
joins in 48 complete arms. On one shared logical CPU the full-window measured
Save root p95 reached 8.986 ms elapsed and 0.439 ms thread CPU. The timed
inherited-affinity replay measured 1.140 and 1.032 ms respectively. A
forced torn last line preserved 5,265 complete records and 401 supported
joins. Two unfinished requests had no terminal cost observation. Eight
controls passed on each interpreter and four review findings closed.
This synthetic replay confirms the two metrics can be recorded separately
under contention. It leaves the previous native slowdown unattributed.
Continue the private native integration under standing authority. Acquisition,
pooling and qualification decisions continue. Proof tooling and documentation
account for the change. Scaffold, shared UI, agent context and ADR impacts
require no edits.
[Findings](../../.local/e1-opening-observer-cost-20261122/findings.md).

The 18:17:36–18:26:22 UTC spec marker observed 43 requests in two attributable
sessions with usage and no unattributed sessions. Opening discovery and final
recording fall outside the window. Human effort, actual billing and factory
savings remain unknown.
[Coverage](../../.local/factory-usage/reports/138bec068001bd69ee9f24fd.json).

**2026-11-22 — D00 native synchronous observer integration verified and run.**
Two ASGI controls first failed on the missing cost. Final verification passed
36 Python checks per interpreter, 40 Node checks, and real Uvicorn shutdown.
The independent review identified a shutdown flush that could complete an
unconfirmed record, an ASGI disconnect boundary and a host timeline overwrite.
Repairs preserved complete prefixes and unfinished-request accounting.
The seal bound 762 ordinary and 54 private or retained inputs. Standing
approval bound the verified packet and fresh nonce before the single invocation.
[Verification](../../.local/e1-opening-native-observer-20261122/offline-verification.md) ·
[Approval](../../.local/e1-opening-native-observer-20261122/approval.json).

The run passed 480 warmup saves and stopped at 94.252 measured seconds with
357 saves and 18 journeys after one missed cadence slot. All 855 offered
requests aligned, with 6,840 validated owner costs and no missing mapped
owner costs. Save root elapsed-write p95 rose from 9.437 to 13.710 ms and
thread CPU p95 rose from 5.989 to 7.362 ms. CPU pressure and runnable wait
rose concurrently. Sampler admission passed at 5.155 ms. Eight samples
exceeded 25 ms during measurement. The diagnostic ended before the earlier
late-window slowdown. Independent terminal custody confirmed 837 clone-only
Save receipts and provider exit 0 with no OOM. The stopped fixture is
retained. The 250 ms acquisition hold and production pooling deferral
continue. Both-scale qualification remains a separate checkpoint.
[Native result](../../.local/e1-opening-native-observer-20261122/native-outcome.md) ·
[Independent custody](../../.local/e1-opening-native-observer-20261122/independent-custody.json).

The 18:32:24–18:50:37 UTC marker observed 78 requests in two sessions with
usage, configured GPT-6.2 Sol/high. One unattributed session was excluded.
The window includes integration, review, execution and terminal
reconciliation. Opening discovery and final records fall outside the
window. Human effort, actual billing and factory savings remain unknown.
The change affected diagnostic tooling and documentation. Scaffold, shared
UI, agent context and ADR decisions required no edits. Continue D00 from
the early stop evidence at the next ordinary qualification readiness boundary.
[Coverage](../../.local/factory-usage/reports/b1c12e9d1fe909a90bc4b0e0.json).

**2026-11-22 — D00 ordinary dedicated qualification stopped early at 500.**
The root replay reproduced both diagnostic window reports and the ordinary
cadence attribution. The standing-approved invocation spent its verified
one-use nonce and exited 1 in 479.379 seconds. All 18 setup commands,
18 browser correctness checks and 480 warmup saves passed. A cadence overrun
ended measurement at 52.751 seconds with 191 saves and ten journeys.
The focal Open spent 3.168 seconds before headers in the ordinary proof.
The 1,000-employee workload stayed unstarted. Earlier late-window cause and
shared scheduling remain unresolved. Independent custody matched 671
acknowledgements exclusively in the retained clone, a normal Auth provider
exit, and all 762 source hashes. The Linux and Windows disk observations
are retained. [Native result](../../.local/e1-opening-ordinary-settled-20261122/native-outcome.md).

The 15 focused runner checks, 66 Leave characterization checks and 60 Access
characterization checks passed. The latter recovered on the host after sandbox
TestClient stalls. Continue D00 when the proposed combined own Access
decision reaches its next bounded readiness decision. Keep the acquisition
hold at 250 ms and production pooling deferred. Both-scale qualification
and Leave D3 readiness remain open. This segment affected proof tooling and
documentation. Scaffold, shared UI, agent-context and accepted ADRs require
no changes. [Readiness and exact test receipts](../../.local/e1-opening-ordinary-settled-20261122/next-readiness.md).

The root-thread report through 19:09:50 UTC covers 70 requests in one
configured GPT-6.2 Sol/high session, including opening discovery before
the explicit 18:55:23 UTC continuation timestamp. Fifteen unlinked sessions
in the date window were excluded. This excludes final recording and does
not establish human effort, actual billing or savings.
[Coverage](../../.local/factory-usage/reports/8b62480940bd76d3a1eafc26.json).

**2026-11-22 — D00 combined own Access decision readiness advanced.**
The existing authorization function accepts each fixed permission under the
dedicated restricted-role contract. The proposed read-driven query would return
current read and optional manage in one statement. All 68 focused offline
baseline checks passed. The source witness observed the missing route and the
existing fixture oracle's refusal. This defines the Access producer acceptance
boundary. Native PostgreSQL, Leave consuming acceptance and latency evidence
are pending. Keep the 250 ms acquisition hold, production pooling deferral and
both-scale qualification open. The next action is focused Access route and
fixture-oracle RED/GREEN, then a source-bound owner proof before Leave adoption.
[Readiness and commands](../../.local/e1-access-own-context-readiness-20261122/readiness.md).

The continuation was recorded at 19:14:56 UTC. The root-thread report through
19:19:18 UTC captured 27 requests in one configured GPT-6.2 Sol/high session,
including opening discovery. Fifteen unlinked sessions and the final recording
are outside the attributed observations. Human effort, billing and savings
remain unknown. This segment changed the planning and handoff records. The
future Leave consumer work includes maintained and fresh scaffold parity under
the existing UI, agent instructions and ADRs.
[Usage coverage](../../.local/factory-usage/reports/dc8eb1c9e266de1a94ce9b36.json).

**2026-11-22 — D00 combined own Access producer passed offline.**
The HTTP RED observed 404 and the qualifier RED rejected the nested response.
The final 259 checks covered the additive route, existing callers and the
focused fixture oracle after independent review. The review found gaps in
route coverage, the SQL witness shape, independent lifecycle cases and
bearer/organization binding. Follow-up controls passed after the repairs.
The generated contracts are current. The source inventory binds 157 inputs
and its SHA-256 is
`a79a59cf6ee1c9ff4477fa83f5dafe3648f1d21ff1ea5dd68b708f393e54aa5a`.
[Verification](../../.local/e1-access-own-context-owner-20261122/verification.md) ·
[Source-bound proposal](../../.local/e1-access-own-context-owner-20261122/native-proof-plan.md).

The baseline segment observed 64 requests across two sessions in the spec
marker window. Human effort, billing and factory savings remain unknown.
The Access producer and owner documentation account for this increment.
Shared UI, agent context and ADRs already cover the behavior. Maintained and
fresh scaffold parity belongs to consumer acceptance after the native proof.
The 250 ms hold, pooling deferral, both-scale qualification and D3 remain open.
[Usage coverage](../../.local/factory-usage/reports/d2064aee24550286c7b0c6cf.json).

**2026-11-22 — D00 actual combined Access proof and local Leave adoption.**
The separately approved run verified the read-driven statement under
`access_runtime` and passed 24 checks. Committed manage revocation returned
explicit null and committed read revocation denied the same bearer. The
focused PostgreSQL and Auth receipts confirmed restricted permissions,
fixture-only writes, ended Auth sessions and normal owner shutdown.
The successful 13.342 MB scratch database was removed. Host-drive reclamation
was not measured. The 101-request Access closeout snapshot overlaps the
existing 64-request snapshot and must not be added to it.
[Native outcome](../../.local/e1-access-own-context-owner-20261122/native/outcome.md) ·
[Extended Access coverage](../../.local/e1-access-own-context-owner-20261122/native/usage.json).

Maintained and fresh Leave passed 153 offline checks each. Independent
review caught the historical scaffold test import issue. The repaired
historical adoption passed 66 checks. The consumer marker observed 57 requests
across two configured sessions. Human effort, billing and factory savings
remain unknown. The consumer source, scaffold and owner documentation account
for the change. Shared UI, agent context and accepted ADRs already apply.
Continue with the native consumer and existing performance qualification.
[Consumer verification](../../.local/e1-leave-own-context-consumer-20261122/verification.md) ·
[Rendered-copy disposal](../../.local/e1-leave-own-context-consumer-20261122/scaffold-disposal.json) ·
[Consumer usage coverage](../../.local/factory-usage/reports/a3f52a2508692f2b839ec83a.json).

**2026-11-22 — D00 first ordinary combined-route run passed both scales.**
`proof-rTMPI9` passed 18 setup commands, 18 native browser correctness
checks, and both full windows. Save/Open/Close p95s were
1.098/1.992/1.529 s at 500 and 1.024/2.147/1.420 s at 1,000. All 5,760 Save
acknowledgements were independently found only in the clone. The disposable
provider and database were removed after normal stop and source custody.
The first nine aligned measurement ticks had 180 Save acknowledgements per
arm. Save acknowledgement p95 was 0.951 s on this build and 2.572 s on the
earlier ordinary run. Observational host conditions leave causal attribution
open. [Ordinary evidence](../../.local/e1-opening-combined-access-20261122/native-outcome.md).

Review reproduced three malformed-response accepts across duplicate decision
IDs and timestamp format. The corrected maintained and fresh APIs each
passed 159 checks, and generation passed 11. The current candidate uses its
own sealed ordinary run because the new validations execute against valid
replies too. Scaffold seeds and generated guidance changed with the owner.
Shared UI and accepted ADRs apply. The 250 ms acquisition hold and production
pooling deferral continue. [Review](../../.local/e1-opening-combined-access-20261122/review-verification.md) ·
[Corrected native scope](../../.local/e1-opening-combined-contract-final-20261122/readiness.md).

**2026-11-22 — D00 reviewed combined Access consumer reached terminal.**
The exact reviewed candidate passed native correctness. Its `proof-ZsWL39`
workload stopped at 500 after 39.751 seconds, 139 measured saves and
seven journeys. The longer focal Open waited 3.865 seconds before headers.
Independent custody matched all 619 acknowledgements to the retained
clone and found normal Auth exit with no OOM. The offline comparison of
valid response handling measured median paired CPU increases of 1.314 μs
with manage and 2.540 μs read-only. Its single-process conditions leave
native service wait and scheduling unattributed. Stop unchanged workload
repetitions and prepare the next bounded evidence decision. Acquisition
stays held at 250 ms, pooling is deferred and D3 readiness remains open.
[Current native result](../../.local/e1-opening-combined-contract-final-20261122/native-outcome.md).

The spec-marker report observed 192 requests from 20:06:24 to 20:55:31 UTC,
excluding two unlinked sessions. Opening discovery and final recording sit
outside the coverage. Human effort, billing and factory savings remain
unknown. Continue D00 at the next natural Leave readiness boundary.
[Usage coverage](../../.local/factory-usage/reports/df002e6baca635924c947f10.json).

**2026-11-23 — D00 first-40-second attribution readiness completed offline.**
The three ordinary 500-employee runs share six leading complete ticks. Save
acknowledgement p95 was 0.913 s on the first combined-route pass and 3.246 s
on the reviewed stop. The mixed aggregate pressure interval leaves both
focal waits unattributed. The prior owner profiler's route and hop oracle
use the earlier capability topology. The local controls distinguished
runnable delay from sleep, and the revised owner projection retained
83,762 of 111,995 rows with all 855 historical tree joins preserved.
The focused current-topology checks passed four cases. Review added an
explicit caller-body hop, recognized one People read for editable missing
timezone and required a parked-process witness for the sampler comparison.
Both retained replays matched across interpreters. The bounded next work is
private observer verification on the current route, with existing runtime
cost admission before native load. Acquisition remains held at 250 ms.
Pooling, current both-scale qualification and D3 remain open.
[Readiness and receipts](../../.local/e1-opening-delay-readiness-20261123/readiness.md).

The spec marker recorded 44 requests across two attributable sessions with
no unlinked sessions in the 05:07:24–05:15:38 UTC window. Opening discovery
and final recording fall outside that window. Human effort, billing and
factory savings remain unknown. Continue D00 at the next verified private
observer increment.
[Usage coverage](../../.local/factory-usage/reports/a2eb6beed496f8e2439e6370.json).

**2026-11-23 — D00 current combined Access diagnostic reconciled.**
The standing-approved 500-employee arm passed 18 browser correctness checks
and all 480 warmup Saves. Two cadence overruns stopped measurement after
38.752 seconds. Offline replay recovered all 517 wall samples with two CPU
costs unavailable and joined all 135 measured Saves and seven Opens. One
warmup wait stays unclassified. The first six complete ticks had 120 Save
acknowledgements and p95 of 3.078 s. Direct header waits widened in Current
Session, combined Access and People alongside increased role runnable delays.
The causal share is open. Independent custody confirmed all 615
acknowledgements only in the retained clone and normal Auth exit. The 250 ms
hold and both-scale qualification and D3 gates continue.
[Native outcome](../../.local/e1-opening-current-observer-20261123/native-outcome.md).

D00 collected 126 attributable requests in the spec-marker segment, with
one unlinked session excluded. Human effort, billing and factory savings
remain unknown. The next readiness decision uses the retained direct-hop
and role windows to choose a bounded comparison under the same product
workload and stops. [Usage coverage](../../.local/factory-usage/reports/6e5c982695d513889e4361c0.json).

**2026-11-23 — D00 recipient timing contrast verified.**
Sixty pairs in the retained measured phase showed 43–86 ms increases
within recipient boundaries and 2–6 ms increases outside those boundaries.
474 of 480 recipient intervals overlapped another tagged request.
The cross-phase check preserved the missing warmup pair. The scheduler
control distinguished the two effects in 20 witnessed trials. The qualified
HTTP control reproduced different payload-completion and terminal-ASGI
ordering under length and chunked framing. The original Leave wait remains
unclassified. The next proof-only observer can collect distinct boundaries
and per-stage times. Both-scale qualification, the 250 ms hold and D3
readiness continue. [Readiness and evidence](../../.local/e1-opening-contention-contrast-20261123/readiness.md).

The continuation observed 56 requests across three attributable sessions
and excluded one unlinked session. Human effort, billing and factory
savings remain unknown. [Usage coverage](../../.local/factory-usage/reports/ee7c53d901ed1d9d0e4336f7.json).

**2026-11-23 — D00 private stage observer reconciled.**
The proof passed offline framing, overlap and partial-evidence controls.
Blind Hunter review reproduced two gaps. The repaired join accepts a
validated length-framed payload before the late ASGI terminal event, and
fixed role windows use successive absolute runnable counters.
After 3.220 ms admission, the sealed diagnostic passed 480 warmup Saves
and stopped at 500 employees after 21.001 measured seconds, 64 Saves and four
Open/Close journeys. All 548 observed actions and expected stages joined.
All 501 wall samples survived. Three measured CPU costs were unusable.
Independent read-only checks verified both retained nonpassing fixtures
and normal Auth exits. The preceding unclassified warmup Save stays open.
[Verification and native result](../../.local/e1-opening-stage-observer-20261123/native-outcome.md).

The same-editor contrast across warmup and measurement localized a larger
increase in People organization checks than in People SQL. The short
measurement covers only four within-phase pairs. Continue with the nested
Access provider/checkout/SQL sensitivity before any new diagnostic.
Acquisition stays held at 250 ms, production pooling remains deferred
and current both-scale ordinary qualification and D3 remain open.

The new root's spec-marker segment observed 96 requests across two
attributable sessions with one unlinked session excluded. Earlier segments
remain separate. Human effort, billing and factory savings are unknown.
This private checkpoint required no product runtime, scaffold, shared UI,
agent guidance or ADR changes. [Usage coverage](../../.local/factory-usage/reports/354e1ee25ea6f789b48385e4.json).

**2026-11-23 — D00 nested Access sensitivity verified offline.**
The replay reproduced both 60-pair branch baselines. Wall-only filtering
retained 52 and 51 pairs. Excluding either flag retained 38 and 37,
with median increases in provider header wait, dedicated checkout and
SQL in both branches. Provider body reading changed less. Review found
that separate logical CPUs could share a physical core. The isolated
control now requires separate physical cores and verified topology.
This checkpoint used retained files. Both nonpassing fixtures and
the earlier unclassified Save remain in custody. Acquisition remains
held at 250 ms, pooling stays deferred and unchanged ordinary repeats
stay paused. Both-scale qualification and D3 remain open.
[Verification and control scope](../../.local/e1-opening-org-check-sensitivity-20261123/readiness.md).

The continuation segment observed 26 requests across two attributable
sessions with zero unlinked sessions in its marker window. Preserve
earlier usage observations separately. Human effort, billing, and
factory savings remain unknown. No product runtime, scaffold, shared UI,
agent guidance or ADR changes were needed.
[Usage coverage](../../.local/factory-usage/reports/fcdcff89ca905ba886d71e05.json).

**2026-11-23 — D00 isolated Access organization-context contention completed.**
Five paired loopback trials verified the actual owner route, fixed replies and
scripts, and competitor onset and CPU overlap. Access runnable delay increased
3.75 ms at the paired median, including an increase in all five pairs. Provider
header wait grew 0.33 ms and checkout and SQL medians decreased. Guest affinity
establishes separate WSL2 core groups, with Windows placement unobserved.
Review repaired the qualification binding and moved lazy initialization before
measured offers. Four private and eight focused owner checks passed. The
broader sandboxed Access suite was interrupted. Use the bounded two-request
control next. The 250 ms hold, pooling deferral, unchanged ordinary pause,
both-scale qualification and D3 gates continue. Existing fixture custody
and the earlier unclassified Save remain in place.
[Result and controls](../../.local/e1-opening-org-check-contention-20261123/result.md).

The marker observed 47 requests across two attributable sessions and excluded
one unlinked session. Prior observations remain separate. Human effort,
billing and factory savings are unknown. The isolated experiment required no
product runtime, scaffold, shared UI, agent guidance or ADR changes.
[Usage coverage](../../.local/factory-usage/reports/11472c9d2c43e3951724fcd9.json).

**2026-11-23 — D00 isolated two-request Access overlap verified.**
The final qualification and five measured pairs used the same Access route,
fixed provider response, checkout and SQL scripts, and independent request
witnesses. Access overlap was 61.9–81.4 ms with concurrent provider header
waits. SQL median deltas were +0.56 and +0.33 ms by offer position. The final
provider-header and runnable-wait medians fell, with variation across the
retained qualification and measurement revisions. Runnable delay covers the
Access role window, and its overlapping windows were shorter. Separation was
verified within the WSL2 guest. Windows host placement was unobserved.
Verifier repairs rejected truncated qualification, incomplete dependencies,
overlapping serial provider terminals and backwards role counters. Four
focused tests, two receipt mutations and the independent timing audit passed.
[Private result and retained receipts](../../.local/e1-opening-org-check-overlap-20261123/result.md).

The next read-only check counts same-role peers during the retained native
provider-header, checkout and SQL intervals. Compare paired stage deltas with
similar overlap and report coverage after existing sampler exclusions. Native
stage attribution, both-scale ordinary qualification and D3 remain open.
The 250 ms acquisition hold, pooling deferral, unchanged ordinary pause and
both native fixtures stay in place. The older warmup Save remains unclassified.

The fresh segment observed 61 requests across two attributable sessions.
One unlinked session was excluded. Earlier markers and receipts remain
separate. Human time, billing and savings are unknown. The control required
no product runtime, scaffold, shared UI, agent guidance or ADR changes.
[Start marker](../../.local/factory-usage/bindings/bb7011b5ced1a60d80d3222c.json) ·
[Usage coverage](../../.local/factory-usage/reports/bb7011b5ced1a60d80d3222c.json).

**2026-11-23 — D00 retained native stage-overlap replay verified.**
All 2,192 observed Access lifetimes reconciled. The same-editor and
relative-tick branches reproduced the earlier 60/60, 52/51 and 38/37
sampler scopes. In the strict scope, 2–9 pairs per comparison had equal
entry peer counts, with mixed stage deltas. Allowing one peer difference
at entry and in average occupancy retained 9–16 pairs and positive medians
across the two provider-header, checkout and SQL comparisons. Peer time
depends on stage duration, the comparison crosses phases, and exact
support is sparse. Native causal attribution remains open.
[Replay, support and limits](../../.local/e1-opening-native-stage-overlap-20261123/result.md).

Five focused checks passed. System and qualified replay results matched
byte for byte. The independent audit recomputed 1,200 individual intervals
and 72 support and median cells. Blind Hunter verified all 240 raw branch
joins and found no supported defects. The next action is offline readiness
for a two-request PostgreSQL control with fixed provider behavior and
server-side checkout and SQL witnesses. Both native fixtures and the
unclassified warmup Save remain in custody. Acquisition stays at 250 ms,
pooling deferred and ordinary repeats paused. Both scales and D3 stay open.

The fresh D00 segment observed 30 requests across two attributable sessions
and zero unlinked sessions in the marker window. Earlier receipts are
separate. Human time, billing and savings remain unknown. This replay was
read-only against native inputs and needed no product runtime, scaffold,
shared UI, agent guidance or ADR changes.
[Start marker](../../.local/factory-usage/bindings/9701f5fd3e8cf6a1c44b66bc.json) ·
[Usage coverage](../../.local/factory-usage/reports/9701f5fd3e8cf6a1c44b66bc.json).

**2026-11-23 — D00 PostgreSQL overlap control readiness recorded.**
The private plan pairs the fixed two-request workload with real PostgreSQL
startup and statement observations under the dedicated Access adapter.
The socket-free protocol receipt reproduced on the qualified Access
interpreter. It confirms four simple commands and one parameterized
extended command. The retained Identity 0027 capture matched all 75
hashes, and both migration graph heads verified. Review resolved the
catalogue USAGE prerequisite, the existing-organization denial control
and the coverage limits of PostgreSQL wall-clock observations. Review
also confirmed the effective psycopg minimum connect wait with a separate
socket-free check. [Readiness and checks](../../.local/e1-opening-postgresql-overlap-readiness-20261123/readiness.md).

Build the private synthetic seed manifest and socket-free parser and joins
next. Server behavior and overlap remain to be qualified. Both earlier
nonpassing native fixtures remain in custody and the warmup Save remains
unclassified. The 250 ms acquisition hold, pooling deferral and pause on
unchanged ordinary repeats continue. Both-scale qualification and D3 stay open.

This segment observed 65 requests across two attributable sessions and
zero unlinked sessions in the marker window. It retains the earlier
receipts. Human time, billing and savings remain unknown. The work used
local source inspection and inert tests. No native fixture invocation or
product runtime, scaffold, UI, agent guidance or ADR change was needed.
[Start marker](../../.local/factory-usage/bindings/0a5473f6dc41d4ce9f44b58d.json) ·
[Usage coverage](../../.local/factory-usage/reports/0a5473f6dc41d4ce9f44b58d.json).

**2026-11-23 — D00 private PostgreSQL seed and log join verified offline.**
The generated manifest binds 90 sources and the 75-file Identity capture.
All four controlled seed envelopes matched the owner parser and planned
authority scopes. System and qualified Access Python each passed 16
socket-free tests and produced identical manifest and receipt bytes.
Blind review repaired the common clock-offset and duration checks, full
session continuity, candidate selection and impossible connected tuple reuse.
Four review regressions were observed red. The synthetic receipts verify
serial and overlapping evidence joins. Actual PostgreSQL and runtime
integration are the next proof boundary.
[Offline verification and handoff](../../.local/e1-opening-postgresql-overlap-readiness-20261123/offline-result.md).

The fresh session should integrate the isolated bootstrap, dedicated driver
and server log join, then verify its packet, applicable native authority
and custody procedure. Both native nonpasses and the earlier warmup Save
remain in custody, and the Save remains unclassified. Acquisition stays
held at 250 ms, pooling deferred and unchanged ordinary repeats paused.
Both-scale ordinary qualification and D3 remain open.

The marker observed 48 requests across two attributable sessions, with
zero unlinked sessions in its window. Prior receipts are preserved as
separate observations. Human time, billing and savings remain unknown.
This segment exercised local inputs and inert tests without starting
native resources. Product runtime, scaffold, shared UI, agent context
and ADRs required no changes.
[Start marker](../../.local/factory-usage/bindings/885efa7a8b610f87eb60564a.json) ·
[Usage coverage](../../.local/factory-usage/reports/885efa7a8b610f87eb60564a.json).

**2026-11-23 — D00 PostgreSQL overlap runner verified and sealed offline.**
The fresh Identity 0027 and Access 0019 bootstrap path uses the membership
ID returned by the owner command and carries it into the restricted allow
and existing-organization deny checks. A closed runtime-only cutover sentinel
bounds each measured phase. The fixed provider and production dedicated
adapter are wired into a schedule that stops on the first failed log,
clock, geometry or hold check. PostgreSQL sessions and bounded PostgreSQL
startup are reported alongside separate Access and driver intervals.
Forty-seven qualified and 38 system tests passed. Review repaired four
custody and publication gaps with red/green regressions.
[Verification and limits](../../.local/e1-opening-postgresql-overlap-qualification-20261123/offline-result.md).

The nonce is unused. The existing Leave workload authority leaves the
isolated native database qualification pending explicit approval.
Live owner seeding, restricted HTTP outcomes, observed overlap, terminal
state and cleanup are open. Both earlier native nonpasses and their
receipts remain in custody, and the historical warmup Save remains
unclassified. The 250 ms hold, pooling deferral and pause on unchanged
ordinary repeats continue. Both-scale ordinary qualification and D3 stay
open. The next action is one bounded native invocation after approval
and an independent nonce-specific custody check.
[Authority and exact invocation](../../.local/e1-opening-postgresql-overlap-qualification-20261123/native-approval-proposal.md).

The fresh marker observed 84 requests in the 09:44:32–09:59:57 UTC window.
Two of four linked sessions supplied usage. Their configured capability
was GPT-6.2 Sol High and no unlinked sessions appeared in the window.
Earlier receipts remain separate. Human effort, billing and savings
remain unknown. The checkpoint changes private proof tooling and delivery
records. Product runtime, scaffold, shared UI, agent context and ADRs
required no changes.
[Start marker](../../.local/factory-usage/bindings/d4a1669855e6c0f834580d0b.json) · [Usage coverage](../../.local/factory-usage/reports/d4a1669855e6c0f834580d0b.json).

**2026-11-23 — D00 first isolated PostgreSQL qualification stopped in seed setup.**
Packet nonce `5c0bab12fc89b417368bbf17` was authorized and consumed by one invocation.
The fresh PostgreSQL 17.11 cluster accepted a restricted TLS 1.3/SCRAM
setup login, and its four lifecycle rows replayed through the parser.
The seed reached the restricted session guard after owner commands and
migration checks. Its compound `seed_runtime_session` error leaves the
failed predicate and returned membership ID unobserved. There were zero
Access HTTP offers, so all four requested live overlap observations
are open. The database exited 0, the setup worker exited 1, and
independent inspection found both stopped and retained with no OOM.
[Native receipt, replay and custody](../../.local/e1-opening-postgresql-overlap-qualification-20261123/native-outcome.md).

For the successor, isolate the failed guard predicate with safe typed
observations and preserve the owner receipt before the guard. A fresh
native run depends on offline verification, a new packet and authority.
Both earlier Leave nonpasses and the unclassified warmup Save remain
in their prior custody. The 250 ms hold, pooling deferral and unchanged
ordinary pause continue. Both-scale ordinary qualification and D3 stay
open. This native continuation sits outside the preceding 84-request
marker window. The earlier usage receipt remains a separate observation.

**2026-11-23 — D00 PostgreSQL seed-witness successor sealed offline.**
The successor flushes the owner receipt with the fresh synthetic membership
ID before checking the restricted session. It reports typed evidence for
each guard predicate and refuses unclassified setup-role activity within the
fixture database. Both logging modes passed host cutover tests with synthetic
complete and incomplete sentinels. Qualified Access Python passed 55 checks
and system Python passed 46. Review closed the host admission coverage gap.
The earlier failed predicate remains unresolved and live overlap remains
open. [Verification and limits](../../.local/e1-opening-postgresql-overlap-seed-witness-20261123/offline-result.md).

The successor nonce `b6fe5db46dc9d03dfb641428` remains unused. Its source and
payload verification bound the predecessor packet and custody as well as
the selected runtime. Obtain one explicit authorization and bind it to the
successor before starting resources. The consumed predecessor and both
historical Leave nonpasses stay in custody. The historical warmup Save
remains unclassified. The 250 ms hold, pooling deferral and pause on
unchanged ordinary repeats continue. Both-scale qualification and D3
remain open. [Exact authority and invocation](../../.local/e1-opening-postgresql-overlap-seed-witness-20261123/native-approval-proposal.md).

This marker observed 37 requests across two attributable sessions configured
for GPT-6.2 Sol High and zero unlinked sessions in its window. Earlier
usage receipts remain separate. Billing, human effort and savings remain
unknown. The offline work changed the private fixture and handoff records.
Product runtime, scaffold, shared UI, agent context and accepted ADRs required
no change. [Start marker](../../.local/factory-usage/bindings/f813599330ee271e79f4cfb3.json) · [Usage coverage](../../.local/factory-usage/reports/f813599330ee271e79f4cfb3.json).

**2026-11-23 — D00 native seed witness verified and privilege probe corrected.**
One invocation consumed `b6fe5db46dc9d03dfb641428`. It verified both
migration ledgers, four scoped owner operations, membership `1`, the
restricted session guard and both organization projections. The earlier
broad predicate would have counted one row outside the in-fixture
client or unclassified counts. The prior compound failure is still
unresolved. Setup stopped on the incorrect expectation of a privilege
error for the Identity bridge's selected organization column. No Access
offer ran. Independent inspection confirmed the seed worker exited 1 and
the database exited 0. Both are stopped and retained, with no OOM.
[Native evidence and custody](../../.local/e1-opening-postgresql-overlap-seed-witness-20261123/native-outcome.md).

The corrected offline packet tests empty and selected scope through the
granted column, denial of an ungranted Identity column, and denial of
the direct Access grants read. It preserves partial typed observations
on failure. Fifty system and 59 qualified tests passed. The unused nonce
`dd5054342f10c215c6b5af91` needs explicit authority. Live cutovers and the four
overlap measurements, both-scale qualification and D3 stay open.
Preserve all previous nonpasses and the unclassified warmup Save. The
250 ms hold, pooling deferral and pause on unchanged ordinary repeats
continue. [Offline result](../../.local/e1-opening-postgresql-overlap-bridge-20261123/offline-result.md) ·
[Exact invocation](../../.local/e1-opening-postgresql-overlap-bridge-20261123/native-approval-proposal.md).

The new offline segment observed 25 requests across two attributable
sessions configured for GPT-6.2 Sol High. No unlinked sessions were
observed. The native execution and initial diagnosis preceded the
marker. Earlier receipts remain separate, and human effort, billing
and savings are unknown. [Start marker](../../.local/factory-usage/bindings/99e7d7a24757683c4789e9bb.json) · [Usage coverage](../../.local/factory-usage/reports/99e7d7a24757683c4789e9bb.json).

**2026-11-23 — D00 native Identity bridge passed and HBA cutover stopped.**
One confirmed invocation consumed `dd5054342f10c215c6b5af91`. Both migration
ledgers, four owner operations, membership `1`, the restricted guard,
both organization projections and all four corrected privilege
observations passed. Server replay corroborated the two SQLSTATE
`42501` denials and four restricted setup disconnects. The cutover
command returned `docker_command`; no verifier, Access request or
measured arm started. Independent inspection found both exact containers
stopped and retained with exit 0 and no OOM. Both preceding PostgreSQL
attempts also appear in stopped custody.
[Native result, replay and custody](../../.local/e1-opening-postgresql-overlap-bridge-20261123/native-outcome.md).

The next offline work should separate postmaster identity, atomic HBA
replacement and reload dispatch, and preserve bounded command diagnostics
before seeking authority for a fresh packet. Live Access, driver,
PostgreSQL session and bounded startup overlap remain open. The historical
Leave nonpasses and unclassified warmup Save stay in custody. The
250 ms hold, pooling deferral and pause on unchanged ordinary repeats
continue. Both-scale qualification and D3 remain open. Native execution
followed the preceding 25-request marker. Earlier usage receipts remain
separate.

**2026-11-23 — D00 PostgreSQL HBA witness verified and sealed offline.**
The successor distinguishes postmaster identity, atomic HBA replacement
and reload dispatch. Both runtime phases retain the restricted checks and
closed sentinel before measurement. The shell check, 65 system tests and
74 qualified Access tests passed. Blind review repaired three gaps in
exit and interrupt diagnostics and predecessor custody. No native
resources were started. The original failed stage, live overlap,
both-scale ordinary qualification and D3 remain open.
[Offline result](../../.local/e1-opening-postgresql-overlap-hba-20261123/offline-result.md).

The unused nonce `af06fc9cb810d5b3d2ad7a97` needs separate authority.
Preserve all prior nonpasses and the unclassified warmup Save. The
250 ms hold, pooling deferral and pause on unchanged ordinary repeats
continue. [Exact packet and authority](../../.local/e1-opening-postgresql-overlap-hba-20261123/native-approval-proposal.md).

The new marker observed 40 requests across two attributable sessions
configured for GPT-6.2 Sol High. Zero unlinked sessions appeared in its
window. Earlier receipts remain separate. Billing, human effort and
factory savings remain unknown. This work changed private proof tooling
and delivery records. Product runtime, scaffold, shared UI, agent
context and accepted ADRs required no changes.
[Start marker](../../.local/factory-usage/bindings/cc9d4e77daa1d0cb2b1e0c36.json) ·
[Usage coverage](../../.local/factory-usage/reports/cc9d4e77daa1d0cb2b1e0c36.json).

**2026-11-23 — D00 native HBA stop isolated to the process name.**
The exact run consumed `af06fc9cb810d5b3d2ad7a97`. It verified both
migration heads, four owner operations, membership `1`, the restricted
guard, organization projections and privilege observations. The first
HBA transition exited 21 at `identity comm_mismatch`. No replacement,
reload, Access request or measured arm ran. Independent inspection
verified two stopped retained resources with exit 0 and no OOM, plus
the database SIGINT and exit events.
[Native receipt, log replay and custody](../../.local/e1-opening-postgresql-overlap-hba-20261123/native-outcome.md).

Read-only inspection verified the pinned wrapper and exact regular
ELF target. An inert process reproduced the kernel comm difference.
The new private successor checks the image-bound executable, PID and
role. It passed the shell check, 71 system tests and 80 qualified Access
tests. Blind review reported no supported defects. The exact nonce
`6adbde88658bc37b30d0262f` remains unused and needs explicit authority.
Live cutovers and overlap, both-scale qualification and D3 remain open.
The earlier nonpasses and unclassified warmup Save stay in custody.
The 250 ms hold, pooling deferral and ordinary-repeat pause continue.
[Offline result](../../.local/e1-opening-postgresql-overlap-executable-20261123/offline-result.md) ·
[Exact packet and authority](../../.local/e1-opening-postgresql-overlap-executable-20261123/native-approval-proposal.md).

The offline segment observed 31 requests across two attributable
sessions configured for GPT-6.2 Sol High. Zero unlinked sessions
appeared. Native execution at 14:05 UTC and its initial diagnosis
precede this marker and have no separate attributable sample. Earlier
usage stays separate. Human effort, billing and savings remain unknown.
The work changed the private proof and its delivery records. Product
runtime, scaffold, shared UI, agent context and ADRs required no changes.
[Start marker](../../.local/factory-usage/bindings/f691377d40fb9c2bfc117957.json) ·
[Usage coverage](../../.local/factory-usage/reports/f691377d40fb9c2bfc117957.json).

**2026-11-23 — D00 live HBA cutover passed and worker packaging was repaired.**
One approved invocation consumed `6adbde88658bc37b30d0262f`. The
postmaster executable, HBA replacement and reload passed. The server
corroborated the restricted logging-off cutover and the closed
sentinel. The measured worker exited 1 before readiness and sent zero
HTTP offers. Both setup workers and the database exited 0. All four
exact resources are stopped and retained with no OOM. Database SIGINT
and exit were independently corroborated. Eight predecessor resources
remain stopped.
[Native result, replay and custody](../../.local/e1-opening-postgresql-overlap-executable-20261123/native-outcome.md).

Offline replay reproduced the stale module path from the sealed worker.
The successor pins a shared staging path, verifies the exact loaded
module and retains a typed startup or terminal observation. The sealed
import, multiprocessing import and staged Access route passed. The
system suite passed 79 with one qualified-only skip and the qualified
suite passed 89. Review repaired one role custody regression. The
unused nonce `f4d89e30476f864db8a04983` needs packet-specific authority.
Live worker readiness, logging-on cutover, all four overlap measures,
both-scale qualification and D3 remain open. The 250 ms hold, pooling
deferral, pause on unchanged ordinary repeats and prior custody continue.
[Offline result](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/offline-result.md) ·
[Exact packet and authority](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/native-approval-proposal.md).

The offline marker observed 39 requests across two attributable
sessions configured for GPT-6.2 Sol High. Zero unlinked sessions
appeared. The native run at 14:33–14:34 UTC and its initial diagnosis
preceded the marker and have no separate attributable sample. Earlier
usage stays separate. Human effort, billing and savings are unknown.
The repair changed private proof tooling and delivery records. Product
runtime, scaffold, shared UI, agent context and ADRs required no changes.
[Start marker](../../.local/factory-usage/bindings/e096ed84b6ba6952083cf65e.json) ·
[Usage coverage](../../.local/factory-usage/reports/e096ed84b6ba6952083cf65e.json).

**2026-11-23 — D00 standing authority and native child startup witness.**
The user approved `f4d89e30476f864db8a04983` and gave standing approval
for corrected successors of this same isolated PostgreSQL control.
That invocation passed the first cutover and stopped at child-role
startup. The automatic successor `4f0106e050c71a69308e25b5` verified
provider readiness and recorded Access timing out after importing
Uvicorn, before owner app readiness. Both roles exited 0 during
containment. Neither invocation sent an HTTP request. Their four
containers each remain stopped and retained.
[Authority](../../AGENTS.md#implementation-approval-for-leave-continuation) ·
[Worker layout run](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/native-outcome.md) ·
[Role startup run](../../.local/e1-opening-postgresql-overlap-role-startup-20261123/native-outcome.md).

The 14:52:35–15:06:41 UTC marker observed 35 requests from two
attributable sessions configured for GPT-6.2 Sol High and excluded
one unlinked session. The initially approved native run preceded
this marker. [Usage coverage](../../.local/factory-usage/reports/ff168b885409002cda4cbf5a.json).

**2026-11-23 — D00 isolated PostgreSQL control passed.**
The automatically authorized successor `a8fec50123b5fd38544fa23a`
waited for the control listener through Docker logs and preserved the
live hello. The run passed both cutovers and all 31 requests in 16
windows. Five staggered pairs showed concurrent PostgreSQL startup.
All joins replayed exactly. The largest driver checkout was 39.44 ms.
Verified cleanup removed all six successful containers and independent
inventory confirmed all 20 earlier containers still stopped. No
volumes or host port bindings were used. Reclaimed host space was
unmeasured. [Native results and cleanup](../../.local/e1-opening-postgresql-overlap-quiet-readiness-20261123/native-outcome.md).

The paired driver checkout median increased 8.83 ms. PostgreSQL
startup median change was bounded at 4–8 ms. Driver SQL grew 6.00 ms
at the median and logged server statement phases grew 0.71 ms.
The ordinary trace lacks the joined server witness. Close the isolated
control and evaluate the retained scaled evidence for a supported
remedy or a changed full-window control. Both-scale ordinary
qualification and D3 remain open. The 250 ms acquisition hold,
pooling deferral and unchanged-repeat pause continue. Earlier
nonpasses and the unclassified Save are preserved.

The 15:06:41–15:13:57 UTC marker observed 35 requests across two
attributable sessions configured for GPT-6.2 Sol High. One unlinked
session was excluded. Compare these partial observations separately.
Billing, human effort and factory savings remain unknown. The work
changed private proof tooling, delivery evidence and the standing
authority note. Product runtime, scaffold, shared UI and ADRs did not
require changes.
[Start marker](../../.local/factory-usage/bindings/23f2e78ed1f60e58456fca06.json) ·
[Usage coverage](../../.local/factory-usage/reports/23f2e78ed1f60e58456fca06.json).

**2026-11-23 — D00 retained scaled timing review complete.**
The system and qualified Python replays matched four instrumented
misses and pinned 22 raw input hashes. The latest overrun was
689.03 ms, with 687.49 ms in six serial dedicated Access checkouts.
Two earlier misses had 421 ms and 2.42 s of overrun beyond all of
their observed dedicated checkout. The reviewed ordinary traces lack
matched server timing. The next diagnostic candidate reads the same
backend's start through the existing context-setting command. The
command alone was too wide for an 8 ms clock bracket in 110 of 204
measured calls. Qualify the PID join, independent clock bound and
probe cost before a changed scaled packet. No fixture ran in this
segment. Both-scale qualification and D3 remain open.
[Replay and readiness](../../.local/e1-opening-scaled-witness-20261123/result.md).

The continuation report observed 38 requests from one session and
excluded five unlinked sessions in its observation window. This is
thread-window coverage. Prior markers and results remain separate.
Human effort, billing and savings remain unknown.
[Segment](../../.local/e1-opening-scaled-witness-20261123/continuation-segment.json) ·
[Usage coverage](../../.local/factory-usage/reports/e02b4702f9623991e5135c28.json).

**2026-11-24 — D00 scaled backend-start join passed offline.**
System and qualified Python passed 15 new and 16 retained checks each.
Blind review found that individually compatible SQL and fence offsets
could disagree with each other. The red regression passed after requiring
one common offset. The 501 retained host fences had a 719 ns common
intersection. This establishes historical host geometry. Live shared
clock placement and continuity, restricted-role SQL and probe cost
remain open. The next action is pre-offer clock and SQL qualification
for the existing scaled diagnostic scope. Both-scale ordinary
qualification and D3 remain open.
[Verification and continuation](../../.local/e1-opening-scaled-witness-20261124/result.md).

The start marker observed 31 requests across two attributable sessions
and excluded zero unlinked sessions. Human effort, billing and factory
savings remain unknown. The work changed private proof code and evidence.
Product runtime, scaffold, shared UI, agent context and accepted ADRs
required no changes.
[Start marker](../../.local/factory-usage/bindings/2278fc45078fa801aa0dc7a6.json) ·
[Usage coverage](../../.local/factory-usage/reports/2278fc45078fa801aa0dc7a6.json).

**2026-11-24 — D00 pre-offer checks rehearsed and epic-end human review reaffirmed.**
Qualified Python passed 12 checks including real Linux timer and process-lifetime
evidence. System Python passed 11 with one qualified-only skip. Blind review
reproduced acceptance of disabled timeouts. The repaired candidate uses the
exact organization-context statement and verifies effective owner limits.
Independent recheck passed. A read-only check matched the pinned PostgreSQL
container to a local cgroup. The inherited seal mismatch was confined to the
November 23 authority addition. Its prior guide preimage and unchanged source
hashes are retained. Live SQL, observer cost and scaled clock continuity
remain open. Both-scale ordinary qualification and D3 remain open.
[Verification and next action](../../.local/e1-opening-scaled-preoffer-20261124/result.md).

The continuation marker observed 45 requests across two attributable sessions
and excluded zero unlinked sessions. Human effort, billing and factory savings
remain unknown. The user reaffirmed epic-end human review. This independently
checked repair provides one evidence point about internal review and establishes
no estimate of time saved. Private proof code and delivery records changed.
Product runtime, scaffold, shared UI, agent configuration and accepted ADRs
required no edits. [Usage coverage](../../.local/factory-usage/reports/038513c7419cc5f4398edbb5.json) ·
[Review cadence](../../apps/leave/docs/implementation-handoff.md#human-review-at-the-end-of-each-epic).

**2026-11-24 — D00 scaled successor verified offline, native admission pending.**
Qualified Leave Python passed 55 cases, system Python passed 10 focused cases,
and selected Node passed seven. Independent review repaired Access-child nonce
propagation, rejection on terminal clock failure, and the missing-witness
denominator. A later check preserved the primary browser failure when the
clock also refuses. Historical timing receipts lack an instance-wide backend
population. Three read-only cgroup observations passed on the pinned host and
counted nine processes with no SQL statements. This establishes passive host
observation feasibility. The scaled seal refused before resource setup. The next
action is qualified workload census evidence and a supported paired cost comparison.
Both-scale ordinary qualification and D3 remain open.
[Verification and continuation](../../.local/e1-opening-scaled-native-20261124/result.md).

The continuation observed 92 requests across three attributable sessions.
One unlinked session was excluded. Billing, human effort and savings remain
unknown. Private proof tooling and delivery documentation changed. Product
runtime, agent configuration, scaffold, shared UI and ADRs had no edits.
[Usage coverage](../../.local/factory-usage/reports/ba1ad3a09d74aa65e111eb9c.json).

**2026-11-24 — D00 passive census captured live scaled occupancy evidence.**
The 500-employee diagnostic passed 18 correctness checks and 480 warmup Saves.
The restricted pre-offer calibration matched 16 SQL backends to 17 host
processes. All 120 warmup and 146 measured census snapshots were valid. The
measured maximum was 33 processes. Seventy-four measured samples exceeded
the pre-offer count. The unchanged cadence rule stopped the window after
about 145 s, 550 Saves and 28 Open journeys. Independent replay and terminal
custody passed. Both created failed fixtures remain retained. Exact
under-load SQL occupancy and projection cost remain unresolved. Both-scale
ordinary qualification and D3 remain open.
[Native result and predecessor custody](../../.local/e1-opening-passive-census-safe-20261124/native-result.md).

The marker observed 219 requests across two attributable sessions and
excluded one unlinked session. Billing, human effort and savings remain
unknown. The segment changed private proof code and delivery evidence.
Product runtime, scaffold, shared UI, agent configuration and accepted
ADRs had no edits. [Usage coverage](../../.local/factory-usage/reports/49bd664f7bbf1990d9026e65.json).

**2026-11-24 — D00 matched SQL projection exceeded its cost cap.**
The one approved isolated calibration completed all 60 pairs in 3.814 s
with a peak of 24 idle sessions. Eight focused tests passed on both
qualified and system Python. Independent replay reproduced the 0.782,
1.382 and 1.520 ms paired p95 at 17, 26 and 33 processes. The latter two
exceeded the 1 ms cap. All four containers stopped with exit 0 and no
OOM, and the stopped fixture was retained. Exclude this projection from
the scaled run. Both-scale ordinary qualification and D3 remain open.
[Matched result and custody](../../.local/e1-opening-matched-cost-20261124/result.md).

The separate marker observed 95 requests in three attributable sessions
and excluded one unlinked session in the window. Human effort, actual
billing and savings remain unknown. The segment changed private proof
code and delivery records. Product runtime, scaffold, shared UI, agent
configuration and accepted ADRs had no edits.
[Usage coverage](../../.local/factory-usage/reports/ab736431d9c3ff6a847eaeb7.json).

**2026-11-24 — D00 offline checkout timing screened.**
System and qualified Python replayed 31 database checkouts with roughly
1 ms-wide log landmark bounds. Independent verification recovered every
bound and all 18 dedicated spans in the latest three cadence misses.
Subtracting every observed dedicated checkout left 2.92–6.30 s of overrun
with other timing fixed. Prioritize the broader Save and Open waits.
Connection logging cost at scale remains open. Both-scale ordinary
qualification and D3 remain open. This checkpoint used retained evidence.
[Offline timing screen](../../.local/e1-opening-connection-log-screen-20261124/result.md).

The November 24 thread window observed 598 requests across eight
attributable sessions and excluded two unlinked sessions. This window
overlaps prior delivery and cannot isolate this replay's usage. Actual
billing, human effort and savings remain unknown. Private replay and
delivery documentation changed. Product runtime, scaffold, shared UI,
agent configuration and accepted ADRs had no edits.
[Thread-window coverage](../../.local/e1-opening-connection-log-screen-20261124/usage-window.json).

**2026-11-24 — D00 retained Save and Open waits located.**
System and qualified Python reproduced ten input digests, the three misses,
three same-editor earlier journeys and four complete Save cohorts. An
independent reviewer checked caller and nested owner intervals, worker
medians and the browser Save sequence. Four direct caller envelopes and
Leave time outside the calls grew on both workers. One miss inherited
about 2 s of waiting for the previous Save. Continue with retained host
and role evidence. Both-scale ordinary qualification and D3 remain open.
[Wait attribution](../../.local/e1-opening-cadence-wait-attribution-20261124/result.md).

The November 24 thread window observed 654 requests across nine
attributable sessions and excluded two unlinked sessions. This overlaps
prior delivery and cannot isolate the replay's usage. Billing, human effort
and savings remain unknown. Private offline replay and delivery records
changed. Product runtime, scaffold, shared UI, agent configuration and
accepted ADRs had no edits.
[Thread-window coverage](../../.local/e1-opening-cadence-wait-attribution-20261124/usage-window.json).

**2026-11-24 — D00 host contention confirmed during the retained slowdown.**
Both Python replays and an independent reviewer reproduced the pressure
and runnable wait rise across the proof roles. An earlier rise coincided
with a wall-offset step and retained ordered monotonic samples. The capture
has no per-workload evidence for unrelated Linux or Windows activity.
PostgreSQL CPU is instance-wide, and the sampler's own wall cost was
elevated at onset. Prepare a source-matched quiet-host diagnostic. Both-scale
ordinary qualification and D3 remain open. No native run occurred.
[Host evidence and next proof conditions](../../.local/e1-opening-host-contention-20261124/result.md).

The November 24 thread window observed 686 requests across ten attributable
sessions and excluded two unlinked sessions. This overlaps prior delivery
and cannot isolate this replay's usage. Billing, human effort and savings
remain unknown. Private replay and delivery documentation changed. Product
runtime, scaffold, shared UI, agent configuration and accepted ADRs had no
edits. [Thread-window coverage](../../.local/e1-opening-host-contention-20261124/usage-window.json).

**2026-11-24 — D00 source-matched quiet-window repeat stopped later.**
The 500-employee diagnostic passed 18 browser checks and 480 warmup Saves.
Tick-25 Save medians were 0.66/0.64 s, versus 4.86/5.04 s earlier. The
measurement ran 309.573 s, acknowledged 1,219 Saves and completed 61
journeys before two later misses. Windows aggregate CPU reached 91.12%
over the late interval and Linux tick-60 pressure was 30.7–31.0%. The
data leave the source of contention open. Terminal custody matched all
1,699 acknowledgements to the retained clone. Both-scale ordinary
qualification and D3 remain open.
[Native result and matched replay](../../.local/e1-opening-quiet-host-20261124/result.md).

The separate spec marker observed 99 requests in two attributable sessions
and excluded one unlinked session. Billing, human effort and savings remain
unknown. Private diagnostic tooling and delivery records changed. Product
runtime, scaffold, shared UI, agent configuration and accepted ADRs had no edits.
[Usage coverage](../../.local/factory-usage/reports/fbc560a2fddc310fe466a75c.json).

**2026-11-24 — D00 late cadence and observer publication replayed.**
The same-editor replay located longer API waits and runner intervals
after readiness. The first offer after a periodic checkpoint was the
largest late start. Browser observer receipts paused around the checkpoint
and first cadence failure while matching Save requests reached Leave.
Nine offline synchronous publishes reproduced retained receipt bytes and
delayed a timer by 64.38 ms median versus 1.18 ms in nine controls.
Independent review verified the action timing and receipt-gap arithmetic.
Select an offline proof publication change. Both-scale ordinary qualification
and D3 remain open. This checkpoint used retained evidence and inert Node work.
[Late waits and control](../../.local/e1-opening-late-cadence-20261124/result.md).

The November 24 thread window observed 852 requests across 12 attributable
sessions and excluded three unlinked sessions. This overlaps prior delivery
and cannot isolate the replay's usage. Billing, human effort and savings
remain unknown. Private replay and delivery documents changed. Product
runtime, scaffold, shared UI, agent configuration and accepted ADRs had no
edits. [Thread-window coverage](../../.local/e1-opening-late-cadence-20261124/usage-window.json).

**2026-11-24 — D00 worker receipt publication verified offline.**
Nine paired exact-byte trials reduced median runner timer delay from
62.17 to 0.93 ms using the retained 11.78 MB receipt. Median completion
increased from 62.24 to 80.13 ms and the longest observed dispatch turn
was 1.84 ms. Offline writer, runner integration and inherited checks
passed. Independent review verified the setup and phase-end fixes,
primary browser error and interrupted evidence. The next native
comparison needs a fresh diagnostic packet. Both-scale ordinary
qualification and D3 remain open.
[Publisher result and verification](../../.local/e1-opening-receipt-publisher-20261124/result.md).

The separate spec marker observed 50 requests across two attributable
sessions with no unlinked sessions in its window. Billing, human effort
and savings remain unknown. Private offline proof tooling and delivery
records changed. Product runtime, scaffold, shared UI, agent configuration
and accepted ADRs had no edits.
[Usage coverage](../../.local/factory-usage/reports/4881c036d54012ab13faf501.json).

**2026-11-24 — D00 worker variant published native failure evidence.**
The diagnostic passed 18 correctness checks and 480 warmup Saves. It
acknowledged 125 measured Saves and completed six journeys before a
2.728 ms cadence overrun. Measurement ended at 36.002 s, before its
first periodic checkpoint. Independent replay verified the failed receipt,
source seal and custody of all 605 acknowledgements. The common first
30 seconds had higher Linux and Windows pressure than the synchronous
run. Establish comparable loaded host conditions before another run.
Both-scale ordinary qualification and D3 remain open.
[Worker result and custody](../../.local/e1-opening-worker-native-20261124/result.md).

The separate marker observed 70 requests across two attributable sessions
and excluded one unlinked session. Billing, human effort and savings
remain unknown. Private native proof tooling and delivery records changed.
Product runtime, scaffold, shared UI, agent configuration and accepted
ADRs had no edits. [Usage coverage](../../.local/factory-usage/reports/c59ae49459b35bf6b66dd653.json).

**2026-11-24 — D00 user observation on host activity.** The user reported
opening WhatsApp and seeing a CPU spike near the end of the first worker
diagnostic. The retained aggregate counters leave its contribution to the
missed slot unknown. Failure publication and custody remain verified. The
user later reported stopping most background processes for the repeat.
[Worker result and coverage](../../.local/e1-opening-worker-native-20261124/result.md).

**2026-11-24 — D00 worker repeat verified live publication.**
The same fixture, workload and observers under a fresh sealed packet
produced nine live minute receipts. Eighteen correctness checks and the
scale workload check passed. The measured cadence ran for 601.805 s with
2,400 acknowledged Saves, 120 journeys and zero missed slots. Editor 0
started 0.16–2.39 ms late at the five matched minute edges, compared with
26.33–404.50 ms in the synchronous run. The matched host windows showed
lower Linux pressure and Windows CPU in the repeat. The worker's
independent cadence effect remains open.

The native exit was 0 and terminal custody matched all 2,880 Saves in the
clone alone. Independent read-only review verified the packet and terminal
split. The wrapper exited 1. Owner costs were partial because 15,992
mapped spans lacked a cost consistent with the recorded elapsed time. One
of 602 eligible measured census samples was invalid. Retain the fixture
and inspect the observer gaps offline. Both-scale ordinary qualification
and E1-D3 remain open.
[Worker repeat, comparison and custody](../../.local/e1-opening-worker-repeat-20261124/result.md).

The repeat is its own continuation segment on the existing diagnostic
spec. Its marker observed 111 requests across two attributable sessions
and zero unlinked sessions in the sampled window. Billing, human effort
and workflow savings remain unknown. Private diagnostic evidence and
handoff records changed. Product runtime, scaffold, shared UI, agent
context and accepted ADRs had no changes.
[Repeat usage coverage](../../.local/factory-usage/reports/0c941e8be14bd70bc2c76db7.json).

**2026-11-24 — D00 proof clock divergence confirmed.**
The source-bound replay traced all 15,992 owner-cost rejections to the
CPU/elapsed inequality and reproduced it in 897 of 1,016 repeat host
sampler costs. The independent Windows bracket confirmed a 9.28%
shortfall in WSL's adjusted monotonic time during the follow-up. The
later probe leaves historical per-request elapsed corrections unknown.
The single census gap records an invalid sample with no cause or counts.
Eleven focused controls passed. The real-clock observer assertion
failed when run with those controls, reproducing the evidence issue.
The completed browser run retains correctness and publication evidence.
Both-scale qualification and E1-D3 remain open. The stopped fixture
remains in custody. [Replay, verification and next action](../../.local/e1-opening-observer-replay-20261124/result.md).

The replay usage snapshot covers 30 requests in one attributable
thread, including initial reconciliation. The 45 unlinked sessions
belong to the wider observation window and their relationship to this
work is unknown. Billing, human time and savings remain unknown.
[Usage snapshot](../../.local/factory-usage/reports/721323875700ed78995cd867.json).

**2026-11-25 — D00 paused time-sync comparison completed.**
Linux raw monotonic matched Windows in all 82 successive brackets.
The proof clock matched through the last 42.08 s of the pause and the
7.65% rate shortfall returned after restart. Independent verification
confirmed the service active and enabled and the fallback timer inactive.
Both-scale opening qualification and D3 remain open. The same-root
usage snapshot includes the earlier replay. Human time and savings remain
unknown. [Comparison, custody and coverage](../../.local/e1-opening-clock-trial-20261125/result.md).

**2026-11-25 — D00 ordinary workloads passed with an elapsed-time nonpass.**
The first approved pause returned to agreement too late for admission
and ran no workload. A fresh corrected packet admitted the unchanged
reviewed sources after 70.015 consecutive seconds of agreement. Both
ordinary workloads completed. The independent clock matched 180 of 185
intervals. The five rejected intervals at the scale transition cover
47.110 Windows seconds and about 50.06 WSL seconds. The host wrapper
exited 1 and both-scale timing qualification and D3 remain open.
The restarted time-sync service and synthetic fixture disposal were
verified independently. [Workload, replay and custody](../../.local/e1-opening-ordinary-clock-settled-20261125/result.md).

**2026-11-25 — D00 ordinary qualification passed with time sync active.**
The read-only host screen matched 33 intervals over 330.481 s. The
same boot and service invocation passed the fresh admission and all
185 proof intervals. Both workloads passed with 2,400 measured Saves,
120 journeys and zero cadence failures per scale. The independent
review verified clock, workload, source and asset evidence. Live
custody matched 5,760 acknowledgements in the clone alone and the
guarded disposal removed the exclusive synthetic resources.
Local opening qualification is complete. E1-D3 readiness is next.
[Result and custody](../../.local/e1-opening-clock-host-readiness-20261125-uUoWw2/result.md).

The continuation report observed 108 requests with usage from one of
three linked sessions, attributed to the thread window. Two linked
sessions had no available usage. The 40 unlinked sessions belong to
the wider observation window. Billing, human effort and workflow
savings remain unknown. This segment changed private proof tooling and
delivery evidence. [Usage coverage](../../.local/e1-opening-clock-host-readiness-20261125-uUoWw2/factory-usage.json).


**2026-11-25 — D00 E1-D3 controlled acceptance and native handoff.**
The first browser case failed at the missing in-editor organization picker.
Both maintained and fresh Chromium later passed 16 cases. Independent
review and regression cases addressed current source reauthentication,
co-batched source denial and account replacement with shared organization
access, including the sign-out boundary. Leave frontend, API, scaffold and
build tests passed. The offline one-use packet verified its source bindings
and refused execution before native preflight without explicit authority.
Source and target durable evidence remains pending that one run.
[Delivery evidence](../../apps/leave/docs/testing/e1-d3-evidence.md).

The spec-start snapshot observed 298 requests with usage from four of
six linked sessions. Two linked sessions lack usage. Two sessions in the
wider window are unlinked and their attribution is unknown. The snapshot
ends before the final edit-permission follow-up. Human effort, billing and savings remain
unknown. Scaffold and generated guidance adopted the bounded option.
Shared task UI and Leave's scope handling changed. Existing HTTP, schema
and ADR contracts cover the work. [Usage](../../.local/factory-usage/reports/61b40f74b69066c30a25360c.json).

**2026-11-25 — D00 E1-D3 authorized native continuation stopped at Vite bootstrap.**
The exact bound invocation exited 1 after 27.516 seconds between its UTC receipts.
All 1,577 packet bindings and 200 native source preimages verified independently.
The clone reached Identity 0030 and contained all three synthetic Auth accounts.
The guarded source reported Identity 0027 and contained none of those accounts.
The provider exited 0 without OOM or a forced stop, all owned processes stopped,
and the provider, clone and dedicated role remain in custody. The run reached
zero organization-switch checks. Both Vite optimized dependency caches hit the
root's missing `apps/receipts-web` TypeScript reference. Four offline transform
controls reproduced the error and passed with explicit Leave configuration.
Verify both corrected browser startups before binding a fresh packet for approval.
E1-D3 stays open. The continuation changed private evidence and delivery records.
[Native result and custody](../../apps/leave/docs/testing/e1-d3-evidence.md#authorized-packet-and-terminal-result).

The continuation's spec-start snapshot covers 19 requests in one linked session,
through the report call. One unlinked session in the broader window is unattributed.
Human effort, billing and workflow savings remain unknown.
[Continuation coverage](../../platform/deployment/.local/e1-d3/proof-uio688va/factory-usage-at-failure.json).

**2026-11-25 — D00 E1-D3 startup repaired and successor packet prepared.**
The factory tested whether a signed-out startup check could expose the fixture
configuration failure without consuming native authority. Both Chromium arms
failed with the original Vite configuration and passed with per-arm Oxc
TypeScript configuration. The maintained app and exact successor peer passed
again at desktop and phone widths. Independent review confirmed the changes were
limited to startup and binding. The successful smoke caches were removed after
verification. The earlier failed native resources remain in custody.
The fresh packet adds the root TypeScript binding, verifies all 1,578 files
and awaits explicit authorization. One offline preparation attempt stopped
under a sandbox constraint and succeeded with local execution permission.
D3 stays open pending the next native outcome.
[Startup and successor evidence](../../apps/leave/docs/testing/e1-d3-evidence.md#corrected-successor-ready-for-authorization).

The same-root snapshot through successor preparation covers 67 requests in two
linked sessions and overlaps the previous snapshot. One unlinked session in the
broader window is unattributed. Human effort, billing and workflow savings remain
unknown. [Preparation coverage](../../platform/deployment/.local/e1-d3/proof-vacbkqz8/factory-usage-at-preparation.json).

**2026-11-25 — D00 approved E1-D3 successor reached the target-audit fault.**
The startup correction carried the successor through native bootstrap and three
passing maintained-arm cases. The real audit fault exposed a fixture assertion
that expected a source workspace URL while target selection was still unresolved.
The server context also called a nonexistent close method at teardown. Independent
review matched the assertion and exception to the owner contract and code.
Read-only reconciliation verified 17 observations, three matching Save receipts,
one matching observed target event, no event for the rejected operation, and no
observed operations in the source. The provider and owner processes stopped.
The clone, provider, role and evidence are retained. The remaining maintained
cases and the fresh arm are open. Verify the fixture assertions and shutdown
before preparing a new packet for explicit authority. No runtime or release
changes were made during this continuation.
[Successor outcome and custody](../../apps/leave/docs/testing/e1-d3-evidence.md#successor-terminal-result).

The same-root observation covers 100 requests with usage from three linked
sessions through the report and overlaps both earlier snapshots. One unlinked
session in the wider window is unattributed. Human effort, billing and workflow
savings remain unknown.
[Successor reconciliation coverage](../../platform/deployment/.local/e1-d3/proof-vacbkqz8/factory-usage-at-failure.json).

**2026-11-25 — D00 E1-D3 selection oracle and server teardown repaired.**
The actual consumer reproduced the close-method defect with a loopback
server and database access disabled. Both corrected paths closed the socket
and kept their browser outcome. Chromium verified unresolved 503 and 202
responses followed by a same-operation retry. The maintained and exact
fresh matrices passed 17 each. Independent review checked the fixture
assertions and later cases against the owner contract. The unused packet has
1,578 verified bindings and awaits explicit authorization. The previous
failed fixtures remain in custody. The continuation changed proof scripts,
one controlled case and delivery evidence.
[Test and packet evidence](../../apps/leave/docs/testing/e1-d3-evidence.md#selection-and-teardown-repair-ready-for-authorization).

The same-root snapshot through this preparation observes 146 requests across
four linked sessions and overlaps earlier snapshots. One unlinked session
in the wider window is unattributed. Human effort, billing and savings
remain unknown.
[Preparation coverage](../../platform/deployment/.local/e1-d3/proof-yihf1g86/factory-usage-at-preparation.json).

**2026-11-25 — D00 E1-D3 local native acceptance completed.**
The bound repair packet ran once and exited 0 after 103.610 seconds between
UTC receipts. Both arms passed their six Chromium checks. Read-only
reconciliation matched 52 observations, including six observed Save receipts
and six observed selection events, with none of those operations in the
source. Independent review verified the packet and native source inventories.
The provider exited cleanly. Guarded cleanup removed the successful
provider, clone and dedicated role. Independent inventory verified absence
and confirmed that both failed fixtures remain in custody. Disposable
passing browser scratch was removed. The continuation changed private
evidence and records only. D3 is at review.
[Native acceptance and disposal](../../apps/leave/docs/testing/e1-d3-evidence.md#native-acceptance-and-verified-disposal).

Continue D00 baseline collection alongside E1-D4 readiness. This
continuation ties the specific preparation repairs to the final outcome.
The same-root snapshot covers 186 requests with usage from five linked
sessions and overlaps earlier D3 snapshots. One unlinked session in
the wider window is unattributed. Human effort, billing and workflow
savings remain unknown.
[Completion coverage](../../platform/deployment/.local/e1-d3/proof-yihf1g86/factory-usage-at-completion.json).

**2026-11-25 — D00 E1-D4 controlled acceptance and native handoff.**
Readiness verified the reuse of the existing closed row and immutable receipt.
The first API and Chromium tests observed the missing command and confirmation.
Independent frontend review drove a held-refresh failure and repair for a stale
draft action and focus. Independent API review verified exact replay and scoped
transaction behavior and documented the predecessor outcome compatibility
boundary for release recovery. Final maintained and fresh Chromium passed ten
cases each. The API passed 228 tests, web regressions passed 209, and affected
builder regressions passed 34. The packet verified 1,592 source bindings and
both signed-out startups. Authority is required for its single native invocation.
The continuation changed Leave runtime, shared task UI, optional scaffold seeds,
generated guidance and acceptance evidence. Existing ADRs cover the design.
[D4 delivery and proof](../../apps/leave/docs/testing/e1-d4-evidence.md).

The prospective marker observed 190 requests with usage from six of seven linked
sessions. Its interval begins after readiness. Three sessions in the broader
window are unattributed. Billing, human effort and workflow savings remain unknown.
[Usage](../../.local/factory-usage/reports/78839a53946ef5d9cba6b5fb.json).

**2026-11-25 — D00 E1-D4 native acceptance and disposal completed.**
The first approved invocation reached both restricted race orders and stopped
on an assertion that matched authorized work-profile metadata. Independent
custody found no submitted draft input in its receipts. An offline replay
reproduced that failure and rejected four copied-input cases with the repaired
assertions. The same-scope successor changed one fixture file and passed five
restricted API checks and six Chromium checks under the user's standing
authorization. Independent custody matched 14 receipts and three payload-null
closures in the clone alone. The passing fixture was removed and verified absent.
The failed D4 and two failed D3 fixtures remain in custody. D4 is at sprint review.
The continuation changed the fixture assertion, authorization guidance and delivery
evidence. The next authorized delivery checkpoint is E1-D5 readiness.
[Native results and custody](../../apps/leave/docs/testing/e1-d4-evidence.md#native-acceptance-and-verified-disposal).

The same-root spec-start snapshot observed 239 requests and usage from six of
eight linked sessions. Four broader-window sessions are unattributed. The total
overlaps the 190-request controlled-acceptance snapshot. The corrected packet
used recorded standing authority without a second chat approval. This observation
leaves billing, human effort and workflow savings unknown.
[Completion usage](../../platform/deployment/.local/e1-d4/proof-0e52806m/factory-usage-at-completion.json).

**2026-11-25 — D00 E1-D5 acceptance, review repair and disposal completed.**
The first maintained browser case exposed the missing Microsoft sign-in action.
The first guarded packet passed its bounded browser cases. Independent review
then reproduced an unintended Save following an SDK publication during an
in-flight restored read. The repaired source passed 39 maintained and 39
generated Chromium cases. One same-source native attempt ended before its
terminal receipt and wrote no draft receipts or selections. The fresh-nonce
continuation passed six browser checks under standing approval. Independent
custody confirmed clone-only effects and verified cleanup of the passing
fixture. The three earlier failed fixtures and the interrupted fixture
remain in custody. D5 is at review alongside D3 and D4.
[Delivery evidence](../../apps/leave/docs/testing/e1-d5-evidence.md).

The prospectively marked segment connects the red, first native pass,
independent reproduction, repair and final pass. It observed 425 requests
with usage from five of seven linked sessions. Three sessions in the wider
window are unattributed. Human effort, billing and workflow savings remain
unknown. Continue the baseline at the integrated review and the next
authorized Leave checkpoint. [Usage coverage](../../.local/factory-usage/reports/cc4e0f05e049d1087dd6d887.json).

**2026-11-25 — Integrated local Epic 1 review accepted.** The user accepted the
local review and asked how physical UI testing fits. The handoff now gives the
operator a short browser journey and identifies the target and expiry trigger
needed for the remaining evidence. The decision adds human sign-off to the
local results. No additional test or human timing was observed.
[Human review and browser checks](../../apps/leave/docs/testing/e1-d5-evidence.md#integrated-epic-1-gates).

**2026-11-25 — D00 device and hosted preflight.** The continuation observed
public NXDOMAIN for the named Leave site, a working parent-zone control and
no current authenticated Cloudflare profile. It checked the retained D3/D4/D5
packet and custody bindings and source-reviewed Supabase's account-scoped
revocation against Leave's current-session enforcement. The device card and
hosted handoff record the remaining target bindings. One thread-window
snapshot observed 27 requests from one visible session. Human time, billing
and workflow savings remain unknown. The next action is authenticated
inventory or binding an already approved isolated target. Provider and device
outcomes are pending, along with the separate hosted Reference run.
[Preflight receipts](../../.local/e1-d5-device-preflight-20261125/result.json) ·
[Usage coverage](../../.local/factory-usage/reports/0744a1b3a8e77221860748bc.json).

**2026-11-25 — Existing Cloudflare credential checked.** The prior activation
receipt led to the retained token. The active zone and exact DNS reads succeeded.
Both Worker reads were refused. Leave still needs effective Workers metadata
access for the account inventory before the hosting plan can proceed.
[Authenticated receipt](../../.local/e1-d5-device-preflight-20261125/existing-credential-check.json).

**2026-11-25 — Worker read access confirmed.** The same token succeeded
after the user added Workers Metadata Read-Only. No `machon-leave` Worker
appeared in the search or list and the zone contained no exact or wildcard
DNS record. The local pilot profile manifest check passed. The next
delivery dependency is the reviewed D5 release source, artifact identity
and Cloudflare publication preparation. No provider or device outcome was
observed. [Worker and manifest receipt](../../.local/e1-d5-device-preflight-20261125/workers-metadata-recheck.json).

**2026-11-25 — Private D5 publication preflight completed.** The source
export matched 123 proof bindings and captured 11 supplemental inputs.
The isolated D5 frontend built with synthetic public settings. Four
routing checks and the final credential-free `cf` dry run passed.
Independent review found two reuse failures, then the coordinator
verified fresh output, stable manifests, and modified asset refusal.
The exact release revision, CI artifact, deployed API and live binding
are outstanding. The spec-start snapshot observed 64 requests from two
linked sessions and excludes initial investigation. Human and billing
observations were unavailable.
[Delivery record](spec-e1-a1-cloudflare-publication-preflight.md) ·
[Usage](../../.local/factory-usage/reports/70da73bbd3d39c2c905c971d.json).

**2026-11-25 — D5 build-only candidate staged.** The private patch
reproduces its Git tree on the verified remote parent and keeps all 123
proof-bound inputs. The unrelated dirty registry failed manifest validation.
The committed shared registry and existing Leave opt-in passed.
The selected Node/npm reinstall and local artifact build passed. The
GitHub branch is absent and awaits exact commit and push authorization.
The thread-window usage overlaps earlier work and supplies no segment total.
[Candidate review](../../.local/e1-d5-release-review-20261125.QdHtBnxx/REVIEW.md) ·
[Usage summary](../../.local/e1-d5-release-review-20261125.QdHtBnxx/factory-usage-source-review-summary.json).

**2026-11-25 — Approved D5 CI and frontend package verified.** The
single approved GitHub ref update triggered one build-only run. The
downloaded artifact passed ZIP digest, source, attempt and resolved payload
checks. The package for the named Leave Worker passed a credential-free
Cloudflare dry run using the verified browser assets. The source-only
backend inventory check found that the shared pilot registry lacks the
People manifest required to be bound for Leave. The live runtime and
recovery inputs lead the next checkpoint. The current 214-request
thread-day snapshot overlaps the earlier publication and source review.
[Candidate and package](../../.local/e1-d5-release-review-20261125.QdHtBnxx/REVIEW.md) ·
[Factory window](../../.local/e1-d5-release-review-20261125.QdHtBnxx/factory-usage-ci-window.json).

**2026-11-25 — D00 live hosted dependency check.** The continuation
tested whether the existing production baseline could serve the reviewed
D5 candidate. Trusted read-only checks matched six images, the retained
gateway routes and the true hosted ledgers. Access lacks the D5 combined
operation, and neither People nor Leave has an installed runtime or
schema. The prior A1 qualification correctly refused the changed
consumer. The exported Leave and People owners passed 228 and 113 tests
respectively after moving their local HTTP fixtures to loopback-enabled
execution. The exact Supabase app callback is absent. A failed Graph read
was reconciled using the present client ID and its retained Machon
Production operator attestation. The next implementation segment starts from the retained Access
source and has its own prospective marker. No separate usage total is
attributed to the preceding hosted intake. Human time and billing remain
unknown. [Readiness evidence](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/readiness.md).

**2026-11-25 — D00 hosted Access source successor verified.** A
prospectively marked BMAD segment reproduced the 404 and added the
accepted operation to the retained Access source. Three independent
review layers identified two focused test repairs and confirmed two
hosted release dependencies. The final 21-module run passed 630 cases
and the package verifier passed. The candidate exposes the route in
local verification. Restricted hosted SQL execution and the refreshed
Studies artifact still gate release. The prospective snapshot observed
169 requests in five linked sessions. Two broader-window sessions are
unattributed. Human effort, billing and workflow savings remain unknown.
[Delivery evidence](spec-e1-a1-hosted-access-runtime-successor.md) ·
[Usage coverage](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/factory-usage-access-successor.json).

**2026-11-25 — D00 packaged image preflight and mobile verification.**
The original Access context failed its owner verifier on two omitted
files. Independent review reproduced the classic builder's directory
mode mismatch for the two other owners. Corrected private inputs passed
their verifiers, and the current packet passed 17 inert tests and exact
input verification. The Studies source closure retained 338 inputs and
passed 108 focused tests. The user moved physical mobile verification to
after rollout. The exact CI assets passed four local signed-out
emulation cases. The image packet awaits one scoped local invocation.
The prospective segment observed 227 requests across seven linked sessions.
Two wider-window sessions remain unattributed. Human time and billing
remain unknown. [Preparation](../../.local/e1-d5-packaged-20261125.fGVFUA/qualification-path.md) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-packet.json).

**2026-11-25 — D00 native local owner image build.** The initial
invocation stopped on an absent base inspection field. The corrected
packet built four images before the Windows backing drive fell below
its 3 GiB admission floor. After removing verified temporary stages
and trimming WSL, an equivalent single-image retry passed 18 inert
controls and built the Leave migration image. Both native successors
used standing user authority bound to a verified digest and fresh
nonce. Independent Docker metadata reconciled all five retained
candidate images after 14 temporary verification stages were removed.
This completes the build input to the separate synthetic hosted-profile
qualification. The extended snapshot observed 310 requests across
seven linked sessions from the existing prospective marker. It
overlaps the prior snapshot, and five wider-window sessions remain
unattributed. Human time and billing remain unknown.
[Build evidence](../../.local/e1-d5-packaged-20261125.fGVFUA/qualification-path.md) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-native-build.json).

**2026-11-25 — D00 packaged migration qualification prepared.** The
test-first missing-module failure was followed by 20 final focused
controls and four prior targeted controls. Independent review reproduced
early adapter execution and a late readiness acceptance. It also found
that the generic packaged migration failure could stand in for a failed
login. The verified successor binds the executable closure and requires
an authenticated job observer and durable pre-disposal evidence.
Read-only Docker matched both allocator images and both original
migration entrypoints. The local retained Scribeswell cache matches the
recorded hosted digest for the later Studies run. The fixture awaits
separate native authority. The prospective snapshot records 204 requests
across seven linked sessions with five usage-bearing and five wider-window
unlinked sessions. Human effort and billing remain unknown.
[Migration evidence](spec-e1-hosted-packaged-migration-qualification.md) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-packaged-migration.json).

**2026-11-25 — D00 packaged local migration qualification passed.** The
user granted standing approval for bounded local Leave packets. Successors
corrected blocked bridge allocation, incompatible Docker logging, the
full constructor receipt limit and the report initializer's access to
the UID-private Python executable. Twenty-five focused controls and an
exact no-network initializer run passed. The final native packet passed
in 63.746 seconds, including six restricted SQL denials and the expected
activation failure behavior. Independent reconciliation verified the
final fixture's disposal and the receipts remain. The extended marker
snapshot observed 271 requests across seven linked sessions, with usage
in five. It includes the earlier preparation snapshot. Eight wider-window
sessions are unattributed. Human time and billing remain unknown.
[Native recovery and verification](../../.local/e1-d5-packaged-20261125.fGVFUA/migration-native-recovery-checkpoints.md) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-native-migration.json).

**2026-11-25 — D00 Studies qualification prepared and disk-stopped.**
Candidate import and migration-history probes reproduced two missing
auxiliary inputs. The exact retained catalogue and Alembic INI restored
those checks and preserved the 338-path owner binding. The retained
artifact was refused against the candidate. Final inert verification
passed 11 focused and 25 existing guard controls. The native fixture
passed all 20 owner-constructor stages and then refused the low Windows
space. Both owned services stopped cleanly, and the attempt remains in
custody. A fresh verified and standing-approved retry awaits disk
headroom. The marker snapshot observed 187 requests across seven linked
sessions, with usage in five, and two wider-window sessions unattributed.
Human effort and billing remain unknown.
[Studies evidence](spec-e1-hosted-studies-source-qualification.md) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-studies-source.json).

**2026-11-25 — D00 source-native Studies completed.** Scoped disposal of
generated build dependencies and subsequent WSL trim increased observed
Windows free space by 247,070,720 bytes and preserved the qualified CI
and Cloudflare packages. The guarded retry passed in 65.447 seconds.
Independent owner checks verified all five stage files, the 338-path
source closure, distinct-account Save and reload, and removal of the
successful fixture. The exact packaged Access validator accepted the
artifact. The completed marker snapshot observed 224 requests across
seven linked sessions, with usage in five, and includes the earlier
187-request observation. Four wider-window sessions remain unattributed.
Human effort and billing remain unknown. Continue with the actual
packaged TLS pair and the Access, People and Leave HTTP proof.
[Studies outcome](spec-e1-hosted-studies-source-qualification.md) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-studies-native-pass.json).

**2026-11-25 — D00 packaged Studies TLS controls.** A fresh marker
starts at the packaged-pair work item. Two networkless default-command
Scribeswell controls rejected plaintext SQL settings independently
for public data and private Studies. Both exited as expected and their
disposal was independently verified. The positive packaged pair proof
continues with a fresh read-only owner preparation and real SQL sessions.
[Packaged pair work item](spec-e1-hosted-packaged-studies-qualification.md) ·
[Independent control reconciliation](../../.local/e1-d5-packaged-20261125.fGVFUA/packaged-studies-tls-refusal-935f3ee81159f6efecb024cb7dc25db4/independent-reconciliation.json).

**2026-11-25 — D00 default packaged Studies passed.** The first full
invocation encountered a nullable Docker metadata field during
preflight. The next reached actual Save and reload, with an early TLS
log line outside the collection window and forced relay shutdown.
Operation-bound witnesses and normal signal handling resolved both.
The verified successor passed in 80.217 seconds. The owner validated a
fresh artifact and confirmed TLS 1.3, current denial, public recovery,
private row preservation and current PtS authorization. Independent
checks verified terminal cleanup and retained the earlier forced-stop
record. Combined offline checks passed 44. Source review and the
separate packaged Access, People and Leave proof continue.
[Independent pair result](../../.local/e1-d5-packaged-20261125.fGVFUA/packaged-studies-packets/ded4d2dadc9462c5412e46370c00f5f3/independent-reconciliation.json).

**2026-11-25 — D00 packaged Studies review complete.** The three review
layers reproduced a deadline overrun, abnormal-owner disposal and a
missed cleanup transition. The repaired launcher also binds parsed
custody bytes, one-use claim durability and recovery TLS to its
operation window. Fifty-five combined offline controls and the hardened
native run passed. The local, no-remote evidence checkout records
`f7985766cbb1d1551d239992b8b2b574793f652d`. The prospective marker
observed 310 requests across seven linked sessions, six with usage.
One wider-window session remains unattributed. Human effort and
billing remain unknown. The next HTTP item has separate startup
evidence and its own prospective marker.
[Hardened native result](../../.local/e1-d5-packaged-20261125.fGVFUA/packaged-studies-packets/1b7020761cbcbc8fb994d45acbc805bf/independent-reconciliation.json) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-packaged-studies-pass.json).

**2026-11-25 — D00 combined packaged HTTP completed.** Two corrected
harness failures concerned the fresh migration report and PostgreSQL
temporary-role expiry syntax. Independent source review strengthened
the custody, deadline, People imports and durable Save checks. Post-review
verification passed 75 guard controls, 58 maintained Access controls and
the hardened native packet in 83.458 seconds. All four ledgers, 24 Access
cases, current People employment, one durable draft receipt, local
GoTrue logout and same-input reload were independently reconciled.
The local comparison branch records `b9b062caa3636afa6f8e9bda52eaddd8cf3710b7`.
The prospective marker observed 306 requests across six linked sessions
with usage in all six. One wider-window session is unattributed. The
packaged Studies and combined HTTP observation windows overlap. Human
effort and billing remain unknown. Live cutover preparation now needs
the bound image publication and successor recovery invocation.
[Independent hardened result](../../.local/e1-d5-packaged-20261125.fGVFUA/packaged-http-packets/ea9918f183c7ea3b8cff1696a55f984b/independent-reconciliation.json) ·
[Usage](../../.local/e1-d5-packaged-20261125.fGVFUA/factory-usage-packaged-http-pass.json) ·
[Hosted cutover inputs](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/readiness.md).

**2026-11-26 — D00 hosted image-publication checkpoint.** The default
credential failed Access registry preflight with 403. The dedicated image
credential confirmed the five exact candidate tags were free and completed
the bounded publication. A second registry read validated all five tag
and immutable manifest bindings to their qualified image configs. The
retained topology and file hashes also matched. Production pilot mapping,
target Studies preparation and compatible recovery remain open. The
continuation window begins at the observed 03:57:30 UTC credential
preflight. It includes 38 requests in one linked session and excludes
three unattributed sessions. Human effort, billing and savings remain
unknown. Continue D00 at the next natural hosted preparation boundary.
[Registry verification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/ghcr-image-publication-20261126/registry-verification.json) ·
[Cutover bindings](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/ghcr-image-publication-20261126/hosted-cutover-bindings.json) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/ghcr-image-publication-20261126/factory-usage.json).

**2026-11-26 — D00 new pilot organization preparation.** The established
Khula Identity bootstrap supplied the transport and audit precedent.
The exact two-organization payload passed six controls on isolated
PostgreSQL 17.11. The first harness expected the wrong constraint name
for the deliberately rejected second audit insert. The corrected run
proved both inserts roll back together and passed readback. Both test
containers were disposed with logs retained. The production preflight
confirmed both names and slugs free and the existing Liseli record
distinct. The continuation window starting at 04:26:32 UTC observed 24
requests in one linked session and excluded one wider-window session.
Human time, billing and savings remain unknown. The production
organization-only operation awaits approval.
[Prepared operation](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-organization-preparation-20261126/proposal.json) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-organization-preparation-20261126/factory-usage.json).

**2026-11-26 — D00 audited production organization creation.** The single
approved invocation committed both organizations and their audit rows.
The exact SQL reused the local rehearsal and the established Identity
transport. Independent readback used a fresh TLS connection to verify
both generated IDs, audit rows, zero memberships and the preflight
fingerprint of the existing Liseli record. The next read-only check
found zero production Azure identities and signup disabled. The
continuation window from 04:38:22 UTC observed 19 requests in one linked
session with usage. Two wider-window sessions remain unattributed.
Human time, billing and savings remain unknown.
[Production readback](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-organization-preparation-20261126/production-20261126/readback.json) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-organization-preparation-20261126/production-20261126/factory-usage.json).

**2026-11-26 — D00 controlled Microsoft onboarding rehearsal.** The
cached fixture used v2.197.0. The production health endpoint identified
v2.199.0. The final proof used the official matching image and passed
all five controls. Earlier attempts exposed fixture search-path, error
expectation, explicit-link response mode and synthetic claim assumptions.
The exact-version successor preserved the user ID through invitation,
explicit linking and ordinary Microsoft-route sign-in with manual linking
disabled. The fixture used a synthetic issuer. All eight disposable
attempts have terminal and cleanup evidence. The production check found
manual linking disabled and the operator redirect absent. The archived
Microsoft accounts lacked object IDs. Hosted onboarding remains open.
The 05:31:45 UTC continuation window observed 64 requests in one linked
session. Two wider-window sessions remain unattributed. Human time,
billing and savings remain unknown.
[Onboarding plan](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/onboarding-plan.md) ·
[Local proof](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/proof-ae7dcd599cb043f7b8a8f3b75a98e33a/result.json) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/factory-usage.json).

**2026-11-26 — D00 supervised production Sagelift sign-in.** Raw HTTP
controls masked the first browser form and redirect issues. Independent
review identified the browser referrer policy, deadline, malformed
invitation and slow connection problems and the need to reconcile an
unintended provider link. The repaired helper passed Chromium and scoped
synthetic rollback, then validated the operator's actual browser return
twice. The production controller restored the shared manual-linking flag
and exact redirect list. Independent verification observed the original
settings, an exact Microsoft identity and one confirmed Auth account.
The private isolated checkout recorded `0529c5153ab0911d29d55d3e7369a7d7c309dd1d`.
The 06:23:50 UTC thread window observed 70 requests in three linked
sessions, two with usage. Three wider-window sessions are unattributed.
Other pilot identities and Leave admission remain open.
[Independent closure](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/sagelift-trial-preflight-20261126/approved-trial-20261126/independent-closure.json) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/sagelift-trial-preflight-20261126/approved-trial-20261126/factory-usage.json).

**2026-11-26 — D00 remaining pilot recipient and owner preflight.** Two
confirmed existing Auth accounts require a different sign-in handoff than
the new Sagelift invitation. The first account-grant inspection used the
organization grant's `user_id` column. The corrected read used
`account_id` and found existing access for the personal candidate. The
exact Sagelift owner target has a current profile, one matched Azure
identity, and no actor binding or membership. Three Identity and four
disabled Access command inputs passed their maintained parsers without
execution. The continuation window observed 13 requests in one linked
session with usage and two unattributed wider-window sessions.
[Read-only preflight and next steps](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/remaining-pilot-20261126/next-pilot-steps.md) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/remaining-pilot-20261126/factory-usage.json).

**2026-11-26 — D00 existing-account sign-in preparation.** The usual SSH
transport was unavailable. The provider's read-only database route
returned the scoped sign-in flags, and its team route returned exact
recipient eligibility. Both existing accounts have passwords configured.
The default email sender is unavailable for the Liseli recipient's
address. The isolated v2.199.0 password-first successor passed six
controls and removed all four disposable containers. The hosted Liseli
plan and exact Auth restoration are staged privately. The continuation
window observed 12 requests in one linked session with usage and two
unattributed wider-window sessions. Existing account linking, Leave
permissions and activation remain open.
[Existing-account readiness](../../apps/leave/docs/activation-next-session.md#liseli-input-and-personal-account-selection-recorded--2026-11-26) ·
[Usage](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/pilot-onboarding-20261126/remaining-pilot-20261126/existing-account-preflight-20261126/factory-usage.json).
