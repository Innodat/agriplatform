---
title: 'E1-A1: Qualify the local Leave activation executor and recovery boundary'
type: chore
created: '2026-11-06'
status: in-progress
route: dispatch
review_loop_iteration: 0
baseline_commit: 99d9cdc9a8ef48040f24b4057189eeffe7003ffe
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
---

## Active approved scope — scoped Leave release, 2026-11-06

The user approved: “Ok, happy with this simplification. Next”, following the explicit
proposal to use an additive Leave-only migration, normal Supabase database recovery,
compatible code/configuration recovery and no mandatory globally synchronized SQL/
Storage backup. This is an intentional user-approved replacement of the earlier
frozen intent's whole-project fence/backup prerequisite for this release. The original
frozen block, old tasks and appended observations remain verbatim historical evidence;
this section governs current dispatch. Do not reactivate earlier queued dispatches.
The user need not contact Supabase support or create a test bucket. No accepted ADR
changes. No production mutations, publication, commit/push, accounts/grants, backup/
restore, service restart or key/policy changes are approved by this simplification.

### Current goal and boundaries

Prepare the ordinary scoped rollout and prove that its role provisioning/migration
preserve existing application data and privileges. Use ADR-0020 and focused migration
verification, with original restricted logins and controlled migration before activation.
A1/E1 remain open; preserve frontend b464084/artifact and runtime c76b28e provenance,
whole reviewed predecessors, dirty work, root HEAD/index, accepted ADRs and generated
runtime/scaffold files. No invented published digest, live authority or full readiness.

New work root:
`.local/e1-a1-activation-readiness/20261106T132629Z-scoped-release/`.
Coordinator owns root docs/spec, preservation, read-only backup/route observation and
rollout/recovery proposal. Dispatch implementer owns only new `prepare_leave_roles.sql`,
`test_scoped_roles.py`, `README.md` and create-only local RED/GREEN/native receipts in
that root. No edit to any prior packet or root application/template/runtime source.
Do not build a new deployment engine, receipt framework, generic SQL parser, universal
object whitelist, provider adapter or global write freeze. Existing prior tests remain
source-bound; rerun only behavior affected by the new provisioning input.

### Source investigation and reuse

- Runtime source: isolated repository
  `.local/e1-a1-activation-readiness/20261106T070006Z-approved-runtime-source-commit/repository/`.
  Leave's `api/migrations/versions/0001_baseline.py` is empty;0002_selection creates a
  Leave table/function/trigger/policies only. `api/migrate.py` uses owned_migration and
  Alembic under original leave_migrator, SET LOCAL ROLE leave_owner, private reports.
- Existing root/generated and template `apps/leave/api/tools/prepare_roles.sql` /
  `platform/builder-cli/templates/application/leave/tools/prepare_roles.sql` are bootstrap
  recipes. They end with REVOKE CREATE ON SCHEMA public FROM PUBLIC. Do not execute
  that shared change in an existing project. Derive the new existing-project operator
  input in the new private root; retain the original recipes/snapshots unchanged.
- New role setup uses ordinary transactional PostgreSQL: only leave_owner(nonlogin),
  leave_migrator/login and leave_runtime/login, leave schema/USAGE and migrator owner
  membership. Supply passwords separately under protected custody; no credential output.
  Existing roles/schema require reconciliation rather than DROP/ALTER/reset/upsert.
  Detect the concrete inherited PUBLIC CREATE hazard before committing provisioning;
  refuse/rollback rather than revoking shared privileges. No all-effective-permission
  audit or whitelist is introduced. Runtime never gets owner membership/CREATE.
- Reuse ONLY Fixture.start(tls=True)/close and ordinary pinned PG17 image mechanisms
  from `.local/e1-a1-activation-tooling/20261106T080344Z/owner-transport/native_support.py`.
  Never invoke setup_owner_source, Auth, old owner/adoption/profile/recovery drivers.
  Selected Python: `.local/leave-content-read-20261027/owner-env/bin/python`.
  Prefer a small standalone native test with real psycopg original restricted logins,
  SCRAM/TLS, ordinary transactions/Alembic. Pin/read approved source; never modify it.
  Keep one bounded execution plus separate bounded owned cleanup, intent before create,
  nonce-only reconciliation, safe logs, private dirs0700/files0600 and exact sources.

### Tasks and acceptance for this increment

- [x] Relevant RED demonstrates the bootstrap's shared public-privilege change against
  a fresh representative existing project; retain source hashes and safe evidence.
- [x] New scoped SQL provisions only Leave roles/schema/grants transactionally. Under
  normal existing public permissions, existing non-Leave rows, ACLs, role attributes
  and permitted reads/writes survive unchanged; verify behavior, not row counts alone.
- [x] On a fresh fixture with inherited PUBLIC CREATE, scoped provisioning refuses
  and rolls back without changing PUBLIC/other-role grants or leaving new Leave roles/
  schema. Existing Leave role/schema collision likewise preserves existing state.
- [x] Under the corrected provisioning, apply the actual approved Leave migration with
  original leave_migrator and schema-owner role. Verify0002_selection, selection event
  operation through actual restricted leave_runtime, forbidden Leave/public DDL and
  cross-owner data access, existing application sentinel read/write compatibility.
  Reuse earlier general migration/retry/lock tests; do not rerun their full qualification.
- [x] Record source/tool/command hashes, observed RED/GREEN, real TLS/login/allow-deny,
  successful new fixture cleanup and limitations. Unit doubles cannot establish DB
  permissions. No live connection/effect by implementer; report ready to coordinator.
- [x] Coordinator updates existing delivery docs with a finite normal release sequence:
  confirm actual backup availability/recovery implications; review exact source/images;
  lock/reconcile current deployment; provision scoped roles; controlled Leave migration;
  only then start Leave/update gateway and authorized admission; health/acceptance.
  Retain six existing image identities and each actual configuration delta (Access
  preferences/current-session keys, Directory origins and gateway routes) explicitly.
  No shared schema migration, global app shutdown, auth/storage freeze or mandatory
  byte restoration. Ordinary recovery keeps compatible new Leave schema/audit and
  restores reviewed compatible code/config; corrective migration if needed. Whole
  project restore is exceptional with explicit data-loss implications/authority.
