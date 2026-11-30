---
title: 'E1-CONTENT-READ: Enforce ownership and stream fixed private content'
type: feature
created: '2026-10-27'
status: done
route: dispatch
baseline_commit: 02ffd98c7568158be50b8ed3c2f86d0488ef0c52
review_loop_iteration: 2
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
  - '{project-root}/platform/docs/architecture/contracts/content-ownership-and-authenticated-read.md'
  - '{project-root}/platform/docs/architecture/contracts/content-association-and-reclamation.md'
---

<frozen-after-approval reason="approved consolidated Content scope; user authorized autonomous next delivery">

## Intent

Enforce Content's single application/resource ownership and stream exact finalized private
bytes to authorized application servers, without storage read links or duplicated end-user
authorization. Preserve existing identities/history and safe upload/finalization behavior.

## Boundaries & Constraints

Always enforce typed application/organization/account variants in PostgreSQL, current
service app/operation policy, durable executor versus asserted initiator attribution,
immutable verified publication, bounded transfer and controlled release recovery.
Never add browser cookies, PtS cutover, Leave attachments/cleanup workers, public Content
routing, arbitrary provider URLs, broad user-permission checks, live adoption or commits.
Keep historical migrations unchanged and unrelated work intact. Root alone owns isolated
native/provider fixtures, release/image proof and evidence. No production activation.

## I/O & Edge-Case Matrix

| Scenario | Result |
| --- | --- |
| Exact service/app/scope + ready content | GET/HEAD/private byte stream; no provider locator/token |
| Wrong caller/app/scope or unsupported operation | Safe typed denial before metadata/provider access |
| Application/account without organization | Valid closed owner variant; no synthetic organization |
| Same digest, foreign owner | Distinct identity; no foreign deduplication or existence leak |
| Full/single bounded/open/suffix range | Exact200/206; strong validator; correct length/Content-Range |
| Unsatisfiable/multiple/malformed range | Authorized416 or typed400, no unauthorized size disclosure |
| If-Range mismatch | Full200 same representation; HEAD authorized with no body |
| Upload replay/concurrent finalizers | Attempt-unique verified candidate, one immutable publication |
| Provider failure/cancellation/capacity | Safe pre-header503/429; post-start incomplete abort; close resources |
| Explicit legacy adoption | Preserve ID, original event scope/actor and associations; reject unknown/collision/mismatch |

</frozen-after-approval>

## Code Map

Authority: epics CONTENT-READ criteria3909–3995 and accepted ADR0064 adoption supersede
historical candidate labels. Owning contracts in context select transport/provider bounds.
Existing `services/content-service/main.py` has org-only v1 upload/finalize and obsolete
signed-read/Access-v1 flow. `provider.py` owns S3 signing/sealing; old schema0001–0004
stores composite org/text ID, active hash uniqueness, immutable events and failed identities.
`recover_failed.py` retains interrupted old finalization. Preserve those tables/history;
new typed owner storage sits alongside, with explicit adoption mapping. Old upload routes
stay compatible; v1 signed-read route must fail closed pending PTS-ADOPT. Old PtS document
journeys are gated already; no claim their old signed-link assertions still apply.
`apps/pts/tests/test_services.py` contains retained upload/finalize characterization and
old read assertions. New owner tests belong under `services/content-service/tests/`.
Existing platform scaffold `owned_migration.py` proves the small conventional migration
transaction pattern; use local owner copy without recursive catalogue whitelists.

## Tasks & Acceptance

