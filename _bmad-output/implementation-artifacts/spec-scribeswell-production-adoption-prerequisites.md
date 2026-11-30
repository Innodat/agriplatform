---
title: 'Studies production adoption prerequisites'
type: 'chore'
created: '2026-10-28'
status: 'draft'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '7eb27133a887b481e84b0c2f2ce2de5c5c112e55'
context:
  - 'apps/scribeswell/docs/STUDIES_TARGET_READINESS.md'
  - 'apps/scribeswell/docs/BOUNDED_STUDIES_ROLLOUT.md'
  - 'platform/docs/architecture/decisions/0052-pts-account-scoped-access-and-coordinated-adoption.md'
---

<frozen-after-approval reason="scope decision pending; existing routine BMAD checkpoint approval retained">

## Intent

Prepare a safe bounded private Studies release against the actual restored production target. Preserve public reading and saved data; stop activation on migration/readiness failure. A short maintenance window is acceptable, and a broad upgrade rehearsal is excluded.

Decision2026-10-28: include the coordinated Identity/Access/PtS prerequisite work, with production unchanged until separate execution approval. Resolve the necessary corpus/Content boundary under accepted ADRs and preserve unrelated staged/working changes in an isolated release checkout.

## Boundaries & Constraints

**Always:** preserve unrelated staged/working changes. Keep existing production protections effective until coordinated replacement. Use owner-reviewed migration/permission contracts and explicit grants; preserve authenticated Expense helper behavior and existing corpus data/identities. Derive any new adoption reference from pinned synthetic bootstrap sources, never the production target. Keep rollback data-preserving and prefer verified forward recovery. Separate local/isolated qualification from production execution approval.

**Never:** infer account grants from legacy organization grants, fabricate readiness, bypass strict owner catalogues, temporarily reopen PUBLIC helper execution, silently add a legacy authorization facade, adopt the mixed Identity0027 worktree, publish or mutate production without concrete execution approval, or treat previous native success as target compatibility proof.

## I/O & Edge-Case Matrix

| State | Required behavior |
|---|---|
| Supported source-bound owner pair and compatible consumers | Eligible for concrete maintenance proposal after focused evidence |
| Actual legacy Identity/Access plus v1 PtS caller | Refuse release; resolve owner adoption and consumer scope first |
| Missing managed-role authority or qualification material | Refuse preparation; obtain explicit supported recipe/proof |
| Failed/unknown migration or readiness | No activation; preserve evidence/data and reconcile actual state |

</frozen-after-approval>

## Code Map

- `apps/scribeswell/docs/STUDIES_TARGET_READINESS.md` and `docs/evidence/bounded-studies-rollout-20261028/target-readiness.json` — actual current target, source/image comparisons and blocked activation evidence.
- `services/access/IDENTITY-MIGRATIONS.md`, `identity-migrations/identity_baseline.py` — existing exact adoption excludes postgres-owned profile/PUBLIC-helper correction. New support needs an independently qualified profile and exact convergence, not comparator normalization.
- `services/access/migrations/versions/0012_strict_grant_integrity.py` — requires registered permissions and complete active grant provenance; no backfill for the three actual legacy PtS grants.
- `services/access/main.py` at reviewed `deb424b0c4d29016917c9df39b540a468ca8e1cf` and frozen image792933 — v1 deliberately returns503; do not alter the qualified runtime/archive to hide the mismatch.
- `apps/pts/backend/clients.py` at actual deployed `2480de173149cc646e8c1c55d088a93c4b196f47` — real image byte hash79eded confirms v1 dependency. Current PtS/Content adoption must follow accepted application/resource contracts.
- `services/access/tools/prepare_studies_runtime_roles.sql` — requires superuser; actual managed postgres is NOSUPERUSER/CREATEROLE. Needs specifically qualified capability-based preparation, not unconditional removal of guard.
- `apps/scribeswell/docs/MIGRATIONS.md` — public corpus already has an explicit ownership/role preparation contract; preserve legitimate defaults, importer and reader.

## Tasks & Acceptance

