---
title: 'E1-A1: Prepare the restricted hosted Leave entry pilot'
type: feature
created: '2026-11-01'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: e16d441ff26cee838f81fe118f980c7971c1745f
story_key: 1-14-e1-a1-sign-in-and-enter-an-authorized-leave-organization
context:
  - '{project-root}/platform/docs/architecture/decisions/0065-machon-platform-domain.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
  - '{project-root}/apps/leave/docs/testing/e1-a1-evidence.md'
---

<frozen-after-approval reason="human-owned delivery intent">

## Intent

Prepare the existing Leave entry/shell for a restricted production pilot at
`https://leave.machon.io`. The user accepts hosted preparation and Samsung A16,
iPhone, iPad and Mac checks. Deliver reviewed release integration and local proof,
then present the exact activation plan. This increment does not activate production.

## Boundaries & Constraints

Reuse Netlify/Hetzner/the selected Supabase project and existing coordinator. Preserve
the full service inventory, Scribeswell/PtS routes, dirty tree, fixtures and historical
evidence. No commit/push, live migration, provider/grant/site mutation or release trigger.
Read-only target inspection may supply sanitized evidence. No staging, second backend
host, competing workflow, Reference activation or Leave domain expansion.

Use Microsoft PKCE/current admission. Preserve intended work2/1/personal0organization
access; verify production mappings without copying local IDs or provisioning on login.
Retain selection audit and the unexplained missing-session nonpass. Reference VERIFY
and supported session-return qualification remain separate.

## I/O & Edge-Case Matrix

| Scenario | Expected behavior |
| --- | --- |
| Candidate | Root-origin callback/deep links, same-origin API, explicit Directory/Auth inputs. |
| Foreign/private/local inputs | Refuse; no secrets, localhost or repository files in artifacts. |
| Shared configuration | Dedicated paired keys, restricted declared roles and supported TLS. |
| Migration failure/uncertainty | Block activation; reconcile/recover without automatic downgrade. |
| Existing consumers | Preserve complete inventory; no orphan removal or implicit cutover. |
| Device checks | Exact versions and actual touch/reflow/keyboard/VoiceOver results; untested stays open. |

</frozen-after-approval>

## Code Map

- `platform/deployment/`: reuse registry/loader, runtime preparation, build/fingerprint/publication, gateway and host coordinator. Gaps are recorded in the linked A1 evidence.
- `apps/leave/{api,web,deployment}`: generator-owned outputs; update owning `platform/builder-cli/{src,templates}`. Root `/api/v1` must reach native `/v1`.
- `services/access/{identity_preferences.py,deployment/manifest.json,IDENTITY-MIGRATIONS.md}`: preferences authority/TLS gaps; revision17 adoption may require maintenance. Live revisions remain unknown.

## Tasks & Acceptance

- [x] `platform/deployment/tests` and builder `tests/leave-generation.test.mjs`: observe acceptance RED before changes.
- [x] Deployment tools above: opt-in complete candidate inventory, separate Leave artifact/fingerprint, narrow routing and compatible publication. Default release cannot activate Leave accidentally.
- [x] Owning scaffold/templates and Leave outputs: isolated public-input production build, frozen `api/` packaging and fresh-consumer parity.
- [x] Leave database configuration and Access preferences/manifest: bounded TLS options, declared authority and paired-key refusal tests.
- [x] Leave migration adapter/image and host tests: writable restricted reports, controlled prerequisites, failure blocking and recovery.
- [x] A1 evidence/readiness/handoff/tracker and deployment runbook: exact candidate/activation plan, protected pilot bindings, four-device run card and five impacts.

Given a frozen candidate and isolated production-shaped fixture, when built frontend
and packaged APIs run through the gateway, then entry/contracts/TLS/denial/migration/
recovery pass without leakage or regression to existing consumers.

Given missing target revisions, recovery, callbacks/site or pilot bindings, when
readiness is assessed, then activation stays blocked. Incompatible shared adoption
requires a concrete maintenance/recovery plan; historical reports are not current proof.

## Implementation Notes