- [x] `tests/test_owned_content.py`, `test_streaming.py`, `test_adoption.py` under owner -- observe failing acceptance first; preserve legacy upload/finalize characterization; cover matrix plus deadlines/cleanup and exact typed errors.
- [x] `migrations/versions/0005_owned_content.py`, `migrations/env.py`, `database-tools/owned_migration.py` -- additive ownership/publication/event/mapping tables; exact scope checks, scoped dedup, forced RLS and alternate-write immutability. Restricted content_runtime owns no schema/ledger and cannot reassign owner or verified bytes. Migration owner performs explicit adoption; no runtime adoption. Use ordinary controlled upgrade, lock/timeouts and safe failures.
- [x] `contracts.py`, `service_policy.py`, `repository.py`, `owned_api.py`, `main.py` -- closed v2 metadata/creation/finalize and GET/HEAD routes. Policy from mode0600 server configuration maps distinct key to fixed app, executor actor UUID, operations and permitted scope kinds; exact comparisons, no prefixes/selector authority. Bound asserted initiator separately; no Identity/Auth administration keys. Reset complete transaction-local context; provider waits outside SQL. Disable legacy signed-read output safely while retaining v1 uploads.
- [x] `provider.py`, `streaming.py` -- retain900s staging-only PUT; unique sealed candidate per finalization claim, verify actual length/SHA256/media signature before atomic publication; ready retries resolve published locator. Persist provider bucket/key/version/ETag binding; reads conditional against that representation. No candidate overwrite/reuse. Reconcile failed publication without another writer. Support S3 first; unqualified providers stay disabled, with Azure/expiry/cleanup full gates explicitly later E4 work.
- [x] `streaming.py`, `client.py` -- typed server HTTP client and bounded1MiB streaming/backpressure. GET/HEAD/single range, strong ETag/If-Range, safe type/disposition/length/range/no-store headers; HTML/SVG never inline.5s connect/30s upstream idle/900s total,16 active streams/instance and2 per asserted verified account, safe429 Retry-After. Release permits on HEAD/preflight failure/disconnect; never append JSON or retry bytes after start. Record requested/started/completed/failed observations honestly without sensitive payloads or long DB locks.
- [x] `adoption.py`, `CURRENT-CONTENT.md`, deployment owner configuration -- explicit closed manifest of selected source tuples, expected bytes/type, app/resource owner and source associations; inventory IDs globally, reject duplicate/unknown mappings and changes. Preserve original legacy tables/events/association references, exact content ID through mapping; verify sealed bytes and publish fixed candidate outside locks, then atomic adoption evidence. Document planned maintenance and previous/non-enforcing consumer gates. No blanket org-to-PtS mapping.

Acceptance: Given root-prepared real PostgreSQL/S3-compatible fixtures, when actual
restricted HTTP/client and clean/adopt/mismatch/failure/retry run, then exact bytes,
owner isolation, replay safety and recovery are proved. Given128MiB at1MiB/s and slow,
failed or cancelled consumers, then measured memory stays bounded and incomplete transfer
is detectable. Browser/gateway/PtS integration remains its explicit downstream delivery.

## Implementation Notes

No unresolved product choice; engineering selects additive side-by-side storage and explicit
manifest adoption. Root captured pre-edit source under .local/leave-content-read-20261027.
Root owns Python3.15 lock/toolchain packaging, native provider preparation, independent
release/adoption evidence and final reports; child owns business sources/tests/runbook.
Use existing shared patterns; promote only actually proven neutral helpers, no unused
framework. Shared UI/agent-context/accepted ADRs unchanged; owner documentation updated.

## Engineering review loop 1 — 2026-10-27

B1/B5/B8 are non-frozen engineering gaps; product scope is unchanged. Re-derive only
these deficient engineering portions. KEEP all positive owner/RLS/publication/streaming,
legacy upload characterization, fixed-byte native evidence and fixture state. Do not
restore whole files or revert unrelated/prior delivery. Root retains the pre-repair
sources privately; the incomplete recovery function is removed for re-derivation.

- B1: `platform/deployment/host-release.py` must reject a release containing Content
  and the current legacy PtS reader before any pulls, migrations or activation, even
  with a valid service policy. Use an explicit build-time consumer contract declaration
  in the PtS manifest (`content_read_contract: owned-private-stream-v2`). The current
  PtS manifest MUST NOT claim it: PTS-ADOPT earns it with actual coordinated consumer,
  browser and maintenance proof. Missing/old/unknown declarations block; no env boolean
  bypass. Test the actual current manifests fail and synthetic compatible manifests
  reach the existing policy/migration guards. Document maintenance/stopped old consumers,
  previous-version compatibility and forward recovery without activating production.
