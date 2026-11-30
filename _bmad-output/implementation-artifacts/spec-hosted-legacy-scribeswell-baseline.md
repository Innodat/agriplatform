---
title: 'Verify the hosted legacy Scribeswell baseline during shared releases'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '53b7493196134820ba63e0202b3eb85d44e4a407'
---

<frozen-after-approval reason="human-owned intent">

## Intent

The installed shared release coordinator expects eight Alembic histories and system TLS trust. Production has seven histories plus the legacy public Scribeswell corpus, and the direct database endpoint verifies with the provider CA already used by KDG.

Qualify the coordinator locally against this baseline. Read the seven real ledgers and a catalog-only fingerprint of the public schema in one read-only transaction. Require the public schema to exist without a ledger, and bind the fingerprint to inspection, approvals and deploy or rollback checks alongside the real heads. Use a root-controlled, hash-verified CA file and keep full verification. Keep candidate and recovery compatibility evidence for both public reading and private Studies. The Scribeswell owner may prepare its existing adoption migration separately. This delivery has no production deployment, activation, database mutation or hold change.

</frozen-after-approval>

## Implementation Notes

- Reuse the owner catalog queries from `apps/scribeswell/migrations/catalogue.py`. The coordinator needs neither public Scribeswell schema USAGE nor corpus row permissions. A missing schema, newly present ledger, altered catalog fingerprint, stale approval or unexpected CA is a refusal.
- Update the production runbook and exercise the query under the actual restricted PostgreSQL role in an isolated fixture. Keep runtime/build transport, Compose inventory, routes, frontends and recovery semantics unchanged. No scaffold, shared UI or ADR change is required.
- The existing Scribeswell migration validates exact owner-only ledger ACLs. When Scribeswell adopts the public schema, coordinate the new Platform readback contract with the owner before granting any new access to that ledger.

## Review Triage Log

- Verified and fixed a CA rotation race. The new regression failed when libpq's path could resolve to different bytes from the approved hash. `psql` now reads a private temporary snapshot of the verified bytes, and the snapshot is removed when the command finishes.
- Tightened fixture verification of write denial. The role now attempts the write in an explicit read-write transaction and PostgreSQL must deny it on privileges.

## Verification

- `python3 -B -m unittest discover -s platform/deployment/tests -p test_retaining_release.py` passed all 16 focused checks after observing the expected failures on the old ledger shape and the CA rotation regression.
- `python3 -B -m unittest discover -s platform/deployment/tests -p test_tls_renewal.py` passed all 35 tests with local loopback enabled.
- The isolated, networkless PostgreSQL 17 fixture verified seven real ledger reads, schema drift detection, missing schema and unexpected ledger refusal, no Scribeswell schema USAGE, denied business reads and denied ledger writes. The fixture was removed. This used a Unix socket, with the coordinator's TLS arguments checked separately.
- The same catalog expression returned a digest on the read-only production Supabase administrative endpoint. This verifies the catalog expression against the live schema. Readback through the installed coordinator and a dedicated production login remains pending.
- The broader `test_host_profiles.py` suite reported 37 failures and seven passes on both this checkout and a disposable archive of the exact baseline commit. The first failure is an existing staging mock that rejects the `file_origins` keyword. The broader baseline failures remain open.
