# E1-D2-B editor delivery evidence

## Local closure and current continuation — 2026-11-08

The short regression path is implemented and calibrated. All three required BMAD
reviews completed; four medium patch findings were fixed and verified, none deferred:
forward Tab containment, Review busy-state cleanup, native calendar clearing, and
context-cleanup evidence restricted to the demonstrated acceptance witnesses.

Current maintained and fresh applications each pass 44 focused tests and all 16 real
browser correctness groups (`proof-0wqp8A`, 136.30 seconds for the complete invocation).
Seven targeted RED/GREEN cases cover the four fixes; the current driver also runs the
27 policy/cadence/acknowledgement/read-observer characterizations. Edited-file strict
TypeScript checks pass. Final catalogue/generation checks pass in two test files.

| Current post-review short attempt | Saves / Open / Close | p95 ms save / Open / Close | Complete invocation | Result |
| --- | --- | --- | --- | --- |
| `proof-ojkHFl` | 240 / 12 / 12 | 1389 / 2027 / 3436 | 140.09 s | NONPASS: Close exceeds 3000 ms |
| `proof-sPcg26` | 240 / 12 / 12 | 1462 / 2993 / 2119 | 146.82 s | PASS short only |

Both have exact 120 warmup and 240 measured offer/operation/acknowledgement memberships,
no pending saves, unexpected request failures or cadence errors. The first measured
61.3155 seconds after 30.0005 seconds warmup; the repeat measured 61.0447 after 30.0010.
Exactly one unchanged-source repetition was declared before execution; both outcomes
remain, with no further repeats, pooling, dropped samples or relaxed criteria. The slow
Close's browser-clock save acceptance was 1465 ms; Node-received dispatch-to-ack was
2917 ms plus 417 ms to observed Close. This difference does not establish a cause.

Calibration on the final observer path previously gave two improved passes with
240 / 12 / 12 samples in 134.09 / 140.37 seconds and a preserved pre-TLS slow NONPASS
with 41 / 2 / 2 partial samples in 95.12 seconds. That A/B/A comparison uses the same
executed sources except the exact five-site TLS baseline overlay (seven copied files),
matched provider/proxy/dependency policy, and two explicitly recorded nonexecuted
Markdown differences. Post-review results are a separate cohort. All 11 short attempts,
including earlier failures, remain separately recorded; percentiles are never pooled.

Twelve journeys make nearest-rank p95 and p99 the maximum. The current mixed outcome
and repeat's 7 ms Open margin demonstrate tail sensitivity and limited headroom. This
is a useful fast screen for the demonstrated slow behavior, not reliable population
tail estimation, universal discrimination, capacity or long-term stability. Sequential,
nonrandomized local runs share fixture/history/cache/host effects. Initial provisioning
is excluded and a compatible retained original fixture is required. No time here is the
whole development cycle; 33.8 seconds still means preparation of 20 authenticated contexts.

The separate ordinary full `proof-sch8Fd` checkpoint PASSED at 500 and 1000 employees:
2400 saves / 120 Open / 120 Close per scale, unchanged 120-second warmup and at least
600-second measurement, p95 save/Open/Close 1416/2554/1733 and 1550/2975/2066 ms.
Its complete invocation was 1834.38 seconds. The 1000 Open p95 margin is only 25 ms;
Open p99 is 3117/3232 ms. The 500 full run also contains one 3321 ms Close among 120;
its p95 is 1733 ms. No single execution proves a soak, leaks, accumulating queues,
expiry/refresh behavior, higher concurrency or hosted/device/provider acceptance.

Full qualification is explicitly bound to its pre-review freeze. Eight modified
inventoried paths have exact immediate preimages in `review-fixes/preimages`; two new
shared-control tests were previously absent. The bounded changes affect Review cleanup,
calendar clearing, keyboard assertions and a stricter proof fallback; backend TLS,
measured Open/save/Close implementations, scheduler, windows, loads and ceilings did
not change. Current correctness plus two short outcomes verify the review changes.
`full-2-postreview-audit.json` reconciles historical custody without claiming current
source equality. `full-2-postreview-context-audit.json` applies the stricter rule to raw
full data: zero generic context exemptions; all three completed contexts already have
exact acceptance witnesses. The original full NONPASS remains unchanged. No completed
toolchain or predecessor qualification was replayed for freshness.

Short and full workload assets use production mode with disclosed exact source-bound
proof observation, not byte-identical release assets. Observer overhead is included and
unmeasured. Hashes of inputs, transformation and served assets, raw samples and attempts,
actual provider/image/resource identities and unforced exit/noOOM are independently
verified. The correctness-only run serves two Vite development frontends; its separate
production builds pass, and the short runs exercise the actual production-mode assets.
The initial correctness auditor wrongly expected production serving in that mode and
failed; the corrected auditor checks its actual development mode explicitly, without
changing workload or qualification checks.

Terminal receipts are under `.local/e1-d2-b/20261108T101906Z/short-regression/`:
`postreview-summary.json`, `postreview-correctness-audit.json`, each `postreview-*-audit.json`
and `postreview-*-context-audit.json`, `review-fixes/readiness.json`, the three raw reports
in `reviews/`, and the separate full audits. Final documentation/catalogue-only changes
have exact terminal-source preimages in `finalization-preimages.json`. The optional
editor catalogue is qualified only for `leave-local-draft-browser-editor-only`; other
patterns and hosted/full-E1 gates retain their own status.

Successful `proof-sch8Fd` and `proof-0wqp8A` disposable provider containers, exact
nonce-owned databases and exclusive roles were removed after terminal audits. Their
sources, images, manifests, receipts and preimages remain. Failed `proof-HC0sjm`, borrowed
`proof-PUfRbt`, short nonpasses and unrelated resources remain. Cleanup removed
219,458,918 reported PostgreSQL bytes, no volumes or images. `final-cleanup-audit.json`
verifies every other container's image/name/execution state and health status; only
routine healthcheck log times advance. Linux available space rose 213,725,184 bytes;
Windows C free space rose 138,055,680 bytes in separate observations. These are observed
deltas, not exclusive causal reclamation or a VHD shrink claim. Earlier copied-payload
cleanup remains separately recorded. HEAD and the pre-existing index are unchanged.

Scaffold seeds and managed tests are updated through their owner and regeneration;
shared neutral UI is consumed and tested; no agent-context or ADR change is needed.
Documentation and requirement-to-test evidence are updated. D2-B local delivery is done;
D3/D4/D5 and hosted/provider/device/human/full-E1 acceptance remain separate. No commit,
push or publication occurred.

## Open latency attribution — latest user priority

The user reports slow PtS usage too and questions whether roughly three-second Opens
reflect network, backend calls, SQL or design. Read-only retained analysis is in
`short-regression/open-path-analysis.json`; no new workload or PtS change was made.

For the exact 2993 ms Open (`proof-sPcg26`, editor 2), clock-local browser witnesses
show draft read dispatch-to-body 965.7 ms, then choices 514.6 ms. Choices starts 5.7 ms
after the draft body; both bodies finish 1487.8 ms after the captured click. The remaining
roughly 1505 ms of the harness sample is unallocated among pre-click automation,
render/enablement, Playwright polling/IPC and scheduling. No browser DOM-editable timestamp
was captured, so it cannot be assigned to rendering or subtracted from acceptance.
Node requestfinished reports choices1846 ms, demonstrating why those receive timestamps
must not be presented as server processing. This is one journey, not a population split.

