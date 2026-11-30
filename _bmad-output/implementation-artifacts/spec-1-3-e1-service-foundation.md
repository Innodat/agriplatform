---
title: 'E1-SERVICE: Generate an independently owned internal service'
type: 'feature'
created: '2026-10-26'
status: 'done'
route: 'dispatch'
review_loop_iteration: 2
baseline_commit: 'faac78ee0da3009ac7b69ca6423a2b74a6139b27'
context:
  - 'AGENTS.md'
  - 'platform/builder-cli/AGENTS.md'
  - 'platform/docs/architecture/contracts/scaffold-environment-and-generation.md'
  - 'platform/docs/development/migration-verification.md'
---

<frozen-after-approval reason="Approved E1-SERVICE scope; user requested next with autonomous implementation and epic-level reviews">

## Intent

Complete the existing public generator's independently owned backend-only variant,
following E1-SERVICE acceptance in epics.md. Reuse P1's renderer/validator/installer
and current runtime-manifest/release adapter. Generate and prove the minimum explicit
PostgreSQL service foundation, preserving owner custom behavior through regeneration.

## Boundaries & Constraints

Use selected Node26.11.1/npm12.2.0/TypeScript7.0.2, Python3.15.0/uv0.13.1 and PostgreSQL17.
Service dependencies/uv.lock are independent; never copy another app's requirements or
server code. No React/launcher, worker variant, employee/domain table, inferred CRUD,
real grant/customer/provider operation, production registration/deploy, commit or remote
operation. Keep prior uncommitted P1/ENV and all unrelated concurrent edits intact.
User autonomy supersedes routine dirty-tree/spec approval stops; this remains one story.

Generate health only. Supply fail-closed injected caller-verification/typed verified
user/scope hooks and bounded outbound HTTP/error adapters for later explicit domain
contracts; no permissive protected endpoint or claim that placeholders prove Access.
Credentials are owner-specific, runtime and migrator distinct, loaded explicitly outside
nonsecret recipes/manifests; no universal platform key or production fallback.

Controlled owner Alembic migration runs separately before activation. Empty baseline
history creates no business table. Prepared schema/roles belong to that owner; runtime
and operator cannot migrate, read the private ledger, switch to migrator or cross owners.
No startup migration, automatic downgrade/repair or second deployment/migration engine.
Actual native proof uses only E1-ENV's disposable Leave acceptance target; never mutate
shared KDG. Preserve failed artifacts/volumes; stop only this acceptance instance normally.

## I/O & Edge-Case Matrix

| Scenario | Expected result |
| --- | --- |
| Valid explicit service/PostgreSQL recipe | Owned API/config/examples/tests/start, migrations, package/image inputs and existing-adapter manifest; no frontend or business objects |
| Missing/invalid/secret/unsupported configuration | Safe typed refusal before publication/start; no secret echo/default production route |
| Conflicting/foreign/escaping/symlink target or pending unknown install | P1 no-overwrite, read-only check and identity-bound recovery guarantees |
| Repeated generation/check/regeneration with owner code/imports | Deterministic nonsecret manifest; custom edits/deletions/behavior preserved; managed drift refuses |
| Unconfigured/spoofed caller/context or wrong typed scope | Fail closed; no authority inferred from raw headers/private network |
| Explicit test verifier/dependency integration | Typed verified context only; owner-specific credential and total bounded HTTP wait; safe failure/log handling |
| Controlled setup/upgrade/repeat/failure | Only declared owner history changes; actual restricted identities, runtime DDL/cross-owner denial and failure blocks activation |
| Startup/container | Independent Python3.15 runtime health, non-root hardened isolated image, no migrations/setup credential or leaked env artifacts |

</frozen-after-approval>

## Code Map

- `platform/builder-cli/src/generate.ts`: existing strict CLI; extend owner routing and
  composition catalogue for services without weakening apps. Preserve check/recovery.
- `src/recipe.ts`, schema exporter/catalogue: add bounded explicit service profile;
  derive owner schema/role/env names safely (fit PostgreSQL63-byte limits). Reject
  unsupported profiles. Auth hook qualification is limited to fail-closed integration.
