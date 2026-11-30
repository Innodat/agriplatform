# ADR-0067: People-Owned Work Profiles and Calendars

**Status:** Proposed — ownership direction agreed; management and executing-draft freshness choices pending

**Date:** 2026-11-10

**Scope:** Shared employment working arrangements and application consumption

**Would partially supersede:** the Leave work-profile/calendar ownership clauses of
[ADR-0040](0040-shared-employment-core-and-application-settings.md) and
[ADR-0041](0041-shared-supervisor-department-and-location.md).
The treatment of ADR-0044's local work-configuration clause remains an explicit
pending decision; this proposal does not silently relax it.

## Context

The user requested incorporation of shared work-profile ownership and Access
performance changes after discussing future employee applications such as payroll.
The ownership reason is avoiding competing employee schedules and applications
depending on Leave for shared working arrangements. Performance is a separate
question: moving ownership expands People's responsibilities and availability
dependency; fewer calls or lower latency must be demonstrated, not assumed.

The current implementation has employment/periods in People and only the
timezone-chain subset of work profiles in Leave. Weekly schedule and calendar
administration remain planned. Moving ownership must not pull those later features
into E1 merely to populate a new service.

## Proposed decision

People owns organization-scoped work-profile identity and effective versions,
normal working weeks/net minutes/advanced work and break intervals, work timezones,
holiday/closure calendars, organization default profile, employment assignments,
explicit overrides and their history. Preserve the already accepted schedule,
nominal civil-minute/DST, closure, inheritance, effective-boundary and retirement
semantics; ownership is not a new elapsed-time payroll or shift engine.

Leave owns leave types/policies, entitlement/accrual/balances, requests/approvals,
leave consumption and display-unit rules, application-specific source-change
consequences, and immutable calculation/decision snapshots. A shared scheduled
435-minute day does not decide how Leave consumes it or Payroll pays it.

Applications consume authorized versioned People HTTP observations. People never
calls Leave to discover work configuration; consumers never read People tables or
import its server implementation. Existing own-employment reads remain compatible.
The new work observation composes current employment and applicable work facts in
one owner snapshot, then derives the business date and employment interpretation.
Opening observations never authorize later mutations.

People does not own Leave absence records. No shared availability endpoint,
absence calendar, new launcher application, payroll feature or general HR product
is included. Source review may still obtain the existing authorized Leave impact
summary through ADR-0062; this is not a shared availability product.

## Decisions required before acceptance

1. **Management authority:** recommended independent People work-configuration
   capabilities using ADR-0063's existing internal registration and shared setup
   surfaces, with explicit reviewed adoption of previously authorized source
   administrators. Alternative: management remains limited to Leave Managers
   through a scoped People integration. Neither option grants rights from a role
   name, organization membership or employment alone.
2. **Executing draft preservation:** recommended explicit adoption of ADR-0044's
   bounded shared observation for remote work facts during one non-consequential
   E1 save, with fresh execution, known-invalidation checks and protected local
   lifecycle/revision/date/boundaries. This would partially supersede the old
   Leave-local work-configuration protection clause only for that action.
   Alternative: retain the existing exclusion guarantee through a coordinated,
   versioned subordinate projection and a protected local guard. A plain remote
   GET does not provide that guarantee. Submission/approval/reservation and other
   consequential actions retain ADR-0062's stronger coordination under either choice.

## Transition and verification

Use controlled additive migrations and source-bound adoption preserving IDs,
organization scope, UTC applicability, attribution, history and old receipt
meanings. Establish one authoritative writer with coordinated activation and
explicit recovery under ADR-0020. Preserve previous-version compatibility where
ordinary releases permit it; otherwise plan a maintenance window. Do not rewrite
applied migrations, dual-write two masters or resume a retired bypassing writer.
No migration or customer grant is authorized by this proposed document.

The owning [shared work contract](../contracts/shared-work-configuration.md)
specifies implementation slices, acceptance and adoption evidence. Prove the
current minimal E1 consumer first; later schedule/calendar stories implement their
existing scope against the new owner. No latency, qualification or full-E1 closure
follows from the ownership decision.

## Impacts

- Scaffold: update owner seeds, explicit adoption, controlled migrations/contracts
  and actual first-consumer fixtures; preserve earlier supported compositions.
- Shared UI: keep established setup and whole-form Save/Cancel conventions; source
  administration uses the chosen shared authority, with Leave-owned consequence UI.
- Agent context: update owning guidance and root ownership references after approval.
- Documentation: update source specifications/epics/trackers and cross-owner contracts,
  retaining stable delivery IDs and historical completion/nonpass evidence.
- ADR: accepted predecessors remain byte-identical; Leave adopts this via ADR-0172.

Access helper naming, standard SQLAlchemy/Psycopg pooling and combined independent
read/manage decisions are separate bounded delivery slices under ADR-0014 and
current authorization contracts; they need no expansion of shared work ownership.
