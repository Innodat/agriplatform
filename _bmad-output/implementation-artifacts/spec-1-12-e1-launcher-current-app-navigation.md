---
title: 'E1-LAUNCHER: Show accessible apps with honest discovery states'
type: feature
created: '2026-10-28'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: a266f9815c74bf189b560c7e6c8c14c8c3fb47ef
story_key: 1-12-e1-launcher-show-accessible-apps-with-honest-discovery-state
context:
  - '{project-root}/platform/docs/architecture/contracts/application-admission-and-discovery.md'
  - '{project-root}/_bmad-output/implementation-artifacts/e1-launcher-readiness.md'
---

<frozen-after-approval reason="human-owned delivery intent">

## Intent

Show currently accessible published apps; distinguish loading, anonymous, expired
authentication, empty success and unavailable discovery across Directory, shared
client/control, consumers and generated shells.

## Boundaries & Constraints

Access owns admission; Directory owns presentation. Scribeswell appears only with
account-scoped PtS admission; its anonymous reader remains independent. Recheck current
discovery without positive caches, stale links, JWT-role authority or selected-org
requirements. Preserve v1 response shapes through the same filtering authority.

Preserve approved URLs, new tabs, keyboard/mobile behavior, shared edits, retained
fixtures and KDG semantics. No commits, live/provider/DNS changes, deployment, resets,
Leave domain or PtS cutover. Fresh guarded synthetic Leave-topology fixtures only.

## I/O & Edge-Case Matrix

| State | Required outcome |
| --- | --- |
| No bearer | Empty `sign_in_required`; no public catalogue fallback. |
| Verified discovery | Intersect published catalogue; deduplicate; PtS account admission alone permits Scribeswell visibility. |
| No eligible apps | Empty `complete`, distinct from failure. |
| Invalid/expired bearer | Typed401; clear links; existing host sign-in path. |
| Dependency/transport/schema failure | No links; unavailable with Retry; public reader continues. |
| Sign-out/account/token change or late response | Clear/mask old links immediately; reject superseded responses. |
| Revoke/disable between checks | Next check removes entry; destination independently checks current access. |
| Empty/loading/error keyboard interaction | Reachable status/Retry; no focus trap or zero-item navigation failure. |

</frozen-after-approval>

## Code Map

- `services/access/discovery.py`: delivered Directory-only HTTP contract; never import server code.
- `services/app-directory/`: catalogue/v1 currently advertises all enabled apps.
- `platform/app-directory-client/src/`: retain existing DTOs/exports compatibly.
- `platform/ui-business/src/components/app-launcher/`: reuse styled cards, variants and focus.
- `platform/builder-cli/src/shell-renderer.ts`: current generator; retired templates are insufficient proof.

## Tasks & Acceptance

- [x] `services/app-directory/tests/`, consumer launcher tests -- characterize behavior; observe acceptance RED before implementation.
- [x] `services/app-directory/{discovery.py,discovery_config.py,catalog.py,routers/apps.py,schemas/app_schemas.py,main.py}` -- bounded Access adapter, v2 route, filtered v1, typed errors and remove full-catalogue HTTP exposure.
- [x] `platform/app-directory-client/{src,tests,package.json}` -- validated v2, typed errors, cancellation/no-store; retain v1 API shape.
- [x] `platform/ui-business/{src,tests,package.json,tsconfig.json}` -- accessible states, Retry, session-bound hook and focused type-check repairs.
- [x] `apps/pts/web/src/main.tsx`, `apps/scribeswell/web/src/{hooks/useMyApps.ts,components/layout/Topbar.tsx}`, both `web/tests/` -- adopt shared current-state handling; remove anonymous catalogue fallback; prove account races and unchanged public reading.
- [x] `platform/builder-cli/{src,schema,templates/application/web,examples,tests,scripts}` -- optional launcher-shell composition; generate/regenerate/render with an explicit fixture session adapter; no Auth claim.
- [x] `services/app-directory/{pyproject.toml,uv.lock,deployment}`, `platform/deployment/{host-release.py,record-production.py,tls/renew.py,tests}` -- pinned packaging, Access configuration, safe route/probe replacement and local image proof.
- [x] Owner READMEs/changelogs, Leave evidence/handoff/tracker -- commands, traceability, custody, five impact decisions and three independent reviews.