- B5: `adoption.py` gets a migration-only terminal recovery operation for an exact
  identity/claim after the executor is stopped. Require explicit stopped-executor
  confirmation, executor UUID, operation UUID and a canonical evidence SHA256 binding
  the operator's retained inventory. Allowed outcomes: verify/publish the same candidate
  or mark still-finalizing exact claim failed atomically with an immutable event whose
  fixed event type carries the evidence digest; retain old identity/claim/candidate and
  all history. Failure is explicit, never automatic after an outage. No pending reset,
  recopy, reclaim, ready mutation or runtime authority. An exact operation/evidence retry
  resolves; changed evidence/claim conflicts. Prove rollback on event failure and actual
  runtime denial, migrator success, dedup replacement and old-identity nonpublication.
  Add a closed operator CLI alongside adoption, not a runtime endpoint. Reconcile must
  retain existing same-candidate semantics. Provider waits remain outside SQL locks.
- B8: `diagnostics.py`, `owned_api.py`, `streaming.py` and runtime packaging retain
  minimal structured operational events: fixed service/action/error category/outcome,
  duration and operation UUID; content UUID only for authorized work. Emit selected
  events for provider construction/preflight/transfer/cancellation/teardown and audit
  failure, including when the audit database is unavailable. Dedicated Content logger
  must emit under critical-only Uvicorn without third-party/raw exception logging.
  Never include raw exceptions, provider locators/URLs, policy keys, headers, payloads
  or account/actor fields. Business audit remains separate. Inject sensitive sentinels
  into these failure paths and inspect actual captured records. Document restricted
  operator access and bounded operational retention before eventual release.

Implementation agent owns B1/B5/B8 and recorded B2/B3/B4/B6/B7/E1/E2/V1/V2 repairs,
focused failing-first tests, generated OpenAPI and owner runbook. Inspect source first.
B3/B7 cover BOTH host/runtime parsers with shared malformed documents, nonblocking
regular-descriptor validation, duplicate keys, bounded bytes and safe canonical errors.
B6 declares existing service key, paired initiator, operation and range headers without
new browser authority. E2 requires actual ASGI2.3 cancellation at the final send; normal
return alone is not completion. V1 checks actual prepare bytes/headers/If-Range; V2 uses
actual asynchronous S3 signing with intercepted transport and version/conditional range.
Root owns B9 retained native HTTP/race/large/container proof drivers and qualifier guard
repairs, frozen packaging/image/native verification, final evidence and delivery tracking.
Do not edit root-owned qualifier/drivers, shared CI or delivery evidence in the child.

Given each recorded defect, when its focused regression runs before the repair, then
observe failure and retain exact commands/results. Given repaired owner/release code,
when focused and native proofs rerun, then retain actual results without claiming old
image evidence binds changed sources. Do not advance DISCOVERY before review closure.

## Engineering review loop 2 — HEAD errors and final-send observations

All three loop1 review layers have reported. Each of six findings is logged separately;
L1-B1/L1-E2 share the premature-HEAD-completion defect. The verification findings are
accepted as filed. L1-E1 needs a non-frozen wire-contract repair; product scope stays.

KEEP every working ownership/policy/immutable publication/recovery/range/GET disconnect
behavior, release gate, restricted attribution and prior native evidence. Retain previous
source bytes privately. Re-derive only the deficient HEAD response/error projection;
never restore whole files or touch unrelated changes/fixture data.

- `main.py`, `streaming.py`, `client.py`, `owned_api.py`, `openapi.json`: v2 error
  responses carry `X-Content-Error-ID` equal to the existing JSON error_id, with private
  no-store. HEAD sends no error body and the server client reads this header, preserving
  status/typed identifier. Missing/malformed identifiers safely become invalid_response;
  GET continues using existing JSON. No status-to-English mapping, extra request or
  provider authority. Generate OpenAPI with this safe error header for existing statuses,
  including routing404/405; preserve Allow and existing safe retry/range headers.
- `streaming.py`: authorized HEAD records requested/started before returning, but
  completed only after a successful terminal ASGI body send. Send failure/cancellation
  records failed, releases permits exactly once and never opens provider bytes. Cover
  actual response invocation for success/OSError/CancelledError, and retained GET cases.
