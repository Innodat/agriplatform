# Composed editor-opening evidence

**Status:** Implementation, targeted verification and all three formal BMAD review layers complete locally.
The reviewed combined Access build passed current-source native editor
correctness and independent elapsed-time qualification at both ordinary
scales on 2026-11-25.

Delivery: [spec](../../../../_bmad-output/implementation-artifacts/spec-leave-composed-editor-opening.md).
Product contract: [editor opening](../architecture/contracts/e1-editor-opening.md).
Platform convention: [ADR-0066](../../../../platform/docs/architecture/decisions/0066-composed-form-opening-data.md).

## Source-matched ordinary qualification passed

`proof-WT1gNk` passed at 500 and 1,000 employees. Each scale
acknowledged 480 warmup and 2,400 measured Saves and completed
120 Open/Close journeys without a cadence failure. Save/Open/Close
p95 were 1.024/1.933/1.514 s and 1.092/1.941/1.541 s. The independent
Windows witness matched all 185 intervals, and both source and
production-mode asset custody passed. All 12 shutdowns were unforced.
The disposable fixture was removed after independent receipt and
resource verification. This satisfies the local opening performance
prerequisite for E1-D3.
[Result and exact receipts](../../../../.local/e1-opening-clock-host-readiness-20261125-uUoWw2/result.md).

## Both ordinary workloads completed during an unstable host-clock window

The reviewed sources completed both ordinary workloads with every
expected Save and journey and zero reported cadence failures. The
Windows Stopwatch witness disagreed with WSL in five intervals around
the 1,000-employee warmup even while time sync was paused. Keep the
measured distributions on their recorded clock basis. The service
was restored and the verified disposable fixture was removed.
Both-scale elapsed-time qualification and D3 remain open.
[Ordinary result and independent elapsed coverage](../../../../.local/e1-opening-ordinary-clock-settled-20261125/result.md).

## Clock comparison after the full worker repeat

The 500-employee diagnostic completed all 2,400 measured Saves and 120
Open/Close journeys with zero cadence misses on the recorded runner
clock. The wrapper remained a diagnostic nonpass. Retained replay
matched all 15,992 invalid owner costs and isolated one invalid census
sample. An independent Windows Stopwatch probe measured 41.964 s while
WSL's adjusted monotonic clock advanced 38.071 s. The raw Linux clock
matched the Windows brackets. Preserve the browser correctness,
membership and publication receipts. Both-scale elapsed-time
qualification and D3 remain open.
[Clock comparison and replay](../../../../.local/e1-opening-observer-replay-20261124/result.md) · [Worker repeat](../../../../.local/e1-opening-worker-repeat-20261124/result.md).

The 2026-11-25 time-sync pause matched Windows in its final 42.08 s.
After the service was restored, WSL's proof clock again ran 7.65% slow.
The trial establishes a temporary host effect. Both-scale elapsed
qualification and D3 remain open.
[Time-sync trial](../../../../.local/e1-opening-clock-trial-20261125/result.md).

## Worker receipt publication under browser load

The worker variant published the failed terminal receipt after the cadence
rule stopped measurement at 36.002 s and 125 acknowledged Saves. The
first measured minute checkpoint stayed unobserved. Matching the first
30 seconds showed higher Linux pressure and Windows CPU use than the
synchronous run, with slower Saves and Opens. The cadence effect of the
publisher remains open, along with both-scale qualification and D3.
[Worker native result and custody](../../../../.local/e1-opening-worker-native-20261124/result.md).

## Worker-based receipt publication

The private runner's worker published identical retained receipt bytes
and reduced median timer delay from 62.17 to 0.93 ms in the offline
11.78 MB comparison. Median publication completion increased from 62.24
to 80.13 ms. Ordered, interrupted and failed publication were exercised.
The comparison covers an inert payload and leaves browser workload
effects, both-scale ordinary qualification and D3 open.
[Publisher result and verification](../../../../.local/e1-opening-receipt-publisher-20261124/result.md).

## Late cadence misses and synchronous publication

The late actions showed slower API responses and increased runner
time after browser readiness. Editor 0 started 405 ms late at the fifth
progress checkpoint. The offline Node check found that publication of
the retained receipt delayed a timer by about 64 ms at the median.
Historical callback time remains unmeasured. Preserve the recorded
nonpass and existing workload and timing boundaries while testing the
proof runner's periodic and failure publication paths offline.
[Late waits and offline control](../../../../.local/e1-opening-late-cadence-20261124/result.md).

## Source-matched quiet-window repeat

The 500-employee diagnostic ran 309.573 s, up from 145.320 s. At tick 25,
both workers' median Save time stayed near 0.65 s versus about 5 s in the
earlier run. The repeat stopped later on two cadence overruns near 305 s,
when Linux pressure and Windows aggregate CPU were elevated. It recorded
1,219 measured Saves and 61 journeys. Both-scale ordinary performance
and D3 remain open.
[Repeat result and custody](../../../../.local/e1-opening-quiet-host-20261124/result.md).

## Host contention at the cadence slowdown

Linux CPU pressure rose from 6.3% at tick 24 to 33.9–36.3% at tick 25.
Runnable wait rose across both Leave workers, Access, People and the
runner. Another local workload could contribute. Unrelated Linux and
Windows activity was outside the capture, and the database counters
cover the whole instance. This supports a source-matched quiet-host
diagnostic. Both-scale ordinary performance and D3 remain open.
[Host evidence](../../../../.local/e1-opening-host-contention-20261124/result.md).

## Save and Open waits across both Leave workers

At measurement tick 25, Save handler medians rose from 0.94/1.08 s to
4.86/5.04 s. Both workers had ten mapped Saves at each tick. Current
Session, combined Access context, both People calls and time outside
those envelopes increased. Two focal Opens took 5.48 and 4.49 s to reach
editable. The third took 0.93 s and followed a Close that had waited about
2 s for an earlier Save. The read-only replay identifies these intervals.
The cause of the shared slowdown and both-scale performance remain open.
[Wait attribution](../../../../.local/e1-opening-cadence-wait-attribution-20261124/result.md).

## Checkout timing and the latest cadence misses

Replaying 31 isolated checkouts placed PostgreSQL's connection receipt
and authorization logs in roughly 1 ms-wide bounds. Scaled coverage,
logging cost and the earlier backend-start timestamp remain open. The
latest three 500-employee misses retained 2.92–6.30 s of overrun when
every observed dedicated Access checkout was subtracted with other time
fixed. Continue with the Save and Open caller and owner waits.
[Offline timing screen](../../../../.local/e1-opening-connection-log-screen-20261124/result.md).

## Matching the SQL projection's added cost

Twenty balanced pairs at each of three isolated process levels
measured paired p95 overhead of 0.782 ms at 17 processes, 1.382 ms
at 26, and 1.520 ms at 33. The genuine restricted organization
outcome and membership witnesses matched in all pairs. The candidate
exceeded the approved 1 ms cap at both higher levels. Projected
workload admission, both-scale ordinary performance and D3 remain open.
[Matched calibration and custody](../../../../.local/e1-opening-matched-cost-20261124/result.md).

## Passive PostgreSQL process census under load