- `src/service-renderer.ts`: preserve internal renderService/renderHttpFiles candidate
  behavior shared with P1. Add separate public service map/templates, reusing neutral
  error/HTTP sources without changing KDG managed outputs unnecessarily.
- `src/scaffold-install.ts`: reuse extension snapshots, generated/seed ownership and
  guarded recovery; no competing installer. Existing generated root README collisions
  should refuse; use dedicated scaffold guidance for doc-only owner coexistence.
- `templates/application/database-tools/owned_migration.py` and native checks: proven
  neutral bounded migration transaction/denial oracles; emit owner Alembic configuration,
  empty baseline and focused native fixture adaptation rather than copying KDG server.
- `platform/deployment/release.py`: validate_manifests/load_manifests(root), runtime_contract
  and coordinate supply isolated manifest/group validation and activation failure behavior.
  Production registry is untouched. `tests/container_smoke.py` may gain explicit isolated
  root/selection support preserving defaults; no new deployment runner.
- Existing service pyproject/runtime tests and pinned Python cache supply independent
  uv lock/install/HTTP tests. Add SQLAlchemy2.1.4/psycopg[binary]3.3.6/alembic1.20.0/httpx0.28.1
  only to this public service profile as needed, not the P1 shared minimal API.

## Tasks & Acceptance

- [x] Public service generation acceptance — observe failure first; cover matrix, exact
  error identifiers, target/ownership/recovery safeguards and custom behavior after regeneration.
- [x] Generator/schema/catalogue/public service renderer/templates — add one supported
  service configuration with loopback local start, selected PostgreSQL owner layout,
  safe examples, hooks, independent dependencies and generated-versus-owner guidance.
- [x] Generated persistence — controlled migrate entry, ordinary Alembic owner-only
  history, bounded existing transaction helper and separate runtime/migration environment;
  prepared roles/schemas stay explicit setup, not API startup. No domain tables.
- [x] Generated package/runtime-manifest — independent Python3.15 image inputs and
  Dockerfile/env/health/dependencies/migration mapping validated through existing adapter
  in a disposable root, never register production. Runtime secret material stays out of image.
- [x] Actual public-output qualification — two deterministic targets, custom pure behavior
  still runs after regeneration, independent locked install/tests/start/health, fail-closed
  hook and bounded HTTP tests, actual owner native setup/upgrade/repeat/denials/failure,
  hardened non-root container health and release-coordination failure gate.
- [x] Application regression — affected P1 tests/parity and actual public application
  runtime proof still pass; shared HTTP changes cannot silently break app output.
- [x] README/example/changelog/contracts and Leave evidence/tracker — exact RED/commands/
  source identities, requirement-to-test mapping and five impact decisions; close only SERVICE.

Given public output and explicit local runtime inputs, when its documented commands
run, then the service installs/starts independently with health only. Given separate
prepared restricted identities, when controlled migration and API startup run, then
only owned history is applied separately and actual runtime DDL/cross-owner denial is
proved. Given custom behavior, when regeneration runs, then that behavior still works.
Given isolated manifests, when migration fails, then existing coordination blocks activation.

## Implementation Notes

Root owns native target startup/private fixture credentials and final proof/evidence;
implementation agent owns code/templates/tests and a portable public service qualifier.
Use service-specific new templates to preserve current P1 output. Root will supply a
private owner fixture URL file/adapter for native proof; never print secrets. The local
cached OS carrier is python:3.12-slim-bookworm at immutable digest
sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e;
container runtime must instead use the explicitly copied selected Python3.15 standalone
and independently locked dependencies. Package the explicit runtime bundle as a build
artifact; never silently fall back to the carrier's Python3.12. No pushes/pruning.

Scaffold changes with first consumer; no shared UI. Generated agent guidance links
BMAD/repository/ADR authority and actual commands. Documentation/runbook/evidence update;
accepted ADRs unchanged. Broader builder/Scribeswell gaps from P1/ENV remain unqualified.

## Spec Change Log

Loop2: selected raw-owner binding was missing from the non-frozen package plan. Reverted builder-only changes, retained KEEP2 working foundation, and re-derived exact source contexts plus all loop2 corrections; frozen intent and unrelated work preserved. See detailed loop2 instructions and triage below.

