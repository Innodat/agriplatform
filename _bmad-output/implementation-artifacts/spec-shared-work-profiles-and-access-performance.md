---
title: 'Shared working arrangements and current Access performance'
type: 'feature'
created: '2026-11-10'
status: 'draft'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/architecture/contracts/shared-work-configuration.md'
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Leave owns reusable working arrangements; ordinary Access checks repeat
connection and authorization work. Current performance qualification remains open.

**Approach:** People owns shared work facts; Access gains neutral helpers, standard
async pooling and combined independent read/manage decisions. Deliver separate
slices against the canonical contracts in `context`, with measured evidence.

## Boundaries & Constraints

**Always:** Preserve dirty index, preimages, accepted ADRs/evidence, current authority,
restricted roles, lifecycle/history, time/calendar semantics and release recovery.
Transfer E1's implemented timezone subset; reassign future calendar/profile stories.

**Never:** Shared availability/absence endpoint, People launcher/payroll feature,
cross-owner table/server access, two masters, automatic grants, startup migration,
threshold relaxation, inferred qualification, commit/push/publication.

## I/O & Edge-Case Matrix

| Scenario | State | Expected behavior | Error handling |
| --- | --- | --- | --- |
| Scoped shared work | Current own employment/work facts | One coherent People observation; app domain rules remain local | Wrong caller/scope denies |
| Missing setup | Authorized draft with missing work config | Preserve input under existing rules | Outage is unavailable |
| Independent capabilities | Read with/without manage | Editable/read-only respectively | Missing read denies, including manage-only |
| Resource pressure | Pool full/cancelled request | Bound acquisition and clean return/replacement | Safe existing unavailable result |
| Work change during save | Newly observed remote work changes | Apply explicitly selected Q2 policy | New/restarted actions recheck |
| Adoption/recovery | Existing IDs/history/receipts | One owner, compatible reads and preserved evidence | Failed migration blocks activation |

</frozen-after-approval>

## Open Questions

1. Shared administration: independent People managers with explicit verified adoption
   (recommended), or Leave-Manager-only scoped integration?
2. Executing draft freshness: bounded shared work observation (recommended), or
   coordinated projection/local guard retaining current writer exclusion?
   Preserve date boundaries and consequential protection under either choice.

## Code Map

- Canonical contracts in `context` contain exact owner files, wire, scenarios,
  source reconciliation and verification obligations.
- `services/access/{studies_identity,main,identity_context,capability_check}.py`:
  shared helpers, connections and decisions; private current-session stays separate.
- `services/people/{main,contracts,employment,repository}.py`: shared observation.
- `apps/leave/api/{draft_context,work_timezone,people_client,access_client,drafts}.py`:
  consumer waterfall, guards and historical receipts.
- `platform/builder-cli/src/leave-renderer.ts` and owner templates: deliberate
  seed adoption/generation; migrations0003/0005/People0002 remain immutable.

## Tasks & Acceptance

**Execution:**
- [ ] Proposed0067/Leave0172 and canonical reconciliation map: settle Q1/Q2,
  update authority/epics/tracking without changing completed states.
- [ ] `services/access/`: track [helper extraction](spec-access-neutral-helper-extraction.md)
  and the proposed ordinary pool with its asyncio dependency/lock/runtime proof.
- [ ] Advance combined own decisions on the dedicated adapter using the
  [Slice C acceptance matrix](../../platform/docs/architecture/contracts/access-pooling-and-own-decisions.md#slice-c-acceptance).
  Qualify Access before Leave consumes the route.
- [ ] `services/people/` and `apps/leave/api/`: add scoped work observation,
  controlled adoption and consumer with chosen freshness/history protection.
- [ ] Owning builder templates/exporters: regenerate contracts and prove adoption;
  update active packaging, docs, agent guidance and setup authority.
- [ ] Owner acceptance/release/browser suites: prove real-role behavior, source
  custody and performance tiers; complete BMAD reviews and scoped cleanup.

**Acceptance Criteria:**
- Given approved ownership, when work stories execute, then People owns shared
  facts and Leave retains policy/absence/calculation consequences.
- Given authorized save/Open, when new adapters run, then current independent
  permissions and one scoped work observation replace redundant preparation.
- Given change/cancellation/restart, when executing, then selected freshness,
  authority, deadlines, historical receipts and recovery remain protected.
- Given verification, when reporting, then retain actual results/limits;
  non-reproduction and short screens never become qualification.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

2026-11-22 Slice C readiness maps one scoped PostgreSQL statement on the
dedicated adapter, Access owner tests, a restricted-role oracle and maintained
and fresh Leave acceptance. The source witness reproduced the missing route
and fixture oracle. The next local delivery step is focused Access route and
oracle RED/GREEN, followed by an independently authorized native proof.
The parent remains draft while shared-work Q1/Q2 and the pooling decision are open.
[Readiness evidence](../../.local/e1-access-own-context-readiness-20261122/readiness.md).

2026-11-15 readiness continuation: the independent
[Access A extraction draft](spec-access-neutral-helper-extraction.md) and
[readiness checkpoint](e1-access-a-readiness.md) now map the smallest proposed slice.
This is planning, not approval or implementation of A/B/C. The canonical contracts,
this draft status, frozen intent and shared-work Q1/Q2 remain unchanged. Evidence
reconciliation selected no further load; both-scale qualification stays open.

User requested both goals; coordinate Access A/B/C and People adoption separately.
Preserve completed ADR-0066 delivery. Frame:
`.local/people-work-profiles-access/20261110T080804Z/`;1949 working and6989 historical
files verified before proposal writes. Existing dirty main/index authority persists.

## Verification

Check links/scope/preservation now. Delivery uses qualified owner manifests and the
canonical acceptance maps: focused RED/GREEN, actual roles, generated contracts,
maintained/fresh consumers, release/recovery, then unchanged performance tiers at
frozen source. Record exact commands/results. No runtime verification has run yet.