The guarded 500-employee attempt passed all 18 correctness checks and
480 warmup Saves. It stopped on cadence after 145.320 s of measurement,
550 acknowledged Saves and 28 mapped Open journeys. Calibrating before
warmup matched 16 PostgreSQL backend PIDs to 17 host processes. The
passive measured snapshots spanned 15–33 processes. All 146 measured
snapshots were valid. The data establishes that pre-offer process
levels alone do not cover the observed loaded window. Both-scale
ordinary performance and D3 remain open.
[Native census verification](../../../../.local/e1-opening-passive-census-safe-20261124/native-result.md).

## Scaled pre-offer checks — 2026-11-24

The guarded successor passed 55 qualified Python and seven runner
checks. Source verification passed and the seal guard refused ahead
of setup because the required representative occupancy evidence is
missing. Three read-only process-group samples confirmed passive host
observation at the pinned database. These samples leave PostgreSQL
backend counts and cost under the 500-employee workload unverified.
[Successor verification](../../../../.local/e1-opening-scaled-native-20261124/result.md).

The private clock witness passed a real Linux timer and subprocess
rehearsal. The paired SQL harness checks the nonce-bound synthetic clone,
restricted role, effective timeouts and same backend. Its tests cover
the cost decision with controlled inputs. The prospective scaled fixture
still needs live clock placement and continuity, restricted outcome
parity and a probe cost measurement before browser offers.
[Verification and continuation](../../../../.local/e1-opening-scaled-preoffer-20261124/result.md).

## Offline backend-start join — 2026-11-24

The private join passed 15 cases on both Python runtimes and retained the
true timing bounds in 512 inert examples. A blind review regression
requires one offset compatible with both host fences and the SQL clock
sample. Live shared-clock qualification, restricted SQL behavior and
observer cost remain open before the scaled diagnostic. Both-scale
ordinary performance and D3 remain open.
[Verification and scope](../../../../.local/e1-opening-scaled-witness-20261124/result.md).

## Scaled dedicated-checkout attribution — 2026-11-23

The isolated PostgreSQL control passed. The retained scaled replay
covered four instrumented cadence misses separately from the reviewed
ordinary run. In the latest miss, dedicated Access checkout across
Save and Open totaled 687.49 ms of a 689.03 ms overrun. Two earlier
instrumented misses still had 421 ms and 2.42 s beyond all observed
dedicated checkout. The reviewed ordinary run lacks matched checkout and
server observations for its two misses.

System and qualified Leave Python reproduced the same projection.
The existing Access context-setting command exceeded 8 ms in 110
of 204 measured calls, so its dispatch and return alone are often
too wide to resolve the isolated control's 4–8 ms startup shift.
The next diagnostic candidate adds a same-backend start witness with
an independently qualified clock bound. Reviewed-source both-scale
performance and D3 remain open.
[Replay, commands and next diagnostic](../../../../.local/e1-opening-scaled-witness-20261123/result.md).

## Reviewed build passed editor correctness and stopped during load — 2026-11-22

The reviewed client passed all 18 native browser checks, including persisted
Save and Close/reopen on maintained and fresh Leave. All seven restricted
HTTP checks passed. After 480 warmup saves, two cadence overruns stopped
the 500-employee workload after 39.751 seconds with 139 acknowledged saves
and seven journeys. The 1,000-employee workload stayed unstarted.
Independent custody matched 619 acknowledgements exclusively in the
retained clone and verified normal provider exit. Both-scale performance
qualification remains open for the reviewed runtime.
[Current-source native outcome](../../../../.local/e1-opening-combined-contract-final-20261122/native-outcome.md).

## First combined Access build passed both scales — 2026-11-22

Maintained and fresh Leave passed real browser Save and Close/reopen with
restricted PostgreSQL storage. The ordinary proof passed both scales. Its
500-employee Save/Open/Close p95s were 1.098/1.992/1.529 s. The
1,000-employee p95s were 1.024/2.147/1.420 s. All 5,760 acknowledgements
matched the clone and the successful fixture was removed.
[Native evidence](../../../../.local/e1-opening-combined-access-20261122/native-outcome.md).

The review tightened checks for duplicate decision IDs and malformed
timestamps, with 159 API cases per owner, 11 generation checks and the
maintained generator check passing. Scope and evidence tests verify that a
rejected decision cannot reach protected reads and Save retains the exact
manage decision ID. A separate ordinary packet binds the reviewed runtime.
[Review verification](../../../../.local/e1-opening-combined-access-20261122/review-verification.md) ·
[Corrected packet](../../../../.local/e1-opening-combined-contract-final-20261122/readiness.md).

## Combined Access decision verified at the owner and adopted locally — 2026-11-22

The actual restricted Access proof passed 24 cases at Identity 0030 and Access
0019. It witnessed read-only, both and denied scopes, committed revocation,
membership rejoin and protected read/write refusal. The scratch copy and all
four fixture Auth sessions were removed after custody verification.
[Owner outcome](../../../../.local/e1-access-own-context-owner-20261122/native/outcome.md).

Maintained and fresh Leave now perform Current Session and one combined Access
request before People. The initial adoption passed 153 API checks per owner,
60 browser-logic checks and 11 builder checks. The later runs above verified
native persistence and browser Close/reopen and exercised both-scale
qualification. Activate additive Access before Leave.
[Consumer evidence](../../../../.local/e1-leave-own-context-consumer-20261122/verification.md).

## Ordinary qualification stopped during the 500-employee measurement — 2026-11-22

The ordinary dedicated proof passed all 18 setup commands and 18 browser
correctness checks, then acknowledged all 480 warmup saves. One overrun
ended measurement after 52.751 seconds, 191 acknowledged saves and 10
Open/Close journeys. Editor 8 took 5.901 seconds for the focal action.
Its Open waited 3.168 seconds for headers and another 40 ms to reach editable
state. The 1,000-employee workload did not start.

The ordinary proof reproduced the early symptom without the private diagnostic
observers. Sparse Linux pressure reads accompany the receipt. Attribution of
service waiting, scheduling and the earlier late slowdown remains open.
All 762 source hashes matched the seal. Independent custody found all 671
acknowledgements in the clone and zero in the source. The provider exited
normally with no OOM. The failed clone, role and provider are retained.
[Native result and receipt replay](../../../../.local/e1-opening-ordinary-settled-20261122/native-outcome.md).

## Native observer diagnostic and retained attribution — 2026-11-22

The approved instrumented run acknowledged all 480 warmup saves. A missed
cadence slot stopped measurement at 94.252 seconds with 357 acknowledgements
and 18 Open/Close journeys. All 855 offered requests and 6,840 owner cost
records aligned. The focal Open took 2.433 seconds in Leave, including
7.571 ms of measured root observer writes. Linux CPU pressure rose from
10.14% in the last warmup minute to 18.40% in measurement. Eight measurement
samples exceeded the sampler's 25 ms admission budget after admission.
Independent custody found 837 acknowledgements in the clone and zero in the
source, with a normal provider exit. The clone, role and provider are retained.
[Native diagnostic](../../../../.local/e1-opening-native-observer-20261122/native-outcome.md).

Replaying the two instrumented windows and the prior ordinary cadence
attribution reproduced all timing results. The slow Opens spent most of
their browser intervals before response headers. The instrumented Opens
also spent most of that interval inside Leave. Neither instrumented run
reached the ordinary failure at ticks 59–60. The relative contributions of
service waiting, host scheduling and observer interference remain unresolved.
[Retained replay and decision](../../../../.local/e1-opening-ordinary-settled-20261122/readiness.md).

