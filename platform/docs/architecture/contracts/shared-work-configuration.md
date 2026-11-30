# Shared work configuration and Leave adoption

**Status:** Proposed, 2026-11-10. User requested incorporation; two decisions remain open.
**Decision authority:** proposed platform ADR-0067 and Leave ADR-0172. Until accepted,
existing owner contracts remain binding. This is the canonical proposed shared
work contract; BMAD records delivery, not a second feature specification.

## Ownership and bounded delivery

People owns work profiles/calendars, employment assignments, defaults/overrides
and effective history. Leave owns absence records, entitlement/policy/calculation
rules, workflow consequences and immutable submitted evidence. Existing nominal
civil-time, net/advanced schedule, closure, exact-minute and effective-date rules
in the Leave calendar contract remain applicable shared-input semantics.

E1 currently implements only four Leave timezone-chain tables: work_profile,
work_profile_version, organization_settings and employment_settings. People has
employment and periods. Transfer this implemented subset first; later E2 stories
2.18–2.24 implement schedule/calendar administration against People. No new shared
availability endpoint, absence calendar, People launcher, payroll workflow or
full HR product is included.

## Current/effective observation

Add `GET /v2/organizations/{org_id}/employment/me/work-context` as a separate
versioned People contract. Preserve the closed v1 discovery/exact-date routes and
their errors. No arbitrary employee, account, person or permission selector enters
this own-read route. An admitted application consumer uses its distinct service
credential and forwarded end-user bearer; People verifies current organization/
person context through Access. The app independently checks its current business
capability. Do not require an employee's management grant merely to consume their
own authorized work facts.

Return a closed, versioned employment/work observation: employment absent or its
stable ID/revision and `has_periods` on every found-employment branch, including
missing/invalid work setup; explicit ready/missing/invalid work configuration; observed UTC
instant; when ready, resolved IANA timezone, business date, existing effective
employment state/period, exact source IDs/revisions and the next effective/date
boundary. Missing work setup is distinct from absent employment, ended employment
and unavailable dependencies. Employment without periods remains read-only even
when work setup is missing. Preserve lightweight draft input when business setup
is missing under ADR-0049; never invent UTC or turn an outage into missing setup.
Do not return whole period history, names, notes or unused future schedule fields.
Define concrete Pydantic variants and generate OpenAPI/client types before runtime
consumer adoption; existing receipt observation variants continue to decode.

After current Access observation, one People database statement/snapshot reads
employment/periods and the applicable work chain. Select work sources by retained
UTC applicability first; then derive the local date and employment interpretation.
Retain anchored timezone transitions, midnight/DST and skipped-date semantics;
never select a source using a date that depends circularly on that source.
All success identity/scope bindings must agree. This is an owner snapshot, not a
cross-service atomic snapshot or continuing authority.

Keep the existing three-second People read budget including Access/storage. Leave
keeps ten-second executing preparation and two-second local transaction including
commit. A restart/retry reobserves required shared inputs; previous opening or
browser state supplies no freshness. Source/version evidence is selected and safe,
not a diagnostic request/response dump.

## Pending business decisions

**Q1 — administration.** Recommended: independent organization-scoped People
work-configuration management capabilities under ADR-0063, with explicit verified
adoption mappings for existing authorized source administrators. Shared setup may
be reached from Leave; source administration is not granted by Leave Manager's
name or a new launcher. Alternative: Leave-Manager-only administration through an
explicit scoped integration. Resolve this before capability/UX adoption.

**Q2 — executing draft work-input freshness.** Recommended: permit a single short
non-consequential save to finish from its newly obtained shared work observation
under an explicit ADR-0044 adoption. Retain source boundary/date guards, observation
evidence and protection from known invalidation. Alternative: preserve the current
work-writer exclusion through a coordinated versioned subordinate local projection
and protected guard. This needs actual writer participation/fencing, not a GET
followed by an assumed remote lock. Select before removing any current guard.

Under both choices, local ownership/revision/editability/lifecycle remain protected;
delayed/restarted executions recheck; committed operations replay their retained
outcome under current access. No submission, approval, reservation or other
consequential action uses the draft observation exception. Extend ADR-0062's actual
prepared-source protocol to People work-setting writers before such mutations and
their consuming workflows activate. Preserve source review and Leave consequences.

## Adoption and release