2026-10-26, review loop1: non-frozen implementation plan lacked owner-editable dependencies,
reproducible production bundle provenance/collision checks, bounded response parsing and
ordinary next-revision authoring. Frozen intent stays unchanged. Reverted builder code
only to the captured pre-story bytes; KEEP root deployment adapter/loopback correction,
public installer/recipe layout, all service features/native guard, actual qualifier and
focused tests, plus all P1/ENV and unrelated changes. The reviewed builder version is
retained at .local/leave-service-20261026/review-keep; rederive by preserving that working
foundation and correcting all triaged defects below. Initial proofs remain historical.

## Review Triage Log

| ID | Verdict / route | Evidence |
| --- | --- | --- |
| Blind1 | medium / patch (moot on rederive) | Public substitution omits the existing trailing-separator normalization; accepted sample_ produces invalid sample- metadata. |
| Blind2 | medium / patch (moot on rederive) | PostgreSQL reserves pg_ object/role names; service validation currently accepts an unprovisionable owner. |
| Blind3 | medium / bad_spec | Public pyproject is protected generated content; no supported owner dependency edit survives regeneration. Existing dependency surface should be an owner seed. |
| Blind4 | medium / bad_spec | Dockerfiles accept manually prepared bundles without binding them to the owner lock; production packaging needs an executable reproducible path and checked provenance. |
| Blind5 | medium / bad_spec | Owner-code COPY follows managed runtime COPY; a same-name owner import can replace managed security/startup modules. Packaging must refuse these demonstrated collisions. |
| Blind6 | high / bad_spec | get_json buffers an unbounded response before parsing, allowing dependency-driven memory exhaustion; a fixed bounded response is needed. |
| Blind7 | medium / bad_spec | Synchronous unbounded JSON parsing cannot be interrupted by asyncio.timeout; bounded bytes and off-loop parsing must preserve the caller deadline. |
| Blind8 | medium / bad_spec | Explicit remote HTTP currently transmits the owner bearer credential in plaintext. Keep HTTP only for exact loopback development and require HTTPS remotely. |
| Blind9 | medium / bad_spec | The generated history lacks script.py.mako, preventing ordinary owner revision creation; provide the Alembic template and qualified authoring command. |
| Blind10 | medium / patch (moot on rederive) | Generated injected-verifier tests cover only immediate returns; exception, timeout and cancellation behavior is unprotected. |
| Edge1 | medium / patch (moot on rederive) | Same trailing-underscore package failure as Blind1, independently traced. |
| Edge2 | high / patch (moot on rederive) | SQLAlchemy query user overrides the checked URL username; reject authority-affecting query input before engine creation. |
| Edge3 | high / patch (moot on rederive) | Inspected Docker binding is IPv4 only; localhost can select an unrelated IPv6 listener. Fixture URLs must use exact127.0.0.1. |
| Verification1 | medium / patch (moot on rederive) | Pre-verified gap: removing the verifier timeout leaves all current tests green. Add a stalled verifier case with an independent outer watchdog. |

### Loop2 findings

| ID | Verdict / route | Evidence |
| --- | --- | --- |
| Blind2.1 | medium / bad_spec | Raw selected owner source hashes are not retained/build-bound, so current owner edits can silently produce stale packaged behavior; plan must include selected source binding via exact safe context paths. |
| Blind2.2 | high / patch (moot on rederive) | Existing provenance checks named migrations only; a newly added executable revision is copied into the image without being recorded. Compare full current migration membership. |
| Blind2.3 | medium / patch (moot on rederive) | Migration image omits the already selected owner-code bundle, so a revision importing an explicitly packaged helper fails. |
| Blind2.4 | medium / patch (moot on rederive) | Fixed baseline compatibility_inputs omit future history; reference the package provenance file carrying the complete current migration inventory through existing adapter file inputs. |
| Blind2.5 | medium / patch (moot on rederive) | Explicit fastapi.py/httpx.py/sqlalchemy.py can accidentally shadow installed required framework modules; extend existing reserved import guard. |
| Blind2.6 | medium / patch (moot on rederive) | Byte-only inventory ignores executable-bit drift; selected Python may become unstartable while verification stays green. Bind required modes. |
| Blind2.7 | medium / patch (moot on rederive) | Default editable production installs can retain source paths outside image. Use ordinary uv noneditable production installation. |
| Blind2.8 | medium / patch (moot on rederive) | Probe cwd is owner output, selecting raw custom code instead of bundled imports. Assemble an isolated runtime layout and prove packaged code executes. |
| Blind2.9 | medium / patch (moot on rederive) | Pure verification tests and positive packaging do not exercise executable packaging refusals/artifact retention. Qualify actual CLI failures in portable proof. |
| Blind2.10 | medium / patch (moot on rederive) | Refusal of existing bundle is safe, but fresh-owner advice supplies no concrete repeat-build path. Document and execute explicit unique archival rename plus repackage without dropping owner changes/history. |
| Edge2.1 | high / patch (moot on rederive) | Independent same demonstrated unrecorded-migration addition as Blind2.2. |
| Edge2.2 | medium / bad_spec | Same raw owner-source binding gap as Blind2.1, independently traced. |
| Edge2.3 | medium / patch (moot on rederive) | Same missing migration helper copy as Blind2.3. |
| Verification2.1 | high / patch (moot on rederive) | Verified reproduction adds0002 after recording provenance; verify succeeds and Dockerfile copies it. Same membership defect as Blind2.2. |