- [x] Coordinator audits diff/results, runs the three independent BMAD review layers,
  repairs supported findings and records remaining actual source/publication/pilot/
  site/window/device inputs without claiming activation or old frozen tasks complete.

### Impacts and governance

Scaffold/shared UI/agent context/accepted ADRs unchanged; this is an existing-project
operator input and focused consuming proof, not a replacement bootstrap generator.
Documentation changes in existing seven delivery records; old evidence and support
proposal remain historical through exact preimages. General Storage disaster recovery
is separate operational follow-up, not silently declared complete. New destructive,
cross-owner or file-mutating release changes require reassessment under ADR-0020.
Selected implementation: Sol High sequential context-free. Routine local approvals
and review remain automatic under the user's sustained instruction.

### Resumed local verification — 2026-11-07

User requested continuation with automatic approvals wherever possible, confirmed the
recorded SageLift2/Liseli1/personal0 pilot matrix, and included all remaining E1 draft
stories in the longer-term goal. Complete this increment, then investigate each next
story's actual dependencies/readiness before implementation; no draft source is changed
by this increment. Current production/publication authority is still unbound.

Scoped SQL is implemented. GREEN02 passes49native checks across four fresh PG17/TLS
fixtures: actual approved0002_selection via original leave_migrator/leave_owner,
SCRAM/TLS positive and wrong-password/non-TLS controls, runtime selection/RLS, DDL/
cross-owner/ledger denials, unchanged existing sentinel CRUD/ACLs/roles/memberships,
PUBLIC CREATE refusal and existing role/schema collisions. All four databases stopped
exit0/noOOM/noDead and exact nonce containers/networks were removed. Coordinator read
the receipts and independently matched all12source hashes and cleanup state. GREEN01
is a retained sandbox image-inspection nonpass with zero checks/creates; RED02 remains
unchanged. Three independent BMAD reviews are next; no reviewed-complete claim yet.

The current release plan explicitly lists all six retained image identities and each
Access/Directory/gateway delta. Dated exports must be reconciled with fresh actual
state under the release lock. Old bootstrap/credential-bearing role recipes are not the
current provisioning input. Passwords are assigned separately through protected operator
custody after exact-state checks. No live effects, source publication or old-proof replay.
Five impacts remain scaffold/UI/context/accepted ADRs unchanged, operator SQL/tests/docs
only. Selected implementer gpt-6.1-sol/high, one sandbox retry; actual model/usage only
when exposed by the local collector. Context headroom and elapsed project time unknown.

---

## Historical approved scope and evidence (superseded where stated above)


<frozen-after-approval reason="user authorizes sustained local readiness work; stop only at a significant boundary or an actual external approval dependency">

## Intent

Replace the three local activation-tooling gaps with a source-bound, tested successor
under `.local/e1-a1-activation-tooling/20261106T080344Z/`. Deliver the organization
owner-command transport, current SQL/private-byte backup/restore verifier and bounded
hosted Leave executor as one controlled activation capability. Qualify only new
behavior using fresh isolated synthetic resources. Prepare a concrete blocked live
invocation; never turn synthetic success into production readiness.

## Boundaries & Constraints

No production/provider/account/grant/site/DNS effect, publication, push or further
commit. Preserve dirty work, runtime review commit c76b28e2c7cec71821c0d844fd2b15d939c61404,
frontend b464084/actual CI artifact, frozen623 owner closure, old unconditional blockers,
all packets and attempts. Never rerun completed shared adoption/hosted-profile proof.
New synthetic schema setup is test setup only. A1/E1 open; Reference VERIFY separate/
backlog; Leave first. Runtime/generator/shared UI/accepted ADRs remain unchanged.

Use original owner APIs and restricted logins/TLS/current authority. No implicit role
bootstrap, synthetic Auth accounts or fixture-to-production mapping. External owner
observations stay outside coordination/write locks. New files0700/0600; executable
payload modes only inside private ancestors. Never log credentials, SQL business rows,
request bodies, signed URLs or arbitrary subprocess output. Bound all operations by
one absolute deadline; no auto-retry, downgrade, old-dump restore or uncertain cleanup.

## I/O & Edge-Case Matrix

| Given / when | Then |
| --- | --- |
| Three typed organization commands execute or exact-operation outcome | Correct organization/account/app/member selectors and typed receipts; native current-authority/TLS/original-login allow/deny. Owner join additionally needs join_owner authority. |
| Malformed/mismatched/revoked input, wrong login/TLS or lost commit reply | Safe failure before unauthorized effect; outcome reconciles the original operation without second execution. |
| Frozen predecessor plus complete source/target/approval/window evidence | Verify exact full retained inventory, acquire existing lock, durable create-only attempt and absolute deadline; only fixed supported handlers execute. |
| Missing/opaque/stale evidence, foreign marker, writer restarted or expired budget | Refuse before affected stage; no synthetic receipt can satisfy a hosted target. Restart cannot reset deadline or replay a stage. |
| PG17 snapshot, full installed schemas/roles/dependencies and fixed private-byte inventory | Actually restore into independent synthetic destination; compare row/ledger/ownership/ACL/constraints and independent SHA256/size copies. Listing alone never passes. |
| Missing schema/byte, mutated identity/hash/default ACL or restore failure | Block activation with retained safe evidence. Include scribeswell, saved Studies, Content legacy/owned/in-flight candidates and optional existing Leave. |
| APIs stopped but direct signed uploads may remain live | Quiescence unproved; require independently qualified fresh provider write-fence/drain evidence and stable inventory. No stopped-container or opaque boolean substitute. |
| Guarded install/roles then Leave migration | Only leave-owned0002_selection; UID65532 private report before effects, process exit/notOOM/notforced plus report AND actual ledger required before full7service activation. |
| Timeout/failure/unknown process or incompatible recovery | Durable reconciliation, preserve running-process/report custody and data; no retry/automatic recovery. Explicit recovery restores compatible code/config only. |