- `tests/qualify_transport.py`: distinct configured executor, asserted initiator actor
  and account for HTTP read probes. A restricted migration connection inspects persisted
  requested/started/completed read events for actual content and exact operation UUID;
  require exact attribution, not count/names alone. No new runtime SELECT grants.
- `tests/qualify_transport.py`: after disconnect, reacquire two simultaneous streams for
  each affected account and all16global streams using those same account identities;
  keep streams genuinely open, assert excess429, and retain counts. Recheck full batches
  after initial disconnect, rather than claiming full recovery from a HEAD. Bound waits,
  close each proof context in finally, preserve partial inventories. This verifies existing
  limits; it does not add an administration route or capacity implementation.

Given each demonstrated defect, when its focused regression executes before a fix,
then it fails; after rederivation it passes. Given changed frozen runtime and enhanced
native qualification, when actual HTTP/attribution/head/full-reacquisition and128MiB
proofs run on the new image, then bind source/image results and retain previous evidence.
No migration changes are needed. Scaffold/shared UI/agent context/ADRs unchanged;
owner docs/generated HTTP contract/evidence updated. Inline implementation is used
because all current agent slots remain occupied; actual coordinator/model usage unknown.

## Spec Change Log

- 2026-10-27, loop 1, B1/B5/B8: added exact consumer activation gate, stopped-executor
  terminal recovery and selected operational diagnostic contracts above. Avoid legacy
  PtS breakage on host activation, permanently blocked scoped dedup and silent transfer/
  audit failures. KEEP: typed ownership, restricted SQL, immutable verified publication,
  fixed/ranged bytes, same-candidate recovery, attribution, legacy upload compatibility,
  existing native proof and unrelated working tree/fixture data. No frozen edit.

- 2026-10-27, loop2, L1-E1: selected safe X-Content-Error-ID for bodyless HEAD errors,
  synchronized server/client/OpenAPI and final-send observation semantics. Avoid losing
  typed errors or claiming unsent HEAD success. KEEP all positive loop1 behavior and
  evidence; requalify affected runtime/image and strengthen attribution/capacity proofs.

## Review Triage Log

| ID | Layer | Verdict / route | Evidence and required work |
| --- | --- | --- | --- |
| B1 | Blind | high / bad_spec | Unchanged PtS ContentClient still calls v1 signed-read; Content now returns410. Current Access already gates that journey, but host activation has no enforced coordinated Content/PtS cutover gate once the new policy is configured. Add an explicit release activation gate/maintenance contract before allowing this combination. Preserve fail-closed v1 and later PTS-ADOPT scope. |
| B2 | Blind | medium / patch | `ServicePolicy.authorize` compares arbitrary header strings with `compare_digest`; non-ASCII input raises TypeError. Return canonical403 and test malformed headers. |
| B3 | Blind | medium / patch | Runtime and host policy loaders open blocking before fstat. A FIFO can hang request/preflight. Use nonblocking descriptor open and reject special files; retain0600/UID/nonlink checks. |
| B4 | Blind | medium / patch | `provider()` executes outside streaming.prepare's protected block. Construction/config failures bypass canonical503. Catch initialization failure at the owning route and test it. |
| B5 | Blind | medium / bad_spec | A missing/bad candidate leaves finalizing forever; reconcile only publishes valid candidates. Schema permits migration-owner terminal failed, but no controlled operation documents/records this path, so scoped dedup blocks replacement. Define stopped-executor terminal-failure recovery with retained evidence, then implement/prove it. |
| B6 | Blind | medium / patch | Owning OpenAPI declares response DTOs/errors but request-accessed key/initiator/operation/Range/If-Range headers are absent. Declare existing authentication/header inputs and regenerate; no new browser authority. |
| B7 | Blind | medium / patch | Host parser rejects duplicate JSON keys and >1MiB; runtime parser does neither. Match closed bounded parsing and test both against shared malformed cases. |
| B8 | Blind | medium / bad_spec | Critical-only Uvicorn plus swallowed transfer/audit exceptions can lose operational diagnostics, especially when audit writes fail. Define minimal selected diagnostic IDs/operation references per ADR0023; never log provider URLs, credentials, payloads or raw exceptions. |
| B9 | Blind | medium / patch | Only SQL/adoption qualifier is retained publicly. Actual HTTP/race/large/container drivers are private. Retain credential-free repeatable proof drivers with explicit bound inputs and durable inventories. |
| B10 | Blind | low / patch, resolved | Review-time documentation promised a final result still pending. Checkpoint combined run is now recorded; do not claim acceptance while substantive findings remain. |
| B11 | Blind | medium / patch, resolved | Review capture's large proof predated explicit deadline check. Final frozen image subsequently passed128MiB in129.285s with8,556,544-byte RSS growth, both limits and18 cancellation recoveries. Updated machine evidence binds that image. |
| E1 | Edge | medium / patch | Same reachable non-ASCII header defect as B2. Keep this row separately; one root-cause fix covers both. |
| E2 | Edge | medium / patch | ASGI2.3 disconnect may make StreamingResponse return normally after verified final chunk is cancelled; ManagedStream sets completed=True. Observe successful terminal body send rather than normal return; add actual ASGI2.3 disconnect regression. |
| V1 | Verification | medium / patch | Retained range tests call parser; every prepare execution is headerless GET. Add matching/mismatching If-Range and exact bytes/status/length/Content-Range through prepare. Native private proof passed, but normal-suite regression protection is missing. |
| V2 | Verification | medium / patch | Production uses open_fixed_async; retained provider tests only call synchronous open_fixed and fake async adapter. Execute actual async signing/request path with intercepted HTTP transport, checking If-Match, Range and selected VersionId. |