Post-closure ownership clarification —2026-11-01: the user directed alignment with
Scribeswell/PtS, avoiding duplicated release work. The existing production-adoption
delivery owns shared target migration/cutover/recovery and consumes completed E1 shared
implementation. This pilot consumes that qualified release; full Leave E1 does not
gate it. The [cross-release handoff](../../apps/scribeswell/docs/OWNER_READINESS_HANDOFF.md#leave-e1--scribeswell-pts-release-alignment--2026-11-01)
records the frozen Studies Identity0026 versus PtS/Leave0030 candidate gap. No new
implementation, activation or acceptance result; local preparation remains done,
A1/E1 open and VERIFY separate/backlog. Documentation/tracking only; scaffold, shared
UI, agent context, runtime and accepted ADRs unchanged.

The user accepted preparing the restricted production pilot and confirmed four-device
availability. No new product choice remains; that session authorization covers the
routine local preparation checkpoint. Specific activation stays outside this increment.
Preserve authorized dirty main. Dispatch Sol/high; reviews retain coordinator capability.
Model usage/elapsed attribution is observational. Preserve preimplementation snapshots;
audit only this increment's diff without staging unrelated existing work.

## Spec Change Log

## Review Triage Log

Independent round 1 used three context-free reviewers at coordinator capability, all
launched before collection. Incremental diff: `/tmp/leave-hosted-preparation-review-20261101.patch`;
42 paths isolated from preserved preimplementation bytes, including untracked source.
No review layer was skipped and no unrelated dirty changes were staged.

| ID / layer | Finding | Verdict and verified evidence | Route |
| --- | --- | --- | --- |
| B1 / blind | Leave artifact cannot use established publisher | high: `build-release.mjs` selects `public-release-leave`, while `publish-frontend.py:26` unconditionally reads/copies shared `public-release`. With both present the publisher can send the shared artifact to Leave site credentials. Select the existing publication and verify its identity before publishing. | patch |
| B2 / blind | Published Directory Leave URL can default to localhost | medium: pilot preflight checks Directory CORS but never checks `APP_URL_LEAVE`; Directory defaults it to localhost:5180 and permits that development URL. An enabled catalogue entry therefore points admitted users to localhost. Require the approved URL when Leave publication is enabled. | patch |
| E1 / edge | Different unused public.host values bypass prefix uniqueness | medium: `validate_manifests` keys duplicate prefixes on public.host, but `routes` binds every route to its single host argument and ignores that field. Two manifests can pass validation and collide on the actual gateway. Restore prefix-only uniqueness. | patch |
| V1 / verification | Pilot adoption gate has no host-boundary tests | medium: pre-verified regression gap; existing key test appends Leave to default manifests and never selects the pilot profile/adoption gate. Extend the existing harness to exercise valid evidence and missing/older/unsupported admission before effects. | patch |
| V2 / verification | Coordinator Leave report qualification lacks regression coverage | medium: pre-verified regression gap; direct migration-image proof does not invoke coordinator qualification or activation. Extend the existing host harness to prove valid report acceptance and wrong/incomplete/reconciliation/malformed report refusal with retained evidence. | patch |

Each finding has a distinct demonstrated root cause. All five fixes are direct local
corrections or tests of existing contracts; no public surface or new state is needed.
No intent/spec loopback or deferral is required. Same implementer re-engaged for patches.

## Verification

Focused RED/GREEN, affected deployment suites and generation/parity; then selected-tool
Leave workspace `api:check`, `test:entry`, `test:auth`, `type-check`, `build`, isolated
artifact/container/native proof and independent review. Run
`python3 platform/deployment/release.py check` and
`python3 tools/py/run_compose_supabase.py --check-only`. Record exact commands/results
and source/tool bindings. Real provider/device observations follow activation.


Implementation verification —2026-11-01: complete opt-in profile and separate Leave
artifact; owner-generation parity; restricted TLS/key contracts and migration evidence;
activation plan/run card recorded in `platform/deployment/LEAVE_PILOT.md`. Final
`proof-KuaIfR` passes22commands/50native checks with unchanged sources, including
7static-browser/TLS/gateway/packaged-owner checks. Image migration covers repeat,
refusal and retry at0002_selection; fresh upgrade is separate native source evidence.
Builder119, affected deployment76, preferences34, controlled browser8pass; both
publications, both registry profiles and composition dry run pass. Durable exact
commands/limits: `.local/e1-a1-hosted-preparation/implementation-20261101T134000Z/verification.json`.
Broad deployment replay timed out at240seconds; no full-suite pass claimed. Production
bindings remain blocked, A1/E1 open and hosted Reference VERIFY separate/backlog.
Implementation complete; required independent reviews remain with coordinator.

Final recorder correction: a local302→401fixture first reproduced an incorrectly
accepted redirected denial. Leave publication now refuses redirects and requires the
401response URL to be the original same-origin endpoint; the redirect target receives
no request. All76affected deployment tests pass after repair. This recorder-only change
does not alter packaged/native owner sources. Independent review remains pending.

Coordinator implementation audit: inspected the incremental preimage diff; final22commands exit0, all661source hashes match current bytes and before/after, and all202Microsoft fixture files are unchanged. Device matrix row is the preparation/evidence contract: run card exists, every actual device result remains untested and A1/E1 open; no physical qualification is claimed. Independent review follows.

Production read-only retry after the user reactivated the link: strict SSH succeeds;
forced read-only catalog receipt `20261101T135525Z` observes PostgreSQL17.6, legacy
Identity/no owned ledger, Access0001/Content0004/PtS0001, Scribeswell/no owned ledger,
and no Studies/Leave schemas. Backend state SHA2480de1 and matching running owner
image prefixes, no pending markers. No business/account/session rows or mutation.
The compatible-only pilot gate must refuse this actual predecessor. Runbook now
requires separate concrete coordinated adoption/maintenance with verified recovery;
current-head receipts cannot be inferred or invented. Earlier failed-route evidence
is retained. Provider/site/pilot readiness and full A1/E1 remain open.

Final review closure —2026-11-01: all five individual findings above were repaired by
the original implementer; no deferrals. Exact repair RED/GREEN logs and preimages are
in `.local/e1-a1-hosted-preparation/review-repair-preimages/repair-result.json`.
Coordinator rerun:92affected deployment/publication/profile/workflow tests pass
(exit0; `review-verification/receipt.json` under the same evidence root). Both registry
checks, composition dry run and whitespace check pass after repair. Owner/package/
native sources were unchanged by these deployment-only patches; their original exact
source bindings and earlier successful results remain separate and current. No broad
suite pass is claimed; the earlier sandbox/default-tool nonpass and240second broad
replay timeout remain retained. All202Microsoft fixture files remain unchanged.
This local preparation spec is done; full A1/E1 stay open and hosted VERIFY backlog.
No commit was created because the explicitly authorized scope excludes commit/push;
the generic sprint-status.yaml does not exist and Leave's tracker intentionally keeps
the full A1 story in-progress. Production inspection was read-only; activation is
blocked by the actual older shared predecessor and unverified recovery/provider/site/
pilot bindings. The next prerequisite is coordinated shared adoption, not a blind
pilot migration.