</frozen-after-approval>

## Code Map

- New root above: `owner-transport/` owns successor carrier/tests/native evidence;
  `recovery/` owns backup verifier/tests/native evidence; `executor/` owns orchestration,
  tests/integration/readme. Implement sequentially; communicate module interfaces in
  local files. Coordinator owns spec, root preservation and five delivery docs.
- Frozen `apps/scribeswell/.local/shared-adoption-identity30/services/access/release_operator.py`:
  derive a successor outside frozen tree; explicit pinned owner/deployment import roots,
  extend SUPPORTED and _selection only as needed. Typed existing APIs:
  Identity JoinMembershipCommand outcome(command,org_id,account_id);
  Access ConfigureOrganizationApplicationCommand outcome(command,org_id,app_id);
  AssignGrantCommand outcome(command,org_id,account_id,membership_id,permission).
  Grant ID is generated, never an assignment input. Keep existing six families.
- Frozen `platform/builder-cli/scripts/leave_entry_native_fixture.py:62` has narrow
  authority/command setup recipes only; do not run its provider/proof driver.
- `.local/e1-a1-activation-readiness/20261105T100957Z/host-installation/installation.py`:
  reuse source-bound verify_installation/read_ref/validate_migration mechanics;
  qualify_native.py supplies nonce/network/SCRAM/process-custody patterns only.
- Same prior directory `controlled-window-recovery-plan.json`: actual pointer/six
  images, lock `/srv/agriplatform/state/production/release.lock`, proposed host root,
  staged-v4 manifest and PG17 image. Preserve Studies enabled/enrollment off and PtS/CORS.
- Frozen Studies rollout: lock/marker/drain patterns only. Its dump omits scribeswell,
  has no byte backup and restore_verified=false; never invoke it.
- Content provider.py Storage.open_fixed uses Bucket/Key/IfMatch/VersionId. Retained
  provider is Supabase S3 bucket pts-private/eu-west-1. Copy fixed identities and full
  SHA256; include owned_objects identity fields plus legacy sealed/staging and owned
  staging/sealed/adopted claim candidates. Signed uploads last900s; stopping APIs alone
  cannot establish one SQL/byte boundary.

## Tasks & Acceptance

- [x] New owner-transport: observed RED, minimal successor, focused GREEN and new actual
  TLS/restricted-role/authority/outcome evidence; frozen sources unchanged.
- [x] New recovery: observed RED then actual PG17 SQL+byte restore and negative evidence;
  exact target/source/quiescence custody and sensitive-output handling.
- [ ] New executor: observed acceptance failure then tested fixed stages, semantic gates,
  lock/deadline/attempt/unknown-process recovery handling; focused native integration
  through new handlers, not replayed prior proof; live invocation blocked on real gates.
- [x] Coordinator: independently inspect actual results/matrix/source/predecessor/cleanup,
  complete BMAD reviews/repairs, link packet and five impact decisions in delivery docs.

Given a fresh synthetic target, when new handlers are qualified, then actual command,
restoration, permission, migration and failure evidence supports only observed claims.
Given the current unbound production plan, when checked, then no command executes and
missing actual pilot/provider/publication/window/recovery evidence remains explicit.

## Implementation Notes

User explicitly requests carrying on and stopping only at significant boundaries;
this authorizes local construction and routine technical decisions without duplicate
dirty-tree/spec checkpoint prompts. Dispatch remains sequential, Sol High, context-free.
This is one activation capability with three dependent components, not three approval
cycles. Live target choices/authority are external gates, not guessed implementation
inputs. Final native claims require actual database/provider/process evidence; doubles
only prove control flow. If some production provider operation cannot be qualified
locally, implement truthful refusal and record the exact remaining gate rather than
claiming the whole live executor is qualified. No promotion to shared runtime/scaffold
without proven neutral consumption. No new ADR authority is needed.

Test-setup scope clarification: the restriction on synthetic Auth accounts concerns
operational/production account creation and fake live identity binding. Fresh isolated
SQL fixture rows representing synthetic subjects are permitted where existing owner
eligibility requires them, under the explicit native acceptance. No real Auth/provider
account-creation API is authorized. This clarifies fixture setup; production authority
and existing frozen behavior remain unchanged.

## Spec Change Log

## Review Triage Log

Round1: all three layers completed before triage. Each finding below was assessed
separately; duplicates remain separate rows. Seven direct correction groups route to
patch: existing state/contracts already settle the fix; no new production surface or
authority is added. Preserve old sources/results; new attempts bind repaired code.

| ID | Layer | Verdict / route | Evidence and disposition |
| --- | --- | --- | --- |
| B1 | Blind | high / patch | native_handlers.py records job_started after docker start. A lost reply reaches cleanup with false flag, skipping inspect before report handoff. Confirmed by tracing stage_migration and reconcile_and_cleanup; move intent before effect and exercise actual lost-reply custody. |
| E1 | Edge | high / patch | Same reachable start-uncertainty custody defect as B1, independently confirmed; same repair group, separate finding retained. |
| E2 | Edge | medium / patch | SyntheticStorage.open_fixed calls inventory without the existing deadline; full second scan can continue hashing after expiry. Pass the same bound through this existing internal scan and test expiry there. |
| E3 | Edge | medium / patch | snapshot compares rolconnlimit/rolvaliduntil/rolconfig; independent role preparation omits them. Nondefault source attributes cause a truthful but unnecessary refusal. Restore those observed attributes and prove nondefault fixture roundtrip. |
| E4 | Edge | high / patch | pg_sequences.last_value is NULL when is_called=false; two different stored next values can hash equally. Include qualified sequence last_value/is_called, with actual mismatch proof. |
| E5 | Edge | high / patch | View pg_get_viewdef is absent; ownership/columns/ACL can stay identical while query predicate changes. Add that ordinary catalogue comparison and actual same-shape view mutation proof. |
| E6 | Edge claim | false / reject | Cited hosted guard is an intentional refusal, not an available hosted executor accepting complete gates. Hosted handlers/provider qualification are explicit undelivered capabilities, no reachable qualified-handler premise or completion claim exists. The spec/task and A1/E1 remain incomplete; this rejects a defect in the guard, not the real remaining hosted work. |
| V1 | Verification | medium / patch | Filed mutation evidence: removing post-health deadline check leaves36tests green. Add controlled-clock final-stage expiry with pending/no-completion assertions. Pre-verified gap accepted. |
| V2 | Verification | medium / patch | Existing receipt negatives fail outer schema before _receipt; replacing _receipt with success leaves36tests green. Add private populated receipt acceptance/rejection through valid proposal. Pre-verified gap accepted. |
| E3b | Edge repair check | medium / patch | Existing-role continue still skips nondefault limit/validity/configuration on image-provided roles. Confirmed directly at restore loop; complete same E3 restoration path and prove actual image-provided-role case. |


