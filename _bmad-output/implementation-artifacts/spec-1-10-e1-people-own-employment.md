---
title: 'E1-PEOPLE: Resolve my shared employment'
type: feature
created: '2026-10-27'
status: done
baseline_commit: 183b57d1789de9886f1c1e126d45fbc15b045fb4
route: dispatch
review_loop_iteration: 0
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/architecture/contracts/identity-access-employment-e1.md'
  - '{project-root}/platform/docs/architecture/contracts/e1-controlled-provisioning-and-evidence.md'
---

<frozen-after-approval reason="human-owned delivery intent">

## Intent

Provide shared employment discovery/effective reads and controlled relationship/period
provisioning, so Leave can consume People without duplicating an employee master.

## Boundaries & Constraints

Use the delivered service scaffold, current authorization, accountless employment,
short transactions and immutable history. Employment grants no access. Preserve owners,
unrelated changes and fixtures. No E2 administration/assignments/corrections, E5 protocol,
Leave implementation, live adoption, production activation or commits.

## I/O & Edge-Case Matrix

| Scenario | Expected behavior |
| --- | --- |
| Authorized own discovery, no date | GET /v1/organizations/{org_id}/employment/me returns exact not_found or found variant; found includes has_periods, string revision; no invented effective date/status. |
| Valid as_of_date | Exact effective variant: containing current period, otherwise earliest future, otherwise most recent ended; inclusive dates, rehire gap future, no periods setup_required/null period. |
| Invalid caller/auth/scope/mapping/input/dependency | Exact owning error variants; authenticate consumer before identity disclosure; inconsistent periods fail500, outages never become not_found. |
| Other org/person, changed link, connection reuse | Derive person through current Access context; no supplied employee/person selector or stale positive authority; restricted own/org reads. |
| Controlled create/period_add/retry | One enduring relationship per org/person; stable period IDs; inclusive nonoverlap; atomic relationship revision/history/outcome; exact retry receipt, changed input rejected, no duplicate effects. |

</frozen-after-approval>

## Code Map

People is absent. Reuse platform/builder-cli public PostgreSQL generation, migration
and packaging. Access capability_check.py supplies organization-context. Generated
outbound_http.get_json cannot call its POST with user-Bearer/X-Service-Key: add a bounded
adapter. Private Identity setup SQL needs a narrow HTTP interface. Preserve seeds/managed
files; operator code is pattern evidence, not cross-owner server imports.

## Tasks & Acceptance

- [x] `services/people.scaffold.json`, `services/people/` -- generate/freeze/package service.
- [x] `services/access/` -- setup-reference contract/projection; append migrations/tests.
- [x] People migrations/operator -- employment/period/change/outcome, constraints and protected recovery.
- [x] People employment/access_client -- closed read variants, current context, consistent snapshot.
- [x] People tests/contracts/OpenAPI -- failing-first matrix, typed consumer and native proof.
- [x] Shared fixtures/Leave evidence -- promote proven neutral support; record impacts/recovery.

Prove isolation, concurrent overlap, atomic history/revision/outcome rollback/retry;
real HTTP, changed mappings/revocation, accountless storage and bigint/date boundaries.

## Design Notes

No intent gap; new schema/interfaces require dispatch. Finite Gregorian dates:
0001-01-01..9999-12-31; null end unbounded. Use approved GiST daterange exclusion with
controlled btree_gist setup. Force org/person RLS; separate runtime/operator/migrator;
no cross-owner FKs/table reads. employment_change is the sole domain event; commands use
typed SHA256/JCS outcomes and protected login actor/authority/target bounds.

Incoming own-read permits configured Leave service (synthetic reference only in proof),
X-Service-Key plus end-user Bearer and configured org restrictions. Separate People→Access
credential obtains current organization-context. Preserve Access actor/person/verification
setup distinctions; wire variants/errors follow the owning contract. Three-second total
read budget; no remote wait under People locks or positive context cache. People never
checks leave.request.*; consuming APIs retain application admission.

Accountless setup checks references before local locks through new restricted Access
POST /v2/identity/people-setup-references: exact {org_id,person_id}, separate
PEOPLE_SETUP_SERVICE_KEY and explicit org allowlist. Return matching IDs, observation_id,
checked_at; safe404reference_not_found/403service_access_denied/422validation_failed/
503dependency_unavailable. Identity owns the projection; no names, browser/runtime
callers, table grants or setup writes. This verifies references, not operator authority.
Record technical wire in the owning contract.

