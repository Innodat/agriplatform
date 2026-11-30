# Access pooling, neutral helpers and combined own decisions

**Status:** Proposed, 2026-11-10; concrete follow-up to retained evidence.
**Authority:** platform ADR-0014/0020/0021/0022/0023/0031/0053 and existing
application admission and Identity/Access execution contracts. This does not
change grant ownership or authorize deployment/customer grants.

## Measured target and limits

Retained diagnostic `.local/e1-cadence-diagnostic/20261109T061228Z-repair2/`
contains 2400 measured saves and120 Opens. Median Leave ASGI save/Open durations
were281/323ms; median per-request shared-call fractions78%/80%. Ordinary Access
capability/context connection setup cost a median34/47ms per save/Open. These
are observations from one diagnostic, not guaranteed savings or the original
incident's cause. No cross-clock subtraction or nested-span addition establishes
a residual. The original full nonpass and all qualification flags remain unchanged.

### Short pooling comparison — proposed 2026-11-22

Use one non-production comparison to decide whether standard pooling merits further
Leave work. The control is the current dedicated adapter. The candidate uses the
existing `create_app(capability_db=...)` seam and one standard SQLAlchemy async engine
for ordinary Access. Start with five connections, zero overflow and the proposed
250 ms queue timeout. Both arms use the same pinned driver/runtime, restricted login,
transaction-local authorization, SQL and outer request deadline. The existing B0
exit-cleanup nonpass still applies to any integration decision. The short trial measures
normal work through the existing boundary. It provides no proof of cold end-to-end
acquisition or bounded fault cleanup. [Factory seam](../../../../services/access/main.py#L23) ·
[Transaction boundary](../../../../services/access/database.py#L8) ·
[Retained dependency and B0 result](../../../../_bmad-output/implementation-artifacts/spec-access-pool-feasibility.md#b0-native-outcome--2026-11-16).

Use the existing 500-employee short browser workload for one control arm followed
by one candidate arm. Each uses 20 editors, 30 seconds of warmup, 60 seconds of
measurement, 240 measured save offers and at least 12 measured Open and Close journeys.
Use identical cadence, shaping, fixed service topology, browser assets and instrumentation.
Give each arm an independently restored copy of the same synthetic starting state and
fresh fixture sessions. Use the retained source-bound clone and custody mechanisms and
the selected qualified runtime. Keep the original 1,000-employee failure and full
both-scale acceptance criteria. [Existing short policy](../../../../platform/builder-cli/scripts/leave-draft-proof-policy.mjs#L22) ·
[Retained clone evidence](../../../../.local/e1-cadence-diagnostic/20261109T061228Z-repair2/results.md) ·
[Full acceptance](../../../../apps/leave/docs/architecture/contracts/e1-editor-opening.md#L104).

Compare ordinary Access acquisition and request durations alongside the existing
browser readiness, runner Save/Open/Close, cadence overrun and error observations.
The previous same-source short arms observed Open p95 of 962 and 2,653 ms. With
twelve journeys and that spread, a single percentile movement is too weak to justify
integration. Continue only if the traces show faster ordinary Access work and a
corresponding improvement in slow browser journeys without correctness or timing
regressions. Defer this optimization if gains are small, contradictory or confined
to Access spans. Stop after one pair or the first setup, scope, correctness or
deadline failure. Keep the receipts and use the slowest attributable span for any
later investigation. [Prior comparison](../../../../apps/leave/docs/testing/e1-editor-opening-evidence.md#completed-declared-short-comparison).

Prepare the comparison with the existing short workload and an isolated Access
startup binding. The current short runner has no pool selector and points Access at
the owner's virtual environment, whose lock lacks `greenlet`. Bind both arms to the
same retained compatible runtime. Its B0 bundle includes `greenlet` 3.5.6. Prepare the
exact command, clone and runtime identities, stop conditions and cleanup together
before requesting the required native execution approval. Active B stays deferred.
If later work is justified, keep focused actual-role checks for clean reuse across
accounts and organizations and for safe cancellation/recovery before qualifying the
full workload. Resolve the intended production TLS trust and login policy before any
production integration. [Short runner](../../../../platform/builder-cli/scripts/leave_draft_editor_reuse_fixture.py#L36) ·
[Production observation](../../../../.local/e1-access-deployed-endpoint/20261122-effective-policy/execution/findings.md).

For this decision, use the existing factory usage report and elapsed-time receipts.
Record preparation, each arm, rework and the resulting decision. Record actual charges
and human time only when available. [Factory study](../../development/factory-improvement-study.md).

## Slice A — clear shared infrastructure names

Extract generic helpers from `services/access/studies_identity.py` into neutral
owner modules `access_errors.py`, `account_identity.py` and `database.py`.
Use `AccessFailure` for generic failures; preserve caller-specific safe envelopes.
Retain Studies-specific account evidence/setup wrappers with Studies names and
their current SQL routines, credentials and error semantics. Remove generic
consumers' dependency on the Studies-named module. The intent is a correct module
boundary, not renaming historical grants, SQL objects, fixtures or proof receipts.

Characterize current provider checks, error mappings, scopes, transaction/deadline
behavior and restricted callers before extraction. Update live import consumers,
package/readiness source inventories and active verification references. Historical
source-object hashes, nonpasses, pinned release identities and receipts are immutable.

## Slice B — standard ordinary Access pooling

Use SQLAlchemy async Core with the existing pinned Psycopg driver. One application-
lifespan engine for the ordinary capability database uses standard async pooling;
do not create a pool/engine per request or write a bespoke pool. Keep separately
restricted logins/engines separate; do not broaden a login for convenience.

Access currently pins plain SQLAlchemy2.1.4 and its lock has no greenlet. Add the
SQLAlchemy asyncio extra through `services/access/pyproject.toml`, resolve/update
`uv.lock` with the selected Python3.15 toolchain, and verify the actual async import,
driver/engine operation and frozen offline runtime bundle. Retain the existing
Psycopg choice. This is required new-dependency verification, not a replay of the
completed old toolchain qualification. Missing compatible dependencies block this
slice; do not silently substitute a different toolchain or a blocking sync engine.

Initial technical bounds: pool_size5, max_overflow0, pool_timeout0.25 seconds per
Access process. These are limits to verify, not an established capacity result.
Acquisition must also obey the remaining existing request/SQL deadline; it does
not restart that deadline. Preserve total capability5s/provider2s/SQL2s limits,
read-only transactions, transaction-local trusted GUCs, exact binding and current
queries. End external provider waits before acquiring business transactions.

Use standard SQLAlchemy transaction return/rollback/disconnect handling. Replace
the custom ordinary adapter's socket-finishing timer coherently; no old callback
may close a returned/reborrowed connection. Request cancellation, failed execution
and acquisition expiry return a known-clean connection or invalidate it safely,
within the existing request bound. Dispose engines during bounded service shutdown.
Do not introduce verbose SQL/payload logging or expose database details to callers.

The current-session/file-cleanup private connection contracts are explicitly
unpooled and remain separate. Migration/operator and Studies-specific connections
are not blanket-converted. Do not conflate this candidate with provider-side pool
configuration already exercised in historical evidence.

Prove our integration under actual restricted roles: return/reborrow across users
and organizations, current grant revocation, pool exhaustion/expiry, cancellation
and subsequent reuse/replacement, shutdown and safe errors. Rely on SQLAlchemy's
implementation; do not recreate its pool unit-test suite. Characterize our custom
deadline behavior before replacing it, including its concrete cancellation cases.

### B0 outcome and proposed acquired-lease cleanup design — 2026-11-16

B0 is complete with **defer active B**. Its declared2.2s exit-cleanup fault
takes2.211476758s against unchanged SQL2s; active-checkout shutdown never ran.
The failure establishes neither ordinary rollback latency nor historical cause.
Keep the original matrix, clone and sealed runtime bundle unchanged. Do not replay
the dependency checkpoint, matrix or qualification for freshness.

The proposed next mechanism uses the existing standard pool and public connection
APIs, with a small lease deadline coordinator. It is not active integration authority:

1. Retain one absolute SQL deadline, `min(sql_start+2s, remaining request deadline)`;
   capability5s and discovery3s remain distinct. Checkout, context setup, query and
   cleanup consume that same deadline. Reserve200ms inside it for cleanup; if too
   little remains, fail closed without starting more SQL. Checkout is also capped
   at250ms. These are proposed inner allocations, not additional time.
2. Acquire explicitly with `await engine.connect()`. Obtain the public raw proxy
   using `get_raw_connection()` and its `driver_connection`, without returning or
   closing that proxy independently. One task owns SQLAlchemy operations and normal
   explicit `close()`. Avoid `AsyncConnection.__aexit__`, whose pinned implementation
   shields its close task. Explicit close alone still proves no wall bound.
3. Give each checkout a unique lease token. A standard asyncio deadline task may
   close only that still-owned Psycopg driver, using public `AsyncConnection.close()`,
   before cancelling the SQL/cleanup owner. Installed Psycopg3.3.6 finishes the client
   connection without network waiting on this SQLAlchemy-owned route; no Psycopg
   pool or `close_returns` integration is introduced. This is a source-based candidate,
   not evidence that query cancellation, owner completion or server rollback is bounded.
4. Serialize public SQLAlchemy `invalidate()`/`close()` after the operation task has
   quiesced; never manipulate its transaction concurrently. Normal public pool checkin
   disarms token ownership synchronously before reborrow. Invalidation and failed
   acquisition retire their tokens too. A timer cancelled only after request return
   is insufficient. No old timer may close a subsequent borrower's connection.
5. Stop admission during shutdown; drain/cancel tracked operation and deadline tasks
   with their leases, then dispose the engine within the existing20s shutdown bound.
   Engine disposal alone does not close active checkouts. A surviving task, driver or
   checkout is a failed witness, never reported as completed recovery.

The [B1 proof checkpoint](../../../../_bmad-output/implementation-artifacts/spec-access-bounded-cleanup-checkpoint.md)
is now done/deferred. One exit-fault witness completes within SQL2s, but the driver-
wait row used an undeclared10s server statement timeout and is nonconforming evidence.
Reborrow and active-lease shutdown were not executed. Later server recovery is eventual
only. Three review layers closed source-control findings;60portable checks establish
patched proof controls, not native integration. The corrected B1 probe refuses its
ineligible driver-wait stage; preserve it and the original native sources/receipts.

### Next fault and acquisition design — 2026-11-17, proposed only

A new acquired-lease checkpoint could replace the single10s sleeping statement with
a finite sequence of short statements in the same synthetic transaction. Candidate:
one tiny probe update followed by at most eight `pg_sleep(0.4)` statements, each retaining
the existing1500ms server cap, while the one original SQL2s deadline/200ms reserve runs
continuously. The purpose is to reach the lease alarm during a later statement without
raising a timeout. Do not implement this by disabling B1's eligibility guard or editing
its frozen intent. This is a new fault shape, not historical runtime behavior.

Before execution, verify the actual per-statement timeout and all emitted SQL; preserve
pool5/overflow0/checkout250ms and exact pinned runtime. Observe actual backend identity,
transaction and PgSleep near the alarm through a separate bounded nonblocking observer.
Record observer timestamps/uncertainty and individual statement starts/completions.
If the observer/setup cannot establish that state, or a server timeout fires first,
record an unestablished witness and stop, without retrying or adjusting limits to pass.
Caller completion, owner/timer quiescence, driver disposition, server disappearance,
original0 and lock reacquisition remain separately required within the declared bound;
an after-deadline observer establishes only eventual state. Preserve a failure before
cleanup. Reborrow and active-lease shutdown would follow only after earlier stages pass.
The prior exit-fault result need not be replayed for freshness; materially changed
coordinator behavior would require an explicitly justified affected witness.

**Pre-driver acquisition remains unproved.** Installed Psycopg3.3.6
`timeout_from_conninfo()` clamps positive `connect_timeout<2` to2seconds; it cannot
implement250ms checkout. Its `connect()` resolves attempts before per-attempt waiting,
and can try several addresses. A driver handle reaches our owner only after connection
completion. The inspected async wait removes socket readers/writers on cancellation;
that alone proves neither immediate native-socket destruction nor server/auth cleanup.
The optional compiled generator route also prevents treating a Python source excerpt
as runtime resource-lifetime proof. These are source observations, not a native result.
Frame `.local/e1-next-design/20261117T030052Z/installed-source-identities.json` binds them.

A public SQLAlchemy `async_creator` could own the Psycopg connect task under the same
absolute acquisition cutoff and close a connection that completes after expiry before
it can enter the pool. This is a candidate only. It still needs real partial-handshake/
authentication and name-resolution cancellation witnesses, task/FD/connection cleanup
without garbage-collection assumptions, no late pool admission, safe subsequent checkout
and bounded shutdown. A sleeping creator double or immediate connection refusal is
insufficient. Do not patch private generators, build a pool or install background
connectors to hide surviving work. No supported complete acquisition solution has yet
been established; active B remains deferred if this cannot be shown within the bounds.

Even a complete acquired-lease pass would not establish full B readiness, HTTP current-
authority/revocation, capacity or product-performance acceptance. Cooperative asyncio
timers cannot establish a wall bound during event-loop starvation. Keep the current
active adapter until a separately ready integration exists. No B0/qualification/native
replay occurred in this design continuation.

Public API references: [SQLAlchemy asyncio](https://docs.sqlalchemy.org/en/21/orm/extensions/asyncio.html),
[pool events](https://docs.sqlalchemy.org/en/21/core/events.html),
[Psycopg connections](https://www.psycopg.org/psycopg3/docs/api/connections.html).
Current online documentation is newer than the pins; implementation reasoning uses
the hashed installed2.1.4/3.3.6 excerpts in
`.local/e1-b-cleanup-d02/20261116T181605Z/cleanup-design/installed-sources.json`.
No library patch, bespoke pool, timeout relaxation, accepted ADR change or active
runtime/dependency change follows from this proposed design.

### Explicit server-cancellation candidate — 2026-11-17, proposed only

B3 is terminal: valid near-alarm fault and client completion1.804124315s, but the
backend/transaction/lock/PgSleep remain observed at SQL+1.995110060s. Reborrow and
shutdown were not executed. Do not reissue B3 or infer bounded recovery from later
original0/no-backend observations. No historical performance cause is established.

Read-only continuation `.local/e1-access-cancel-design/20261117T060842Z/` reconciles
seven relevant files against B0's sealed provenance. Pinned Psycopg3.3.6
`connection_async.py:210–224` closes through `pgconn.finish()` without sending query
cancellation. This is consistent with B3, not a new native or causal result.
`cancel_safe()` supplies explicit cancellation but falls back to a worker thread
when nonblocking capability is unavailable. Its hidden generator/handle lifetime
also does not explicitly finish the cancellation handle on every error path;
callback removal alone does not prove native handle disposal.

A supported alternative is the public `PGconn.cancel_conn()` handle with
`PGcancelConn.start()/poll()/socket/finish()`. A proposed proof can own that handle
directly, use ordinary asyncio readiness and an absolute cutoff, remove callbacks
and explicitly finish in every path. This uses standard driver/libpq cancellation,
not a new pool or patched generator. Actual runtime/build support is not present
in B3's observations: a future approved preflight must verify it before fixture SQL,
refusing unsupported capability without a legacy/thread fallback or new tools.

Ownership is essential: claim expiry synchronously, retain its worker separately,
and do not let QueryCanceled/checkout retirement cancel that worker. The operation
owner never initiates return. Finish the handle, close the original driver, then
cancel any surviving owner; join both before explicit SQLAlchemy disposition.
SQLAlchemy may implicitly invalidate/check in a disconnected driver, so safety
must survive that event rather than assuming all checkin is coordinator-controlled.
Never reuse the closed driver or allow delayed cancellation to affect another lease.

[B4 draft](../../../../_bmad-output/implementation-artifacts/spec-access-explicit-cancel-checkpoint.md)
proposes one active-query witness only, under the unchanged original SQL2s and200ms
reserve. Cancellation ends at deadline-minus150ms, spending at most50ms of that
reserve; all timing remains unproved. Explicit dispatch is not evidence of rollback:
server disappearance, original0 and lock reacquisition still need independent
observations before the original deadline. No runtime operation ran during this
preparation. Acquisition, normal-exit cleanup, native reborrow/shutdown, active B,
HTTP authority, both-scale qualification and D3/full E1 remain open.

Public references: [Psycopg cancellation handles](https://www.psycopg.org/psycopg3/docs/api/pq.html#psycopg.pq.PGcancelConn),
[connection cancellation](https://www.psycopg.org/psycopg3/docs/api/connections.html#psycopg.AsyncConnection.cancel_safe),
[PostgreSQL17 cancellation and explicit disposal](https://www.postgresql.org/docs/17/libpq-cancel.html).
Online Psycopg documentation currently describes3.3.9; pinned3.3.6 source/provenance
owns the implementation reasoning. This adds no accepted ADR or integration authority.

### B4 result — 2026-11-17; active B still deferred

One approved active-query witness passes with exact archived sources: caller1.805745s,
server disappearance/original0 by1.807217s and original0 lock reacquisition1.811216s,
within unchanged SQL2s. Actual nonblocking libpq capability180006 is verified; explicit
handle disposal, callback/task/driver/checkout/FD disposition and source/role/supervisor
evidence reconcile independently. Source-review repairs have67portable passes and
three-layer confirmation; no patched native run or qualification follows. A separate
terminal diagnostic self-lock failure remains retained, corrected prospectively only.
Successful exclusive clone was removed with verified absence; all failed evidence stays.

This completes the narrow proposed active-query mechanism checkpoint. It does not
establish normal-exit cleanup, native reborrow/shutdown, pre-driver acquisition, active
owner integration or product latency. Next read-only readiness starts at existing
pinned connect/async_creator ownership findings for250ms acquisition and actual native
resource lifetime. No old proof replay, threshold change or new native approval.

### Acquisition ownership investigation — 2026-11-17; no checkpoint ready

Read-only frame `.local/e1-access-acquisition-design/20261117T065940Z/` reconciles
six prior acquisition observations and22 sealed source/binary/stdlib identities.
Pinned getaddrinfo runs through a thread executor; cancellation cannot stop an already
running lookup. An async_creator result guard does not establish resolver quiescence,
partial-socket disposal or complete checkout by250ms. Cleanup still has only the
remaining original SQL2s deadline; no new250ms cleanup limit is introduced. Pool timeout covers queue waiting;
physical creation and subsequent initialization need the same absolute outer cutoff.

Public PGconn.connect_start/connect_poll/finish and AsyncConnection(pgconn) permit a
foreground owner for the partial native handle, with explicit finish on failure and
ownership transfer after success. This is a partial source-based candidate. libpq
nonblocking start/poll requires appropriate hostaddr; hostname-only polling may block
on DNS. Supplying host plus authoritative hostaddr can preserve TLS name identity, but
no address/freshness/failover contract or cancellable resolver is established by the
inspected ordinary Access configuration. Do not silently restrict inputs, weaken TLS,
move resolution out of scope or claim a hostname acquisition solution from an address
fixture. No complete mechanism or new proof checkpoint is ready.

Normal-exit cleanup also remains a design gap: current repaired B4 source retires the
unclaimed lease/timer before explicit close. Next bounded read-only design starts at
`services/access/tests/probe_pool_cancel.py:175–213` and pinned SQLAlchemy public
close/rollback/checkin paths, retaining deadline ownership through disposition without
an old timer reaching reborrow. This grants no repair, new native run or B4 later row.
Acquisition reopens only with supported cancellable resolution ownership or an explicitly
accepted endpoint contract. Original B0–B4 evidence/windows remain terminal. No tests,
runtime imports, SQL, fixture/resource operations, new tools, dependencies or qualification
ran; active B/native reborrow/shutdown/HTTP authority and product gates remain open.

### Normal-exit public reset design — 2026-11-18; proposed B5 only

Read-only frame `.local/e1-access-normal-exit-design/20261118T105726Z/` verifies nine
sealed source identities. Default SQLAlchemy reset invokes its event before another
possible rollback. Explicit rollback then close may also trigger a second rollback.
Retiring the deadline at operation end or only guarding the start of reset is unsafe.

A concrete proposed proof keeps explicit close in the operation owner and retains
its alarm through transaction rollback. Use standard SQLAlchemy's public custom-reset
extension: pool_reset_on_return=None, PoolEvents.reset and AdaptedConnection.run_async
perform ordinary driver rollback/bookkeeping followed by a final claim gate. Check
absolute expiry synchronously after rollback. Healthy reset has no later await before
synchronous checkin retirement/nonblocking pool return; the proof's single-lease fresh
case engine cannot hit a full return queue. Missing/mismatched lease identity fails
closed, never skipping reset because its default was disabled.

Claimed reset drains its independently tracked worker and requests discard through
a safe reset failure. The worker finishes its cancellation handle, closes the original
driver, then cancels the owner; it never awaits the owner or touches SQLAlchemy
transactions. Implicit invalidation may skip reset, so verify closed-original-driver
checkin and preserve worker tracking across retirement. Bind actual driver/record/token
identities; delayed cancellation/close must not target a replacement connection.
Original SQL2s/200ms reserve/50ms cancellation allocation and all other bounds remain.

[B5](../../../../_bmad-output/implementation-artifacts/spec-access-normal-exit-checkpoint.md)
proposes clean return and a declared post-rollback normal-return barrier, with separate
case engines and one guarded new invocation. This is a new materially changed return
owner, not B0–B4 replay or a missing-row addition. The barrier does not witness stalled
network rollback. No implementation/native approval follows until checkpoint1 is
resolved. No runtime imports/tests/SQL/fixtures/resource operations/qualification ran.
Acquisition, native reborrow/shutdown, active B and product gates remain open; accepted
ADRs/runtime/dependencies unchanged. Evidence/source-only cross-check is not formal review.

### B5 result — 2026-11-18; active B still deferred

The one approved clean-return/post-rollback-barrier invocation passes with archived
sources: clean return25.623ms; barrier caller1.846007s/backend disappearance1.849051s/
original0 lock reacquisition1.852245s under original SQL2s. Public custom reset and
lease ownership establish this narrow mechanism only, not network-stalled rollback,
acquisition, native reborrow/shutdown or product qualification. Three BMAD reviews
complete; prospective repairs have parent28portable passes and confirmations, no
patched native result. ATDD prototype sequencing gap remains explicit. Successful
exclusive clone removed/absence verified after review/custody; failed/shared resources
preserved. Frame `.local/e1-access-b5/20261118T115143Z/` retains receipts/preimages.
Next bounded read-only remaining B readiness starts with acquisition hold and current
reborrow/shutdown ownership; no new checkpoint approval inferred or old proof replay.

## Slice C — one current Leave capability operation

Add `POST /v2/organizations/leave-own-context`, admitted only for the registered
Leave service credential and current end-user bearer. Body is exactly `{org_id}`.
No permission array, target person/account, alternate owner or account-scope fallback.

Verify provider/account once, before one short read-only SQL transaction. Use a
fixed SQL statement invoking the existing `access.check_organization_capability`
function for the two fixed permissions `leave.request.own.read` and
`leave.request.own.manage` in one statement/snapshot. Existing function privileges
suffice; a new SQL routine is not required for this selected approach.

Use the dedicated `access_runtime` adapter and the same transaction-local account
and organization bindings as the existing capability check. Drive the statement
from the read invocation and left join the manage invocation. Project both
bindings and an explicit manage-row presence flag. Zero joined rows deny read.
Reject multiple joined rows, malformed present rows and binding disagreement as
unavailable. The presence flag distinguishes an absent manage row from an invalid
binding on a returned row. These are the only two permission inputs and both are
owned by Access. [Existing reader and grants](../../../../services/access/migrations/versions/0018_current_capabilities.py) ·
[Transaction boundary](../../../../services/access/identity_context.py).

Success is a closed `LeaveOwnContext` Pydantic response with `read: OwnDecision`
and `manage: OwnDecision | null`. Preserve exact permission, organization and own
resource-scope assertions, source decisions and UTC checked-at fields. Read is
required. Manage absence permits read-only access; it never supplies or implies
read. Both successful decisions must agree on account/actor/person/membership/org.
Check required authority before disclosing missing actor/person setup.

| State | Outcome |
| --- | --- |
| Current read and manage |200 with both scoped decisions; Leave can apply its own editability/domain checks. |
| Current read only |200 with read and manage:null; preserve current read-only behavior. |
| No current read, including manage-only grant |403 access_denied; no setup or record disclosure. |
| Invalid/revoked authentication or wrong service | Existing401/403 contract; no fallback. |
| Current read, with actor or person setup missing | Existing 409 setup identifier, with actor checked before person. |
| Dependency timeout/error or inconsistent binding | Safe503 authorization_unavailable; never reinterpret as manage:null. |

Retain Leave's separate current-session check and the existing single-capability
route for other callers. Verify current authority for every new or restarted
execution. The combined statement supplies the current-read witness previously
obtained through the read-again check after a manage denial.

Adapt Leave `AccessClient.own()` while preserving `OwnContext.decision`, `.manage`
and `.manage_decision`, ten-second preparation and three-second dependency caps.
Validate both nested decisions at the HTTP boundary and compare read's account
with Current Session. `own_read()` and shell admission keep their existing paths.
The People discovery, Leave timezone lookup and conditional effective People read
still run in their existing order. A restarted preparation under the original
deadline obtains fresh authorization. [Leave client](../../../../apps/leave/api/access_client.py) ·
[Preparation](../../../../apps/leave/api/draft_context.py).

### Slice C acceptance

| Boundary | Required observation |
| --- | --- |
| Access HTTP | The owning app accepts only the Leave service key plus current bearer and a closed `{org_id}` body. Wrong, repeated or absent service credentials, repeated bearer, malformed input and unexpected query selectors do no provider or SQL work. Invalid or revoked bearers do no SQL work. Success and failure are `private, no-store`. OpenAPI requires both credentials. |
| Access execution | One provider verification precedes one dedicated read-only transaction. The transaction sets scoped local context and performs one capability decision statement. Instrument those boundaries in focused tests, including cancellation and timeout. Preserve the three-second reception, five-second execution, two-second provider/SQL and one-second SQL lock caps. |
| Restricted PostgreSQL and owner HTTP | Run the same statement as `access_runtime` under current Identity and Access migrations. Independently seed read-only, both, manage-only and neither, plus wrong organization, disabled application/organization, ended membership and rejoin without replacement grants. Observe committed manage revocation returning `manage: null` and committed read revocation denying a subsequent request with the same bearer. Check account, actor, person, membership, organization, permissions and own resource on each decision. Prove the runtime still cannot read protected tables directly or write. |
| Faults and ordering | Use focused injected rows for duplicate or conflicting bindings and dependency errors. Already-authorized bounded execution follows [ADR-0021](../decisions/0021-revocation-and-in-flight-operations.md). A later check observes revocation. Check read before exposing 409 setup responses. Return unavailable for binding and dependency failures. |
| Leave consumer | A provider-verified Current Session and one combined authorization call precede People. Exercise read-only, denied and unavailable Open, persisted Save, Close/reopen and a restarted preparation. Reject malformed/mismatched responses before reading People or protected data. Reuse the same checks on maintained and freshly scaffolded Leave. |

Extend the existing [capability qualifier](../../../../services/access/tests/qualify_capabilities.py)
with independently specified nested read/manage expectations and tagged controls
for this route. Keep its loopback, restricted login, process/source, fixture and
journal guards. Its current route allowlist and flat response oracle exclude the
new operation. Count provider verification and capability transactions with
focused controls and correlate the native success and revocation cases with the
restricted-role SQL observations. Fixture execution needs its own authorized,
source-bound scope before launch.

## Delivery, generation and verification

For Slice C, wire the route, response and current transaction through
`services/access/{main,capability_check,capability_contract,identity_context}.py`.
Generate Access OpenAPI and TypeScript from the owning sources. Verify the old
`/v2/check`, organization entry and People context operations while Access rolls
out independently. Deploy the additive Access operation before a Leave consumer
uses it, and roll Leave back first if recovery is needed. Use the builder's active
`application/leave/draft-editor/api/access_client.py` seed for fresh Leave output
and deliberately update the maintained owner seed. Update the affected owner
documentation and generated guidance. Shared UI and existing ADRs already cover
the behavior. No schema, grant, dependency or pool change is indicated for C.

The earlier slices touch `services/access/main.py`, `identity_context.py`,
`discovery_query.py`, `capability_check.py`, `capability_contract.py` and generic
imports in discovery, organization entry, People setup, preferences and Studies
wrappers. Pooling owns its engine lifecycle. For each affected slice, update
package/readiness inventories and source-bound tests and retain the source identity
of each historical result.

Acceptance is ATDD/focused RED/GREEN, affected native owner/contract suites, then
maintained/fresh consuming integration. Record exact command/results, source
identities and qualification scope. New-source performance verification follows
the existing tier policy at a frozen checkpoint: short screens stay unqualified;
full qualification retains both scales, cadence/windows/samples/ceilings and all
nonpasses. No workload is launched by this planning document, and no historical
qualification/toolchain/fixture replay is needed merely for freshness.

Retain prior routes and schemas. This is a local delivery proposal. The performance
diagnostic measures Leave and supplies no Scribeswell latency observation.