## Verification

Use selected owner Python/pytest and immutable PG17/Leave images. Each component records
exact RED/GREEN/native commands, tool/source/image/input hashes, outcome and cleanup in
new attempt directories. Coordinator audits every matrix row and incremental diff,
unchanged root index/history/retained evidence and tracker scalar states. No root npm
command, full old suite replay, current production backup or actual activation claim.

Coordinator pre-review observation:223 focused tests pass in2.07s using the four exact
new test-file paths (no retained snapshot discovery). Owner native07 passes9checks;
recovery native08 passes9checks, including actual PG17 membership flags restoration;
executor native03 passes all8stages and native-negative04 passes actual running-process
refusal/custody/deadline/no-retry observations followed by separate synthetic cleanup.
All final fixture cleanup receipts confirm stopped exit0/noOOM and nonce removal.
Hosted install/drain/backup/activation handlers remain undelivered; file-provider
qualification is not a Supabase fence. The intended hosted capability remains partial.
Selected implementation settings:gpt-6.1-sol/high, context-free sequential dispatch.

Repair check round2: Blind and Verification reviewers independently confirm their
original gaps closed. Edge identified one remaining case within E3: image-provided
roles are skipped before their nondefault connection limit/validity/settings are
restored. Verdict medium/patch (E3b), same demonstrated role-attribute restoration
state; apply existing attribute restoration to preexisting fresh-destination roles
and test an actual image-provided role. No new authority/public execution surface.
Native09 recovery12checks and executor05positive/negative06lost-start all pass on
repair01 sources; preserve them as historical when this further correction lands.

Final reviewed local checkpoint — 2026-11-06:240focused tests passed in4.10s;
owner native07=9checks; recovery native10-final=13checks; executor native07-final=8stages;
native-negative08-final=actual discarded-start-reply/running-process custody refusal,
then separate normal stopped-state reconciliation. All final runtime/test source
snapshots match current sources. Review findings B1/E1/E2/E3/E3b/E4/E5/V1/V2 are closed
in seven root-cause groups; E6 guard-defect claim rejected with explicit remaining
hosted capability retained. No deferrals. Blind/Verification repair checks and Edge
final E3b check independently report no supported remaining repair defects.

The executor task remains unchecked: synthetic stages and closed document-custody
checker are delivered; actual hosted adapters, Supabase storage fence and live current-
data recovery are not. This is a significant reviewed local boundary, not overall
spec completion. Generic BMAD done/commit actions are not applied: incomplete work
and the user's explicit no-further-commit/publication/push/production instruction
control. Continue from exact packet and next proposal; do not rerun old qualifications.
Scaffold/sharedUI/context/ADRs unchanged; private tooling/evidence/documentation only.

Fresh-session planning continuation — 2026-11-06: the user requests continued work
until a suitable new-session boundary. Source investigation and official provider
references are captured in `.local/e1-a1-activation-readiness/20261106T093959Z-fresh-session-preparation/STORAGE_BOUNDARY.md` and
`HOSTED_IMPLEMENTATION_PLAN.md`; canonical restart instructions are in
`apps/leave/docs/activation-next-session.md`. The whole reviewed predecessor packet
is immutable. No new runtime code, tests, fixtures or completed-proof replay occurs.

Next local dependency: separate provider inventory/fixed-read transport with original
absolute deadlines and fresh fixture acceptance. Before hosted backup, resolve full
writer/bucket/legacy coverage and exported SQL snapshot versus later source equality.
Managed writers and possible legacy REST signing are not covered by a six-service
stop. No provider mechanism, additional maintenance scope or live authority is inferred.
Existing frozen intent/tasks/status stay unchanged; A1/E1 remain open and actual hosted
handlers/fence/recovery incomplete. All five impacts unchanged except readiness docs.

Fresh-session handoff review: all three BMAD layers returned zero supported findings
on the incremental readiness/docs artifacts. No implementation, tests, fixtures or
provider qualification ran in this continuation. Existing spec remains in-progress,
with its frozen intent and unchecked hosted-executor task intact. This is the chosen
fresh-session boundary before the next larger adapter/hosted work item; available
context headroom is not independently exposed. Resume from activation-next-session.md.


## Active successor increment — 2026-11-06 fresh session

The user now asks for autonomous continuation, automatic routine approval and review
until A1/E1 completion or an action requiring the user. Prior external-effect limits
remain binding. This section scopes the next sequential implementation dispatch;
completed tasks and immutable packets above are consumed as evidence, not replayed.

Active private root:
`.local/e1-a1-activation-tooling/20261106T100947Z-provider-successor/`.
Coordinator has captured root HEAD/index/file hashes and all13849 predecessor files
there. Never modify the predecessor or historical evidence. Only implement this
increment during this dispatch; report other incomplete hosted work to coordinator.
Root delivery documents/spec remain coordinator-owned.

### Provider transport code map and actions

