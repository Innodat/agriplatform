---
title: 'E1-A1: Qualify Leave against deployed hosted owners'
type: feature
created: '2026-11-05'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: 99d9cdc9a8ef48040f24b4057189eeffe7003ffe
story_key: 1-14-e1-a1-sign-in-and-enter-an-authorized-leave-organization
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/apps/scribeswell/.local/shared-adoption-identity30/apps/scribeswell/docs/SHARED_PRODUCTION_ADOPTION_HANDOFF.md'
---

<frozen-after-approval reason="user-directed bounded qualification; production separately gated">

## Intent

Qualify the existing Leave pilot against completed shared production adoption, fix
local release integration, and prepare concrete activation/recovery for leave.machon.io.
Consume existing owner contracts/tooling; shared adoption must not repeat.

## Boundaries & Constraints

Preserve dirty main, unrelated work, fixtures and historical evidence. Bind actual
hosted31/20 histories, hosted-e1-v1 and exact source/reference/image custody separately
from selected canonical30/19 contracts. Preserve all six existing services, active
Studies/enrollment settings, PtS corpus/files and independent frontend. Use controlled
Leave-only migration and qualified invocation/recovery. Fresh uniquely owned synthetic
local proof is allowed; positive sources remain immutable. Managed changes use generators.

No history alias/stamp, canonical ancestry on hosted owners, invented proof booleans,
shared re-adoption, cross-app runtime import or implicit Leave grants. No commit/push,
production mutation/migration/configuration/provider/grant/site/publication/activation,
KDG work or Reference activation. Read-only safe inspection is allowed. Keep A1/E1
open, prior Microsoft2/1/0 evidence and missing-session nonpass; no invented device results.

## I/O & Edge-Case Matrix

| Boundary | Required outcome |
| --- | --- |
| Qualified canonical30/19 | Existing supported behavior retained. |
| Exact qualified hosted31/20 | Explicit source/reference/image-bound admission; actual ledger names retained. |
| Unknown/malformed/missing/stale profile or proof | Refuse before effects; no fallback. |
| Hosted preparation | Complete retained inventory/settings/routes/frontend; only Leave migration; unsafe whole-registry invocation refused. |
| Leave migration failure/uncertainty | Block activation; retained evidence and explicit reconciliation/recovery. |
| Missing target/site/provider/pilot inputs | Concrete blocked plan, no deployment readiness claim. |

</frozen-after-approval>

## Code Map

- `platform/deployment/host-release.py:preflight/deploy`, `release.py:load_registry`: canonical-only gate and unsafe all-group migration selection.
- New `platform/deployment/{leave_hosted.py,prepare-leave-hosted.py}`: bounded build-time qualification/preparation, not another release engine.
- `I=apps/scribeswell/.local/shared-adoption-identity30/`: reuse owner `services/access/hosted/e1_profile.py:trusted_reference/verify` and pure mechanics from `studies_readiness.py` / `apps/scribeswell/deployment/studies_rollout.py:forward_shared_gate/forward_topology`. Consume complete pinned frozen closure; never regenerate reference to bless root drift or copy Studies authority. Root PtS migration adapter lacks I's hosted selection: do not execute ordinary groups.
- `platform/builder-cli/scripts/leave_entry_native_fixture.py` proves canonical only. New `leave_hosted_profile_fixture.py` reuses consumer oracles with explicit hosted source/runtime.
- `apps/leave/api/{migrate.py,tools/prepare_roles.sql}`: restricted owner0002_selection; initial role setup is not repeat-safe.

## Tasks & Acceptance

- [x] `platform/deployment/tests/test_hosted_leave.py` and focused adapter tests: observe genuine hosted-mapping/shared-migration-selection RED; implement all matrix refusals.
- [x] `platform/deployment/{leave_hosted.py,prepare-leave-hosted.py,host-release.py}` and affected owners: qualified hosted branch and retained-inventory preparation, preserving canonical behavior and existing consumers.
- [x] `platform/builder-cli/scripts/leave_hosted_profile_fixture.py` and consuming tests: actual isolated hosted-owner/Leave HTTP proof for admission, selection/audit, current-session/preferences, dedicated-key/cross-scope denial and controlled Leave migration failure/repeat/recovery. Bind sources/tools/targets; preserve canonical proof and fixtures.
- [x] `platform/deployment/LEAVE_PILOT.md`: actual completion/source/frontend identities; Leave-only activation/recovery/invocation; exact roles/paired keys, organization grants, callback/site/TLS and protected evidence requirements. Unbound inputs block execution.
- [x] Leave `docs/{implementation-handoff.md,implementation-plan.md,testing/e1-a1-evidence.md}`, BMAD readiness/tracker: supersede stale pending-adoption status with dated evidence; preserve history and record five impacts/results.

