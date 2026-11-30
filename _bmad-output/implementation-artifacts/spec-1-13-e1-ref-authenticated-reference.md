---
title: 'E1-REF: Prove the maintained authenticated reference application'
type: feature
created: '2026-10-28'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: 5f995f437dc4bcc3d5de66dc5bd0db8a9479ed02
story_key: 1-13-e1-ref-prove-a-generated-authenticated-application-against-r
context:
  - '{project-root}/_bmad-output/implementation-artifacts/e1-ref-readiness.md'
  - '{project-root}/platform/docs/architecture/contracts/generated-owned-write-reference.md'
---

<frozen-after-approval reason="human-owned delivery intent">

## Intent

Build the maintained scaffold-generated platform verification app: sign in, choose an
authorized organization, explicitly create an example, then read it through the API
and real Access/persistence. Prove the same journey in fresh generated output.

## Boundaries & Constraints

Consume approved WRITE wire and owned backend; preserve its exact-input retry,
restricted roles, attribution and release safeguards. Reference owns its UI, adapter and records. Reuse neutral Auth lifecycle, generated
clients and launcher; browser Supabase is Auth only. Current checks stay server-authoritative.
Use ordinary provider sign-in; no test authentication bypass.

Preserve all concurrent dirty work and retained fixtures. Fresh guarded synthetic local
targets only; no commit, live/provider/DNS/deployment operation or reset. No Leave
policy/employment, drafts/autosave/editor, fake submission or privileged test console.
Hosted delivery stays VERIFY; local proof does not establish Entra/device qualification.

## I/O & Edge-Case Matrix

| Scenario | Expected behavior |
| --- | --- |
| Allowed sign-in and organization | Current app API discovery lists only entry-authorized organizations; pagination/empty state are honest. |
| Exact label create then read | One explicit operation commits; later current authorized read shows exact label and server actor/UTC attribution. |
| Invalid label or spoofed identity | Safe typed validation/denial; no write or client attribution override. |
| Lost response/retry | Retain operation ID and exact input; lookup/retry recognizes one result. Unresolved is never rollback or permission for a new action. |
| Changed payload with committed key | Existing409 mismatch; no second record or overwritten binding. |
| Missing read/create grant, disable or revoke | Exact protected request fails under current authority; no UI/direct-API bypass. |
| Foreign organization/record | No read/write disclosure across scope, including reused connections. |
| Sign-out/account/token/org change, late result | Immediately mask old context/input/results; cancel/reject superseded work. |
| Auth expiry/dependency failure | Distinct safe sign-in/denied/unavailable with Retry; no success-shaped failure or sensitive logs. |

</frozen-after-approval>

## Code Map

- `platform/builder-cli/src/{recipe,generate,owned-write-renderer,shell-renderer,auth-pattern}.ts` — extend Reference composition; preserve backend/health profiles.
- `platform/builder-cli/templates/application/` — proven WRITE backend and neutral Auth; owner policy/presentation are seeds.
- `services/access/discovery.py` — private organization HTTP; never import server code. Readiness maps clients, launcher and native/install helpers.

## Tasks & Acceptance

- [x] `platform/builder-cli/{tests,scripts}`, future `apps/reference/{api,web}/tests` — observe acceptance RED; cover every matrix row.
- [x] `platform/builder-cli/{src,schema,templates,examples}` — exact authenticated Reference composition, current Auth/session adapter, typed entry/create/read/recovery and accurate generated guidance.
- [x] `apps/reference/{api,web,deployment}`, `apps/reference.scaffold.json`, root workspace/lock — generate maintained owner, independent Python lock, generated API client, ordinary sign-in/org/create/read UI and restricted packaging.
- [x] `services/app-directory/{catalog.py,discovery_config.py,tests,deployment/runtime.env.example}` — explicitly published internal Reference presentation, hidden by default, current admission only.
- [x] `platform/builder-cli/scripts/{prove-reference.mjs,reference_native_fixture.py}` — guarded fixture and two-target real journey, controlled setup/lost-response proof and provenance/shutdown evidence.
- [x] Owner docs/changelog, Leave evidence/handoff/tracker — five impacts, exact commands and traceability/source reconciliation. Three independent reviews follow the implementation audit through BMAD step4.

Given real synthetic Auth, two organizations including for-profit and restricted
Reference runtime, when maintained and regenerated apps run browser→API→Access→DB,
then the complete matrix passes with no direct browser business-table path.

Given owner seed/extension changes and a compatible generated consumer, when output
regenerates, installs, exports/contracts-checks, builds, starts and packages, then
preservation and protected migration behavior remain valid without startup migrations.