## Full-window 500-employee attribution stopped early — 2026-11-22

The approved native diagnostic passed 18 setup commands, 18 browser correctness
checks and 480 warmup saves. Two cadence overruns stopped measurement at
18.533 seconds with 54 acknowledged saves and three Open/Close journeys.
All 537 workload requests mapped, and all 488 one-second sampler observations
were present through terminal custody. Save acknowledgement p95 rose from
1.092 s in the last warmup minute to 3.811 s in the truncated measurement.
Linux CPU pressure increased from 9.16% to 23.95% over the corresponding
sampled intervals. Current Session, Access capability and People employment
request timings also increased. The earlier late window remained unobserved.
The unit records include observer overhead and cannot establish the slowdown's
cause. Independent custody verified a normal provider exit and all 534 Save
receipts confined to the retained clone. Both-scale qualification remains open.
[Native outcome](../../../../.local/e1-opening-full-window-20261122/native-outcome.md).

## Full-window 500-employee attribution prepared — 2026-11-22

Offline replay mapped 480 warmup Saves, 2,400 measured Saves and 120 rotating
Opens to owner spans and host samples in the complete synthetic control.
It also replayed the previous 372-request short diagnostic and preserved
independent evidence when the retained ordinary run stopped at two cadence
overruns. The ordinary browser receipt shows Save acknowledgement p95 rising
from 1.472 s in the first four minutes to 2.337 s at ticks 50–60. Open
click-to-headers p95 rose from 1.709 s to 2.574 s across those windows.
The retained run lacks the owner and host data needed to attribute that delay.

The longer diagnostic passed 32 Python checks on each interpreter, seven
derived runner checks and 33 ordinary Node checks including Chromium.
Three review layers' 15 findings were addressed. Verification sealed 762
ordinary source paths and 50 diagnostic or retained paths. The one-use
invocation requires explicit native authorization. Production pooling remains
deferred and both-scale qualification remains open.
[Verification](../../../../.local/e1-opening-full-window-20261122/offline-verification.md) ·
[Native proposal](../../../../.local/e1-opening-full-window-20261122/native-approval-proposal.md).

## Ordinary dedicated qualification stopped at 500 employees — 2026-11-22

The approved no-option proof exited 1 with the monotonic runner. All 18
setup commands passed. The ordinary Chromium tests and 18 browser correctness
checks passed. The 500-employee warmup acknowledged all 480 saves.
Two cadence overruns stopped measurement after 310.251 seconds, 1,220 saves
and 62 Open/Close journeys. The 1,000-employee workload did not begin.
The focal Opens took 2.424 and 2.591 seconds to reach editable state on
their document clocks. The 762 source hashes matched the sealed inventory.
The exact provider exited 0 with no OOM and was retained with the failed
clone and role. Independent SQL reconciled all 1,700 acknowledged IDs to
the clone, with zero in the source. Pooling remains deferred and both-scale
qualification remains open.
[Native result and custody](../../../../.local/e1-opening-both-scale-20261122/native-outcome.md).

## Editor 10 trace replay and ordinary proof timing — 2026-11-22

Both 372-request alignments reproduced exactly from the retained inputs.
Editor 10's pooled Open spent more time in Current Session, People and Leave's
own database work. Current Session's session-check execute grew from 20 to
88 ms and the first People connect from 46 to 134 ms. Both ordinary capability
requests improved. Host CPU pressure was higher in the two intervals around the
pooled request. The retained data localizes the delay without establishing its
cause. Production pooling remains deferred and acquisition stays held at 250 ms.
[Trace results](../../../../.local/e1-editor-open-tail-followup/20261122/findings.md).

Four synthetic wall-step cases failed against the ordinary runner preimage and
passed with the monotonic correction. Those checks now run in the ordinary
proof entry point with the cadence suite. Browser document time and session
expiry keep their existing time bases. The full workload rules are unchanged.
The prior 1,000-employee nonpass remains the current qualification evidence.
[Proof change and verification](../../../../_bmad-output/implementation-artifacts/spec-leave-ordinary-proof-monotonic-clock.md).

## Corrected paired pooling comparison completed — 2026-11-22

The post-build sampler admission check passed in both arms. Each synthetic
500-employee arm acknowledged 120 warmup and 240 measured saves, completed
all 12 Open/Close journeys and aligned 372 service requests. Ordinary Access
checkout and most browser measures improved with pooling. The slowest runner
Open increased from 2.370 s to 2.473 s, so production pooling stays deferred.
The successful cloned databases and Auth providers were removed after receipt
verification. Both-scale opening qualification remains open.
[Results and linked spans](../../../../.local/e1-access-pooling-matched-settled-20261122/native-outcome.md) ·
[Independent cleanup check](../../../../.local/e1-access-pooling-matched-settled-20261122/independent-custody.json).

## First matched pooling comparison — 2026-11-22

The 500-employee diagnostic applies the corrected monotonic runner and
one-second host sampling to both the dedicated control and the five-slot
SQLAlchemy candidate. It restores both starting copies before the first arm
and requires scope, cadence, matching public assets, trace coverage and
save receipt isolation. Clean offline startup checks exercised both Access
adapters. In the first native pair, the control passed all 240 measured saves
and 12 journeys. The candidate stopped before browser launch because its
preflight included a 34.872 ms sample taken during the frontend build.
Independent checks confirmed both stopped providers and labeled databases
were retained. All 360 acknowledged control saves were confined to its clone.
The successor applies the same 25 ms bound to a fresh ten-second window
after frontend readiness in both arms. [First result](../../../../.local/e1-access-pooling-matched-20261122/native-outcome.md) ·
[Successor verification](../../../../.local/e1-access-pooling-matched-settled-20261122/verification.md).

## Dedicated control passed with aligned host observations — 2026-11-22

The corrected 500-employee control acknowledged 120 warmup saves and 240 measured
saves, completed 12 Open/Close journeys, and missed zero cadence ticks. Measured p95
was 1.866 s for runner Open, 1.179 s for browser Save acknowledgement and 1.548 s for
runner Close. Two forward wall-clock steps occurred while all actions met cadence.
The earlier late Save slowdown did not recur. All 372 workload requests matched
service traces. Independent custody checks verified cleanup and zero new workload
receipts in the source. Both-scale qualification and pooling impact remain open.
[Native outcome and evidence](../../../../.local/e1-opening-dedicated-host-20261122-db-name/native-outcome.md).

## Dedicated-control setup failure and fixture-name repair — 2026-11-22

The allocated control name fell outside the inherited Access observer's
restricted database prefix. The single approved attempt recorded 29 setup
samples, zero browser offers and zero Open/Close journeys. It contributes no
workload timings. The successor used the verified fixture naming helper and passed an
isolated real observer startup test offline before its approved native run above.
[Run evidence](../../../../.local/e1-opening-dedicated-host-20261122/native-outcome.md) · [Successor proposal](../../../../.local/e1-opening-dedicated-host-20261122-db-name/native-approval-proposal.md).

## Short dedicated-control diagnosis — 2026-11-22