| L1-B1 | Blind | medium / patch | HEAD cleanup(True) runs inside prepare before any ASGI send. A send failure retains read_completed. Defer completion/permit release through terminal send; same root as L1-E2. |
| L1-B2 | Blind | medium / patch | Main registers FastAPI HTTPException only; Starlette routing404/405 bypass canonical v2 errors. Register the base handler and retain Allow/safe retry headers. |
| L1-E1 | Edge | medium / bad_spec | HEAD error bodies are absent, but ContentClient always parses JSON; actual409 not-ready becomes invalid_response. Define the missing bodyless error carrier and rederive producer/client/OpenAPI together. |
| L1-E2 | Edge | medium / patch | HEAD send failure after prepare cannot revoke the already-recorded completion. Individually confirmed; group with L1-B1 only after this verdict. |
| L1-V1 | Verification | medium / patch | Pre-verified regression gap: read observations may drop asserted actor/account without any retained native assertion failing. Add actual SQL attribution checks with executor distinct from initiator and exact operation UUID. |
| L1-V2 | Verification | medium / patch | Pre-verified broken qualification: a single successful HEAD does not prove16global/two-per-account permits recovered. Reopen full held capacity with the same affected accounts and prove limits/recovery. |


| L2-E1 | Edge | medium / patch | Verified the chunk-generator timeout exits before GET terminal send and HEAD has no response-send timeout. A stalled terminal/HEAD send holds capacity beyond the existing total deadline. Bound the response call by the same existing deadline, preserving cleanup and failed observation; no public surface or new state. |
| L2-E2 | Edge | medium / patch | Actual app/BaseHTTPMiddleware plus real run_in_threadpool and failed downstream HEAD body send produces requested/started only, despite available fake audit storage and released permit. Middleware's cancelled scope interrupts unshielded terminal audit dispatch. Shield the existing bounded cleanup/observation from outer cancellation, retaining audit timeout. |
| L2-V1 | Verification | medium / patch | Pre-verified regression gap: removal of provider ETag/version/Content-Range rejection leaves all58 relevant tests passing. Add mismatched ETag, selected version wrong/missing and range cases through prepare/ASGI; require canonical503, no binary bytes, upstream closure and released/reacquirable capacity. |


Resumed after completed research and installed lightweight overrides; not accepted or complete. See
[review checkpoint](e1-content-read-review-checkpoint.md) for current review-gate state, root
observations and fixture custody; the requested research is complete.

## Verification