### Loop3 findings

| ID | Verdict / route | Evidence |
| --- | --- | --- |
| Blind3.1 | medium / patch | Existing raw-source hashes omit selected directory membership; adding a plugin module is a demonstrated missing-input state. Retain selected roots, compare membership and expose only their supported Python members for verification. |
| Blind3.2 | medium / patch | Interpreter copy includes its inherited site-packages. A contaminated selected prefix can carry undeclared dependencies despite separate production install; omit those inherited directories. |
| Blind3.3 | medium / patch | Required stdlib and installed-module names exceed the fixed reserved list; urllib.py can break health import. Extend the existing collision guard using actual module names. |
| Blind3.4 | medium / patch | Directory traversal modes are missing from inventory, allowing an inaccessible runtime path despite unchanged file modes. Record directory modes and verify drift. |
| Blind3.5 | medium / patch | Immutable installed revision test assumes baseline head even after the supported second revision. Derive current copied head while preserving the follow-head assertion. |
| Blind3.6 | medium / patch | Installed test forbids any future owner route, conflicting with explicit owner API extensions. Retain health contract, leave initial health-only assertion in generator acceptance. |
| Blind3.7 | medium / patch | Export test fixture omits custom Python imports accepted by qualifier. Include required owner Python layout safely and rerun generated tests after supported customization. |
| Blind3.8 | medium / patch | Native network binds IPv4 loopback exclusively (native_cli.py network BINDING contract); existing IPv6 probe can refuse an unrelated listener. Observed review3 deployment RED confirms. |
| Blind3.9 | medium / patch | Failed smoke containers are removed with no retained safe state. Capture selected bounded run/health/exit/oom state before cleanup; never env/log/payload dumps. Observed RED confirms missing artifact. |
| Blind3.10 | maybe-false / defer (unverified medium) | Four original broad file failures lack diagnostics; source causation is undetermined. All four pass focused checks (recipe in62, remaining3 in7). Original concurrent whole suite remains unqualified; an uninterrupted configured combined run with retained child diagnostics must settle concurrency/ordering causes. No result/expectation is changed. |
| Edge3.1 | medium / patch | Same selected-directory membership defect as Blind3.1; plugin additions can be omitted without changing existing files. |
| Edge3.2 | medium / patch | Same incomplete required-module collision guard as Blind3.3, with uuid/dataclasses examples. |

Loop3 verification reviewer reported no verification gaps. Patch groups: selected imports;
clean interpreter; collision checks; modes; extension-compatible tests; IPv4 publication;
safe smoke diagnostics. Source patches require full affected verification before closure.

## Verification

Use existing pinned tools/caches recorded by P1. Smallest service acceptance first,
then affected builder/deployment tests, type/schema/parity, actual generated service
native/container proof and actual P1 application proof. Retain failures and exact
source/tool/output/log identities. Never use root dev/build as verification.
Custom tracker key: 1-3-e1-service-generate-an-independently-owned-internal-service
in _bmad-output/implementation-artifacts/leave-sprint-status.yaml. No inferred whole-epic
or authentication/provider/business/release activation completion.