The retained optimized diagnostic probe has six workload draft reads. Median endpoint
time is 968.6 ms; median awaited outgoing time 815.5 ms, median fraction about 84%.
Each has five sequential Leave calls: current session, read capability, manage capability,
People discovery and effective employment, with a local timezone lookup between the
People calls. Each People read also checks organization context through Access. After
the draft read, the browser loads choices, repeating current session/read capability.
This provides stronger evidence for costly serial dependency composition than for a
single expensive draft lookup. It does not separate nested SQL, provider, fresh connection
setup or queueing; six historical profiled reads do not precisely apportion the final
unprofiled full run. Fresh HTTP/DB connections remain after the TLS-context optimization.

100 ms/10 Mbps shaping applies to browser contexts only; internal calls are unshaped.
Two serialized browser requests amplify network latency, but no controlled unshaped
comparison has isolated its share. The draft read uses a UUID primary key plus scoped
unique key and does not scan the 100000 retained outcomes. No query-plan/per-query or
connection-wait evidence establishes a missing index. PtS shares Access/current-session
boundaries and constructs fresh HTTP clients, including top-level httpx.post checks;
that is a candidate to measure, not proof of the reported PtS root cause.

Next priority before new feature work: separate actual click-to-editable browser time
from automation completion, then use bounded diagnostics for browser network versus
service/connection/query time. Evaluate fewer sequential owner HTTP calls and combined
request-scoped authority observations or read/options composition under BMAD before
changing contracts. Preserve current access/revocation and owner boundaries; no broad
positive authorization cache, skipped checks or speculative index fix. No full/test
threshold was changed and no new performance claim is made.

## Earlier delivery evidence (historical checkpoints)