Create `provider_transport.py`, focused `test_provider_transport.py`, fresh local
wire-fixture qualification and a README under the active private root. Read the
current `services/content-service/provider.py` as an interface pattern, not an import
or runtime change. Use the existing selected Python and installed boto3/botocore;
record exact tool/library versions and commands. Pin source hashes in new receipts.
No environment/credential discovery, provider probe, arbitrary shell/SQL hooks,
production backup or provider mutation. New dirs0700/files0600 and safe error codes.

Explicitly bind endpoint, region, expected complete bucket set and credentials only
through a private configuration/input; default live refusal, no implicit target.
For native qualification bind a new loopback-only fixture target and synthetic keys.
Implement only bucket listing, paginated complete object listings, pending multipart
inventory/refusal, conditional HEAD/GET fixed identity and streamed SHA256/size
verification. All bucket keys, including staging/unassociated/candidates, are in scope.
Do not filter to SQL-known objects. Null provider version stays null; ETag is a
condition, never a SHA256. Never claim stable inventory proves writer fencing.

One caller-supplied absolute monotonic deadline covers all calls, pagination and
stream reads; no retry or deadline reset. Enforce bounded network waits, including
slow drip or hung listing/read responses; checking time only after a blocking call
is insufficient. Close streams/processes on expiry; retain safe incomplete status.
Enforce finite page/object/byte bounds. Refuse redirects/unexpected target, malformed
XML/identities, duplicate keys/pages, repeated/nonprogressing continuation tokens,
missing pages, unknown/missing buckets, pending multipart, truncated/oversized bytes,
changed/missing ETag/version/object, incomplete inventory and deadline exhaustion.
Do not overclaim that a self-consistent provider listing proves provider completeness:
repeated full inventories detect observable drift, not an authoritative absent object.

### Increment acceptance matrix

- Given missing provider transport, when acceptance first runs on the fresh fixture,
  then observe and retain RED before implementation.
- Given exact bucket set and multi-page fixture objects with nullable genuine versions,
  when full inventories and conditional byte verification finish within the original
  deadline, then every key/size/ETag/optional version and independent SHA256 is bound.
- Given duplicate/missing pages or tokens, bucket mismatch, pending multipart,
  malformed identity, disappearance, late writer, changed ETag/version/hash/size,
  then fail safely with no completion claim. Include in-flight held transfer and
  expired/slow-drip deadline cases, with actual local wire evidence where meaningful.
- Given private configuration or signed/private diagnostic content in an exception,
  when failure is recorded, then outputs contain safe codes/references only; preserve
  private custody, close all owned fixture connections/processes and retain attempts.
- Given hosted mode or an opaque fence receipt, when invocation is attempted,
  then actual provider fencing/current SQL-byte consistency/live recovery remain
  explicitly unqualified and no live request or write is sent.

Run only new affected checks. Record requirement-to-test traceability, RED/GREEN,
actual native outcomes, exact commands and cleanup. Do not change current conservative
SQL recovery/full-source-equality verifier or invent a hosted snapshot relaxation.
Scaffold/shared UI/agent-context/accepted ADR impacts: unchanged. Documentation impact:
new private adapter evidence plus coordinator updates to existing delivery records.
Remaining hosted SQL scope/handler work follows after coordinator inspects this result;
this adapter is a dependency, not completion of A1/E1 or the original executor task.


### Active increment observed verification

Separate adapter implemented at the successor above. Final Focused03:58passed in14.92s;
native02:31fresh local-wire cases passed, every owned fixture closed and source hashes
unchanged. Exact retained commands/tool versions/REDs/source copies are recorded in
that packet. Coordinator inspected source and actual result JSON/logs; independent
three-layer scoped review follows. Existing parent status/tasks/frozen intent remain
in progress, including the unchecked actual hosted executor. Do not rerun old240test
or owner/recovery/adoption/profile qualifications.

Direct implementation corrections have retained behavioral evidence: FIFO input now
opens nonblocking before regular-file verification; ambient AWS profile/config lookup
is disabled; final HEAD observes the current version, after version-pinned byte reads,
so equal-ETag/size latest-version drift refuses. A held synthetic PUT demonstrates
read stability while upload remains in flight and drift after publication. Native
claims are local-wire only, not provider-specific signing/fencing acceptance.

Coordinator boundary/source decisions are in `.local/e1-a1-activation-tooling/20261106T100947Z-provider-successor/SQL_PROVIDER_BOUNDARY.md`.
No relaxation of full SQL restore/fresh-source comparison is accepted. Historical cs
current/version keys and Azure/Supabase destinations need actual deployment/owner
mapping. A bounded read-only target-inventory scope is prepared in the adjacent
LIVE_METADATA_PROPOSAL.md; the user's auto-approval clarification is pending, so no
live requests or provider probes have been made. Source/docs impact only; no shared
scaffold/UI/agent-context/accepted-ADR changes, parent completion or release effects.


## Authorized read-only metadata increment — current next dispatch

The user explicitly answered **Allow read-only inventory** to the coordinator's
question about the existing host, SQL catalogue and Storage metadata, with no file
bytes or changes. This overrides the prior probe prohibition ONLY for that bounded
read-only scope. It authorizes no private object-byte GET/HEAD, provider/key/policy
change, write, accounts/grants, service effects, backup/restore or publication.
The provider adapter increment is implemented; do not reimplement or rerun it here.
Coordinator owns root docs/spec and final review. The new implementation dispatch
owns only the following read-only inventory scripts/tests/new evidence in the same
private successor. This is the active dispatch once the provider implementer returns.

Read `LIVE_METADATA_PROPOSAL.md` and `SQL_PROVIDER_BOUNDARY.md` in
`.local/e1-a1-activation-tooling/20261106T100947Z-provider-successor/`.
Proposal's pending-approval statement is now historical; actual user authorization
above supplies this exact scope. Preserve all source/receipts and fixture qualifications.

### Actions and source patterns