## Implementation Notes

Delivery in progress — 2026-10-27: implementer model `gpt-6.1-sol`, effort `high`
(coordinator-selected); token usage unavailable. Native attempts include function-owner
GRANT repair, ambiguous SQL variable repair and a test-harness DELETE repair; failed
fixtures are retained. Child escalation waits were interrupted after449.3s and346.9s;
subsequent new host commands are coordinator-owned. No commits or production operations.

People read/operator acceptance failures were observed before implementation (missing
modules, exit2). Access prerequisite implementation preceded execution of its first
acceptance failure while dependencies waited: the later3-test predecessor failure is
retrospective evidence, not failing-first chronology. This ATDD deviation is explicit.
A private fixture diagnostic was incompletely redacted once; credentials are not
reproduced in public evidence and retained fixture credentials/state were preserved.

Pre-review checkpoint: implementation verification completed; independent review was coordinator-owned.
[People evidence](../../apps/leave/docs/testing/e1-people-evidence.md) and its safe JSON
record contain exact commands, source hashes and requirement/test mapping. Final results:
People111passed; affected Access143passed; neutral fixture7passed; typed consumer5passed;
affected builder/schema/types/generation/OpenAPI/composition checks passed. Positive-source
native39checks and real-provider HTTP/CLI16labels passed; previous generated carrier,
frozen offline package, hardened runtime/migration images and owner release adapter passed.
Guarded final stop preserved the database volume/history; no project containers remain.
The broad builder sandbox run timed out180s, and one unrelated concurrent Studies release
test failed due to stale artifact version/head expectations; both limitations are recorded.
Current native/HTTP source hashes match. No product repair was made for a coordinator
JSON-null concern after actual nine-case rejection/no-effects evidence disproved it.
Wall-clock observation at final capture:163.2minutes since the baseline snapshot mtime,
including approval/test waits; model token usage remains unavailable. At that checkpoint the spec stayed
in-progress pending independent reviews; the completed review/repair record below supersedes it.

Historical approval checkpoint:

Approved by the user on 2026-10-27. Stop at this clean boundary for a fresh session;
no People implementation has started. Preserve the approved frozen intent and current
BMAD overrides; completed Content/Access/Discovery verification is not reopened.

## Spec Change Log

## Review Triage Log

Review round 1 — three independent context-free layers completed against
`/tmp/e1-people-review-9h5ez8un.diff`. Blind hunter returned no supported findings.

| Finding | Verdict | Route | Evidence and required correction |
| --- | --- | --- | --- |
| Edge: repository transaction cancellation/rollback can exceed total read deadline | medium | patch | Confirmed from installed psycopg `AsyncTransaction.__aexit__`, `AsyncConnection.wait` and connection cleanup: a stalled rollback triggered by statement cancellation can reach the outer timeout and then wait through driver's cancellation phases. `Repository.read` has no deadline-triggered socket close, whereas the existing Access adapter explicitly provides it. Bound the dedicated connection at the existing deadline and verify this cleanup path; no API/intent change. |
| Verification: stored employment-change actor attribution is unasserted | medium | patch | Filed regression gap accepted under the review evidence rules: maintained native checks read receipts/counts/rollback but never assert stored history actor. Changing its trigger assignment to an unrelated UUID would leave those checks green. Assert protected executor attribution after relationship creation, period addition and exact retry. |

Both patches are closed. Repository deadline/caller-cancellation regressions failed2tests
before repair and passed2after; full People regression passed113tests. Dedicated libpq
expiry remains active through transaction and connection cleanup. The edge reviewer
confirmed resolution. The maintained qualifier now reads stored history actor/event/
revision/time for creation and period addition, asserting unchanged exact retries;
41actual native checks passed with matching source hashes. The verification reviewer
confirmed closure. Final16-case real-provider HTTP/CLI proof and refreshed frozen bundle,
hardened runtime/migration images passed. No finding deferred; fixtures stopped with
volume/history retained. All three independent review gates are complete. No commits,
pushes, activation or downstream implementation performed.

## Verification

Pinned Node26.11.1/Python3.15.0/uv0.13.1: generation, People/Access and affected builder
checks, generated/typed drift; fresh guarded native clean/previous/repeat/failure/retry,
roles/HTTP/constraints/budgets, frozen package/image; composers and release manifest.
Record commands/source hashes/matrix; three independent reviews. UI/context/ADRs
unchanged; prove neutral scaffold fixtures here. Leave adoption remains downstream.
