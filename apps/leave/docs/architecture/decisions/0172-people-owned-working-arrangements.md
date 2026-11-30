# ADR-0172: Consume People-Owned Working Arrangements

**Status:** Proposed — follows proposed platform ADR-0067; no runtime cutover

**Date:** 2026-11-10

## Proposed decision

Adopt [platform ADR-0067](../../../../../platform/docs/architecture/decisions/0067-people-owned-work-profiles-and-calendars.md)
for work profiles, calendars, employment assignments/defaults/overrides and their
effective histories. Preserve the accepted business semantics in Leave ADR-0023,
ADR-0086 and ADR-0171; only their source ownership/consumption changes where needed.
These accepted files remain unchanged. This document is not an independent copy
of the shared work specification.

Leave retains its own request, policy, calculation, workflow and immutable snapshot
responsibilities. It consumes scoped People observations through HTTP, validates
source identities/revisions and records enough non-sensitive provenance to retain
historical meaning. People work facts confer no Leave admission or action authority.

Move the implemented E1 timezone subset without implementing the later schedule
and calendar administration stories early. Keep existing employee draft/input
identities, recovery receipts, saving/failure UX and source history. Do not copy
approved absences to People or introduce shared availability.

The administration and executing-save freshness decisions in platform ADR-0067
must be answered before this proposal becomes accepted or runtime work begins.
Protect date/effective-source boundaries, ten-second execution and two-second
local commit budgets. Consequential consumers retain the prepared-source protocol;
no remote service wait occurs under Leave business locks.

Update the existing Features, architecture spine, owning contracts, epics and
tracker through the [shared work contract](../../../../../platform/docs/architecture/contracts/shared-work-configuration.md).
Stable story IDs, existing review/backlog states, completed proof evidence and the
open current performance qualification remain. No provider mutation, migration,
deployment, runtime implementation or performance pass is created here.