Given selected frozen hosted owners, when actual Leave consumers and preparation run,
then supported entry/selection/preferences/session and release guards pass without
shared migration, inventory loss or frontend/Studies changes. Given missing production
bindings, when reporting readiness, then distinguish local proof from blocked activation.

## Implementation Notes

User authorizes this bounded preparation and dirty-tree preservation; routine local
checkpoints are covered, production approval remains final. No product question or
irreversible local action. Preimages1144paths: `.local/e1-a1-hosted-profile-qualification/20261105T084929Z/`.
Sol/high dispatch; reviews inherit coordinator. Scaffold parity if affected; shared UI,
agent context and ADR unchanged absent demonstrated need. Docs/evidence update together.

## Spec Change Log

## Review Triage Log

Round1: two context-free reviewers; agent thread limit refused the third fresh
spawn twice. The verification layer reused the read-only integration investigator,
who disclosed retained context and reread implementation/tests independently. This
is a review-independence limitation, not three context-free reviews.

| Finding | Verdict | Evidence and route |
| --- | --- | --- |
| Blind1: Leave URL schemes | medium | target_contract accepts both schemes; runtime_database requires postgresql+psycopg and migrate checks prefix. Reproduced prepared unit fixture has incompatible plain scheme. Patch exact consumer validation and test. |
| Blind2: Directory CORS override | medium | retained_topology checks Access/Scribeswell overrides only; copied Directory environment takes precedence over newly written env_file. Patch refuse Directory overrides. |
| Edge1: Directory publication override | medium | Same Compose precedence also permits APP_PUBLISH_LEAVE=true over generated false. Same root cause as Blind2; grouped patch, both outcomes retained. |
| Edge2: current-session native URL | medium | Frozen current_session_native parses native conninfo with exact role/port; generic target validator accepts SQLAlchemy scheme, absent port and pooler role. Patch concrete native constraints, preserving existing production URL. |
| Edge3: missing Directory route | medium | Append loop never verifies a Directory route exists, so absent route skips required browser CORS/discovery preparation. Patch require exactly one. |
| Edge4: cleanup after Auth stop failure | medium | finally stops Auth before DB; command/assertion failure exits before DB stop and shutdown save. Patch independent cleanup attempts and always save observations. |
| Edge5: optimized interpreter | medium | Fixture relies on assert throughout and doesn't reject sys.flags.optimize; -O removes acceptance checks but stages say passed. Patch refuse optimization before resource creation. |
| Edge6: incomplete consumer custody | medium | consumer_sources omits target_contract.py/render_gateway.py/Leave manifest read by prepare; edits can reuse accepted proof. Patch add these exact dependencies and stale-source test. |
| Verification1: changed-source refusal untested | medium | Preverified mutation gap: missing-file test survives removal of digest comparison. Patch isolated present-file overlay with changed content; real frozen source remains untouched. |
| Verification2: migration report refusals untested | medium | Preverified gap: only owner stage is corrupted in existing matrix, native reports remain valid. Patch rehashed contradictory migration outcomes through qualification, proving no preparation output. |

| Coordinator11: preferences exact username | medium | Frozen identity_preferences.configured_database requires exact identity_preferences_runtime, while generic target validation accepts pooler-qualified usernames. Same URL-contract root cause; grouped direct validation patch. |

All findings are caused by this increment and have small direct corrections with no
new public surface or unobserved workflow state. Route patch to the same implementer;
none deferred. Preserve all passing source-native/canonical behavior and frozen owner
proofs. Final native proof must bind corrected sources.


## Verification

Focused RED/GREEN, affected deployment/publication tests, actual isolated hosted-owner/
Leave proof and source custody; use frozen tools/carriers, no production-positive write/
session. Both registry checks, composition --check-only, whitespace and independent
incremental review. Exact commands/failures/limits; no broad/device claim.