The 500-employee control committed 222 of 240 measured offers before a cadence
nonpass. The Linux journal independently corroborates five wall-clock steps
across the service traces. A step inflated one wall-clock Open reading. Browser
readiness still took 4.450 s and both cadence overruns were monotonic. Median
Leave Save time rose from 1.233 s to 4.834 s from tick 8 to tick 10. Timing alone
leaves the scheduling cause unresolved. The private runner clock correction
supplies a basis for one dedicated-control diagnostic with aligned host sampling.
Both-scale qualification remains open.
[Reconciliation](../../../../.local/e1-opening-clock-audit/20261122T121026Z/findings.md) ·
[Proof runner delivery](../../../../_bmad-output/implementation-artifacts/spec-leave-short-runner-monotonic-timing.md).

## Retained cadence diagnosis — 2026-11-15 continuation

Implementation and formal review remain complete. This continuation does not reopen
them or reset their usage marker. Frame:
`.local/e1-editor-open/20261115-cadence-followup/`; original full nonpass stays
`proof-rZosb7`. `audit_retained.py` reads the retained raw result, hashes it and
independently binds 222 completed Open journeys; its output is
`retained-cadence-attribution.json`.

| Overrun-causing action | Action ms | Save acknowledgement, browser ms | Open click to editable, browser ms | Ready receipt to final read assertion, Node ms | Missed next tick |
| --- | ---: | ---: | ---: | ---: | ---: |
| editor19 / tick99 | 6934 | 2197 | 3084 | 816 | 100 |
| editor0 / tick100 | 8194 | 2104 | 3154 | 1950 | 101 |
| editor1 / tick101 | 5003 | 2171 | 878 | 267 | 102 |

Browser HTTP headers account for 3058/3049/855 ms after the respective Open click;
body-to-ready costs 19/85/21 ms. The failed actions combine real HTTP wait with runner
delay. Browser acknowledgement-to-next-Open capture is 467/743/1191 ms. These are
clock-local, partly overlapping spans; do not sum them into action time, subtract
runner overhead from acceptance, or call all HTTP time backend processing. Fill,
Close click and individual assertion timings were not retained; the five original
service logs are empty. Service/network/host causes remain unproven. Descriptive
time bins show rising save latency within the retained run but do not isolate why.

One separate 1000-only instrumented diagnosis is declared in `diagnostic-plan.json`:
20 editors, unchanged 5-second cadence/250 ms phases, 120-second warmup and at most
600-second measurement, bounded supervisor and first-failure stop. It reuses the
failed synthetic fixture, current unchanged runtime and qualified dependencies.
Derived local drivers add service spans, process samples and runner-step/checkpoint
timestamps. Instrumentation overhead is nonzero/unmeasured, the prior 500 phase is
absent, and **no qualification credit** is possible. Original acceptance policy is
unchanged. No dependency, image, migration or runtime alteration is introduced.

Setup attempt1 stopped before browser traffic: raw provider-custody URLs use
`postgresql`, while People requires the `postgresql+psycopg` configuration used by
native provisioning. Its rejected configuration and exited People process1 remain a
nonpass. `diagnostic-attempt-1/supervisor.json` independently records 42.39 seconds,
provider exit0/noOOM, no timeout/forced termination, unchanged source hashes and all
23 original running services preserved. The corrected driver normalizes only the
URL driver. Attempt2 is the first workload attempt and is now a retained nonpass;
earlier attempts and source/plan preimages remain. Neither attempt is a qualification rerun.

Independent `audit_diagnostic.py` / `diagnostic-attribution.json` confirms attempt2:
120.166s warmup offered480 but produced465 operations/acknowledgements (15 coalesced
offers; integrity failed), then25.782s measurement offered66 with66 acknowledged
operations and three overruns. Failing actions are editor1/tick1, editor2/tick2 and
editor3/tick3; they miss next ticks2/3/4. Their saves take3930/6271/5496ms and browser
Open-to-ready6345/5706/1236ms. Runner Close takes4401/6927/7857ms. Fill is55/120/77ms;
note/choice assertions and readiness-witness work are separately recorded. These
incomplete descriptive samples supply no qualification percentiles.

Four measured opening traces each make exactly five outgoing owner calls. The two
slowest Leave server spans are6158/5546ms, with5498/4698ms in awaited current-session,
capability and employment HTTP-to-headers calls. Their remaining659/845ms is unallocated
local/body/scheduling work, **not measured SQL**. Process samples and host pressure
are retained. Read-only process metadata independently identifies CPU-heavy tests
in another repository; they remain untouched. That interference is a limitation of
this diagnostic, not proof of historical interference in `proof-rZosb7`.

`diagnostic-attempt-2/supervisor.json` closes at211.86s invocation time, independently
matching source hashes and all23original services. Every supervised child exits
normally or on requested SIGTERM; the retained provider exits0/noOOM/noDead and is
stopped. No forced termination/timeout, successful-fixture deletion or background
process is claimed. Failed diagnostics and the borrowed fixture are preserved.

Next, one distinct connection/query attribution microprobe is declared in
`db-probe-plan.json`:1000employees/20editors, unchanged cadence,30s warmup/20s offer
window,240s supervisor. It awaits identical Psycopg connect/execute calls and records
only event/timing/type fields, never SQL/parameters/results. This fills the connection
versus execute gap; it is not a full-workload repeat, a runtime fix or qualification.
Its instrumentation/host limits remain explicit. No further full run is selected
while concurrent CPU-heavy tests prevent an interpretable checkpoint.

The DB probe also has one retained setup nonpass: Directory's qualified environment
has no Psycopg. Restricting the observer to actual PostgreSQL owners corrected setup
without adding a dependency. Its first workload then completes30.001s warmup with
120offers/operations/acks and stops after19.751s measurement,62offers/operations/acks,
three completed Open/Close and one cadence overrun. `db-attribution.json` records
the safe per-trace connection/execute split. Descriptive Access ordinary capability/
context connection medians are about58/57ms; People connection median about51ms.
These waits coexist with provider, query, local and runner costs. They do not prove
pooling alone resolves the original tail, and median components must not be added.
The workload invocation is105.48s; setup nonpass30.57s. Independent terminal checks
confirm unchanged source, original23services and stopped provider exit0/noOOM/noDead,
with no timeout/forced termination. All failed artifacts remain retained.

### Historical evidence reconciliation and decision

The [existing proposed Access contract](../../../../platform/docs/architecture/contracts/access-pooling-and-own-decisions.md)
links an **already completed isolated November9 diagnostic**:
`.local/e1-cadence-diagnostic/20261109T061228Z-repair2/results.md`,
`parent-terminal-audit.json` and `tail-comparison.json`. That diagnostic already
retains connection/query/hop/runner spans and a non-reproduction at2400/120/120,
with p95save/Open/Close386.5/1009/877ms. It is explicitly unqualified. No original
incident service/CPU data exists to explain the first overrun. Its successful
exclusive resources were cleaned; no replay is needed. The current coordinator
discovered this link late, after preparing the new probes. Duplicated driver work
and known setup mistakes are recorded as factory rework, never a saving.
`historical-diagnostic-reconciliation.json` hashes these receipts.

