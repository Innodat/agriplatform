---
title: 'Prepare KDG’s first protected questionnaire publication'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'dispatch'
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
review_loop_iteration: 0
context:
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/epics.md
  - apps/kdg-capture/docs/contracts.md
  - platform/docs/development/migration-verification.md
---

<frozen-after-approval reason="Story 1.2 is the authoritative product scope">

## Intent

The staged four-question definition needs the protected KDG owner command and
authorized retrieval in [Story 1.2](../../apps/kdg-capture/docs/epics.md#story-12-provision-and-retrieve-the-initial-published-questionnaire).
Prepare that command for disposable qualification before publication to Khula.

## Boundaries & Constraints

Keep the existing first-table revisions, private HTTPS endpoint and disabled
production state. Qualify only synthetic data during Build. Production schema
changes and publication require release authority for the successor operation.
Keep authenticated entry, child setup, rollout and device testing on their
existing delivery paths.

On 2026-11-26 the user approved local implementation and isolated synthetic
qualification. Preserve the existing dirty worktree including unrelated
untracked files. Do not read, run, copy, or hash
`apps/kdg-capture/migrations/tests/schema_fixture.py`. Never connect to
production, use real account or child data, or change live DNS/TLS/admission.

</frozen-after-approval>

## Code Map

- `apps/kdg-capture/api/questionnaire.py` provides bounded strict parsing and the
  exact four-question definition. Reuse its stable ID and definition contract.
- `apps/kdg-capture/migrations/candidates/0002_capture_storage.py` owns the published
  tables and their immutable guards. Its `operation_outcome` binds to a capture
  and accepts only capture commands. Keep it intact.
- `apps/kdg-capture/migrations/candidates/0003_provision_eligibility.py` is the hosted
  predecessor. The additive owner revision is
  `apps/kdg-capture/migrations/candidates/initial_questionnaire/0004_questionnaire_setup.py`.
  Existing candidate discovery continues to end at 0003.
- `platform/builder-cli/templates/application/leave/choices/leave_operator.py` and
  its `migrations/versions/0004_draft_choices.py` demonstrate the controlled operator
  and durable receipt pattern. Use Identity's protected actor registry for
  provenance and bind the original operator login to the exact organization
  and command. Use a synthetic executor in fixtures. Keep Story 1.2's
  versioned SHA-256/JCS input comparison for operator receipts.
- `apps/kdg-capture/api/own_runtime.py` and `apps/kdg-capture/write-candidate/provision.py`
  supply the current entry checks and shared published-definition read precedent.
  Verify the precise version route and generated contract through the configured app.

## Tasks & Acceptance

- [x] `apps/kdg-capture/migrations/candidates/` and `apps/kdg-capture/deployment/` —
  define the role, exact actor-binding source, command invocation and owner
  receipt storage before implementation starts. Reuse the existing migration
  harness and test the previous running consumer.
- [x] `apps/kdg-capture/api/` and `apps/kdg-capture/tests/` — add the scoped
  version read and drive the behavior through the Story 1.2 acceptance cases.
  Synchronize generated contracts and recheck the existing provision consumer.
- [x] `apps/kdg-capture/docs/implementation-readiness.md` — record actual
  restricted-role evidence and the verified operator invocation. Record the
  scaffold, shared UI, agent-context, docs and ADR impact decisions.

Given a permitted synthetic operator and an empty target, when the command
commits, then both published records and their attributed receipt commit together.
Given a lost response, changed input, a racing create or an unauthorized caller,
when the command is retried, then it returns the original authorized outcome or
refuses as specified in Story 1.2. Given a published version, when an ordinarily
authorized caller requests its exact ID, then the protected API returns the
immutable definition with private caching disabled.

### Execution and verification details

Use a preprovisioned NOLOGIN, NOINHERIT, non-elevated KDG questionnaire command
owner and the existing distinct KDG operator login. Grant the operator schema
USAGE and EXECUTE of the one narrow wrapper. Grant no table or ledger rights.
Use a migration-owner-managed mapping from the original login to the trusted
actor UUID, fixed organization, and explicit questionnaire/version IDs. The
release custodian must first verify actor provenance through the Identity owner
before installing a production binding. The wrapper accepts no actor inputs.
Exercise deny-by-default, forged session GUCs, direct privilege, cross-org, and
revoked binding cases with restricted synthetic roles. Keep application tables
and existing revisions byte-identical, integrate an additive SQL migration,
and ensure earlier runtime queries can still read the immutable rows.

The CLI takes a typed bounded standard owner JSON envelope via stdin and uses
one explicit database credential from a protected source. Bind the receipt to
the original immutable input using the closed Story 1.2 SHA-256/JCS subset.
The database wrapper authorizes the original login, verifies the invocation
and definition against direct calls, arbitrates fresh create versus replay,
and atomically writes domain rows and attributed immutable evidence. Use
fixed search paths, parameterized calls, bounded PostgreSQL timeouts and
safe machine-readable results. Record a supported invocation and credential
boundary. Establish a relevant acceptance failure before implementing.

The configured API response follows the existing `PublishedQuestionnaire`
shape and existing `kdg_capture.capture.read.own` checks. Check bearer and
current authorization before checkout, use fixed organization and exact version
ID in the query, and conceal missing/foreign versions. Verify private/no-store,
denial/outage, and existing `/provision` behavior. Check production packaging
uses the new module through normal entry points and regenerate owned contracts
through their exporters. Keep app/DB code and native qualification tests in
their KDG silo. Do not edit docs outside this delivery or generated files by
hand. Record the exact acceptance commands, scopes and results.

## Implementation Notes

Production readback confirmed the setup role has no login, schema usage, or
questionnaire write grants. The runtime role can read the version and has no
questionnaire write grant. The production routine inventory contains four
capture guard routines and no setup entrypoint. The staged payload digest and
all 56 definition tests passed before Build. The locally qualified implementation
provides the role, operator invocation, receipt and configured version route.
The production executor’s verified Identity actor and its target binding belong
to successor release custody. The existing first-table production run remains intact.

Selected implementation model GPT-6.2 Sol High. The KDG command reuses the
existing controlled-owner and generated-contract patterns. The scaffold, shared
UI, agent context, and accepted ADRs have no changes. The implementation
readiness, handoff and setup runbook record the local release boundary.

## Spec Change Log

## Review Triage Log

| Finding | Verdict | Evidence and disposition |
| --- | --- | --- |
| An operator credential could select another TLS database | high | The wrapper originally accepted any TLS endpoint. Bind the production invocation to the independently recorded database and CA, then test valid and wrong selections. |
| The fixture had read the first successful acknowledgement | medium | The revised fixture discards the initial stdout, independently checks persisted attribution, then verifies identical replay. |
| A runtime or operator member of the migrator could retain DDL authority | high | The migration checked the command owner membership only. Reject either account’s migrator membership and show the migration refusing that predecessor. |
| Predecessor identification was self-attested | medium | Bind the recorded prior package provenance digest and validate the mounted predecessor runtime contents. |
| The predecessor consumer could borrow current Access dependencies | medium | Run it with its own packaged interpreter and site-packages. |
| The new file changed the existing Story 3.1 candidate head | medium | Its loader discovers the flat candidate directory. Bind the successor from a separate subdirectory and preserve all existing migration files and discovery. |
| No positive verified-TLS operator selection was exercised | medium | Existing tests only reached the non-TLS synthetic invocation. Add evidence for the admitted operator TLS options and custom-CA rejection. |
| A malformed stored definition or failed database read could be masked as absence | medium | Configured route tests now demonstrate both failures as private, redacted 503 responses after a current Access decision. |
| The first-table production runner cannot execute the successor | false | The authorized delivery targets an isolated database. The first-table-only packet and source bindings intentionally remain immutable. A hosted successor needs its own controlled qualification. |
| The sandbox-only provision test timed out | false | The untouched baseline failed the same way in the sandbox and passed outside it. The complete affected regression also passed in the approved execution environment. |

## Verification

- `python3 -B -m pytest -q -p no:cacheprovider apps/kdg-capture/tests/test_questionnaire_definition.py`
  passed 56 tests before implementation. The missing configured route was
  observed in the original OpenAPI before source changes.
- [Read-only hosted permission receipt](../../.local/kdg-initial-setup-20261126/hosted-questionnaire-readiness.json).
- `bash apps/kdg-capture/migrations/tests/qualify_questionnaire_setup.sh`
  passed 11 PostgreSQL 17.11 checkpoints in
  [qualification.0GWjEk](../../.local/kdg-questionnaire-story12-20261126/qualification.0GWjEk/result.json).
  The synthetic roles and both temporary containers were removed. The isolated
  proof covered the predecessor package, migration role denial, rollback, races,
  discarded acknowledgement, CLI replay and protected HTTP readback.
- The pinned interpreter ran the questionnaire and configured own/admin/context,
  release entry/package, and provision, provision batch, HTTP, contract and migration
  regressions plus operator CLI tests using `-I -B -m pytest -q -p no:cacheprovider`.
  Result was 333 tests and 29 subtests passed. The pinned OpenAPI exporters,
  API client checks, TypeScript compilation, release manifest check and the exact
  first-table digest inventory passed.
- The independently verified local frozen bundle passed its packaged liveness
  and anonymous version-route check with zero upstream connections.
  [Packaged process receipt](../../.local/kdg-questionnaire-story12-20261126/package-9fVvoaoE/package-smoke.json).