Coordinator checkpoint —2026-11-05: read-only public/backend/catalog observations are
under `.local/e1-a1-hosted-profile-qualification/20261105T084929Z/` plus catalog
`20261105T085856Z/production-catalog-readiness.json`. Actual current backend pointer
is7d3781317d6bd18b4ff476cb5671c5b6333db343; frontend7470628602584e3d912f624171c6889b3b79d91e,
attempt2026110501-1/deploy6aec2d0ce1915d44f8a21907. New PtS immutable publication
0f7cc3a06eb54455b5fbc863e9821ef71dc258331577559d94b80094508206ab and gateway CORS
successor are qualified by `apps/pts/docs/evidence/reader-cache-publication-20261105.json`
and its release card. Preserve that current inventory independently of Nov4 source59e2c
hosted-owner proof. All six services run/five APIs healthy, no pending markers; root/pts
HTTP200. Actual31/20, Content5/PtS3/Studies9 and PG17.6 are freshly observed. Leave
schema/roles absent; Access lacks Leave keys/preferences URL/key, while restricted
preferences/current-session roles exist. Current-session uses postgresql:// explicit5432/TLS.
Leave DNS does not resolve. Site/callback/grant bindings remain unverified. No production
mutation, business/account/session-row read or positive-provider action; tunnel stopped.

Parent owns final readiness docs and heavy proof execution; implementer owns adapter,
fixture and focused tests sequentially. First native diagnostic
`native-20261105T090510Z` failed on missing auth.jwt before hosted-owner setup: reuse
the qualified GoTrue allocator initialization, not regenerated references. Fresh owned
container stopped exit0/noOOM, retained; this is a setup nonpass, not an application
acceptance RED. Early audit also requires raw Compose env-file format, exact Leave API
host/HTTPS routing and safe whitelist-only Docker inspection logs. Implementation ongoing.


Closure audit before independent review —2026-11-05: final native7 qualification
b42c0dab7a946029165dac527cce84277249939dc285bad5f92f3980597a8413 admitted by coordinator
against current36 consumer bindings and623 frozen pins/five stages. Source HTTP proof
uses genuine isolated GoTrue; it is not deployed-image/Microsoft/device proof. Fresh
processes/containers stopped normally. Six earlier setup attempts remain separately
retained; native6 earlier pass is superseded by tool-bound native7. Preparation is
verified against synthetic retained topology; no production-bound executable plan or
activation claim. Local branch qualifies hosted evidence; ordinary hosted deployment
is deliberately refused pending a separately qualified executable invocation.

Coordinator independently ran hosted16/host23/release9 PASS, both registry profiles
PASS and composition --check-only PASS. Original canonical test file matches preimage.
Readiness/evidence/handoff/tracker and runbook reconciled with actual Nov5 successor;
all five impact decisions recorded in owner evidence. Review diff excludes inherited
unrelated dirty changes by using captured authorized preimages, including all new files.
No commit/push or production mutation. A1/E1/Reference acceptance states unchanged.


Initial acceptance RED (implementer transcript, exec chunk13b1d0):
`python3 -m unittest discover -s platform/deployment/tests -p test_hosted_leave.py`
ran5, FAILED(errors=5), exit1. Four cases could not import the missing adapter; the
ordinary hosted invocation reached missing public config instead of early refusal.
No separate RED log file was retained. These cases moved into the new dedicated test
file after the original eight canonical cases were restored byte-for-byte.


Final closure —2026-11-05: all11 individually triaged findings repaired through eight
root-cause groups. Same implementer changed only adapter/fixture/focused tests; parent
audited the exact fixes, then independently ran expanded hosted23 (66.313s), host23
(4.131s), release9 (0.082s):55 PASS. Both registry profiles and composition dry-run PASS.
Updated source-bound native09 PASS; coordinator qualified_adoption admitted protected
qualification dc44fe14257ad12c31b054e3bb9a7dc0d2043d5d3bba4ed01a23821eb6422ecb,
39 current consumer bindings/623 frozen pins/five stages. All13 cleanup observations
succeeded; both containers stopped0/noOOM and processes unforced. Initial coordinator
attempt08 failed Docker socket access before any container allocation; fresh09 used
authorized local Docker/socket access. All attempts/evidence remain retained.

Final incremental added-line whitespace PASS;1144 preimages have no unexpected changes,
canonical pilot tests byte-identical, generated sources untouched. Diff rewritten with
all14 changed/new files relative to preserved preimages rather than inherited dirty
baseline work. No deferrals, no production mutation and no commit/push per frozen
boundary (overrides generic workflow commit). Review-context limitation remains
explicit above. This bounded increment is done; production-bound executable invocation,
images/site/callback/grants/recovery/operator qualification remain separate gates.
Full A1/E1 remain in-progress and Reference VERIFY backlog.
