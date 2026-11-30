---
title: 'Retaining shared production releases'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '3f8e34d318cf9e929166e5972bc6403c3e71de7e'
context: ['AGENTS.md', 'platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The ordinary shared release model omits live services and can prune them. The hosted owner histories and active KDG gateway make archived or incomplete release invocations unsafe.

**Approach:** Qualify a repeatable Platform Deployment path for compatible shared runtime releases and rollback from the current eight-service baseline. CI and supported operator recovery use an installed, host-controlled coordinator against canonical production state.

## Boundaries & Constraints

**Always:** Before any migration or container change, validate the candidate, retained model, and live inventory under the shared release lock. Keep People, Leave, all existing shared routes, and KDG routes, TLS, and private ingress. An omitted service never implies retirement. Require immutable images and exact compatibility evidence for the actual hosted owner ledgers and the recovery version.

**Never:** Run generic canonical migrations against hosted ledgers, downgrade databases on rollback, execute Python from uploaded/saved archives, replace gateway/TLS or alter KDG private services for runtime releases, touch live production, lift holds during development, or reopen Leave E1 or KDG acceptance.

</frozen-after-approval>

## Code Map

Work only in the isolated checkout containing this spec. `platform/deployment/{release.py,registry.json,ci-build.py,prepare-runtime-bundles.py}` selects owners and images. The hosted retaining profile needs both Leave and People. People uses `services/people/{package_production.py,verify_bundle.py}`. Its legacy migration-group definition depends on ignored packaging output. Explicit hosted runtime releases consume prequalified owner migration evidence and use no generic group execution. Schema changes stay under separately controlled, owner-specific migration and compatibility verification.

- `platform/deployment/{host-release.py,render_gateway.py,tls/renew.py}` supply the lock/journal conventions, installed TLS and live KDG probes, private attachment verification and split gateway-mount resolution. The existing ordinary path hardcodes older hosted-incompatible migrations. Remove implicit orphan pruning there as well. Reuse the live Compose and preserve exact gateway config mounts so the gateway and installed certificates can stay in place during runtime-only promotion. Keep TLS renewals compatible with the new pointer.
- `platform/deployment/{ci-deploy.sh,registry-deploy.py,wireguard/runner.py}` and `.github/workflows/production.yml` currently dispatch uploaded code or probe with `true`. Use a narrowly validated stdin request to an installed root-owned Python entry without caller-selected paths. Share credential cleanup/signal handling with the registry wrapper. Legacy SSH shell/SCP/archive commands refuse. Staging behavior remains supported.
- `platform/deployment/LEAVE_PILOT.md` records the actual eight services and prior gateway-only proof boundary. The `kdg-gateway-v1` bootstrap evidence is gateway-only evidence and cannot authorize application changes.

## Tasks & Acceptance

- [x] `platform/deployment/tests/test_retaining_release.py` — demonstrate failing inventory/rollback/legacy-caller behavior before implementation and run focused plus existing affected checks.
- [x] `platform/deployment/{release.py,ci-build.py,prepare-runtime-bundles.py,host-release.py}` — select a complete hosted runtime inventory, package People through its owning build and remove implicit cleanup. Keep build-time compatibility and staging paths.
- [x] `platform/deployment/retaining_release.py` and production transport — implement canonical trusted request admission, immutable compatibility binding, journaled exact deploy and compatible rollback. Validate observed Compose service/image/health and KDG attachment. Recover durable pending intent and keep it when verification is uncertain. CI and documented manual/replay use the same admission.
- [x] `platform/deployment/{README.md,LEAVE_PILOT.md}` — describe installing and testing the forced command, approval evidence, rollback entry and production hold acceptance.

Given the exact eight-service hosted predecessor and its active KDG binding, when an approved compatible deployment and rollback run, then both keep all services and shared routes, KDG private attachment/TLS/frontend, and the settled owner ledgers. Given an omitted or unexpected service, incompatible or stale approval, other pending operation, archived command, or saved override config, when an invocation is attempted, then it refuses before effect. Given interruption or failed serving verification, when the operator reconciles, then the journal remains until the validated compatible deployment or rollback is settled.

## Implementation Notes

The user approved the local correction after reviewing the inventory, replay, deploy and rollback plan. Installation, live admission and workflow re-enable require the separate production qualification. Product UI, scaffolds and accepted ADRs remain unaffected. Root project instructions are reused, and deployment operations documentation captures the change.

The initial three contract checks failed against the original inventory and entry points. GPT-6.2 Sol High implemented the local correction. The clean checkout ran the independent historical checks, with archive-dependent cases explicitly skipped. All 14 historical profile cases subsequently passed with the retained checkout and interpreter. Native Docker/APISIX passed a People and Leave deploy and rollback in a uniquely named eight-service fixture. Seven HTTPS probes passed in each phase and the unchanged gateway and private KDG upstreams kept their container identities. A network-isolated PostgreSQL 17 fixture verified all eight ledger reads plus representative business-read and ledger-write denial. Both isolated fixtures were removed. Actual hosted compatibility readback and production integration are pending.

## Spec Change Log

## Review Triage Log

| Review finding | Verdict | Evidence and resolution |
| --- | --- | --- |
| Blind reviewer: public build target lost its host binding | High | The CI request could approve runtime images while the frontend used another Auth project. The frame now binds the canonical four public origins before effects. |
| Blind reviewer: three shared routes could be broken at settlement | High | PtS API, private file reads and public Scribeswell now have explicit post-activation probes. The app-specific probes use the existing body, status and cache contracts. |
| Blind reviewer: reconciliation dropped forced-stop and failure evidence | High | The reproduced zero-activation reconciliation previously replaced the original journal. Prior attempts now carry their failure and supervisor records into settlement. |
| Edge reviewer: unhealthy same-image recovery could reuse the container | High | Compose now force-recreates only the named changed or unhealthy services. The native fixture exercises the exact selector. |
| Edge reviewer: previous failure and supervisor information was reset | High | The recovery fixture now asserts the prior attempt survives in the final receipt. |
| Edge reviewer: KDG work could exhaust the later shared probe deadline | Medium | The shared probe gets a separate bounded verification budget after KDG returns. |
| Edge reviewer: missing shared serving checks | High | The new analogous route coverage test checks both PtS read paths and public Scribeswell. |
| Verification reviewer: installed SSH dispatcher was bypassed by tests | High | The test now calls `main()` for probe, deployment, operator rollback, and refusal of both SSH recovery and a legacy command. |
| Verification reviewer: build-only and replay guards were substring-checked | Medium | The matrix evaluates the workflow's actual predicates for the three modes and executes the artifact-input Bash validator. Live GitHub behavior remains a hosted check. |
| Verification reviewer: post-activation ledger drift was uncovered | High | A changed People head during activation now verifies that settlement is refused and pending retained. |
| Verification reviewer: KDG identity producer and recheck were uncovered | High | The host helper fixture asserts the exact identity projection. The transaction asserts that replacing the private web member prevents settlement. |
| Verification reviewer: frozen TLS isolation check did not run in clean CI | Medium | A small synthetic archive exercises the real loader in the ordinary suite. Retained-source and interpreter checks still run with their fixture when available. |
| Initial review: exact replay skipped public retained frontend evidence | High | The replay path now captures the existing frontend identity before host activation and verifies it alongside the public API before reporting success. |
| Initial review: production gateway could admit loopback-only publication | High | The observed TLS bindings must match the known dual-stack baseline. Unpublished APISIX port metadata is still accepted. |
| Clean checkout: image fixture was hard-coded to the original workspace | Medium | The test now supplies a disposable target naming the current checkout. Tool behavior and expectations remain the same. |

## Verification

- `python3 -B -m unittest discover -s platform/deployment/tests -p test_retaining_release.py` passed 15 after review. The repaired workflow, host, production record, and archive/checkout fixture checks passed. The PostgreSQL bootstrap prerequisite suite passed after binding its disposable target to this checkout. Nine fixture-dependent historical checks skipped in the clean profile run. The retained-carrier run passed all 14 historical cases before replacing the import-isolation case with a synthetic fixture that also runs in clean CI.
- `python3 -B -m unittest discover -s platform/deployment/tests -p test_tls_renewal.py` passed 35 with loopback enabled. `node --test platform/deployment/tests/*.test.mjs` passed 15 with disposable Git fixtures. Both release-profile contract checks, shell/YAML parsing, Supabase composition dry run and `git diff --check` passed.
- The final native eight-service Docker/APISIX deployment and rollback passed with 21 HTTPS probes in three phases. The PostgreSQL 17 fixture confirmed eight ledger reads and denied business reads and ledger writes. The documented installation path accepted the readiness probe and refused legacy commands and SSH rollback in a network-isolated container. The fixtures used synthetic traffic and credentials. The function hashes and fixture cleanup results are retained locally.
- The optional unfiltered regression run was stopped during the unrelated synthetic resource supervisor suite. Separate regression cohorts exposed checkout-path and occupied-port fixtures. Startup and PostgreSQL prerequisite retests passed. The runtime configuration suite passed 8, and the toolchain suite passed 24 after using each fixture’s own reserved ports.
- Hosted read-only preflight verified the actual eight services and nine routes with the CI key held and no pending operation. The initial compound Docker inspection failed on the gateway’s absent Docker health record. Indexing the optional health record safely corrected it. The 15 focused tests and a repeat of the live read-only checks passed. This probe used temporary source and did not activate the runtime.
- The host now has the eight verified source files at `e777c5d10c5f21681e28de0f0137b3dec256c0fe`. The independent readback verified their hashes and root custody. The canonical configuration, current release, running service health, KDG binding and CI key hold were unchanged. The installed entry rejected legacy commands and refused readiness while unconfigured. The explicitly approved PostgreSQL client installation added `postgresql-client-16`, `postgresql-client-common`, and `libpq5`, with zero upgrades and zero removals. The production host reports `psql` 16.15. The post-install readback matched the previous release, all eight running services, the canonical configuration and the CI key hold. The restricted ledger credential and coordinator configuration remain pending. Protected receipts are in `.local/platform-retaining-hosted-qualification/`. The exact candidate, authenticated probes, controlled hosted deploy and rollback, and workflow release hold remain governed by the runbook.
- The read-only production catalog verified the `version_num` column for Access, Content, Identity, Leave, People, PtS and Scribeswell Studies. Public Scribeswell still uses the legacy schema without an Alembic ledger, as recorded in its [owner handoff](../../apps/scribeswell/docs/OWNER_READINESS_HANDOFF.md#2026-11-01-private-migration-and-actual-target-preparation-checkpoint). The catalog found no alternate Scribeswell ledger or ambient public relation grants in the checked scope. The reader role is absent. The production host rejected the database certificate with system trust and verified its chain and hostname with the Supabase CA retained from KDG production preparation. No credential was sent for the TLS checks. The final host readback matched the prior release, eight-service inventory, configuration, KDG binding and CI key hold. No role or configuration change occurred. See `provider-ledger-audit.json` and `host-after-ledger-audit.json` in the protected qualification directory.
- Before provisioning the reader, Platform Deployment needs a locally qualified hosted baseline contract with seven actual ledger reads and explicit evidence for the legacy public Scribeswell schema. Bind that evidence to the exact candidate and rollback images and refuse unexpected schema-state changes. Supply the verified provider CA through the coordinator's root-controlled configuration and retain hostname verification. Scribeswell owner adoption follows its own migration process. The shared release hold covers CI, manual releases and saved-artifact retries until hosted deploy and rollback qualification is complete.

## Exact build-only candidate

- The production coordinator and dedicated reader passed the [production baseline inspection](spec-hosted-release-ledger-view.md#production-verification).
- Built the seven `hosted-retaining` runtime images from `1edefa3952e548b6f0ce5804eb5b97ab30ffebbe` while the production workflow was held. The pinned Python and uv archives matched their checked-in hashes and the six lock-backed owners packaged offline. The initial private archive modes blocked the Leave bundle check and Scribeswell startup. Matching CI's bundle modes and Git's staged file modes corrected both, with source bytes preserved. Scribeswell's existing Dockerfile resolved dependencies online. Its exact base and distribution versions are recorded with the candidate.
- All seven exact local image configurations passed isolated non-root health and artifact checks. Each published GHCR manifest was read by both its tag and immutable digest and matched the tested configuration. Candidate and predecessor contain the same seven runtime owners. The standalone `artifact/images.json` has SHA-256 `dd178a14149dcfd5ad88e1a2dedd21090ae3f5012014637afcf7b1c9f470ebed`. It and the build and registry receipts are in `.local/hosted-retaining-runtime-candidate-1edefa3/`.
- Scoped workstation cleanup preserved the seven candidate images, all 23 running containers, and all 454 Docker volumes. Removed six consumed package bundles after retaining their provenance, the unreferenced failed Scribeswell image, and the exact private BuildKit cache records for the completed candidate stages. Docker reported 1,848,100,000 cache bytes reclaimed. The independently measured Windows C: free space was 4,974,600,192 bytes after the operator trim and scoped cleanup. The automated follow-up trim required local sudo. Cleanup and backing-drive measurements are retained alongside the candidate.
- The next gates are the exact candidate and predecessor compatibility dossiers, authorized hosted deploy and rollback, authenticated serving checks, and verification of the guarded CI key before lifting the production hold.

## Hosted compatibility result

- A fresh installed-coordinator inspection matched the recorded predecessor, config, Compose model, nine routes, KDG binding and seven owner ledgers. The read-only GHCR check verified all 14 candidate and predecessor manifests against their exact local image configurations.
- The full `1edefa3952e548b6f0ce5804eb5b97ab30ffebbe` selection is ineligible for hosted deployment. Production Access uses schema 5 of the `hosted-e1-v1` Studies readiness artifact and the bounded single-account policy, with enrollment disabled. The candidate Access image accepts only the canonical schema 2 artifact and omits the bounded-account checks. With the same synthetically valid schema 5 settings, the retained image loaded and the candidate exited with `studies_configuration_invalid`. Access owners need a compatible successor and fresh source-bound readiness evidence before replacing the production Access image.
- Use the narrowed proposed qualification set to exercise the shared coordinator and rollback. Replace exactly People and Leave with the verified images already built for `1edefa3952e548b6f0ce5804eb5b97ab30ffebbe`. Retain the other five immutable runtime images. Scribeswell's archived candidate application Python source matches the retained app, while the interpreter and 16 installed dependency versions changed. Keeping the retained Scribeswell image avoids combining that owner qualification with this shared release.
- People and Leave matched the retained runtime configuration fields, owner application bytes and interpreter bytes. Dependency file content differences were confined to six installation `RECORD` files per service, with packaging mode differences also recorded. The installed coordinator's read-only projection preserved all eight service definitions, gateways, routes and networks and selected exactly People and Leave for image replacement. This is a proposed selection for exact live approval. The production hold and the authenticated deploy and rollback acceptance gates remain in effect.
- Evidence is in `.local/hosted-retaining-runtime-candidate-1edefa3/hosted-readiness/`, including `access-hosted-readiness-metadata.json`, `access-hosted-startup-reproduction.json`, `people-leave-packaged-byte-comparison.json`, and `people-leave-selection-proposal.json`.