Given synthetic account-only, organization, mixed-scope and revoked users, when real
Directory→Access→Auth/PostgreSQL discovery runs, then catalogue filtering, error distinctions,
caller isolation and budgets pass without employment or copied grants.

Given both consuming apps and generated output, when desktop/narrow-screen keyboard,
Retry, session races and public reading run, then all matrix states are observable and
old-user app links never reappear; builds, regeneration and affected release checks pass.

## Design Notes

No intent gap. Readiness records technical selections, compatible v1 context, custody
and generator scope. No migrations or external side effects; disposable fixtures only.

## Implementation Notes

2026-10-28: User explicitly requested continuation through E1 from this concrete launcher spec; checkpoint1 approved by that instruction. Existing dirty workspace and retained fixtures remain authorized and preserved. No intent gaps or irreversible/live actions. Dispatch: gpt-6.1-sol/high; actual runtime usage and model-only elapsed time unknown.

Continuation after interruption: user explicitly said `resume`; implementation remains authorized through E1. Original implementation worker is unavailable after resume; original `/tmp` logs/hashes are absent. Preserve all current source and retained proof directories. New resume hash checkpoint is `platform/deployment/.local/e1-launcher-coordinator/resume-source-hashes.json`; it is not the original inherited baseline.

Observed retained launcher artifacts: native `platform/deployment/.local/e1-launcher/native-6/result.json` passed33 checks (explicit for-profit, packaged Directory→Access→Auth/PostgreSQL, before/after Access+qualifier hashes); image `platform/deployment/.local/e1-launcher-image/proof-x8lwjsaa/result.json` passed8 checks; generated `platform/deployment/.local/e1-launcher-generated/proof-fbsfx2/proof.json` and prior `proof-sOWepN` passed two offline-installed targets, type-check/build and six viewport browser runs. Validate their source hashes before crediting current source; UTC syntax, canonical loopback parity and client ES compatibility changed subsequently. Retain failed native/generated attempts. Original RED was14 acceptance failures before runtime edits.

Prior actual focused results (historical until current-source recheck): frozen Directory47passed/1upstream warning; direct client5passed; ui-business type-check passed; PtS launcher2passed before final Tab-race refinement; Scribeswell134browser and cross-app session12passed before final fixes. Parent affected deployment suite65passed/91subtests in8.55s after repairing stale anonymous-v2 fixture and adding strict-SSL CA extensions in `platform/deployment/tests/tls_fixture.py` (Python3.15 rejected CA without keyUsage; no runtime TLS relaxation). Parent logs were in lost `/tmp`; current final verification must record durable output.

Remaining implementation work: finish affected verification after final source fixes, gateway smoke, evidence/docs/handoff/tracker and task/matrix audit. Gateway smoke gained test-only `GATEWAY_SMOKE_IPV4_SUBNET`/`GATEWAY_SMOKE_IPV6_SUBNET` because default Docker pools were exhausted; read-only inspection found10.254.27.0/24 andfd88:28:1::/64 unused, but recheck at invocation. Never remove retained networks. Shared root Tab handling was changed after a rapid Shift+Tab race; rerun PtS/shared browser coverage. Client now uses `hasOwnProperty.call` for host ES target compatibility; both consumer builds need final confirmation. URL parity fixtures live under Directory tests. Complete owner documentation and `apps/leave/docs/testing/e1-launcher-evidence.md`; three independent reviews belong to the coordinator afterward. Do not mark spec done or review task complete before them.

Coordinator task-audit repair: a release with Directory could pass anonymous health/probe while Access omitted its caller key. Focused preflight RED observed four wrongly accepted configurations (missing Access key, mismatch, blank and reused key); retained `platform/deployment/.local/e1-launcher-coordinator/directory-key-preflight-red.log`. Added conditional current-release pairing/dedication check in `platform/deployment/host-release.py`, focused tests in `tests/test_host.py`, Access manifest smoke configuration and external runtime example. Standalone Access required fields and runtime code remain unchanged. Focused GREEN2tests/5subtests; affected release suite67tests/96subtests passed15.71s (`deployment-units-after-key-gate.log`), Access packaging11tests passed (`access-package-tests.log`); scoped diff check passes. No migration, activation or live configuration operation.