The new probes **did write new synthetic autosaves/session refreshes to the borrowed
original fixture**. Original raw files/source receipts are unchanged, but the original
database's historical105445outcome/data observation is no longer current. Preserve
this provenance; do not claim original fixture data was byte-preserved. No rollback
or deletion was attempted. This differs from the November9 isolated-clone experiment.

Decision: stop load in this continuation; no speculative runtime correction, changed
criterion or new qualification claim. Reconcile the existing proposed Access/People
contracts and delivery proposal through BMAD readiness before implementing a new
slice. They are still proposed/draft; shared-work Q1/Q2 are unresolved. A future
ordinary checkpoint must disclose host conditions and use a frozen source; it is
not an automatic repeat-until-pass. D3 remains behind the existing performance
priority and its own readiness. Five impacts for this continuation: scaffold,
shared UI, agent context and ADR none (no runtime/generator/design change);
documentation updated with diagnostic results, provenance and current handoff.

Factory observations are separate: current root `01a1e05f-874a-7d23-9663-2034f702bf68`,
observed Sol/High metadata, explicit continuation timestamp and original-marker/report
hashes are in `continuation-segment.json`; actual plugin configuration is in
`factory-configuration.json`. The report at18:26:04Z observes71requests,
185219uncached/10544000cached input tokens and47822output tokens, with
`thread_window_only` attribution. One unlinked session is not assigned to this work.
The CLI accepts date-only windows; an invalid timestamp invocation wrote no report,
then one corrective date-only invocation succeeded. No original binding was reset.
`factory-segment-outcome.json` links the report and exact coverage: earlier same-root
reconciliation is included; subsequent reporting/final response is excluded; no
completed-turn duration is available. Four diagnostic invocations total390.30s of
setup/load/shutdown elapsed, not model time or whole delivery elapsed. Billing, human
time and whole-story cost remain unknown. See the
[factory investigation](../../../../_bmad-output/implementation-artifacts/factory-improvement-status.md).

## Why this delivery exists

D2-B's final short outcomes are mixed, including Close3436ms NONPASS and Open2993ms
PASS at12journeys. Its separately passed full1000Openp95 is2975ms. Those original results,
counts and limits remain in [D2-B evidence](e1-d2-b-evidence.md). They do not establish
stable headroom, long-term stability or current qualification for this follow-up.

The exact2993ms journey's browser HTTP bodies complete1487.8ms after click. No direct
DOM-editable timestamp was captured, so the remaining1505.2ms cannot be assigned to
backend processing or subtracted from accepted latency. The new delivery observes
browser readiness alongside existing runner time before claiming improvement.

## Code investigation

Two context-free Sol/high agents performed read-only investigation. No workload,
provider, database or source mutation was delegated.

- Editor opening currently reads the draft then mounts DraftChoices, which starts its
  own HTTP read. Bookmarked entry first loads draft-context, then prepares again for
  draft read. Each editable preparation can call People twice around Leave's timezone.
- A composed Leave endpoint can prepare once and directly read the draft/background/
  choices under the existing authorization. This removes duplicate preparation and
  initial browser choices retrieval without a database migration or People API change.
- Both People calls query employment and periods identically; wire interpretation
  differs. One-call replacement needs an explicit bounded contract because Leave's
  employment-specific timezone is needed for the effective date. Existing draft RLS
  needs employment before lookup; attribution/account fields cannot replace ownership.
- A future Access batch is feasible with one provider verification, existing restricted
  current-session reader and one Access read/manage evaluation. Those remain two short
  owner-specific database reads, not a new cross-owner privilege or common credential.
  That migration/contract scope is not included in the composition-first delivery.
- Existing options are bounded at100 with pagination and independent selected-type
  resolution. Keep the large-list exception, current strict bindings, first-choice
  provenance, explicit refresh/pagination and save independence.

## Preservation and workflow

`.local/e1-editor-open/20261108T190348Z/` retains1074source preimages, exact index bytes/hash,
canonical HEAD, full dirty status and investigation summary. Existing source/index
preservation is authorized; no new VCS permission gate is necessary. No staging, commit,
push or publication. Accepted predecessor ADRs and D2-B qualification are untouched.

BMAD freeform follow-up, `route: dispatch`, step02 concrete-spec checkpoint. Selected
implementation settings will be Sol/high, context-free; three required reviews stay at
coordinator capability. Usage begins once after approval and reports at actual completion.

## Planned verification

Observe focused acceptance failure before API/UI implementation. Verify complete opening
and whole Retry, strict DTO/scoped target/selected bindings, closed/read-only/setup and
missing-timezone variants, provenance/repair, refresh with unsaved edits and subsequent
save independence. Prove opt-in generation/adoption/recovery and predecessor preservation.

Then current maintained/fresh correctness, one declared short baseline/current/current
comparison on compatible retained provisioning and ordinary full both-scale checkpoint.
Keep unchanged loads/windows/ceilings and every result; browser-native timing supplements
runner acceptance. Audit source/assets/raw membership/failures/resources and exit/OOM.
Clean successful exclusive fixtures only after audit, retaining sources/images/preimages.
Use Linux and Windows space observations; no blanket prune or freshness qualification.

Scaffold impact: new proven opt-in layer. Shared UI: initial options integration, with
neutral promotion only if needed. Agent context: existing rules plus explicit ADR/spec
references suffice; no instruction rewrite. Documentation: owning contracts/evidence/
handoff and builder guidance. ADR impact: new0066records the accepted convention;
accepted predecessors remain unchanged. These are planned impacts, not proof.

## Implementation checkpoint — 2026-11-08

The approved implementation is underway in the preserved dirty workspace. The existing
usage marker was not restarted. BMAD coordinator owns the three reviews and final usage
report. No commit, push or publication was made.

`GET /v1/organizations/{org_id}/drafts/{draft_id}/editor` composes one current preparation,
a bounded repeatable-read Leave transaction for draft plus background scope summary,
then the existing bounded choices query using the same prepared authority. External
Access/People waits complete before the local transaction. The choices query retains its
separate owner snapshot; no cross-service/cross-transaction atomicity is claimed. Active
and discarded responses are strict distinct schemas; the active variant binds scope,
summary/revision, editability/notices and selected metadata. Existing routes stay present.

Opening through My Leave, committed start/resume and bookmarks uses this operation.
The editor receives the matching initial choices and the existing StrictMode effect
replay reuses that seed. Initial failures show whole-operation Retry. A committed start's
retry keeps its draft target and created-revision provenance without replaying start.
Later refresh/pagination retains unsaved input; save and explicit Review retain their
existing contracts. No migration, Access/People contract, pooling, permission cache,
submission or D3 behavior was added.

The new `web.leave-editor-opening.v1` layer requires `web.leave-draft-editor.v1`.
`--adopt-leave-editor-opening` permits only its exact additive file/recipe transition.
Adoption preserves all existing owner seeds, including customization; owning applications
deliberately update their preserved seeds. Existing templates remain unchanged. Managed
OpenAPI/types/schema and generated test files use their owning generation tools.

### Focused verification

All Node commands use the retained selected executable
`platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node`
(`node` below). Python uses `apps/leave/api/.venv/bin/python`. Receipts/logs remain under
`.local/e1-editor-open/20261108T190348Z/`.