Add owner migrations; do not rewrite Leave0003/0005 or People0002. Use protected
source export/adoption receipts verifying exact organization/ID/revision/UTC
applicability/attribution/history, content/count equality, absence of unrelated rows
and runtime privileges. Preserve old Leave source identities in historical receipts;
new observations identify People ownership. Do not mutate retained original fixtures
to perform the proof. Use isolated source-bound synthetic adoption fixtures.

Activate compatible People schema/API before the new Leave consumer. Establish a
single supported source writer at cutover and preserve previous-version reads and
recovery where possible. If writer compatibility cannot be maintained, use an
explicit maintenance plan rather than two authoritative masters. Migration failure
blocks activation. Retain recovery images/data/source mappings; do not automatically
downgrade, delete legacy history or restore an old bypassing writer.

## Acceptance and verification

| Requirement | Required witness |
| --- | --- |
| Scoped own work read | Given two organizations/people, when a current admitted consumer reads, then only the verified person's organization facts return; spoofed targets/callers deny. |
| One coherent observation | Given concurrent work/period changes, when a read executes, then identities/revisions and interpreted dates come from one owner snapshot; Leave makes one work observation. |
| Missing versus unavailable | Given missing timezone/profile or absent employment, when preserving authorized input, then the defined setup branch applies; an outage never masquerades as missing. |
| Time boundaries | Given UTC applicability, midnight, DST/date-line or scheduled source boundaries, when reading/saving, then accepted date semantics and the chosen deadline guard hold. |
| In-flight race | Given a work change racing a draft save, when it crosses the observation/commit interval, then the explicitly chosen Q2 behavior holds and subsequent execution rechecks. |
| Historical adoption | Given existing timezone chains and draft receipts, when adoption/cutover/recovery executes, then IDs/attribution/history and receipt interpretation survive without cross-owner reads or duplicate masters. |
| Current authority | Given revoked app/user/source authority, when a new execution starts, then it refuses despite earlier responses; work configuration grants no Leave access. |
| Consequential change | Given active People work writers and Leave consumers, when a source mutation proceeds, then actual prepared-source participation and owner consequence recovery apply. |

Extend existing People `test_people_api.py`, `test_employment.py`,
`test_repository.py`, `test_operator_boundary.py`, `test_openapi_contract.py` and
`qualify_native.py`; Leave `test_draft_context.py`, `test_drafts.py`,
`test_draft_input.py`; and maintained/fresh generator/native/browser acceptance.
Use actual restricted PostgreSQL roles for adoption, permission and cutover proofs.
Record RED/GREEN commands and exact sources. These are required witnesses, not
claims of executed tests or current qualification.

## Artifact reconciliation

Update existing sources after approval, preserving their acceptance provenance:

- `apps/leave/docs/features.md` Permissions/§2/§3 and the architecture spine AD1;
  People owner documentation and platform/Leave ADR indexes.
- `identity-access-employment-e1.md`, `people-leave-change-coordination.md`,
  `e1-controlled-provisioning-and-evidence.md`, `e1-security-audit-ownership.md`;
  Leave `e1-work-timezone-configuration.md`, `work-calendar-and-minute-precision.md`,
  `leave-configuration-and-rule-inputs.md`, draft-persistence and editor-opening
  contracts. Preserve historical adoption evidence and completed frozen specs.
- Epics E1 People/Context/D1/D2, E2 2.18–2.25, calculation 3.7, pending work-source
  impacts 5.15-M–V, historical corrections 6.31–6.40, E7 reports and E8 import.
  Preserve leaf IDs/states; synchronize the existing sprint heading/source map and
  tracking. Do not regenerate an unrelated plan or mark feature/qualification done.
- Update existing shared setup UX source ownership and actual independent capability
  admission; no new application/availability surface.
- Change builder owning templates/renderers and opt-in adoption tests before
  regenerating managed outputs. Existing owner seeds need deliberate updates.
  Promote only demonstrated neutral UI/scaffold patterns; update owning agent
  guidance, including generated guidance through its generator.

## Related performance delivery

The [Access performance contract](access-pooling-and-own-decisions.md) is independently
verifiable. Implement it as bounded slices, not an assumption that moving data
improves latency. Keep original first-cadence-overrun evidence unexplained and
current both-scale qualification open; a successful isolated diagnostic remains a
non-reproduction, never promoted into qualification.