Verification results: focused builder60 passed; generated native/production/container proof28YKki and application regressionYh2uqh passed. Type/schema/KDG parity passed. Exact commands, retained failed helper attempts, boundaries and identities: apps/leave/docs/testing/e1-service-scaffold-evidence.md. Actual container migration repeat and existing release failure gate passed. Internal review pending.

## Review re-derivation instructions (loop1)

Root owns deployment adapter, docs and final native/container/app verification. Re-derive
builder changes from the retained KEEP files listed in
.local/leave-service-20261026/rederive-paths.json under review-keep (same relative paths).
These contain the proven service foundation and are positive preservation inputs, not
current source. Preserve working code/tests while correcting every review finding above.
Do not modify repository root AGENTS or KDG, and do not touch root-owned deployment files.

Make pyproject.toml an owner seed (remove generated warning); prove a declared extra
dependency survives regeneration and an independently updated lock/install. Normalize
trailing separators in package names and reject pg_ service owners before publication.
Reject runtime database URL query authority overrides (reject all query parameters for
this minimum profile). Guard private native fixture URLs to exact IPv4 127.0.0.1.

Add an executable generated production packaging command with explicit selected
Python3.15/uv0.13.1/cache inputs, frozen independent owner lock, absent production env,
production-only dependencies and explicit owner imports. No ambient/download/tool fallback.
Bind bundle provenance to pyproject/uv.lock plus packaged files, and verify that binding
in both image builds; stale bundles fail. Reject owner-code collisions with managed
runtime modules. Keep build context repository-root, separate migration/API images,
non-root execution and no secrets. Document the command in SCAFFOLD.md. Reuse this command
in prove-public-service.mjs instead of bespoke manual bundle construction. Packaging must
preserve failed artifacts, not delete user paths. Tests must demonstrate stale-lock/bundle
and managed-module-collision refusal. Keep custom behavior42 working after regeneration.

Bound outbound response bytes (fixed1MiB maximum), stream under total deadline and parse
bounded JSON off the event loop so caller timeout remains effective; safe errors conceal
content. Reject non-loopback HTTP bearer destinations, retain exact localhost/127.0.0.1/::1
HTTP development and HTTPS remote. Qualify oversize, slow body, malformed data and origin
refusals without leaking credentials. Add exception/stalled-verifier/cancellation tests
with independent outer watchdog. Preserve cancellation rather than turn it into success.

Emit ordinary Alembic script.py.mako and document explicit revision authoring using the
owned Alembic config (no startup migration). Test creating a revision normally. Root can
apply an empty authored revision in disposable native qualification if appropriate;
keep baseline/native oracle unchanged for reproducibility. No business table needed.

Run failing-first focused tests for the defects, then only affected builder/generated
checks. Root runs final larger proof. No commits or remote operations. Read all frontmatter
context first, report source changes and exact tests/results and any incomplete work.

Post-rederive verification correction: proof-yPROBc passed32 generated tests and12 native-fixture guard tests, then refused the direct typing-extensions4.15.0 fixture pin because selected Pydantic requires>=4.16.0. Correct the fixture to the already independently resolved4.16.0; preserve this failed proof and rerun, never change the resolver failure expectation. Focused builder62 and actual application proof-S0RttY passed.

Final re-derived qualification: proof-Lx5qmw passed native and generated packaging/final-byte verification; current container proof container-ba0ddc2e12c0 passed including actual stale-lock build refusal and migration release gate. Application proof-S0RttY has no source drift. Builder62, deployment78, generated32, fixture12 passed. All14 initial findings corrected; second independent review pending.

Review loop2 change log: frozen intent unchanged. The remaining non-frozen plan gap is
binding selected owner sources at image build, requiring exact source context inputs.
Reverted only builder-owned changes to pre-story baseline, retaining all successful
loop1 code in .local/leave-service-20261026/review-keep2; root deployment/docs/native
state and P1/ENV/unrelated changes remain preserved. KEEP all proven generator, native,
caller, bounded HTTP, packaging/provenance and image isolation behavior. All previous
proofs remain historical, including fully passing proof-Lx5qmw/container-ba0ddc2e12c0;
source changes require a fresh final qualification. Carry every earlier fixed behavior.