Create separate `inventory_sql.py` (fixed read-only SQL/metadata selectors),
`inventory_host.py` (fixed host-side metadata/S3 ListBuckets code),
`inventory_live.py` (bounded coordinator transport/GET management inventory), focused
`test_inventory.py`, and `INVENTORY_README.md` in that successor. Start with relevant
fresh local acceptance RED, then implement and verify. Do not change provider module,
fixture tests, README/native snapshots or any old packet. Use existing selected private
Content Python environment if dependencies suffice; no installs or credential discovery.

Reuse patterns from the source files at
`.local/e1-a1-activation-readiness/20261105T100957Z/inspect-host-metadata.py` and
`inspect-production-organizations.py` as code, never execute them (they have different
scope and old output). Existing trusted targets are SSH alias `boabab`, config
`/etc/agriplatform/production.json`, and Supabase project `gjbsnxmbhxsvcblzgfts` /
`db.gjbsnxmbhxsvcblzgfts.supabase.co`. Preserve strict host-key checks and TLS.
Use private existing `.env.prod` DATABASE_URL and `/home/ck/.supabase/access-token`
references, never print either value or whole configuration/env files. Original host
content.env supplies S3 credentials; keep those on host. No secret export or arbitrary
command/SQL/URL hooks. The caller approves fixed operations, not opaque receipts.

Host reads: current pointer/configuration hashes/custody, selected exact service/image
identities and running/health state, pending marker presence. Docker inspect only;
no exec/stop/start/recreate or host file writes. Read only selected content.env keys
locally on host to bind the existing S3 endpoint/region and sign ListBuckets; never
export credentials/raw env. Endpoint must be exact HTTPS selected project Supabase
host with expected storage/v1/s3 path, no credentials/query/fragment/alternate host.
Use installed signing library if available, otherwise a narrowly tested fixed GET-only
SigV4 signer using stdlib; do not install on host or exec a running service. Strictly
refuse redirects/unexpected targets. ListBuckets only with bounded pages/response and
safe metadata/error selection; no object listing, HEAD or GET of keys/bytes. Do not
present provider-reported bucket listing as independently authoritative completeness.

SQL reads: forced READ ONLY/repeatable-read transaction, bounded connection/statement/
lock waits and total execution. Inspect installed non-system schemas, relevant
relations/columns and exact known owner ledgers; aggregate counts for Content and
optional historical cs source/store/version tables. For cs sources select only
provider/deleted-state counts and allowlisted noncredential destination selectors
(account_name, bucket_name/container_name); never whole settings, credential names or
business/account/session/token row values. Include soft-deleted source/reference counts.
Inspect storage.buckets metadata and per-bucket aggregate counts only. Unknown schema/
column/permission/target remains explicit incomplete, never guessed absent. Roll back.
No auth account/session/user row reads, application associations or live byte reference
exports. This observes deployed scope; it does not certify cross-owner mappings.

Management read: GET-only exact project functions list to observe legacy function
identifiers/version/status, with bearer token private. No full function source or
secret-bearing configuration exports; no other provider calls without exact scope.
Use maximum120second original absolute deadline through all independent operations,
connect/tunnel/listing calls and stream reads. Close only owned tunnel/processes;
record forced termination/nonpasses separately. No retries, fallback hosts/keys or
arbitrary subprocess output. Bounded JSON/XML responses, safe codes/types/status only.
Create-only live-inventory01 private output; files0600/dirs0700. Capture tool/source
hashes, exact commands (no credentials) and selected observation time/target references.
Failing observations must still yield a safe retained receipt; do not print exception
text, provider bodies, signed URLs or secret values. Respect sandbox approval routing.

### Read-only inventory acceptance

- Given a fresh fixture and fixed selectors, when metadata collection runs, then only
  approved read operations/fields execute; actual observed types/counts/identifiers
  are retained privately and terminal output contains only safe aggregates/status.
- Given wrong target, redirect, unknown columns/providers, absent relations, unreadable
  config, malformed/paginated provider response or unavailable authority/route, then
  retain exact safe incomplete state. No fallback, mutation or fabricated absence.
- Given an expired/hung/slow response, when the original deadline expires, then bounded
  owned-process/tunnel cleanup and incomplete evidence survive; no deadline reset.
- Given SQL and host observations, when deriving readiness, then legacy/managed writer
  authority, reference mapping, fence/SQL-byte consistency/recovery and full A1/E1
  remain unqualified. Metadata is not permission for consequential actions.

After local affected checks pass and coordinator can inspect exact script source,
report ready-for-live to coordinator before executing. Coordinator will launch the
single reviewed read-only invocation under the user's existing exact authorization;
this internal source check is not a new user approval gate. No root doc edits.


### Live metadata attempt01 and bounded correction scope

The coordinator executed the authorized fixed read-only inventory once. Retain
`live-inventory01/` unchanged:42.845seconds; management observed zero functions;
SQL observed expected current ledgers, Content10legacy/10owned, cs2sources but0store/
0version references, storage2buckets/30objects in pts-private. Overall incomplete is
truthful because optional historical/Leave ledgers are absent. The host stopped at
`inspect_unavailable` (actual docker inspect exit1, stopped normally) before S3; selected
pointer/config/file hashes were captured. No private bytes or changes were made.

The user's read-only inventory grant persists for a concrete source correction.
This is not authority to retry writes, fall back to another target or discard attempt01.
Next correction dispatch: reproduce the actual Docker selector/format defect against
a fresh isolated container (not retained fixtures), repair fixed metadata extraction,
and qualify a new fixed host-only follow-up writing create-only `live-inventory02`.
Use actual supported Compose identities from the preserved source, and handle a
container without health metadata. Derive actual IDs through exact project/service
labels if default synthesized names are not authoritative; unknown/missing/extra
bindings remain incomplete. No broad container env/argv/health-log payloads.

Do not repeat the already-observed SQL/management reads just to finish host/S3.
Add a fixed host-follow-up CLI route (no arbitrary target/command/URL hooks), retain
sources/tool/command/deadline/cleanup receipts as in attempt01, with all readiness
claims false. A fresh120second host-only execution under the same user read-only
scope is deliberate verification of corrected code, not a transport auto-retry.
Source-check handoff to coordinator before the actual execution. Update private
INVENTORY_README and a separate repair-result receipt; preserve original implementation
and qualification files/source snapshots. No root doc edits by implementer.


