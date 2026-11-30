---
title: 'E1-ID-B repair: prove the current Auth session for private file requests'
type: 'bugfix'
created: '2026-10-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ac5499b2bea045db59260150c554cb94ecceb0b0'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/e1-id-b-session-readiness.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
  - '{project-root}/platform/docs/architecture/contracts/content-ownership-and-authenticated-read.md'
---

<frozen-after-approval reason="accepted E1 owner contract; user authorized continued E1 implementation">

## Intent

**Problem:** PtS private-file adoption requires current-session proof, but Identity currently verifies only the account. A credential must stop authenticating file requests after local logout even while its JWT expiry remains in the future.

**Approach:** Provider-verify the exact bearer, bind its account/session claims, then check that current provider session through restricted Identity SQL. Prove actual logout in a fresh isolated fixture.

## Boundaries & Constraints

**Always:** One two-second deadline including provider, SQL and cleanup; no positive cache. Verify current account and exact session association. Distinct service credentials, execute-only runtime, fixed-search-path routine, controlled migrations. Safe typed errors/private-no-store responses and diagnostics. Preserve existing contracts/concurrent work.

**Never:** New auth/refresh owner, decoded-claims-only authority, caller-selected identity, application Auth-table access, identity implying app grants, startup migration, live operations, commits or retained-fixture resets. Never read/run/copy/hash the prohibited KDG fixture. PtS cookies/context/ingress/browser adoption stays with PTS-ADOPT.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Current | Valid caller/bearer/account/session |200 closed account/session/expiry/UTC evidence |No cache |
| Caller | Missing/wrong/duplicate key, ambiguous headers, disabled |403 before I/O |Safe denied error |
| Credential | Malformed/tampered/expired/future JWT; wrong issuer/audience; missing/invalid session; subject mismatch |401 |Authentication error |
| Request | Body/query/selectors |422 |Closed error |
| Authority | Absent/revoked/foreign/expired session; ineligible account |401/403 per typed contract |No stale fallback |
| Logout | Actual local logoutA, independent B |Unexpired A refused; B and current refreshed credential succeed |No global logout |
| Failure | Provider/SQL outage; malformed/oversized/stalled response/read/cleanup |503 within original budget; release owned work |No leaks/detached work |
| SQL | Runtime/app raw Auth reads, unrelated writes |Denied; exact-pair routine works |Native proof |

</frozen-after-approval>

## Code Map

All paths below are relative to `services/access/` unless stated.
- `studies_identity.py`: provider/account rules; preserve callers.
- `actor_display_{contract,http,native,runtime}.py`: optional policy/private reader patterns; separate credentials.
- `identity-migrations/versions/0028_actor_displays.py`, `identity_baseline.py`, `tools/`: predecessor and controlled privileges/postconditions.
- `main.py`, `deployment/`, `openapi.json`, `contracts/generated/`: activation/package/contract closure; regenerate warned files.
- `tests/identity_native_guard.py`, Reference native fixture: clone custody only; fresh provider adapter required (readiness record).

## Tasks & Acceptance

**Execution:**
- [x] `tests/test_current_session.py` — observe matrix RED before behavior; prove provider/deadline/privacy cases.
- [x] `current_session_{contract,http,native,runtime}.py`, `main.py` — closed POST `/v2/identity/current-session`, dedicated optional PtS policy, exact bearer verification/native check.
- [x] `identity-migrations/versions/0029_current_session.py`, `tools/prepare_identity_session_*.sql`, baseline/postconditions — recheck predecessor; minimal Auth-reader owner/execute-only role, native grants and compatible migration/recovery. Preserve prior history/pins.
- [x] `tests/qualify_current_session.py` — guarded clone plus fresh image-bound GoTrue sharing it; real password/refresh/logout, roles, failure/deadline/cleanup proof. Retain hashes, exact commands, outcomes and failures.
- [x] `deployment/`, OpenAPI/client tools — runtime source closure, conditional configuration/key rotation and actual packaged-image proof.
- [x] `IDENTITY-MIGRATIONS.md`, contract implementation notes, repository-root `apps/leave/docs/testing/e1-current-session-evidence.md` and handoff — traceability/support limits and readiness impact decisions.

**Acceptance Criteria:**
- Given provider/Identity share the fresh database, when normal sign-in/refresh/logout run, then HTTP/native session lifecycle passes without retained mutation.
- Given preparation/migration failure, when release runs, then activation blocks with explicit recovery; previous account/Access consumers stay compatible.
- Given packaged service/generated contracts, when affected checks run, then every matrix row passes with source-bound evidence.