Failing-first targeted owner tests, then owner suite plus affected PtS upload/finalize and
release checks. Use owner-local frozen Python3.15/uv baseline with boto3 explicitly pinned;
root prepares environment. Root exports OpenAPI/generated contracts if produced; never
hand-edit generated files. Actual PostgreSQL permissions, S3 sealed replay/ranges and
128MiB throttled memory/cancellation qualification are required. Both composers, migration
failure blocks activation, explicit recovery and hardened frozen image complete delivery.

## Acceptance evidence before independent review

Initial implementation exists; review reopened tests, API, transport and recovery tasks.
Native final-source clean/previous/failure/retry plus SQL and
inventory adoption passed; actual S3 HTTP/ranges, eight-way race, atomic failure and
same-candidate recovery passed. Legacy characterization passed two retained tests.
Throttled128MiB passed with9,412,608-byte RSS growth and18 cancellation recoveries.
Frozen image passed actual UID65532 policy mount, typed errors/reads and shared offline
smoke. Source-bound evidence: [Content verification](../../apps/leave/docs/testing/e1-content-read-evidence.md).

Matrix rows map respectively to native HTTP/container; policy HTTP unit/native denials;
closed-owner unit/native SQL; scoped-digest native SQL; range unit/native HTTP; range
unit/native HTTP plus pre-provider denial tests; native If-Range/HEAD; native race/replay;
transport failure/cancel/deadline unit and native limits/recovery; inventory unit/native
adoption. Every named suite ran and passed. Final frozen image large transfer also passed:129.285s,8,556,544-byte RSS growth.
Combined checkpoint suite:88passed,49subtests. Pending review fixes prevent acceptance.


## Loop 1 implementation and verification

B1/B5/B8 engineering loopback re-derived exact consumer activation gating, strict
stopped-executor terminal recovery and selected safe diagnostic observations. Recorded
B2/B3/B4/B6/B7/E1/E2/V1/V2 patches and root-owned B9/qualifier repairs implemented.
Every original matrix row has actual passing unit/native proof; current-image bytes,
limits, cancellation and controlled recovery passed. [Loop1 verification](../../apps/leave/docs/testing/e1-content-read-evidence.md)
retains traceability, exact commands and [machine results](../../apps/leave/docs/testing/evidence/e1-content-read-review-loop-1-20261027.json).
Independent loop1 review completed with six findings; engineering loop2 below repairs them. No acceptance claim yet.

135tests/49subtests passed in3.68s in the complete affected suite; final guard suite
11passed (overlapping counts). Real SQL/adoption/HTTP/race/terminal-recovery/legacy and
hardened container proofs passed. Frozen image128MiB:129.358s,7,639,040-byte RSS growth,
18cancelled streams with capacity recovery. Source/image hashes bind new evidence;
prior image evidence is historical. Shared CI clean-checkout owner-packaging handoff
remains an explicit PTS-ADOPT coordinated activation prerequisite; no automated-build
claim. No new accepted ADR, UI or agent-context changes. No commit/live adoption/activation.

Model trial: delegated implementation selected gpt-6.1-sol/high; actual model exposure,
coordinator client selection, usage and model/build/provider timing unavailable. One
capacity interruption and one same-model retry. Tests/source and actual native results
were read by root; no model report alone establishes acceptance.


Historical loop1 gate: all three layers have now reported and six findings were
individually triaged above. The user's verification findings closed that external gate.
The standalone loop1 packet is historical. CONTENT-READ remains in-review pending
independent loop2 review after its engineering contract repair; DISCOVERY is backlog.


Loop2 qualifier timing: the original10s total batch-admission budget expired after
three successful200 preflights of3.1–4.1s each, with no429 in that sequence. Preserve
this failed diagnostic/journal. The final qualifier budgets30s per serial upstream
preflight plus10s batch overhead (maximum490s for16), within each held stream's900s
ceiling. Per-request read timeout is30s, matching the existing upstream preflight bound.
All16/two-account assertions remain unchanged; permanent one-permit leakage still fails
the oracle. Transfer metrics are journaled before capacity proof so partial failures
retain measured bytes/RSS instead of losing their observations.


## Loop2 verified implementation