## Design Notes

Readiness settles technical choices/custody. No intent gap or live operation. Approved
WRITE wire supersedes historical verification-contract examples.

## Implementation Notes

User authorized continuing through E1 and explicitly resumed. Concrete REF planning is complete with no intent gap; checkpoint1 continuation is covered by that authorization. Preserve inherited dirty work and all live/reset/commit exclusions. Dispatch gpt-6.1-sol/high; actual usage/model-only elapsed time unavailable.

## Spec Change Log

2026-10-29: separate the mandatory three-review closure from the implementation checkbox to avoid making step4 a prerequisite of step3. Scope, frozen intent, acceptance and review requirement are unchanged.

## Review Triage Log

| ID | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| B1 | medium | patch | Verified App checking unmounts SignIn; its eventual failed-state update targets the old component. Provider rejection becomes authorization_unavailable, so wrong-password feedback disappears. |
| B2 | medium | patch | Verified default argument reads localStorage before the guarded body; a policy SecurityError aborts module initialization before React can present failure. |
| V1 | medium | patch | Preverified regression gap: removing the API deadline leaves12Reference tests green. Existing tests explicitly abort, rather than exercising timeout-driven recoverable settlement. |
| V2 | medium | patch | Preverified regression gap: removing discovery's total deadline leaves24entry tests green. Immediate-response tests do not detect slow-stream requests exceeding the total budget. |
| V3 | medium | patch | Verified package test:browser invokes health-shell smoke requiring API available/Welcome/Main, absent from the Reference App. Declared verification cannot pass. |
| E1 | medium | patch | Independently verified the same declared browser-command failure as V3; same missing Reference browser composition, grouped only after individual verdict. |
| E2 | medium | patch | Verified browser cleanup records forced/unconfirmed exits without failing; native consumes browser success/exit0 and does not inspect those records. Native Python cleanup similarly only records forced termination after publishing success. |
| E3 | low | patch | Verified generated web README says launcher adapter defaults anonymous, while current adapter acquires admitted referenceSession. Everyday generated setup guidance is wrong; a direct Reference-only text correction suffices. |

Eight findings individually triaged, seven root causes after grouping V3/E1. All are
small corrections to demonstrated behavior/verification with no new public application
surface or unresolved intent. All route to patch; none deferred. All seven root causes are repaired and final verification/source reconciliation passed2026-10-29.

## Verification

Implementation audit passed2026-10-29: current `proof-TONxvu` passes28commands, each target163API tests/50subtests,118Auth tests and12Reference tests; native21 and each browser23 checks. Root frontend-only fixtures16, Directory68, package/image13 pass. All nine matrix rows have named executed coverage; coordinator source reconciliation matches182native/210wrapper/49package hashes. Exact commands and limits are in the linked evidence; independent reviews remain mandatory.

Use readiness's ordered commands: acceptance RED, focused tests, schema/client drift,
types/builds, real two-target browser/native and package/image proofs, affected regressions.
Record commands/results and source bindings in
`apps/leave/docs/testing/e1-ref-evidence.md`; never label skipped/mocked evidence native.


## Closure — 2026-10-29

All implementation tasks and nine matrix rows are verified. Final public/generated/native
`proof-pgayVe` passes28commands:164API tests/50subtests,118Auth and14Reference tests per
target; native21 and each actual browser23 checks. Root composed fixtures18, package/image13,
shutdown8+1 and final generation3 pass; builder type/schema checks pass. All193native,
212wrapper,49package,15Directory-image and30frontend bindings match. Review B1/B2/V1/V2/
V3/E1/E2/E3 are closed by seven repaired root causes, none deferred. The optional-launcher
integration follow-up observed RED then GREEN and preserves mandatory nine-pattern checks.

Exact commands/results, preserved failures, impacts and limits are in
[the evidence](../../apps/leave/docs/testing/e1-ref-evidence.md) and
[review record](e1-ref-review-round-1.md). Final diff122paths/9338lines is retained with
source reconciliation. Tracker review preserves the existing epic acceptance gate.
User continuation through E1 covers the routine completion checkpoint; no intent question
remains for REF. The user's persistent no-commit boundary overrides the generic local-commit
step. No commit, live/provider/DNS/deployment or retained reset occurred. E1 remains open.

Closure HEAD observed directly: `ac5499b2bea045db59260150c554cb94ecceb0b0`; other workspace work advanced HEAD during REF. The original baseline remains unchanged.