| Requirement | Command / evidence | Actual result |
| --- | --- | --- |
| One preparation, complete active/closed response, selected binding, read-only/timezone, query rejection, whole failure/Retry | `python -m pytest apps/leave/api/tests/test_editor_opening.py -q` | 17 RED, then 17 GREEN; api-RED.log / api-GREEN.log |
| Bookmark one read, original committed target/provenance, initial failure, late lease, strict DTO | `node --test --test-isolation=none apps/leave/web/scripts/test-editor-opening.mjs` | 6 failures against exact isolated preimage source; GREEN included below; web-preimage-focused-RED.log |
| Existing editor/save/Review/choices behavior plus opening | `node --test --test-isolation=none apps/leave/web/scripts/test-editor-opening.mjs apps/leave/web/scripts/test-draft-editor.mjs apps/leave/web/scripts/test-drafts.mjs apps/leave/web/scripts/test-draft-input.mjs apps/leave/web/scripts/test-choices.mjs` | 50 passed; web-regression.log |
| Owner API regression | `python -m pytest apps/leave/api/tests -q` | 194 passed, 3 loopback-binding sandbox errors; api-regression.log |
| Resolve runtime sandbox errors | `python -m pytest apps/leave/api/tests/test_runtime.py -q` with loopback permission | 8 passed; all 197 distinct cases covered across these runs; api-runtime-GREEN.log |
| Browser-clock readiness, completed intent/read/scope bindings, rejection and delayed runner/read-only distinction | `node --test --test-isolation=none platform/builder-cli/scripts/leave-draft-read-observer.test.mjs` with Chromium/loopback permission | 13 passed before implementation and 13 passed with current controller; observer-GREEN.log / observer-current-GREEN.log |
| Opt-in generation, customized seeds, exact adoption, caught/killed recovery, predecessor preservation | `node --test --test-isolation=none platform/builder-cli/tests/leave-{generation,context-generation,choices-generation,drafts-generation,draft-input-generation,draft-editor-generation,editor-opening-generation}.test.mjs` (explicit paths in invocation) | 24 passed; generation-regression.log |
| Type consistency | `node node_modules/typescript/bin/tsc --noEmit -p apps/leave/web` and `-p platform/builder-cli` | passed; web-typecheck.log / builder-typecheck.log |
| Schema and maintained generation | `node platform/builder-cli/src/export-schema.ts --check`; `node platform/builder-cli/src/generate.ts --config apps/leave.scaffold.json --output apps/leave --check` | passed |
| Managed API types | `python apps/leave/api/export_openapi.py`; `node platform/api-client/src/cli.mjs --schema /home/ck/repos/innodat/agriplatform/apps/leave/api/openapi.json --output /home/ck/repos/innodat/agriplatform/apps/leave/web/src/api/generated` and `--check` | owning generator subprocess failed in sandbox; regeneration and currency check passed under escalation |

The frontend RED test file was briefly added to the terminated baseline isolated copy,
then removed; no original inventoried byte was changed. The repeat focused RED executes
from the evidence frame with its source symlink bound to the unchanged baseline copy.
The first recovery test exposed the new transition's missing recovery allowlist entry;
that entry was fixed and caught/killed recovery now passes. These were implementation
failures, retained in the logs.

### Declared comparison and consuming runs

`comparison-declaration.json` declares one sequential baseline/current/current short
comparison. The baseline is the current pre-change runtime, including its already
qualified TLS correction; it does **not** use `--short-slow-baseline` from D2-B's earlier
TLS study. `baseline-runtime-preimage-binding.json` binds 77 API/web files to the approved
preimages. `baseline-terminal-custody.json` and `baseline-terminal-harness/` retain the
four added observer/harness files; every other baseline source has its approved preimage.

Baseline `proof-aOrW0p` passed its short window with 240 saves and 12 Open/12 Close.
Coordinator audits bind all 726 sources, assets, samples/cadence, actual provider exit0
and noOOM. All 12 supplementary DOM samples bind completed same-scope intents and
successful draft/choices reads. Browser DOM p50/p95 was458/522.9ms; original runner Open
p50/p95 was509/952ms. Observer overhead is nonzero, unmeasured and included; runner
latencies are never reduced by the gap. Twelve journeys make p95/p99 maximum-sensitive.
This is short-only, `performance_qualified=false`, and supplies no stability/headroom claim.

Correctness setup attempt `proof-FhVUfi` stopped before native startup at
`maintained-types-check` with `api_client_stale`: the earlier sandboxed upstream generator
had failed. The generated output was then regenerated/check-passed through the owning
tool with escalation. This retained nonpass is a setup failure, not a workload outcome.
Current correctness/comparison/full results will be appended when terminal.

### Delivery impacts and recovery

- Scaffold: opt-in composed-opening variant, exact adoption/recovery, predecessor seed
  preservation and consuming tests in the same delivery.
- Shared UI: none. Existing neutral task/status/date controls suffice; Leave owns its
  DTOs, option binding, provenance, autosave and HTTP composition.
- Agent context: generated optional-pattern guidance references the owning contract and
  ADR-0066. No competing lifecycle or generic runtime form engine was introduced.
- Documentation: owner contract/evidence/continuation and builder usage are updated.
- ADR: platform0066 supplies the accepted convention; no accepted predecessor changed.

Release order: activate the additive API before its frontend consumer. Existing
frontend/read/context/choices clients keep their old route shapes with the new API.
Rollback the new consumer before removing an API that supports its opening route.
No migration or deployment is authorized by this work. Hosted/provider/device/full-E1
acceptance and higher-load headroom remain outside this local feature delivery.

Correctness setup attempt `proof-yo94AB` reached the new native HTTP checks and stopped
before browser execution because correctness mode has three subjects, while the new
check assumed twenty. The first correction selected the last subject and a different preceding
subject; the later full setup attempt below exposed its denied-sentinel limitation. The failed fixture remains retained with unforced shutdown and
provider exit0; no browser or workload result is inferred.

Correctness attempts `proof-xagsWn` and `proof-04mkzX` both passed the new real HTTP
opening groups, then failed the dev bookmarked-opening count with two editor GETs.
A controlled actual React/Chromium trace showed the first layout-effect microtask
executing before React's later StrictMode cleanup/replay: setup623.2ms, first dispatch
625.3ms, cleanup627.4ms, second setup627.9ms and second dispatch628.9ms. Moving only
initial opening setup into a passive effect lets cleanup/replay finish before the guarded
microtask dispatch. The subsequent trace has one dispatch after setup/cleanup/setup.
No owner App/Auth behavior or authority cache changed. Initial choice repair likewise
uses the passive selection effect, retaining current-controller/input-generation guards.
The focused actual-shell regression passes1/1. Exact traces and diagnostic source are in
the frame. Every failed attempt has a complete742-file source closure with verified
content-addressed bytes and zero missing objects (`proof-*-source-custody.json`).

Corrected maintained/fresh consumer **proof-QUU0P8 passed** (correctness only):16 browser
checks and3 grouped actual restricted-role HTTP checks. Both owner browsers prove one
bookmarked opening read and zero initial context/catalogue fetches under the real dev
StrictMode wrapper; whole Retry exposes no partial editor. Initial saved obsolete
selection repairs through ordinary autosave after reopening; refresh with independent
input/save and explicit Review keep their existing behavior. HTTP checks additionally
prove selected options outside the100-entry page, obsolete resolution without GET
mutation, current read-only/missing-timezone responses, previous read/context compatibility
and cross-employment/organization refusal. `correctness-summary.json` records exact commands,
source identities and total invocation cost. This supplies no performance qualification.