All six loop1 findings have implemented repairs and verification. HEAD completes at
terminal send; routing404/405 are canonical; bodyless typed IDs use the synchronized
safe header. Actual GET/HEAD audit rows preserve distinct executor/initiator/account/
operation. Full same-account native capacity reacquisition succeeds, with excess429.
152 tests/49 subtests passed in16.39s; the final changed native oracle suite passed9.
A native URL handoff defect was caught/fixed with a failing regression; the initial
batch timing bound was corrected only after measured successful-admission evidence.
No expected capacity/byte/attribution outcome was relaxed.

New image sha256:52139db51fd3f1cde1ac80fdea74af9fdac40fda5ae4cee9a5a4710008cbbb0e:
128MiB/131.978s,4,096-byte RSS growth on the warmed process, correct SHA256,36closed
streams, two original account slots and16global slots reacquired using the same eight
accounts. Both composers, manifest check, owner packaging/in-image verification and
network-disabled Content smoke pass. Unchanged SQL/provider/adoption/recovery proofs
are retained explicitly; changed HTTP/client/streaming is requalified on the new image.
[Current evidence](../../apps/leave/docs/testing/e1-content-read-evidence.md) and
[machine results](../../apps/leave/docs/testing/evidence/e1-content-read-review-loop-2-20261027.json).
Historical pre-patch gate: independent loop2 review was still required. It is now closed below. No commits/activation.

Trial observation: inline coordinator fallback because no child slots available;
actual model, usage, headroom and model-vs-provider/build timing unknown. No model
retry this loop. Native failed attempts retained separately from model observations.

## Loop2 review routing

All three independent layers reported before triage. Blind found no supported defect;
edge returned two separately verified defects; verification filed one pre-verified gap.
Each finding has its own verdict above. The three root causes remain separate and route
to patch: existing total response deadline, bounded cancellation cleanup, and tests of
existing provider identity/range rejection. No loop counter increment or scope change.
Implementation agent was re-engaged; focused and full verification plus fresh image/native proof completed below.

## CONTENT-READ closure — loop2 patches, 2026-10-27

All three loop2 layers completed before triage. L2-E1/E2/V1 were individually graded
medium/patch; all are repaired and verified, none deferred. The existing absolute
deadline now covers GET terminal and HEAD sends. Bounded teardown/terminal audit is
shielded from middleware cancellation. Provider ETag/version/range mismatch regressions
require canonical503 before binary reads, upstream closure and recovered capacity.
Removing each corresponding guard in memory causes the new assertions to fail.

Focused red:3 failed/4 passed in2.14s; green:7 passed in1.94s with actual middleware/
threadpool outside the sandbox. Full affected verification:159 tests and49 subtests
passed in9.56s. Both composers and release manifest check passed. Root inspected the
runtime/test delta and actual results. Fresh offline bundle/archive and in-image
verification, hardened-container HTTP/SQL attribution and network-disabled smoke pass.

Final image `sha256:2d65363ab546534f9d4407ab7cb833fa826be1098830050c6306161611d60518`
transferred134,217,728 bytes in131.572s, correct digest,7,528,448-byte RSS growth.
All16global slots and both slots per affected account were reacquired with the same
eight accounts after disconnects;36streams closed and excess remained429.
[Final verification](../../apps/leave/docs/testing/e1-content-read-evidence.md) and
[source-bound machine evidence](../../apps/leave/docs/testing/evidence/e1-content-read-review-loop-2-patches-20261027.json)
retain exact results. Unchanged SQL/provider/adoption/recovery evidence remains explicitly
source-bound, not falsely rerun. All bound fixtures stopped normally; state retained.

Status done; repository delivery tracker remains review under the approved epic review
gate. DISCOVERY may now proceed in the approved sequence. Existing Content no-commit,
production/live-adoption restrictions remain; no commit or activation occurred. No new
accepted ADR, scaffold, shared UI or agent-context change. Shared CI owner-packaging
handoff and coordinated PtS/browser/session cutover remain explicit PTS-ADOPT gates.

Patch implementation re-engaged the original selected gpt-6.1-sol/high agent; actual
model/usage unknown. Child tool approval waited360.8s before coordinator interruption;
root ran the valid focused red/green. This was no new user cancellation or model retry.