### Provider parser follow-up after the host correction (queued)

Actual read-only storage.buckets metadata includes existing bucket
`content_kok-home_dev` as well as pts-private. The provider transport configuration's
AWS-only bucket-name grammar currently rejects underscores before any wire request.
It must accept this actual Supabase identifier safely within the same explicit
expected-bucket-set contract; never omit the bucket or relabel it. After the current
host correction dispatch completes, re-engage the original provider implementer for
this bounded correction and a fresh wire case containing an empty underscore-named
bucket alongside the Content bucket. Preserve all current source snapshots/results;
new final evidence must bind the corrected parser/test/fixture sources. Unknown,
missing/duplicate buckets still refuse; no hosted mode or real-byte request is added.
Do not begin this queued dispatch concurrently with the current implementation agent.


### Continuity checkpoint after user cont

Continue, not a session stop. Actual read-only attempt01 retained; host correction
in progress with metadata_implementation, provider underscore parser correction queued
sequentially afterward. New independent reviews not yet started. Root docs/evidence
remain coordinator-owned. Headroom unknown; do not restart planning or repeat closed
adoption/profile tests. Updated activation-next-session.md carries the exact active
state, including the synthetic137 nonpass and separate cleanup. Existing original
provider agent may not remain available after resumed-turn restoration; if unavailable,
use a fresh selected Sol High context-free dispatch for the bounded parser correction.


### Host follow-up observation and active parser correction

The coordinator source-checked and executed the authorized host-only command once.
`live-inventory02/` preserves the corrected source and a nonpass: SSH exit255,
no remote observation; owned local leader stopped without force. Remote custody is
unknown and no host/S3 conclusion can be drawn. No SQL/management replay, byte read,
mutation or retry occurred. This is a route/access dependency, not provider readiness.

Host correction qualification is retained in `inventory-repair01/repair-result.json`:
64 focused passed/2 native skips; separately1 actual Docker native passed with normal
exit0/noOOM and nonce removal. The original nonpasses remain unchanged.

Activate the queued underscore-bucket provider correction now; host implementation
is finished. A fresh context-free Sol High implementer may work only on the successor
provider parser, fixture, focused/native tests and new correction receipts, reading
this spec as sole task truth. Preserve all previous provider and inventory snapshots.
Produce final source-bound affected focused and wire results; no live requests, root
documentation edits, hosted modes or provider writes.


### Increment review checkpoint

Provider parser correction now passes69focused/35fresh wire cases; current source
hashes match the new native snapshot. Host correction passed64focused/2skips plus
1fresh actual Docker native. Existing SQL native proof is reused unchanged because
SQL implementation is unchanged. The isolated fence-test project/bucket question is
pending; host02 SSH255 remains a retained nonpass, with unknown remote custody.

Review this new successor increment and seven coordinator-owned delivery records
against their preserved session preimages. Exclude unrelated pre-existing dirty work
and the unchanged predecessor implementation; do not mistake the whole baseline
diff for this session's work. Preserve full coordinator diff including this spec;
the blind/verification diff excludes this claims file, which only Edge receives.
Three independent layers must finish before triage. Frontmatter in-review records
this incremental review only; parent executor task/A1/E1 remain incomplete. No commit
or done transition is authorized while required work remains.


### Provider/metadata increment — review round1 triage

All three independent layers finished before triage or repairs. Each finding below
is separate; N-B1 and N-V3 share a repair group. Source preimages are preserved in
`review/source-before-repair/`; reviewer results in `review/*-round1.*`.

| ID | Layer | Verdict / route | Verified evidence and disposition |
| --- | --- | --- | --- |
| N-B1 | Blind | medium / patch | sql_inventory returns bounded_json before finally; _close_group only appends commands. A forced tunnel cleanup cannot downgrade observed. Existing custody contract settles direct propagation before return. |
| N-V1 | Verification gap | medium / patch | Pre-verified: ACTIVE legacy-upload wire input never asserts legacy_mutation_paths_active; constant false survives. Add explicit cases for both known mutation slugs/inactive/unrelated/empty. |
| N-V2 | Verification gap | medium / patch | Pre-verified: no remote_custody receipt assertion; constant normal exit survives. Add actual disposable local process255/noJSON through coordinator with host/result unknown-custody assertions. |
| N-V3 | Verification other | medium / patch | Same independently verified early return as N-B1 at sql_inventory; keep finding separate, same propagation fix. |
| N-E1 | Edge | medium / patch | Native finally calls run() with exhausted execution deadline; assertion skips stop/removal/final receipt. Existing independent bounded cleanup phase must run and record outcome even after expiry. |
| N-E2 | Edge | medium / patch | created=True follows successful docker run; timeout after daemon effect leaves false and skips exact nonce reconciliation. Record intent before effect and reconcile exact owned nonce even when launch reply is lost. |
| N-E3 | Edge | medium / patch | Second process.wait(.4) after SIGKILL is uncaught; unreaped leader can throw before stream closure/custody receipt. Preserve termination_unconfirmed/nonpass with closed local streams, never claim reaped. |
| N-E4 | Edge | medium / patch | collect parses one read then custody reopens config/pointer/compose. Concurrent replacement can bind hashes to other bytes; Content env also rereads before signing. Derive metadata hashes from the same bytes/stat observation consumed, no atomic-host-snapshot claim. |

Seven direct patch groups; existing state/contracts determine these fixes. No new
public surface, live effect or provider authority. Re-engage metadata implementer
with exact fixes; only affected metadata checks/native fixture run. Provider69/35
and unchanged SQL native evidence are reused; no production retry. Retain prior
RED/GREEN/native/live receipts byte-identically; new source-bound repair evidence.


### User target clarification and supported-mechanism prerequisite

