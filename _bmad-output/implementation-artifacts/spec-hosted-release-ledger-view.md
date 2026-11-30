---
title: 'Read hosted release ledgers through a private view'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: 'a35f96677fccf68b188886bba9d1ef5e9b18dcb6'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Make the production coordinator read all seven managed Alembic histories without changing owner ACLs checked by migration tools. Use a Platform Deployment private view with only owner names and live revision values. The dedicated login reads that view and ordinary PostgreSQL catalog metadata for public Scribeswell. Preserve the existing immutable image, route, recovery and compatibility checks. Qualified local work precedes the approved production view, reader and host configuration. The production deployment hold remains in place.

</frozen-after-approval>

## Implementation Notes

- Keep the coordinator's current approval wire and TLS trust. Test the fixed view query and its failure on an incomplete ledger set before implementation. Ship exact view DDL as a Platform Deployment operator input and verify it in PostgreSQL with a scoped reader. No business/schema-owner privileges, application data, owner grant changes, UI, scaffold or ADR changes are required.

## Review Triage Log

- Replaced the runbook's direct owner-grant procedure with atomic private-view provisioning. The independent reviewer confirmed the coordinator refuses stale ledger inputs before writing intent and rechecks before settling. No checked-in production migration was found that replaces the seven base ledgers.

## Verification

- Observed the focused failure on the old direct ledger SQL. All 16 retaining coordinator tests passed after switching to the view. The hosted approval shape and public Scribeswell catalog evidence remained compatible.
- Isolated PostgreSQL 17 ran the exact view DDL and coordinator SQL. The reader saw all seven heads and a visible owner revision update, refused a missing head, and could not read base ledgers or business rows or write through the view. The original ACL inventory matched. The disposable fixture was removed. Hosted provisioning and TLS-authenticated readback are separate release operations.

## Production verification

- Installed coordinator source `84b78f765fd26f7d076982954356e16129575ec6` under the shared release lock and retained the previous installation. The nine exact installed file hashes matched the reviewed source.
- Created the approved private view and dedicated reader in one PostgreSQL transaction. The isolated rehearsal verified the same transaction, permission query and SCRAM login. Production readback verified the exact seven base dependencies, denied writes and other table access, and matched every existing owner and database ACL. Actual hostname-verified TLS login read the seven heads and the legacy Scribeswell fingerprint. Direct base-ledger and representative business reads failed on permissions. The canonical coordinator configuration was written after the login and grants passed.
- The installed coordinator returned `retained_baseline_verified` on the production host. Its readback matched the independently verified owner state, all eight services, the nine-route fingerprint, KDG ingress, and release `bd4387ea1c0a8a7f6bb7108f530942a7304fca93`. The dedicated CI key remains held, with no pending release marker. Private receipts are in `.local/platform-retaining-hosted-qualification/`, including `provision-retaining-view-reader-receipt.json` and `view-coordinator-production-result.json`.
- The reader setup and baseline inspection are complete. The exact immutable runtime candidate, authenticated serving probes, and hosted deploy and rollback qualification remain the acceptance gates for lifting the hold. Leave E1 completion and Leave E2 scope are independent.