Final implementation verification, 2026-10-28: repaired zero-action status focus after observed RED, and moved menu focus to the layout phase after a ten-cycle rapid reopen/Shift+Tab regression reproduced the PtS race. Added PtS host-specific Retry/empty/current-token and expired401→existing-sign-in cases. Final shared5/PtS8/Scribeswell launcher14/cross-app12 pass; Directory50/client6 and affected generator/schema4files pass; both consumer builds and package/generator type checks pass. Native-10 passes33 checks after binding a preserved concurrent Access main.py edit; final image-hpf5agev passes8 and generated proof-nzj8mb passes2targets/six viewport runs. All38native/15image/146generated/95checkpoint hashes and3selected tools reconcile. Broader Scribeswell133pass/1initial reader timeout plus unchanged focused1pass is retained accurately, not called a single134-pass run.

Coordinator repaired a demonstrated host preflight gap: Directory and Access now require matching dedicated nonempty service keys when Directory is included, before migration/activation. Final release67tests/96subtests and Access packaging11 pass. Access standalone requirements/runtime authority are unchanged. Evidence, safe JSON summary, owner docs/changelogs and Leave handoff/plan are updated. Approved Leave topology remains running with retained fixtures. Three independent reviews remain with the coordinator; final documentation/review task and story/tracker closure remain open.

Final review closure: six separately triaged findings repaired through the same implementation worker, including a follow-up parser exception leak. Reviewers inspected each repair and closed their findings. Coordinator final verification and exact source records are in the evidence. Model/effort: resumed implementer gpt-6.1-sol/high; reviewers inherited coordinator capability. Usage/model-only elapsed time unavailable; sandbox and fixture waits are recorded separately. User resumed explicitly; healthy work continues to the next E1 dependency.

## Spec Change Log

## Review Triage Log

Round1: all three independent layers completed before triage; [full record](e1-launcher-review-round-1.md).

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| B1: prior session key revives observation | medium | patch | Hook retains old observation/revision across null/B, then accepts identical restored key before fresh response. Confirmed in current lines8–34; reviewer reproduced with browser fixture. Invalidate across session transitions. |
| E1: malformed Access port accepted | medium | patch | Coordinator constructor/HTTP URL reproduction accepts http://access:abc, then raises uncaught InvalidURL; existing origin validator omits parsed.port. Reject malformed/out-of-range port. |
| V1: retained-user Scribeswell reauth untested | medium | patch | Preverified gap: current expired case never clicks host Sign in; previous !user guard would escape detection. Add dialog/credentials/cancel/passage assertions. |
| V2: incorrect200probe bodies untested | medium | patch | Preverified gap: host/production/TLS fixtures always use correct body; equality guards can be deleted without failures. Add negative bodies and no-success assertions. |
| P1: rejected origin credentials in startup error | medium | patch | Coordinator reproduced rejected short origins http://u:pw@a and https://u:pw@a:abc; ValidationError text contains synthetic password. Settings are constructed at import/startup. Hide input in owning settings errors and prove redaction. |
| P2: parser error echoes malformed credential authority | medium | patch | Follow-up edge review identified urlsplit NFKC authority ValueError. Coordinator reproduced rejection with synthetic credential and confirmed its password remains in str(ValidationError) despite hide_input_in_errors. Catch parser ValueError and replace with fixed safe text. |

## Verification

Use readiness's executable paths/commands: focused RED, service/client/UI, native,
browser, generation/image and affected release checks. Record results and limitations.

Final scoped implementation evidence and source custody: [Leave launcher evidence](../../apps/leave/docs/testing/e1-launcher-evidence.md). All three independent reviews closed; six findings repaired and none deferred. Final64Directory/6client/7shared/8PtS/14Scribeswell/12session and70deployment tests/108subtests pass. Revision7/native-review-2 passes33checks, image-musbolgu8, generated-4y7toR2targets/six journeys; all source inventories reconcile. Both consumer builds and shared type-check pass. No commit per session boundary. E1 remains in progress; continue E1-REF readiness and implementation.