### Completed declared short comparison

All three arms retain240save/12Open/12Close samples,20fresh real issued-session
contexts,500employees/at least100000outcomes and unchanged100ms/10Mbps shaping.
Every arm passes its existing runner ceilings; every arm remains short-only with
`performance_qualified=false`. Distributions are per arm, never pooled.

| Arm | Save p50/p95/p99 ms | Runner Open p50/p95/p99 ms | Close p50/p95/p99 ms | Browser DOM Open p50/p95/p99 ms | Warmup / measured s | Total invocation s |
| --- | --- | --- | --- | --- | --- | --- |
| Pre-change baseline `proof-aOrW0p` | 330.8/427.9/461.5 | 509.0/952.0/952.0 | 857.0/868.0/868.0 | 458.0/522.9/522.9 | 30.001 / 60.037 | 139.264 |
| Current1 `proof-5DyUsz` | 362.9/502.2/562.2 | 948.0/962.0/962.0 | 875.0/890.0/890.0 | 426.0/486.6/486.6 | 30.001 / 60.039 | 137.684 |
| Current2 `proof-6nuJQE` | 393.8/519.1/606.2 | 950.0/2653.0/2653.0 | 874.0/881.0/881.0 | 444.6/538.5/538.5 | 30.001 / 60.014 | 135.923 |

Baseline has12draft reads plus12choices reads. Each current arm has12composed
editor reads with no initial context/choices waterfall. Coordinator audits match all743
inventoried current root sources between the two current arms, all five qualified
dependency identities and provider resources across all arms, and unchanged Access/People
source. A nonexecuted copied evidence document changed between the current arms; its two
exact hashes are retained in `coordinator-arm-comparison.json`. Do not claim every copied
byte was identical. All source/assets/counts/cadence and unforced exit0/noOOM audits pass.

**No consistent latency improvement was established.** Current1's supplementary DOM
readiness is modestly lower; Current2's DOM p95 is slightly higher than baseline. Runner
Open median is higher in both current arms and Current2's p95 is2653ms. The browser→Node
receipt interval difference spans−1.5..1694.5ms in Current2, versus−1.1..5.9ms baseline,
which directly witnesses delayed Node observation. Pre-click actionability and later
assertion time were not independently timestamped, so the remaining gap is unresolved.
No overhead is subtracted from accepted runner latency. These sequential small samples
do not prove stability, headroom or a general speed improvement. Full qualification
retains the original boundaries and criteria.

After the declared comparison, fresh generated owner opening cases passed6/6 separately
(`fresh-opening-GREEN.log`). The ordinary proof's existing web command consumes44prior
cases per owner; it does not include those6new cases. The maintained standalone suite
covered50. Following the strict binding patch below, those counts become7new/51total;
the fresh seven-case suite passed before the corrected full invocation.

### Strict selected binding and full setup correction

The first ordinary full attempt, `proof-LzaOO4`, stopped before browser/workload at the
new helper's initial preparation assertion. Full provisioning has21subjects: current
read/manage grants and periods apply to indexes0..19, while final index20 is a denied
sentinel. Correctness has3subjects, so selecting its last subject had accidentally
worked there. The helper now deliberately uses prepared subject1 and distinct subject0
for ownership refusal, preserving first-created browser provenance. No criteria, load,
Auth/People contract or runtime privilege changed. The failed attempt's exact743-source
closure is retained with zero missing bytes; no workload result is inferred.

A strict-opening inspection during step03 also found a contradictory response: selected
`obsolete` while the same offered page still contains that saved type. The repository's
one choices snapshot cannot produce it, but a malformed DTO could otherwise trigger
repair of a valid selection. Focused RED cases reproduced backend1failure/17passes and
frontend1failure/6passes. The new opening schema/client now reject that contradiction
without changing the prior standalone choices contract. The public opening route maps
it to a safe503 with no input disclosure. Synchronized affected checks pass19API cases,
51web cases, owner type-check, maintained regeneration, fresh7cases and unchanged
OpenAPI currency. Exact logs start `selected-binding-` and `post-patch-`.

The completed short comparison is explicitly **before this strict-binding patch**.
Its three arms are preserved and are not repeated. The corrected ordinary full invocation
uses the patched current source; its terminal result will be appended separately.

### Ordinary full checkpoint — retained nonpass

The selected Node ran `platform/builder-cli/scripts/prove-leave-draft-editor.mjs`
with no flags as **proof-rZosb7**. It ended exit1 in1750.724s. All743inventoried
sources match before/after and have exact retained content-addressed bytes. Eighteen
setup/check commands passed; the native command failed on the ordinary workload criteria.
The supervisor did not time out or request a signal. Provider exit0/attachment0,
noOOM, assets, resource identities and unforced shutdown are independently audited in
`coordinator-full-nonpass-audit.json`. No criteria changed and no repeat was run.

The500-employee window passed its original120s warmup/600s minimum measurement,
20editors,100ms/10Mbps shaping,2400save/120Open/120Close membership and2s/3s/3s p95
ceilings. Actual warmup/measurement were120.046/601.925s. Save p50/p95/p99 was
461.6/815.4/1033.2ms; runner Open1014/1782/2835ms; Close863/1413/2555ms.
Supplementary browser DOM readiness was656.1/1036.1/1188.2ms over120same-scope
journeys, each with one successful initial editor read and no initial draft/choices
waterfall (`coordinator-full-500-readiness-audit.json`). No overhead is subtracted.

The1000-employee measurement failed with three `previous_action_overran_slot` events
at ticks100–102, then `phase_workload_integrity`. The actual cadence phase receipt is
**511.501s**, with2025offers/2025acknowledgements and102Open/102Close;541.359s in
progress is a later observation, not the phase duration. Previous actions lasted
6934.1/8194.3/5003.3ms and started within9.1ms of schedule. The cause of those long
actions is not established. This shortened/incomplete window does not qualify1000
employees, regardless of its diagnostic percentiles. All102completed readiness
journeys still bind one successful same-scope editor body before DOM readiness;
those bindings do not turn the failed window into a pass. Raw observations, failures,
cadence,1700post-ack witnesses and context/read cleanup remain retained. Overall
`performance_qualified=false`; current both-scale qualification is **not obtained**.

### Post-full matrix coverage and final step03 verification

After the independent full terminal audit, only consuming test harnesses changed.
An isolated temporary type now proves explicit Refresh-after-archive repair in addition
to initial obsolete reopen. It preserves the note, clears obsolete type/mode without a
default, autosaves, then restores the prior choice. Both owner browsers execute it.

A bounded actual restricted-role regression wraps the real repository cursor only to
schedule another owner's HTTP save after the first draft row is fetched and before the
summary read. The actual route still prepares through Access/People HTTP and uses
`leave_runtime`. In each owner, forced READ COMMITTED is an expected503 negative
control for the torn opening; production REPEATABLE READ returns200 with coherent old
draft/summary revisions while a fresh HTTP read sees the newer committed revision.
Input is restored using guarded ordinary HTTP saves. No schema machinery or runtime
change was introduced; observed local durations were405.8/361.6ms and302.0/267.7ms,
within the existing2s deadline. Safe result files contain ordering/revision/timing only.