## Implementation Notes

User-authorized E1 continuation; no product intent gap. Migration execution limited to fresh guarded fixtures. Selected gpt-6.1-sol/high; actual model/usage/model-only elapsed unknown. Independent investigation and pinned upstream source inspection complete.

## Spec Change Log

## Review Triage Log

| Finding | Verdict | Evidence | Route |
| --- | --- | --- | --- |
| Verification: success timestamps are unasserted | medium | Filed mutation of `utc` to2099 leaves all53 tests green; native request checks also omit values. Consumers use exact credential expiry and current observation evidence. | patch |
| Verification other: explicit configuration hides host-key collision | high | At `main.py:45`, unrestricted mapping update overwrites ambient KDG credentials used by the host. Existing actor-display equivalent filters only owned keys; reviewer reproduced both routes admitting the reused key. | patch |
| Edge1: unrelated definer EXECUTE escapes session-reader restriction | high | `verify_session_roles` checks tables/columns and only the current routine ACL. Its catalog covers historical roles, not this role's effective outside-Identity functions; an explicit grant on an unrelated definer can pass. The predecessor actor-display verifier already guards this concrete privilege route. | patch |
| Edge2: failed packaged service survives cleanup command | medium | Once `packaged-private.json` exists, any later qualification assertion reaches failure retention. `cleanup_failed` reads only provider private state and stops only the provider, leaving the independently running packaged API and credentials. | patch |
| Edge3: historical source pins no longer enforced at29 | medium | `verify_owned_postcondition` dispatches29 to this helper. `reference_document` discards prior migration hashes and `verify_session_catalog` validates only predecessor reference bytes; neither the28 migration hash nor existing trusted-predecessor validation runs. Legacy ledger validation does not inspect those owner files. | patch |

All five findings were adjudicated individually before grouping. Each is a distinct root cause; all have a small correction within the frozen contract, with no public-surface or intent change. Blind review reported no supported findings. No findings are deferred.

## Verification

- Qualified Python: `-m pytest services/access/tests/test_current_session.py -q` — matrix GREEN after recorded RED.
- Qualified Python: `services/access/tests/qualify_current_session.py --help` — document/run actual guarded native invocation; inspect results.
- Owner contract generation/check, affected migration/entry regressions and image proof — exact commands/results retained.

### Implementation evidence — 2026-10-29

Owner acceptance RED was observed before implementation;53 focused tests pass. Final
native/packaged-image qualification passes16 checks, bound to 58 current source hashes
and image ac39819cfc4aef0aee35be1424a2f6813014ec6f13352332d5272136925df8c3.
Genuine password/refresh/local logout, native authority/timeout, real failed migration
activation blocking/recovery and unforced cleanup are recorded. OpenAPI/client/type,
release and composition checks passed. Full exact results, explained prior failures,
owned paths and final broader regression appear in
`apps/leave/docs/testing/evidence/e1-current-session-20261029.json` and the linked
human evidence. BMAD independent review/triage remains the parent workflow's next gate;
this record does not close E1 or claim PtS browser/hosted adoption.

Final owner regression:2460 passed, one existing Starlette/httpx TestClient
deprecation warning,92.45s. Conditional release14 passed/12 subtests; PtS release5
passed. No open implementation matrix row; independent BMAD review and downstream
PtS/hosted/browser work remain outside this execution handoff.

### Review closure — 2026-10-29

Three independent reviews completed. Five individually triaged patch findings repaired;
none deferred. Parent read the original scoped diff and all443 patch-diff lines, verified
all eight matrix rows, and directly ran116focused tests,14release/12subtests, contract/
type/composition checks, frozen package/image rebuild and2495Access regressions
(136.64s; one existing deprecation). Primary logs/receipts are retained in
`platform/deployment/.local/e1-session-coordinator/final-verification/`.
Final reviewed image2d9d59415810146dc38ba04f8451dec96212dbe8d60c136e04f246114b8e11c2
passes16 native checks in fresh attempt16; all58source bindings matched at closure.
Attempt15 demonstrates direct/PUBLIC definer-guard RED/GREEN and dual-container
failure cleanup, both exit0/unforced. Timestamp mutations and nine copied historical
source mutations are caught. No historical source/reference was edited. No commits or
live operations; continue the authorized E1 work. Full review record:
`e1-current-session-review-round-1.md`.
