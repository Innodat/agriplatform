---
title: 'KDG-only first-table migration worker'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - apps/kdg-capture/migrations/README.md
  - platform/docs/architecture/decisions/0017-runtime-and-migration-database-authority.md
---

<frozen-after-approval reason="continue KDG migration preparation with execution excluded">

## Intent

Prepare the KDG first-table worker and verify its inputs and transaction sequence
offline. Reuse the owned migration transaction. Verify the exact revision sources
and direct production TLS configuration. Refuse a nonempty predecessor and verify
the ledger and table inventory before commit. Keep the CLI read-only. The existing
release lock, current shared-head checks, short-lived credential custody and durable
production coordination are responsibilities of the future host executor. Run no
migrations in this delivery and preserve the installed endpoint and working tree.

</frozen-after-approval>

## Implementation Notes

The KDG worker exports an offline `check` and a programmatic upgrade function
for a future authorized host coordinator. Its CLI exposes only the former.
The source packet's three exact Alembic revisions and owned transaction helper
are copied by verified bytes into private temporary storage. The separately
bound worker environment requires the external SQLAlchemy transaction and the
exact upgrade destination. Libpq receives a private copy of the pinned CA and
explicit direct-host connection settings. Namespace emptiness includes relations,
routines and dependent objects. The postconditions check the exact revision and
eight business tables plus the ledger before the existing wrapper commits.

The host coordinator, native empty-to-head qualification, credential lifecycle
and recovery proof remain open. No migration, hosted runtime, production schema
or migrator credential was touched. The installed private HTTPS carrier remains
outside this scope. Shared scaffold, UI, agent context and ADRs are unchanged.
KDG readiness and the session handoff record the worker evidence. No commit was
made.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Reviewed helper and executed module could come from different checkouts | Load the already verified bytes from private scratch and exercise the actual helper in the offline tests. Bind the replacement Alembic environment independently. |
| Libpq reopened the verified CA path | Pass the captured CA bytes in the private staging directory through connection and disposal. |
| Relations and routines alone missed other schema objects | Include dependencies on the KDG namespace in the predecessor probe. |
| Ledger and redaction needed independent coverage | Test wrong ledger with the expected tables, and inject an Alembic failure beneath the real wrapper. Both paths roll back. |

## Verification

- The focused test first failed on the absent worker module. The final run
  passed 11 tests using the selected retained migration Python.
- The combined offline suite passed 37 tests and five subtests across the
  worker, migration policy, transaction helper and provisioning scopes. The
  original nine rehearsal source digests and the default release manifest check
  also passed. The independent recheck found no remaining issue in the worker.
- The verified CLI invocation uses
  `apps/kdg-capture/deployment/first_tables_executor.py --packet
  .local/kdg-first-tables-preflight-20261126/migration-plan.json --sha256
  e37d659be8f8bcb253b21a8e2daacd4ae471e98f0471e9af9266ca9e8bba7cdd`.
  Adding `--apply` returns a usage error. No PostgreSQL connection was opened.

[Source and check binding](../../.local/kdg-first-tables-worker-20261126/worker-binding.json) ·
[Offline receipt](../../.local/kdg-first-tables-worker-20261126/verification.json).