D2-B implements the approved [browser contract](../architecture/contracts/e1-draft-persistence-and-recovery.md#d2-b-concrete-browser-contract--2026-11-08).
The owner controller preserves complete input-v1, schedules after one second idle or
five seconds continuous typing, and permits one immutable save/recovery sequence.
Acknowledgements advance only the base revision and acknowledged snapshot. Later input
remains dirty. Recovery retains command/operation/target, permits at most three lookups
and one identical retry within fifteen additional seconds, and never changes guards.

Close, Escape and narrow-page Back share the same coordinator. Saved input closes
immediately; pending/newer input flushes. Exhaustion stays inline with Retry while
editing and asks Stay / Close anyway only on exit. Closing retains stored input and
does not promise rollback or recovery of unsent typing. Conflict review is an explicit
authorized read. Known denial removes the form; metadata denial also reaches this
policy. Direct/resumed/restored null input never implies first-choice eligibility;
the created disposition and freshly read revision must both match.

| Acceptance contribution | Executable witness |
| --- | --- |
| AC-01/03/04 exact input, null/default provenance, all modes, Unicode and bounds | `web/scripts/test-draft-editor.mjs`; `leave-editor-browser.ts` |
| AC-04/05/06 truthful coalescing and original command recovery | Controlled clock/deferred/hung work in focused editor tests; real-response delay/drop in browser proof |
| AC-07/08 Close, Escape, Back, exit-only confirmation, reopen | Controller coordinator tests and actual task browser actions |
| AC-12/13/14/15 conflict, lifecycle, read-only/setup/auth, scope and access loss | Terminal controller branches, explicit review/outage tests, real grants/two-page browser fixtures |
| AC-16/17/18 keyboard, associated errors, range/calendar, resize and zoom | Shared task/date controls consumed by TypeScript Playwright; screenshot receipts |
| Agreed performance | Default new proof enables both 500/1,000-employee,100,000-outcome,twenty-editor workloads; correctness-only explicitly leaves this pending |

The first focused run failed because `draft-editor-controller.ts` did not exist:
`.local/e1-d2-b/20261108T101906Z/editor-red.log`. The initial eleven-case GREEN is
`editor-green.log`; the expanded focused/affected run is `focused-green.log` with159
tests passed. Selected Node 26.11.1 was used. Leave and shared UI TypeScript checks pass.
Final correctness receipts and remaining gaps follow below.

Commands from repository root use the selected Node executable at
`platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node`:

```text
node --test --test-isolation=none apps/leave/web/scripts/test-draft-editor.mjs apps/leave/web/scripts/test-drafts.mjs apps/leave/web/scripts/test-draft-input.mjs apps/leave/web/scripts/test-choices.mjs apps/leave/web/scripts/test-auth-lifecycle.mjs
node --test --test-isolation=none platform/builder-cli/tests/leave-draft-editor-generation.test.mjs
node node_modules/typescript/bin/tsc --noEmit -p apps/leave/web/tsconfig.json
node node_modules/typescript/bin/tsc --noEmit -p platform/ui-business/tsconfig.json
node platform/builder-cli/scripts/prove-leave-draft-editor.mjs --correctness-only
node platform/builder-cli/scripts/prove-leave-draft-editor.mjs
```

The isolated native consumer reuses verified synthetic provider/bootstrap/roles and
starts real Access, People, maintained/fresh Leave and Vite processes. It adds no
backend wire/schema change and does not replay completed D1/D2-A migration-race,
package or image qualification. Explicit fixture control actions only affect that
run's verified disposable database. Lifecycle seeding is distinguished from the
deferred employee discard journey. Failed attempts remain evidence, never passes.

The first sandbox attempt stopped at child-process EPERM before fixture startup:
`platform/deployment/.local/e1-d2-b/proof-xm8qN0/proof.json`. The next attempt passed
maintained 38 focused tests/type/build and stopped before native startup because fresh
schema export was missing: `proof-VZysIi/proof.json`. The prerequisite was corrected.

Scaffold impact: additive `web.leave-draft-editor.v1` requires D2-A; exact explicit
`--adopt-leave-draft-editor` preserves existing owner seeds. Caught/SIGKILL journal
recovery and predecessor derivations are tested. Shared UI impact: neutral stable task,
date/range, status and exit controls live in `platform/ui-business`; Leave retains its
DTOs, scheduler and authority/lifecycle decisions. Agent context: generated guidance
documents commands and scope. Documentation: this evidence, acceptance mapping, owner
and builder guidance. ADR impact: existing accepted decisions suffice; no ADR changed.

Full workload qualification remains pending until its complete distributions,
throughput, failures and source custody are independently verified. Actual released
browsers, devices/software keyboards, assistive/human acceptance, Entra and hosted
VERIFY/full E1 remain separate. Local Chromium and emulated viewport checks do not
close those gates. Successful disposable fixture cleanup follows independent review;
interrupted/failed fixtures remain while an investigation needs them.


Final implementation checkpoint — 2026-11-08: maintained/fresh correctness passed
all 14 executed browser groups in
`platform/deployment/.local/e1-d2-b/proof-mMs67H/proof.json`. The native/browser child
receipts report passed; the outer status deliberately remains
`correctness-passed-performance-pending`. Source-before/source-after custody matches,
and shutdown reports no forced termination. The prior successful matrix is retained
at `proof-ay9Hyf/proof.json`; it was followed by additional real 4000/4001-codepoint
and inactive-field repair witnesses, rapid reopen background preservation and blank
input presentation hardening. Desktop/narrow screenshots are in each native receipt.

The final focused affected suite has 159 passed tests (`focused-green.log`), of which 13
are editor/provenance tests. All 12 editor/predecessor generation/adoption/recovery cases
passed (`generation-green.log`). Six schema/owner-generation cases passed
(`schema-owner-green.log`). Maintained/fresh type checks, production builds, generated
API checks and focused 38-case owner runs passed within the consuming proof. Shared UI
type checking passed. The separate TypeScript proof-file check uses `--ignoreConfig`
and explicit `--types node`; initial command-configuration errors do not indicate a
browser or application failure.

Retained intermediate nonpasses `proof-Y2fGCG`, `proof-l3UNi3`, `proof-TnCtlt` and
`proof-B3bXR3` document fixture async provisioning, proof focus sequencing, Stay focus
restoration, and inherited-border geometry corrections respectively. The final browser
proof includes real original-operation lookup/retry after committed response loss,
unsent Close anyway, Escape/narrow Back, two-page conflict/current review, failed
choices preserving input, definitive obsolete reset, account disposal with held real
response, and actual access-grant revocation during metadata reading. None is a mocked
successful backend mutation.

Only performance supervision/receipts changed after the final correctness source
snapshot: explicit one-hour outer/native/browser budgets, minute-level safe progress,
fail-fast invalid-workload reporting, exact measurement boundaries, actual browser and
PostgreSQL/environment identities, and retained-history actor attribution. Product
operation deadlines remain unchanged. These performance harness branches still need
coordinator execution; no performance distribution or higher-load headroom is claimed.
Scaffold pattern remains candidate until independent full qualification/review.

Scale-seed correction — 2026-11-08: independent full proof `proof-8oJko5` passed the
14 browser groups, then failed before performance sampling. A rolled-back insert
against its retained isolated database confirmed `InsufficientPrivilege`, SQLSTATE
`42501`, with the allowlisted reason `people_protected_write`; receipt:
`.local/e1-d2-b/20261108T101906Z/scale-seed-characterization.json`. The scale fixture's
admin INSERT bypassed the required owner command path and was correctly rejected.
Product source, triggers and permissions are unchanged.

Scale preparation now creates synthetic accountless persons through Identity's owned
`person.create`, then runs People's `employment.create` / `employment.period_add` with
actual Access reference HTTP and their protected command owner. It records only safe
phase/count/type/SQLSTATE diagnostics in `scale-seed-events.jsonl` and
`fixture-control-failure.json`. The new focused command is:

```text
node platform/builder-cli/scripts/prove-leave-draft-editor.mjs --scale-seed-smoke
```

It checks actual 500 → 1,000 employees, matching draft scopes/active drafts and at least
100,000 retained outcomes. It performs no browser workload timing and never shortens
the ordinary warm-up/measurement protocol. Full performance qualification remains open.

Focused scale-seed smoke passed:
`platform/deployment/.local/e1-d2-b/proof-mAYQP3/proof.json`, with matched source custody
and unforced native shutdown. Its `native/scale-seed-smoke-result.json` verifies 500
employees/scopes/active drafts with 100,000 retained outcomes, then 1,000 of each with
100,001 outcomes (the second authorized start adds its real compact receipt). Both
actual People provisioning subprocesses succeeded through the protected owner path.
This closes the demonstrated fixture preparation failure only; it supplies no workload
latencies and leaves the full performance gate open. All original failure receipts and
isolated databases remain retained for independent review/cleanup.

Workload observer investigation — 2026-11-08: `proof-qG6oVi` retained an
incomplete workload after its warm-up; its original partial receipt recorded only
failure counts, so it does not establish the cause of each failure. The subsequent
bounded diagnostic probes preserve safe per-request method/route category/status,
allowlisted machine error identifiers and transport errors, operation/attempt trace
links, raw response-reader/abort/rendered-status events, partial samples and failures.
No form payload, credential or raw URL is recorded.

Actual-client loopback characterization in
`.local/e1-d2-b/20261108T101906Z/transport-cleanup-characterization.json` observed
20 concurrent validated successes and two Chromium `net::ERR_ABORTED` notifications
after response-body EOS and successful client validation. Real-stack diagnostic
`proof-aX6exG` then confirmed the same sequence for its three raw aborts:
HTTP 200 → body EOS → completed-body abort → same-operation Draft saved. Neither
receipt proves a pre-body abort is successful. Product client/deadline code is unchanged.

The observer retains every raw transport event. It separately classifies cleanup
only for HTTP 200 `ERR_ABORTED`, exact operation and attempt, body EOS before abort,
subsequent current saved or confirmed safe-Close acknowledgement, and no operation
outcome recovery lookup. Unconfirmed/network/pre-body/error cases remain failures.
Instrumentation is present in all performance browser contexts; process-level safe
HTTP dependency spans are diagnostic-probe-only and excluded from full qualification.

`proof-BGLIZg` completed the 120-second warm-up without semantic save failures and
retained 146 classified post-ack cleanup events. It remains a nonpass: the first
measurement tick exposed a five-second default reopen assertion timeout and the
Close helper incorrectly treated the retained background My Leave heading as a
completed Close. The helper now waits for actual TaskSurface removal. Observation
waits are bounded at 35 seconds while the agreed Open/Close p95 3-second and save
p95 2-second requirements remain unchanged. Full runs collect both scales before
reporting distribution-target misses; unexpected API/editor failures still stop the
workload immediately. The original failed receipts and screenshots are retained.

The corrected, safely profiled bounded diagnostic `proof-YzaogA` completed with
600 real saves across warm-up/measurement, zero semantic failures, 167 retained
post-ack cleanup notifications, matched source custody and unforced shutdown.
Its six measured ticks took 55.103 seconds: save p95 9,200 ms (120 samples), Open
p95 8,832 ms and confirmed pending Close p95 1,615 ms (six each), with 2.18 saves/s.
It is explicitly diagnostic-only and misses the unchanged save/Open targets;
process profiling overhead and the shortened diagnostic measurement prevent any full
qualification claim. Safe span analysis is retained in
`.local/e1-d2-b/20261108T101906Z/yza-whole-workload-profile.json`.
For 600 saves, median Leave elapsed time was 7,043 ms, including 6,408 ms awaiting
five outgoing dependency calls and 86 ms initializing its own per-call clients.
These overlapping spans identify where to investigate and are not additive CPU time.
A separate diagnostic A/B tests reuse of the exact default verified httpx TLS context;
it changes no product code, credential validation, response handling or deadlines.

The exact-context A/B `proof-cyq5JM` also completed without semantic failures,
with matched source custody and 201 retained post-ack cleanup events. It reused
`httpx.create_ssl_context(verify=True, trust_env=False)` only inside the diagnostic
process wrapper, retaining per-call client lifetimes and current checks. Its actual
warm-up was 198.896 seconds; six measured ticks took 53.125 seconds, offering
2.26 saves/s. Measured save/Open/Close p95 values were 7,635/7,275/3,275 ms.
Safe whole-workload analysis is retained in
`.local/e1-d2-b/20261108T101906Z/cyq-whole-workload-profile.json`.
Median own-client initialization fell from 86 ms to 1.73 ms per save, while median
awaited dependency time remained 5,583 ms. This is insufficient to justify a product
TLS optimization as the solution. The inherited synthetic Auth provider is limited
to one CPU and 256 MiB; independent cgroup observation confirmed burst throttling.
No running provider allocation or product source was changed during either frozen run.
Full two-scale, unprofiled qualification remains pending.

The separate original-TLS/two-CPU provider comparison `proof-SvXWoN` remains a
nonpass. Its inspected allocation was exactly two CPUs, 256 MiB and 128 PIDs with
the same provider image. At warm-up tick 17 (168.071 seconds elapsed), one save
returned HTTP 503 `dependency_unavailable`; 103 post-ack cleanup notifications
were separately retained and no measured samples were claimed. Safe same-request
spans show three successful Access calls followed by a People employment read
cancelled at its unchanged three-second deadline:
`.local/e1-d2-b/20261108T101906Z/svx-failure-dependency-profile.json`.
The native stack stopped without forced termination; the provider exited zero.
Increasing provider CPU alone did not establish healthy workload behavior.

The retained-provider connection characterization confirmed the missing idle pool:
`.local/e1-d2-b/20261108T101906Z/provider-churn-baseline.json` records 20 sequential
and 20 concurrent successful account-matched GET `/user` reads, each batch creating
100 PostgreSQL sessions and retaining zero provider backends. The isolated same-image,
role/database/issuer/two-CPU/256-MiB comparison with explicit 20-open/20-idle pooling
retained connections: sequential reads created zero sessions, the first concurrent
batch created 19 (20 retained), and a warm concurrent batch created zero. Warm
concurrent p95 fell from 209 ms to 39 ms. Both containers stopped exit zero/no OOM;
original fixture custody was preserved. Comparison receipt:
`.local/e1-d2-b/20261108T101906Z/provider-pool-comparison.json`.

The consuming one-CPU/original-TLS/explicit-pool bounded probe `proof-8Nezn2`
completed without semantic failures and with matched source custody, retaining 175
post-ack cleanup events. Its actual warm-up was 172.201 seconds; 48.636 measured
seconds delivered 2.47 saves/s. Save/Open/Close p95 values remained
7,017/7,111/1,794 ms (120/6/6 samples). This remains diagnostic-only and fails the
unchanged save/Open targets. The pool option is fixture-only and absent by default;
no application runtime code or authority/deadline contract was changed.

Setup attribution now records one original shaped real-password witness and genuine
per-account issued-session reuse for the remaining contexts, prepared four at a time.
In `proof-8Nezn2`, that witness measured 8,835 ms initial navigation/assets, 109 ms
SDK source load, 7 ms import, 114 ms password exchange, 1,275 ms reload to authenticated
shell, 830 ms organization admission and 862 ms draft opening. Password exchange did
not dominate this measured setup. These values are separate from measured workload
Open/Save/Close. Correctness journeys retain fresh real SDK sign-in.

Lean setup diagnostic `proof-ooL8X3` reused the retained prepared fixture and exact
owners/toolchain, without cloning, provisioning 500 employees, generation, builds or
qualification replay. Restart/setup took 6.83 seconds, including 1.21 seconds for
20 fresh real sessions. Source before/after/current closure covered 713 files; all
nine shutdown observations were unforced and the provider exited zero/no OOM.
This is setup attribution, with no workload/performance qualification.

On the same warmed Vite server, a fresh browser cache loaded in 414 ms unshaped
and 8,856 ms at 100 ms/10 Mbps. Both recorded 45 requests, 42 modules and
10,470,212 encoded bytes with identity encoding. Transfer alone at 10 Mbps is about
8.38 seconds. Warm reloads took 246/1,059 ms respectively, transferring 6,269 bytes.
Thus the observed shaped cold-browser delay primarily follows the large dev asset
transfer; it does not establish slow Vite compilation. Password exchange took 113 ms;
authenticated warm reload took 1,233 ms, admission 840 ms and draft opening 357 ms.
Admission/open CDP aborts remain unclassified, so these are visible-journey timings,
not proof of zero API errors. The observer also misclassified `/src/api/leave.ts`
as `other_business_api` in initial-load phases; those Script requests are not API calls.
Independent server HTTP span attribution is retained separately by the coordinator.

A size-only read of the three known dependency assets confirmed inline source maps:
`.local/e1-d2-b/20261108T101906Z/vite-inline-map-observation.json`. Their served bodies
totaled 8,941,275 bytes, including 6,229,992 bytes of inline base64 maps (about70%).
The asset-only Vite process stopped without force; no provider/API/fixture cycle was
replayed. These are dev-server payload observations, not released frontend sizes.

The previous synchronized 20-editor bursts are retained as observed degradation.
The approved steady workload now uses 250 ms editor start phases and an absolute
five-second cadence per editor. A source-bound characterization proves exact 480
warmup and 2,400 measured offers, minimum120/600-second windows, distinct phase IDs,
and explicit failed/missed cadence when a prior action overruns its next slot, with
no overlapping action or hidden catch-up burst. Actual offers, operation membership,
acknowledgements and drain throughput remain separately audited; none lowers the
Open/Save/Close targets or the all-context network profile.


The steady dev diagnostic `proof-GzopK9` is NONPASS:170warmup offers in47.257seconds,
52unconfirmed observations (37raw transport notifications and15UI-witness timeouts),
all observed save HTTP statuses200. The settled Draft saved label is an invalid
per-operation witness while newer typing legitimately keeps Saving visible. This
does not dismiss the independently observed real server save latency misses
(median about6.3–6.6seconds/p95 about7.6–7.8seconds across owners). Source custody
covered713files; shutdown was unforced and provider exit0/noOOM.

User steering selects actual production builds for the final workload, replacing
dev-server payloads without changing product code or targets. The fixture builds
once per maintained/fresh owner with its actual public Auth/Directory configuration,
serves exact hashed assets using qualified Vite preview and actual API proxies,
and rejects public .map files or inline source maps. Both dev correctness origins
and both production workload origins enter the real Auth/Directory CORS lists.
All20distinct real native sessions prepare unshaped in batches of four; all20
contexts receive the agreed100ms/10Mbps profile before warmup. Separate shaped
production cold-load and actual20-context walltime measurements avoid synthetic
startup additions to Open/Save/Close.

Focused production-harness characterization is GREEN8/8 in
`.local/e1-d2-b/20261108T101906Z/production-harness-characterization.log`: three
absolute-cadence cases and five source-bound acknowledgement cases using the actual
unchanged client/controller. The test-only clone observer reports only the guarded
acceptance of the exact frozen command snapshot after response EOS. Settled and
newer-typing cases pass; wrong operation/target/revision, disposal and stale live
lease produce no acknowledgement. Native clone values, transfer, options and errors
are preserved. A source clone-site assertion fails closed on implementation change.
The browser observer now uses this acceptance timestamp instead of requiring a
settled Saved label. Read cleanup remains raw evidence and is classified successful
only with exact200/EOS/post-EOS abort plus the corresponding newly opened task's
expected input and enabled choice control. Pre-body or unconfirmed failures still
invalidate the clean workload. Strict standalone browser-script type-check passed
(`production-browser-type-check.log`); Python harness compilation also passed.

Full qualification remains pending. The next single full collection retains both
scale latency distributions before deferred target assertions; genuine API/action/
cadence failures stop safely with partial evidence. No backend deadline, authority,
TLS or product pooling changes were made to force a pass.


Production attempt `proof-kZ20gl` retained a real correctness NONPASS before workload:
first-owner date edits immediately after reopen invalidated the initial catalogue
read. No prior catalogue existed, no replacement was scheduled, and Duration stayed
disabled. Its17commands/716source hashes closed exactly; first16commands passed,
production builds/maps were verified, and all12shutdown observations were unforced
(provider exited0/noOOM). No performance sample was taken.

A mounted actual-component characterization confirmed the first-catalogue defect
for both note and date input (`first-choices-characterization-RED.json` in the
session frame): one aborted read, disabled controls and false unavailable state
remained after the original response completed. The D2-owned component/controller
now coalesce those early edits into one fresh latest-generation/type read after
250ms input idle. The original result stays stale and cannot repair input. Existing
catalogues retain their previous observation without per-edit HTTP; real dependency
failures remain manual Retry and disposal cancels pending replacement. Both maintained
seeds and their owning D2 templates were updated through scaffold regeneration.

GREEN mounted-component evidence (`first-choices-characterization.json`) shows
loading rather than false outage, exactly2total reads and enabled controls after
the fresh response for note/date cases. Its asset-only Vite stopped unforced.
Focused Choices/editor tests passed28/28 (`first-choices-focused.log`), including
new first-load stale-result/replacement and genuine-outage/retained-state branches.
The real-browser matrix adds held first catalogue plus early typing for each owner,
asserting disabled controls before typing, one coalesced fresh read, recovered controls
and preserved typed note. This is a product fix; no readiness-only wait hides the race.


`proof-uOVYSb` passed all16real-browser correctness groups and40focused web tests per
owner, then stopped on a measurement observer failure after120.028seconds/480warmup
offers (zero cadence failures). Immediate Open legitimately cancelled Close's
background context reload before body completion. The replacement draft/choices
returned200/EOS and the expected newly opened task appeared. That cancellation was
not yet classified by the observer. Only4measured acknowledgements,1Close/1Open were
recorded; no full workload or performance pass is claimed. The478ack samples across
warmup/partial measurement had p50/p95/p99 about4924/6172/6595ms, retaining real
latency misses separately from the observer issue. All716source hashes closed;
provider exit0/noOOM and12unforced shutdown observations were independently audited.

A narrow source-bound read observer now distinguishes that supersession from
post-body cleanup: actual Open click capture through its synchronous delegated
handler and document bubble, pending context dispatch and same-intent pre-body
abort, followed by same-intent replacement draft read200/EOS and required new-task
input/choice UI. Incomplete propagation, timer expiry or disposal fails closed.
Raw cancelled requests and all witness links remain in the receipt. Five focused
cases passed (`read-supersession-characterization.log`), including actual unchanged
controller/client cancellation and real Chromium capture/handler/bubble ordering,
plus wrong-route/editor/intent, HTTP/network, missing-link and disposal/timeout
rejections. It does not exempt save failures or unrelated read cancellations.

Coordinator review found a separate idle-window defect: edit then undo exactly to
acknowledged input, wait, then edit again could dispatch immediately because the old
first-dirty time remained. The owning contract requires one-second idle scheduling
for the new editing period. A controlled-clock regression failed before the repair
(`clean-idle-RED.log`) and now passes; reset occurs only without an immutable pending
command. Shared TaskSurface also now defaults to neutral Back/Close accessible labels,
with optional overrides; Leave explicitly retains Back to My Leave. Actual narrow
component RED/GREEN is retained in shared-label-characterization(-RED).json.

These product/shared changes invalidate reusing uOV as current matrix qualification.
The next proof runs the ordinary complete matrix and both full workload scales;
there is no claimed rerun/reference shortcut.41affected focused cases, owner/shared
type-check, strict browser script type-check and scaffold generation --check pass.
All generated test changes came through their owning template and regeneration.
PG resource metadata now discovers the actual container from the selected admin
connection's published port instead of embedding this machine's container ID.
No new ADR, agent-context rule, backend deadline, wire/schema or authority change is
needed; shared API/scaffold/docs changes are included with the consuming repair.


`proof-oF51Ww` is retained NONPASS before workload:18commands, first17GREEN,41web
cases per owner and15browser groups. The final owner's Refresh click detached when
an already-pending metadata read correctly removed the form on real grant revocation.
The original receipt did not capture that response status, so screenshot/source
ordering is not claimed as a retrospectively proven403. All719source hashes closed,
all shutdown observations were unforced and provider exited0/noOOM.

The defined explicit-Refresh test now establishes initial metadata readiness, revokes
the real grant, captures the actual draft-choices403/access_denied response and asserts
protected content removal. This does not replace the separate early-input/first-read
race witness or catch/skip a disappearing button. Safe correctness diagnostics retain
owner/route/status/error_id and this precondition without payloads.

A further screenshot exposed retained MyLeave draft existence/Open behind known
editor denial, contradicting the frozen requirement to remove protected content.
Actual mounted parent/editor RED (`denied-background-characterization-RED.json`)
confirmed both remained through a delayed metadata response, unrelated parent render
and pending return read. The narrow onDenied parent callback now clears/suppresses
the retained background, guards against opened.background repopulation, and leaves
the denial task and Back action available. Only fresh authorized context success
restores MyLeave. Actual GREEN (`denied-background-characterization.json`) proves
no input/draft reference/Open during denial, late old response/rerender or pending
context, followed by fresh-context restoration. Its asset-only server stopped
unforced. Both owning D2 templates and maintained seeds were updated via regeneration.

41affected cases, owner type-check and strict browser-script type-check passed again
for this actual product repair (`denial-affected-GREEN.log`,
`denial-owner-type-check.log`, `denial-browser-type-check.log`). The real matrix also
asserts protected background references absent after its captured403. Full current
matrix/workload qualification remains open; prior partial runs are not promoted.
This enforces the existing accepted denial contract, with no ADR, global admission,
auth protocol or backend/schema change.


`proof-0YM2Eu` is retained genuine capacity NONPASS: all16correctness groups passed,
including two actual metadata403s and protected-background removal. Warmup offered
480edits over120.033seconds with no failures. Measurement stopped after54offers/54
acknowledgements in about18.5seconds because two actual Close/reopen actions overran
their next five-second slots. Partial savep95 was about3748ms; Open samples were
1408/6217/2813ms, Close888/3043/4074ms. There were no unclassified HTTP/transport
failures. The coordinator independently matched153accepted cleanup events and3
superseded-context reads; source719hashes and unforced/provider0/noOOM terminal state
closed. This is not a completed600second/both-scale qualification.

Existing exact verified-context diagnostic with selected pool20 (`proof-PUfRbt`)
completed120offered/unique/acknowledged saves and6Open/6Close journeys without cadence
or API failure. Save/Open/Closep95 were1355.9/2726/1512ms. It remains a bounded
profiled diagnostic, with a profiling confound relative to unprofiled0YM; no product
optimization is selected from that comparison alone. Its nominal30second offer
window ended at29.999897358seconds (about0.1ms early), retained honestly as diagnostic
evidence rather than full qualification. A meaningful early-wakeup scheduler test
failed first, then passed with monotonic deadline rechecks and ceiled waits before
each phase and the minimum window (`cadence-early-wake-RED/GREEN.log`,4cases GREEN).
Offer cadence, counts, product deadlines and target thresholds are unchanged.

The existing retained-fixture helper supplies profiled original TLS; its environment
now explicitly records diagnostic_reuse_verified_context=false and profiling=true
rather than inheriting the previous TLS-reuse label. Exact preimages/source closure
are recorded in implementation-PUfRbt-harness-preimages.json. A matched-profile
original-TLS baseline can reuse that exact prepared500employee fixture and real new
sessions without reseeding or repeated owner/tool qualification. No backend/product
source was changed by these two harness repairs.


Selected backend correction checkpoint — 2026-11-08: the matched-profile pool20 original-TLS baseline `proof-1o5Ncr` failed during warmup (429 offers/112.014s, including18 actual503s); the exact-context diagnostic `proof-PUfRbt` completed120 measured offers/operations/acks with no API/cadence failures, savep95=1355.9ms, Open2726ms and Close1512ms. These are bounded diagnostics, never complete qualification. Their initializer totals are summed elapsed construction spans, not measured CPU time.

The selected minimal correction affects five owned call sites: Leave Access/People, People Access, Access ProviderVerifier and Access live_account. It captures the exact verified HTTPX context per module at process startup. The live_account site keeps trust_env=True; the other four keep False. Every actual request/client/credential, current authority check, timeout, response bound and transaction boundary remains current. The generated synthetic Auth proxy independently uses the same trust-context allocation; its setup cost is fixture-only and is not attributed to product clients. No production provider pool, global monkeypatch, authority/session/result cache, wire/schema change or new dependency was introduced. Fresh D2-B API seed variants contain the correction, while exact additive adoption preserves existing owner API customizations. All predecessor templates and generated outbound_http.py are retained. Existing ADRs govern this bounded transport correction; no ADR changed.

Focused HTTPS RED/GREEN receipts are `.local/e1-d2-b/20261108T101906Z/verified-tls-RED/result.json` and `verified-tls-final-GREEN/result.json`:15 isolated cases cover all five sites, exact default verification properties/CA fingerprints, untrusted chains and wrong hostnames rejected before HTTP, startup environment CA behavior, current denial, redirect/deadline behavior, and two distinct actual AsyncClients constructed and closed for two credentials with zero repeated CA construction. The deployed context is never modified by the test-only private CA. Affected suites pass121 Leave tests,21 People tests and191 Access tests. The sandbox TestClient stall remains a nonpass receipt; the same service suites passed with ordinary native threading.

`verified-tls-runtime-import.json` imports the exact current five source files using each owner's retained qualified production interpreter and site-packages (Leave D2-A retained payload, People and Access runtime-bundles). All three owners pass exact TLS properties and CA fingerprint checks, with source-before/source-after equality and recorded interpreter/provenance/certifi identities. This is current-source overlay evidence, not a claim that retained owner-code/images already contain the correction. No prior toolchain, migration or image qualification was replayed. Full production consuming performance at both scales remains pending, as do separate higher-load headroom, hosted/provider/device gates.

Final focused correction checks: `verified-tls-generation-schema-GREEN.log` reports5 passed generation/adoption/recovery/schema cases; `verified-tls-generation-check.log` exits0 for the maintained owner. `verified-tls-predecessor-integrity.json` confirms all71 inventoried predecessor template files unchanged and the three changed Python harness sources compile. Normal consuming proof remains18 commands; the accepted focused TLS/runtime receipts are separate, with no duplicate qualification added. Source readiness is recorded in `verified-tls-source-freeze.json`. The next step is one ordinary unprofiled production full consuming run, followed by independent review, evidence closure and successful disposable-resource cleanup. No full performance pass or deployment is claimed here.


Tiered feedback continuation — 2026-11-08 (implementation/calibration in progress):
focused controller/observer/cadence checks remain the edit loop. A distinct short
regression is being implemented for relevant editor/dependency/performance changes:
one retained500employee/100000outcome fixture,30s warmup/60s measured traffic,
20distinct real sessions, production assets and the existing100ms/10Mbps shaping,
absolute250ms phases and5s/editor cadence. Expected240measured saves and12Open/Close
journeys must have complete operation/offer/acknowledgement membership; existing p95
limits remain save2s/Open3s/Close3s. Twelve journeys are a coarse screen: a p95 estimate
is the observed maximum and cannot reliably characterize the tail. No save-rate or
journey-frequency increase is used to inflate evidence. Raw failures remain failures.

The default full proof stays separate:500and1000employees,120s warmup plus at least
600s measurement at each,2400measured saves and at least100Open/Close each scale.
Run it at performance-sensitive checkpoints and before qualification/release claims;
do not run it automatically after each small edit. Even its ten-minute windows are
not long soak evidence. Short observations cannot establish absence of leaks,
accumulating queues, session expiry/refresh or stability over longer operation.
The33.8s retained timing is preparation of20browser contexts only.

Calibration will compare isolated proof-owned copies of the five exact preserved
pre-TLS owner modules with current optimized sources on the same retained fixture,
using unprofiled processes and matching proxy/provider/resources/settings. Current
fresh owner sources are regenerated without toolchain/predecessor qualification.
No working source or retained target is replaced. Source/asset manifests, real sample
counts, complete wall time and order/history/host variability will be reported in
`short-regression/` under the existing evidence frame. This paragraph records policy
and intended calibration, not a passing execution. Full performance and all three
BMAD story reviews remain open.


Initial short consumer `proof-oadyOk` is retained as a harness nonpass. It completes
120warmup offers/operations/acknowledgements in30.001867s with no cadence failures,
then the new exact receipt check rejects floating subtraction in scheduled offsets
(1250ms recorded1249.9999999999964). No measured qualification samples are claimed.
The focused fractional-clock RED is `short-regression/fractional-cadence-RED.log`;
repair records configured relative offsets directly, without changing actual waits,
deadlines or cadence/latency limits. Exact pre-edit sources remain in
`short-regression/fractional-cadence-preimages/`. Independent terminal audit
`short-regression/current-1-audit.json` verifies726source hashes against terminal
preimages,38strictly matched cleanup notifications, unforced process shutdown and
provider exit0/noOOM. Later repaired source is deliberately distinguished from this
historical attempt. Its full invocation took103.39s; browser preparation30.533s is
only one component. No short pass or full pass is inferred.


## Calibrated development regression — 2026-11-08

Use three tiers. Run the smallest relevant focused checks on each edit. For editor,
API dependency, authorization, query, asset or other latency-sensitive changes, run
short production-load regression. Run the ordinary both-scale qualification at
performance-sensitive checkpoints and before qualification/release claims, not after
every small edit. The current backend TLS change requires that full checkpoint.

From the repository root, use selected Node26.11.1 (path above):

```text
node --test --test-isolation=none platform/builder-cli/scripts/leave-draft-proof-policy.test.mjs platform/builder-cli/scripts/leave-draft-cadence.test.mjs platform/builder-cli/scripts/leave-draft-ack-observer.test.mjs platform/builder-cli/scripts/leave-draft-read-observer.test.mjs
apps/leave/api/.venv/bin/python -m pytest platform/builder-cli/tests/test_leave_draft_short_regression.py -q
node platform/builder-cli/scripts/prove-leave-draft-editor.mjs --short-regression --reuse-prepared=proof-PUfRbt
node platform/builder-cli/scripts/prove-leave-draft-editor.mjs --short-regression --short-slow-baseline --reuse-prepared=proof-PUfRbt
node platform/builder-cli/scripts/prove-leave-draft-editor.mjs
```

The slow-baseline command is calibration-only. Short mode requires a retained original
prepared synthetic fixture; initial fixture provisioning is outside these timings and
is not supplied on a clean checkout. It regenerates current fresh owner source/types,
builds production assets once per owner/public configuration, and uses isolated source
copies with existing owner dependencies. No source map or dependency profiler is served.
All20distinct accounts get freshly issued real sessions and current app admission;
all20contexts are shaped100ms/10Mbps before warmup. Password/sign-in correctness remains
in the separate full correctness matrix. Absolute250ms start phases preserve each
editor's5s offer period.30s warmup supplies120offers; at least60s measurement supplies
240offers and12Open/Close journeys, with exact offer/operation/acknowledgement membership,
no pending requests and unchanged p95 limits(save2s/Open3s/Close3s). Save latency starts
at PUT dispatch and ends at guarded controller acceptance; it excludes idle debounce.

Final matched sequence, same retained fixture/provider/resources and unprofiled proxy:

| Attempt | Complete measured samples save/Open/Close | Observed p95 ms save/Open/Close | Full command wall time | Result |
| --- | --- | --- | --- | --- |
| Current `proof-973Cwk` |240/12/12|1213/1792/1887|138.77s|PASS short only|
| Preserved slow `proof-4r4Nw0` |66/4/4 partial|2546/3720/2576|101.88s|NONPASS; journey overran next slot, window stopped|
| Current `proof-H8RmFt` |240/12/12|971/1520/1429|135.23s|PASS short only|

The two passing measured windows lasted60.3582s and60.0243s, with actual warmups
30.0008s and30.0007s respectively. Pre-browser setup was10.00s/10.95s; context preparation
is a separate component. These are measured harness invocation costs, not a claim about
the whole development cycle. An earlier current pass `proof-sUlfSJ` had240/12/12 and
p95=1420/2792/2588ms in208.07s. Its setup copied1.8GiB of unused historical packages;
focused RED/GREEN now prunes only hidden `.production-*` directories, reducing setup
from64.71s to about10s while preserving sources and all5interpreter bindings. Earlier
slow `proof-BO6GOZ` also failed(60/3/3 partial; p95=4512/6719/4754ms;156.04s). Keep all
observations rather than pooling percentiles or selecting only favourable attempts.

Independent `short-regression/final-arm-source-comparison.json` verifies921copied source
files per arm: the current repetitions match exactly, and only7executed files covering
5TLS sites differ in the baseline. All exact preimage hashes,5dependency bindings and
the same provider container match. Proxy ASTs match apart from configured public CORS
and dynamically bound loopback provider origins. Each terminal audit checks726root
source hashes,8actual commands, assets, raw same-attempt cleanup/superseded reads,
phase membership, recomputed percentiles and unforced/provider exit0/noOOM. Receipts,
exact commands, RED/GREEN logs and all6attempts are in `short-regression/` under the
existing frame; start with `calibration-summary.json` and `*-audit.json`.

Limits: this is a nonrandomized A/B/A on one reused synthetic fixture, with only2final
current repetitions and1final baseline. Host conditions, caches and retained history
vary.12Open/Close samples make nearest-rank p95/p99 equal to the observed maximum;
they are a conservative coarse screen, not reliable tail estimates. Partial baseline
samples do not qualify a full short window. This establishes detection of these known
slow versus improved behaviours only, not sensitivity to every regression or longer
stability. Expiry/refresh, leaks, accumulating queues,1000employee behaviour and higher
concurrency remain outside this screen. Full qualification remains120s warmup/600s
measurement at both500/1000,2400saves and at least100Open/Close per scale, unchanged.
Even that protocol is not a long soak. Every short result has performance_qualified=false.

After independent terminal verification, removed30proof-owned historical package-copy
directories(27nonempty payload copies) from the first3attempts, matching every copied
file to the preserved original first. File bytes removed:5,513,713,710; Linux available
space increased5,692,665,856bytes. Windows host reclamation is not inferred. Runtime
source copies, all original packages/images/preimages/logs/manifests and the borrowed
failed-investigation fixture remain. `copied-payload-cleanup-result.json` supersedes
historical inventory of those duplicate paths. No new provider/container/database was
created by these reused-fixture attempts; all temporary processes stopped.

Scaffold impact is proof tooling only; shared UI, agent-context and ADR impacts are
none. Documentation is this tier policy, existing spec and handoff. Full workload and
three BMAD story reviews remain open until their own evidence closes them.


## Full checkpoint nonpass and observer continuation — 2026-11-08

The ordinary unprofiled full attempt `proof-HC0sjm` remains NONPASS. Invocation
`short-regression/full-1-invocation.json` records1011.09s total. All18preliminary
commands and16correctness groups pass. At500employees, warmup has480unique offers/
operations/acknowledgements in120.0203s; measurement has2400of each and120Open/120Close
in601.9295s, with no phase integrity/cadence errors. Unqualified raw p50/p95/p99(ms):
save568/1121/1363(n2400), Open1106/2004/2460(n120), Close874/1540/2015(n120).
One unclassified background draft_context cancellation invalidates a clean result;
no completed scale and no1000phase are claimed. `full-1-nonpass-audit.json` independently
checks726unchanged source hashes,19actual commands,16groups, memberships, raw
percentiles, assets and unforced shutdown/provider exit0/noOOM. It identifies the
specific failed read; it is not a passing full consuming receipt. Separate
`full-1-raw-classification-audit.json` checks all1001post-ack cleanups,137post-body
UI-confirmed reads and118same-intent supersessions against their exact raw attempts.
The one background read remains unclassified; no retrospective pass is inferred.

The read completes200body before abort, without an active Open intent. The next Open
starts21.7ms after abort. This is outside the existing same-intent pre-body replacement
witness; HTTP200/EOS and later UI alone cannot establish validated/current controller
acceptance. A bounded proof-only source transform is now characterized against the
actual unchanged controller/client in Chromium, binding the real fetch attempt and
emitting a safe completion witness only after existing validation/current-lease guard
and context publication. It must fail closed on source mismatch, preserve Promise,
signal, results and scheduling, and isolate observer exceptions. No credentials or
business payloads are emitted. Transformed input/output and transform hashes must be
disclosed: production-mode proof assets with observation instrumentation are not a
claim of byte-identical release assets. Added observation cost is a limitation; no
backend diagnostic/profiling option is enabled. Focused checks, source freeze and a
short current regression precede another ordinary full checkpoint. Keep this failure
unchanged; no sample/window/latency criterion is relaxed. All3BMAD reviews remain open.


Observer correction focused checkpoint: retained actual controller/client RED and
actual Chromium HTTP RED now pass. `context-completion-harness-GREEN.log` has26cases
(policy5/cadence6/save-ack5/read-observer10); helper6and strict browser TypeScript pass.
The Chromium matrix rejects503, malformed JSON, wrong-organization schema, stale lease,
disposed controller, prebody abort and disposed observer. Throwing hooks preserve
original native Promise identity, call signal, result and published product state.
Source/hash/site mismatch fails closed. Both maintained/fresh real production-mode
build+preview smoke checks pass with no public maps and unforced preview exit; their
input/output/transform hashes are in `implementation-readiness.json`. The product
controller/client hashes match HC0sjm; only proof observation/build code changed.
All13current implementation hashes were independently checked before source freeze.
The corrected final short path is being recalibrated in matched current/slow/current
order because the disclosed instrumentation changes measured assets. Original failed
and successful attempts remain separate; no pooled percentiles or full pass is inferred.


## Final observer-path calibration and full continuation — 2026-11-08

Because disclosed proof instrumentation changes measured assets, final calibration
was repeated on the frozen corrected path, without toolchain/predecessor qualification.

| Attempt | Measured samples save/Open/Close | p95 ms save/Open/Close | Total invocation | Result |
| --- | --- | --- | --- | --- |
| Current `proof-Tu9RMc` |240/12/12|1136/2885/1419|134.09s|PASS short only|
| Preserved slow `proof-IXNopZ` |41/2/2partial|2255/3025/2040|95.12s|NONPASS next-slot overrun;15spartial window|
| Current `proof-PhJWKJ` |240/12/12|1318/2135/2783|140.37s|PASS short only|

Current warmups are30.0015/30.0017s and measured windows60.0418/61.0403s. Both have
120warmup/240measured exact unique offer/operation/acknowledgement memberships and no
unexpected failures. Baseline warmup120passes; its partial window fails membership/
duration/cadence guards and is not a qualified window. Both current results remain
performance_qualified=false. Retain original cohort and all9short attempts separately;
no pooling of percentiles or whole-development-cycle speedup claim.

`final-observer-calibration-summary.json`, each terminal `*-audit.json` and
`*-context-audit.json` independently verify726root hashes,8commands, production-mode
asset/source transform hashes, phase membership/raw distributions, all classified
attempt witnesses and unforced shutdown/provider exit0/noOOM. Baseline exercises one
actual completed-context cleanup with the new source-bound witness; both current
short runs encounter zero, so the focused actual Chromium positive/negative tests
remain direct characterization. Every200/EOS-only unconfirmed case still fails.
`final-observer-arm-source-comparison.json` verifies921copied files/arm, equal executed
sources for current repetitions, only7baseline changes covering5TLSsites, matching5
qualified dependency bindings, same provider and identical disclosed observation.
Initial strict all-file comparison failed because the coordinator updated two copied
nonexecuted Markdown paths(handoff/evidence) after first-arm source copying. The
comparison records their exact per-arm hashes rather than claiming byte-identical
all-file copies or rerunning a completed workload. Proxy ASTs differ only configured
public CORS and dynamic origins to the same inspected provider.

Limitations remain: two current repetitions and one aborted baseline in this final
cohort, sequential/nonrandomized on one reused fixture; host/cache/history variability.
12Open/Close makes nearest-rank p95/p99 the maximum, with individual current maxima
near3s. This detects these known slow/improved cases, not every regression, reliable
tail behavior or longer stability. Retained provisioning is required and its initial
cost is excluded. Synchronous proof observation overhead is included and unmeasured;
assets are production-mode with disclosed instrumentation, not byte-identical release
assets. Short mode does not qualify1000scale, leaks, accumulating queues or expiry.

Second ordinary full checkpoint started16:46UTC through `short-regression/run_full2.py`.
It retains500/1000,120s warmup/600s measurement,2400saves and at least100Open/Close per
scale and unchanged ceilings. `pre-full2-checkpoint.json` records frozen13hashes,
unchanged index/all23original services and Linux/Windows space. No result or full pass
is yet claimed. HC0sjm's retained NONPASS remains unchanged, with exact5next-edit
preimages independently verified in `full-1-postedit-custody.json`; other721sources
remain unchanged. All3BMAD story reviews remain pending step03completion.


## Full both-scale checkpoint verified — 2026-11-08

Ordinary no-flags `proof-sch8Fd` passes, independently checked by
`short-regression/full-2-audit.json`, `full-2-context-audit.json`,
`full-2-final-checkpoint.json` and `final-matrix-audit.json`. All19commands succeed;
maintained/fresh each execute41focused cases and all16correctness groups pass. Both
scale groups finish. All726root source hashes match before/after/current; source
transform inputs/outputs/module hashes and actual production-mode assets match.

| Employees | Warmup offers / seconds | Measured saves/Open/Close | Measurement seconds | p95 ms save/Open/Close | p99 ms save/Open/Close |
| --- | --- | --- | --- | --- | --- |
|500|480/120.0013|2400/120/120|602.1839|1416/2554/1733|1679/3117/2837|
|1000|480/120.2591|2400/120/120|602.9071|1550/2975/2066|1813/3232/2826|

All warmup and measurement offer/operation/acknowledgement memberships are exact and
unique, with no pending requests, cadence/integrity errors or unexpected failures.
Actual offered-save rates are3.9855/3.9807per second; completion rates including drain
are3.9841/3.9780. The1000scale Open p95 has only25ms margin against3s; p99 exceeds3s
at both scales, which remains visible and does not change the agreed p95 criterion.
This single both-scale execution supplies no headroom, population-tail precision,
leak/queue/expiry/refresh or longer-stability guarantee; even ten minutes is not a soak.
The9short attempts remain separately labelled, never substitutes for this result.

Independent raw checks confirm1791same-operation/attempt post-save cleanup witnesses,
234same-intent superseded reads,254existing UI-confirmed read cleanups and3new exact
source-bound current-context cleanup witnesses. Original HC0sjm is still NONPASS;
no old failure is retrospectively promoted. Full builds have disclosed proof-only
observation instrumentation, no served maps, and included unmeasured observer overhead;
they are not claimed byte-identical to release assets. Protected current HTTP checks,
fresh clients and deadlines remain unchanged; no backend diagnostic profiler runs.
Actual provider is1CPU/256MiB/128PIDs with explicit fixture-only pool20/20 and retained
image1181bff5...; full resource/image identities are in the receipt. No mounts/volumes
belong to the disposable provider. All12shutdown observations are unforced; provider
and attachment exit0/noOOM, supervisor has no timeout. Original23services/index remain
unchanged. Cleanup will remove only this successful exclusive fixture after evidence
custody; retain original failed/investigation fixtures, source/preimages/logs/images.

`full-2-invocation.json` records1834.38monotonic seconds for the complete harness
invocation, including setup/correctness and both windows. This is not the entire
development cycle. The33.8s historical figure still refers only to20context preparation.
All six frozen matrix rows have executed maintained/fresh focused and browser witnesses
in `final-matrix-audit.json`. Scaffold/shared UI/agent-context/documentation impacts are
recorded above; the short tier adds proof tooling/docs only, and no ADR changes are
needed. Three required BMAD reviews are next; delivery is not marked complete yet.


## Follow-up: reduce Open work before increasing capacity

Read-only code inspection confirms the draft/options sequence comes from component
mounting: draft-controller publishes opened only after readDraft; DraftChoices then
mounts and starts its request. Concurrency is an available design option, subject to
selected-type input/current-scope guards. A composed Leave-owned read/options response
could also share current authorization inside one bounded execution. No new endpoint
or changed acceptance is implemented by this discussion.

Combining read/manage permission evaluation in one Access-owned request and consistent
DB snapshot is a concrete candidate. Preserve per-capability allow/deny, owner/caller
policy, organization/account scope and current session/revocation checks. A SQL function
that merely repeats expensive work internally would not establish the desired saving.

People Repository.read currently retrieves employment plus all periods in the same
query on BOTH discovery and effective calls; interpret() selects the response afterward.
There is duplicated work. The actual dependency is Leave's employment-specific timezone
lookup between those calls, used to derive the local business date. An existing draft's
stable employment reference or a bounded People-owned period snapshot could support
redesign; keep effective-date meaning and People/Leave ownership explicit. Employment
is not application authorization.

The1505ms residual is not measured backend processing. The two observed HTTP bodies
finished earlier; unexplained time includes before captured click and after bodies.
Installed Playwright locator assertions use retryWithProgressAndBackoff with
[20,50,100,100,500]ms; separate sequential assertions can add observable delay. This does
not prove the residual is polling. Browser DOM-ready and runner event-loop timing must
separate it. Ordinary field rendering has not been demonstrated as a substantial cost.

Evaluate bounded reusable HTTP and DB pools rather than fresh connections per call,
with per-request credentials, transaction-local tenant context, safe reset/discard on
errors and bounded queue waits. Avoid token-result/session caching as a substitute for
current authorization. JWTs can carry identity/scopes/roles, but issued claims cannot
reflect later revocation without a current state mechanism or accepted staleness.
Platform ADR0021requires subsequent authorization checks to observe revocation without
waiting for token expiry; request-scoped combined observations can preserve this.

Primary guidance consulted: RFC9068 (JWT identity/authorization claims), RFC7009 section3
(self-contained tokens and revocation tradeoff), HTTPX clients/async client lifetime,
Psycopg pool lifecycle. No new load test, runtime/PtS change, ADR edit, commit or usage
report was run. Next work should measure click-to-editable, separate DB acquire/query/
lock/provider/queue costs, then reduce duplicated work before parallelizing dependencies.


## Accepted priority and form-opening clarification

The user accepts the prioritization and scaffold direction: compose current form data
and bounded ordinary-editing options in an application-owned opening operation; prove
in Leave and promote the pattern, with explicit large/dependent/expensive-list exceptions.
No runtime implementation or new universal options service follows from this approval.

“Options service” previously referred imprecisely to Leave's own draft-choices endpoint
and ChoicesRepository, not a separate deployed service. It returns leave types with
permitted duration modes and selected-type status, accepting selected_type_id/cursor;
both draft and choices repositories use LEAVE_DATABASE_URL. Composition should reuse
authorized application/domain query logic directly, not call the application's own HTTP
route or bypass authorization. No arbitrary generic all-options/table/filter endpoint.

Prefer simple initial-open behavior: if required draft/options retrieval fails, return
a safe failure and let Retry repeat the complete opening request. Do not add partial
response states or fallback orchestration solely for hypothetical choices-only outages.
Existing unsaved edits must not be overwritten by an automatic refresh/retry. Keep
already-required draft-save independence from business configuration under ADR0049;
that policy does not itself require a partially successful initial opening response.
No changes to accepted ADRs, public contracts, runtime, criteria or tests were made.