## Review re-derivation instructions (loop2; supersedes loop1 restoration path)

Restore the positive foundation from review-keep2 for each relative path in
.local/leave-service-20261026/rederive-paths2.json, then correct all loop2 findings.
Root owns docs/deployment/final proofs; builder sources/templates/tests/portable qualifier
are this agent's work. Do not change source after reporting frozen.

Bind explicitly selected owner Python source hashes in provenance and ensure the exact
selected raw files reach the discarded verification build stage. Existing image ignore
inputs may become owner seeds maintained by the packaging command, using a deterministic
safe allowlist of fixed inputs plus validated exact selected Python import paths; never
allow arbitrary owner-directory context, env/private files, path escape, symlinks or glob
metacharacters. Regeneration must preserve these supported packaging updates. The final
image still copies only explicit runtime files/selected imports and discards binding.
Both images must refuse source edits after packaging. Document ownership clearly. A thin
managed base context file is permitted if needed, avoiding duplicated allowlist definitions.
Do not create a new deployment runner or change production registry.

Verification compares full current migration file membership and hashes with provenance,
not merely recorded paths. Bind executable modes to packaged bytes. Reject collisions
with required installed framework modules using the existing owner-import guard. Install
production dependencies with ordinary uv --no-editable. Include selected owner imports in
migration image; qualify a real authored revision importing a selected helper (no business
DDL needed). Add runtime-bundle/provenance.json to existing migration group's compatibility
inputs so complete new owner history participates in release evidence after packaging.

Probe packaged behavior from an isolated assembled runtime layout, outside owner source
cwd, and assert import origins point to that layout. Portable proof must execute actual
package CLI refusals for lock mismatch, unavailable offline dependencies and managed-module
collisions, preserving failed work and prior bundles. Document and execute repeat packaging:
explicitly archive existing runtime-bundle to a unique retained path, then package the same
owner source again, preserving custom files/migrations. No automatic deletion/repair/new
release activation. Keep existing-bundle refusal and record archive/rebuild identities.

Failing-first focused tests for migration addition, raw owner edit, mode drift and helper
availability; then only affected generated/builder tests. Root reruns native/container/app
qualification. Current selected tool paths are in .local/leave-service-20261026/run-proof.sh.
Do not run native qualification while code is changing. No commits/remote operations.

Loop2 helper proof note: disposable service_probe_1026a currently has0001_baseline. A deterministic ordinary empty0002_helper revision importing selected helper/assert42 may be authored by the portable proof and used as its expected native head; no business DDL, downgrade/reset/repair. Capture it in output/provenance. Future repeats retain that supported history. A smaller ordinary-authored-revision/image execution proof without database writes is also acceptable when it proves the helper import executes in the migration image.

Final loop2 qualification: proof-OfWful passed native head0002_helper, generated packaging/refusals/archive/rebuild and immutable-byte verification. container-95d8f440a4c2 passed both images plus all3 actual stale-input refusals and release gate. Application proof-sJUWFr source-bound passed. Focused builder62+additional7, deployment78, generated36, fixture12 passed. Third independent review pending.

Final patch qualification: proof-Wmdj3Y passed native head0002_helper, generated packaging/refusals/archive/rebuild and immutable-byte verification. container-182bbe7a32b8 passed both images plus all3 actual stale-input refusals and release gate. Application proof-RiqHN5 source-bound passed. Combined builder69, deployment80, generated54 before/after customization, fixture12 passed. Three independent reviews triaged40 findings:39 corrected, one unverified broad-suite concern deferred explicitly; all required current-story checks passed. Normal acceptance stop succeeded with volumes retained.

Closeout: all40 independent findings triaged;39 corrected and the undiagnosed whole-builder concern recorded as unverified medium deferred work. Combined affected69, deployment80, generated54 before/after owner changes, fixture12, type/schema/parity, real native/images/refusals and actual P1 browser proof passed. Final source-bound proof-Wmdj3Y; application proof-RiqHN5. Disposable acceptance stop receipt v5-stop-155058345037.json succeeded; volumes/evidence retained. No commit/push/production operation; next dependency E1-ID-A, Epic1 still in progress.