**Execution:**
- [x] `apps/scribeswell/docs/evidence/bounded-studies-rollout-20261028/target-readiness.json` — retain credential-free actual host/database and deployed/frozen consumer evidence.
- [x] `apps/scribeswell/docs/STUDIES_TARGET_READINESS.md`, `OWNER_READINESS_HANDOFF.md` — record exact blockers, current unchanged public availability and bounded next delivery.
- [x] `apps/scribeswell/docs/STUDIES_TARGET_READINESS.md` and `OWNER_READINESS_HANDOFF.md` — record the 2026-10-28 scope choice and 2026-11-01 ownership clarification: existing Scribeswell/PtS release owns coordinated production adoption; consume completed Leave E1 shared work.
- [ ] `services/access/IDENTITY-MIGRATIONS.md`, owning PtS/Content application contracts — consume the approved, locally implemented account/corpus/Content boundary; investigate remaining precise source-derived target adoption and managed-role gaps, then regenerate actionable implementation tasks in this draft.
- [ ] Reconcile completed E1-PTS-ADOPT contracts/evidence with this actual-target delivery; select an exact source/image/owner-version set resolving frozen Studies Identity0026 versus PtS/Leave Identity0030, then qualify the affected consumers and remaining target-specific adoption/managed-role/recovery gaps. Reuse owner implementations; do not duplicate the completed account/corpus/private-file work.
- [ ] Include KDG's Identity0028 retained-actor/Access/scaffold/WRITE contract needs in the selected shared-version handoff; retain its completed local consumer proof and explicit later requalification. Do not add KDG application activation or whole Leave E1 closure to this release's scope.

**Acceptance Criteria:**
- Given live target metadata, when considering the existing candidate, then known consumer and owner mismatches prevent approval/activation.
- Given supported source-derived fixtures, when authorizing later implementation, then exact owner/consumer contracts and focused failure/recovery acceptance are recorded first.
- Given this investigation, when complete, then production data/configuration/runtime and unrelated local changes are preserved.

## Implementation Notes

2026-11-01 alignment: the user directed coordination with Leave E1 and no duplicated
Scribeswell work. The existing delivery remains the owner of production adoption and
cutover; full Leave E1, its pilot and hosted Reference verification do not gate that
release. The [operational handoff](../../apps/scribeswell/docs/OWNER_READINESS_HANDOFF.md#leave-e1--scribeswell-pts-release-alignment--2026-11-01)
records reusable completed E1-PTS-ADOPT inputs, the unresolved0026→0030 candidate
qualification and the downstream Leave consumption boundary. Status remains draft:
target-specific implementation tasks and exact candidate qualification are not yet
settled. The frozen historical candidate/constraints and old qualification stay intact;
this clarification does not authorize migration, deployment or automatic retargeting.

BMAD planning continues after explicit cross-application scope approval; status remains draft until technical tasks and contracts are sufficiently actionable. Routine checkpoint approval does not choose a new application scope. No implementation/deployment or production SQL mutation occurred. Selected investigation model/effort Sol High; usage/elapsed unavailable. Temporary original current-head qualification/archive paths are unavailable; recover/reissue exact owner proof into durable protected storage, without relabelling older evidence. One rejected full-Compose export was replaced by an approved metadata allowlist, with no secret/configuration export.

## Spec Change Log

2026-11-01: user clarified cross-release ownership. Recorded the already-approved
shared scope, linked completed E1-PTS-ADOPT as an input, and added explicit candidate
version reconciliation. Avoid a parallel Leave adoption/recovery delivery or a
circular full-E1-before-Scribeswell dependency. Preserve frozen constraints, qualified
historical source/image sets, current data and production execution boundaries.

## Review Triage Log

## Verification

Executed read-only SQL with transaction_read_only=on; actual host image/public HTTP inspection; network-isolated frozen-image source hash comparison. Host books200/39; Studies404; no pending activation. Private raw records live in the ignored `apps/scribeswell/.local/release-preparation-20261028/` directory. No broad test/rehearsal or new production readiness claim.

## Active continuation custody — 2026-11-01

The user resumed this release as the sole shared production adoption owner. Current
implementation continues in the same spec path inside the isolated
`apps/scribeswell/.local/shared-adoption-identity30` checkout. Its protected
`.local/release-candidate-20261101/source-before.json` freezes the preserved current
source (5581 entries; SHA256588adb7419a20bff2a46a77b47a1acf3be90a93f06af1cfdafb721326321e160).
Canonical HEAD remains e16d441ff26cee838f81fe118f980c7971c1745f plus captured dirty
source, not a production candidate commit. The older coordinated-release-worktree
and every retained fixture remain unchanged. First implementation phase closes the
executable Studies readiness0026/current-head0030 contradiction and binds all26
current runtime modules; actual-target managed adoption and fresh image/native
qualification remain gated. No production changes are authorized or executed.
