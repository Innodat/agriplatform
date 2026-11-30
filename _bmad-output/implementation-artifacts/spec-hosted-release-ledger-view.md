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