`node platform/builder-cli/scripts/prove-leave-draft-editor.mjs --correctness-only`
then passed as **proof-LLiMNK** in166.807s:19commands,44prior web cases/types/build per
owner,26native checks and18browser groups. All744sources match before/after;
`proof-LLiMNK-source-custody.json` retains every exact source byte. The parent independently
audited both snapshot503/200 sequences, assets, actual exit0/noOOM and unforced shutdown
in `coordinator-final-correctness-audit.json`. This is correctness, not performance.

The final coverage inspection also found no executed nonnull pagination cursor case.
The owning new template now supplies a focused actual choices/editor-controller and
strict-client test: valid seeded100-entry cursor, unsaved input before pagination,
newer note/type during the delayed page, autosave accepted while that page remains
pending, then a late obsolete page cannot publish over newer metadata/input.
Maintained regeneration and currency check pass. The following focused commands each
pass **8/8**, recorded in `pagination-maintained-GREEN.log` and `pagination-fresh-GREEN.log`:

```sh
node --test --test-isolation=none apps/leave/web/scripts/test-editor-opening.mjs
node --test --test-isolation=none platform/deployment/.local/e1-editor-opening-pagination/fresh/apps/leave/web/scripts/test-editor-opening.mjs
node platform/builder-cli/src/generate.ts --config apps/leave.scaffold.json --output apps/leave --check
```

The consuming proof runs44prior cases per owner; the final8new cases are separate
focused runs. Do not claim52consuming cases. The post-proof delta is exactly the new
managed test, its owning template and generation manifest; runtime sources remain
identical to the audited full/correctness freeze. Exact new bytes are retained in
`post-proof-test-only-delta.json`. No full or short arm was replayed for this test addition.

| Approved matrix row | Executed behavioral evidence |
| --- | --- |
| Open/start/resume/bookmark and provenance | API19; focused opening8; prior editor/controller cases; both actual dev StrictMode browser one-read cases |
| Outside first page/obsolete/timezone and exact input | Actual HTTP101-extra-type independent selected resolution; no GET mutation; readonly/timezone group; initial reopen plus explicit Refresh repair in both browsers |
| Required read failure and whole Retry | API failure cases; focused same-target/no-start-replay; both actual browser whole503→Retry with no partial editor |
| Denial/closed/read-only/setup/stale scope/account | API19; focused closed/late-scope cases; existing editor cases; actual current grant revocation, held prior-account reply and lifecycle browser cases |
| Refresh/pagination while edited; later independent save; Review | Both browsers save while Refresh is held; focused seeded-cursor race8th case in both owners; actual concurrent conflict/explicit Review browser case |
| Draft/background concurrent-save coherence | Actual restricted `leave_runtime` route/repository503 negative and200 positive control per owner, with real other-owner HTTP commit between local reads |
| Short/full reporting | All three declared short arms retained separately; full500pass/1000nonpass retained without replay or changed criteria |
| Scaffold and recovery | Generation24; exact additive adoption/custom seed preservation/caught+killed recovery; maintained generation currency and fresh focused8 |

### Scoped successful cleanup

After parent audits, only successful **proof-QUU0P8** and **proof-LLiMNK** provider
containers and their exact synthetic database clones were removed. Their database
logical sizes were15,595,187/15,611,571bytes; container writable layers were0bytes and
there were no attached exclusive volumes. Images, shared network, all source closures,
logs and preimages remain. Every failed fixture, including the full nonpass, and borrowed
`proof-PUfRbt`/provider393f793… remain retained. The same23original services run before
and after. `successful-fixture-cleanup.json` records exact identities and database absence;
older “stopped and retained” receipts describe historical state for these two successes.

Linux available space changed845,354,528,768→845,382,885,376bytes
(+28,356,608); Windows C free changed26,833,575,936→26,846,683,136bytes
(+13,107,200). These are separate observed changes. Removed logical resource sizes
are not measured physical reclaim; no host reclaim or trim amount is inferred.

Step03 construction/verification evidence is ready for the three parent-owned formal
BMAD reviews. Those reviews and final usage reporting remain pending. Current1000-scale
qualification, stable headroom, hosted/device/provider/full-E1 acceptance remain open;
fewer calls and one passing500window do not establish a speed improvement or stability.


### Formal BMAD reviews and final closure

All three context-free layers ran at coordinator capability against the actual session
diff. Blind hunter returned no supported findings. Edge-case hunter reported two test
cleanup defects: Chromium launch failure could leave Vite or the new DOM-readiness
HTTP server alive. Each was verified and triaged medium/patch. Verification-gap reported
a medium/patch regression gap: a64KiB client-cap mutation passed52focused cases while
rejecting a valid82857-byte Unicode composed response. Each finding has its own row in
the delivery spec; no findings were dropped or merged. No intent/spec loopback occurred.

The retained implementer fixed both launch/close cleanup paths using nested finally,
and added maximum-Unicode composed-response and exact196608/196609-byte boundary
tests through the owning template and managed regeneration. Application runtime is
unchanged from the full/correctness freeze. The final maintained and fresh opening
suites each pass **10/10** (`review-fixes-maintained-opening.log` and
`review-fixes-fresh-opening.log`); earlier8-case counts above are historical checkpoints.
The consuming proof still runs44prior cases per owner, not54in one consuming command.

Parent verification ran these exact commands with the retained selected Node:

```sh
node --import ./.local/e1-editor-open/20261108T190348Z/coordinator-force-chromium-failure.mjs --test --test-isolation=none --test-name-pattern 'actual React StrictMode|actual Chromium DOM readiness' platform/builder-cli/tests/leave-editor-opening-shell.test.mjs platform/builder-cli/scripts/leave-draft-read-observer.test.mjs
node --test --test-isolation=none platform/builder-cli/tests/leave-editor-opening-shell.test.mjs platform/builder-cli/scripts/leave-draft-read-observer.test.mjs apps/leave/web/scripts/test-editor-opening.mjs
node platform/builder-cli/src/generate.ts --config apps/leave.scaffold.json --output apps/leave --check
```

The first is intentional launch-failure injection: both selected tests fail with the
synthetic error and the process exits1 normally in0.365s, proving no live Vite/server
handle keeps it open. It is expected fault evidence, not a failed feature check. The
normal affected suites pass24/24 with zero skips; generation currency passes. Exact
arguments, exits, times and log hashes are in `coordinator-review-fixes-verification.json`.
`review-fixes-results.json` retains every changed test/manifest byte; review records and
the isolated mutation probe are retained. No completed short/full workload was replayed.

All frozen matrix rows have executed coverage in `coordinator-matrix-final-audit.json`.
Independent cleanup preservation verifies the two successful provider containers absent,
the failed full provider retained, all23original services unchanged, and original HEAD
and index bytes preserved. No staging, commit, push or publication occurred.

This closes the local implementation/review item, **not current both-scale performance
qualification**. The1000nonpass remains unresolved, its cause unestablished, and no
consistent speed improvement or stable headroom is claimed. Hosted/provider/device and
full-E1 acceptance remain outside this delivery. The original usage begin marker remains
unchanged; final usage observation is recorded at completion with cross-thread
attribution limits, not acceptance or billing evidence.