The user replied that the existing Supabase project was intended and asked whether
a bucket should be created. This is not creation or write approval. The coordinator
asked the user to hold creation while verifying the mechanism. Official provider
migration guidance (checked2026-11-06) describes database defaults as only a soft
freeze; generated S3 keys bypass RLS. No complete supported fence/drain was established.
`SUPABASE_FENCE_QUALIFICATION_PROPOSAL.md` retains source links, scope distinctions and
an unsent support question. A bucket alone cannot isolate project-wide effects or
satisfy this gate. Obtain supported procedure first, then qualify exact isolated
resources/effects. No provider support message, test resource or mutation executed.


### Provider/metadata repair closure and boundary

Three existing reviewers independently checked repair01.diff/current sources after
all original findings were triaged. All N-B1/N-V1/N-V2/N-V3/N-E1/N-E2/N-E3/N-E4 closed;
no supported new finding, no deferrals. Reports are coordinator transcriptions in
`review/*-repair01.md`. Verification reviewer independently passed2process cases;
9socket cases were sandbox infrastructure nonpasses, explicitly not passes. The
coordinator's authorized local fixture checks cover them successfully.

Coordinator full affected verification:76passed/4intentional native skips in2.35s,
then3fresh actual Docker scenarios passed in1.74s. Each records stopped exit0/noOOM/
noDead/exact nonce removal; current source hashes match snapshots. Native cases include
metadata, expired execution after actual creation, and discarded successful launch
reply followed by exact nonce reconciliation. All REDs/nonpasses remain preserved.
Provider69focused/35wire and unchanged SQL native evidence are reused source-bound;
no completed adoption/profile/old240 suite or live request was replayed.

This increment is reviewed; the parent executor capability and A1/E1 are incomplete.
Return frontmatter to in-progress at the boundary rather than falsely mark done.
User has been asked to obtain the supported fence/drain procedure using the unsent
question; no bucket creation is needed yet. Host02 SSH255/unknown remote custody also
remains open. No further provider effects, support message, commit/push/publication.
Selected implementation:Sol High sequential; reviewers inherit coordinator capability.
Actual model/usage is recorded only when exposed by the local usage collector; elapsed
project time is unknown because this continuation includes a user pause/resume.
Five impacts: scaffold/UI/context/accepted ADRs unchanged; tooling/evidence/docs only.


### User-requested stop at scoped-release RED checkpoint

User explicitly requested: “please stop at an opportune time”. The coordinator asked
scoped_release_roles to finish only the already-started bounded native RED and its
owned cleanup, then stop before new implementation/GREEN/review. The existing active
approved scope remains in-progress; no tasks or activation gate are falsely closed.
Current private checkpoint.json/verification.json record exact terminal custody and
next command. Resume that checkpoint; do not rerender/replan or revive the superseded
provider-support/global-fence prerequisite. Host route observed connection_timeout/
SSH255; existing backup metadata observed8physical records/latest completed02:35UTC,
PITRoff. Neither read changes production or proves a current restore. No commits/push.


Stop checkpoint final: native RED02 intentionally failed existing_project_acl_preservation
on fresh PG17/TLS; original bootstrap removed existing PUBLIC CREATE, changing shared
ACL. Source hashes unchanged. red01 was a sandbox image-inspection nonpass with zero
creates. red02 exact nonce cleanup/reconciliation complete: stopped exit0/noOOM/noDead,
container and network removed. No running test/fixture remains. test_scoped_roles.py
and README are preserved; prepare_leave_roles.sql and GREEN/review are not started.
Resume by implementing scoped SQL, then the exact GREEN command in checkpoint.json.
Do not rerun RED02 or old qualifications merely to resume. Stop is the user's request;
parent/A1/E1 remain incomplete, not marked done. No new support or bucket dependency.


### Scoped release review — 2026-11-07

All three independent context-free layers completed before triage. Blind found no
supported issue. Each finding below is separately assessed; all route to existing
verification/source-custody corrections and add no runtime public surface.

| ID | Layer | Verdict / route | Evidence and disposition |
| --- | --- | --- | --- |
| S-E1 | Edge | medium / patch | Driver main checks HEAD only before suite.run; git diff can contain tracked migration edits at the same HEAD. Native source hashes would then bind altered bytes under an approved-commit label. Refuse dirty approved API input before resource creation; prove on a disposable local checkout without changing approved source. |
| S-V1 | Verification | medium / patch | Driver green assigns passwords immediately after scoped provisioning and only later checks SCRAM. A fixed setup password would be overwritten and escape detection. Assert all three initial password verifiers absent before assignment, without logging values. |
| S-V2 | Verification | medium / patch | Role rolinherit and membership presence checks do not cover membership inherit_option; actual migration later explicitly SET ROLE. Prove original migrator cannot create Leave objects before that transition. |

No finding is deferred. Source custody and the two permission assertions are the
remaining repair work; retain GREEN02 as its original pre-repair proof.


Scoped repair closure — 2026-11-07: S-E1/S-V1/S-V2 are repaired, none deferred.
The unchanged scoped SQL is now qualified by final GREEN03:51native checks across four
fresh PG17/TLS fixtures, all stopped exit0/noOOM/noDead and exact nonce resources
removed. Separate disposable-checkout proof verifies dirty-source refusal at the same
HEAD before any resource start; approved source remained unchanged and no commit was
created. Focused repair native33checks passed before coordinator final full run.
Coordinator inspected the repair diff and actual source/result/cleanup evidence; all
three layers completed and all supported findings closed. GREEN02 remains original
pre-repair49check evidence, not current-source proof. Whole previous packets retained.

The active scoped role/release-plan increment is complete and reviewed. Parent spec
returns to in-progress because actual hosted activation/A1/E1 are incomplete. No commit,
push, publication or production effect. Next authorized local task is concrete
E1-CONTEXT story readiness using the approved source map and source-bound local People/
protected-entry prerequisites; retain actual A1 external acceptance as open. No dependency
is silently marked complete. Current closure: ignored continuation verification/checkpoint
under `.local/e1-a1-activation-readiness/20261107T195118Z-continuation/`.
