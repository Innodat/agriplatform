<!-- bmad:context -->
<!-- Verified 2026-09-06 against 5f1c2d5. Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## Agriplatform

A TypeScript/React and Python/FastAPI workspace with Supabase-backed applications. Applications are self-contained silos; generic build-time packages and scaffolding live under `platform/`, while reusable runtime capabilities live under `services/`. Product truth and delivery tracking remain in repository-owned specifications and ADRs; BMAD supplies the generic delivery workflow.

## Policy

- Use BMAD as the sole generic delivery workflow; do not create a competing lifecycle or duplicate feature specifications and ADRs in generated planning artifacts.
- Use ATDD as the outer loop and focused TDD as the inner loop. Observe the relevant acceptance failure before implementing user-visible behavior or cross-service contracts.
- Add characterization tests before risky refactoring of behavior that lacks adequate protection; never change an expected result merely to dismiss an unexplained failure.
- For every feature, record scaffold, shared-UI, agent-context, documentation, and ADR impact decisions. Update reusable artifacts in the same delivery item when applicable.
- Keep applications as silos. Expose reusable runtime capabilities as HTTP services; never import another application's or service's server implementation.
- Accepted ADRs are immutable. Change a decision with a linked superseding ADR, and link application ADRs to platform decisions instead of copying them.
- Do not implement the Leave application until its remaining Phase 1 BMAD planning and readiness work authorizes implementation.

## Where things are

- Platform decisions and governance: `platform/docs/architecture/decisions/README.md`
- Leave product truth and tracker: `apps/leave/docs/features.md` and `apps/leave/docs/implementation-plan.md`
- Leave-specific decisions: `apps/leave/docs/architecture/decisions/README.md`
- Agriplatform safeguards under transition: `platform/prompts/README.md`
- For scaffold work, start at `platform/builder-cli/README.md` and its pattern catalogue; the TypeScript CLI supports bounded public application shells, PostgreSQL service foundations and the Reference profile. Use the documented selected toolchain and verify the supported profile before generating.

## Running and verifying

- Run the smallest relevant failing test first, then the affected acceptance or contract suite, and only then broader regression checks. Record requirement-to-test traceability and the exact commands and results.
- Do not treat root `npm run dev` or `npm run build` as application or repository-wide verification; they route through a stale Tailwind wrapper targeting the missing `apps/receipts-web`.
- There is no root test, lint, type-check, or CI command. Read the affected package manifest or component documentation and report verification gaps explicitly.
- Use `python3 tools/py/run_compose_supabase.py --check-only` to verify database composition. The root npm wrapper currently fails where `python` is unavailable because both it and the dispatcher require that executable name.

## Conventions that differ from defaults

- Application frontends use their silo's FastAPI API for business data; browser Supabase access is limited to authentication and explicitly approved realtime use.
- Promote only proven, domain-neutral UI into `platform/ui-core` or `platform/ui-business`; keep application-specific components in their silo.
- Never hand-edit files carrying a generated-file warning; update the owning generator or template.

<!-- /bmad:context -->

## Project-wide conversation shorthand

The user uses `yn` to mean “yes, next” throughout this repository, across applications,
services and planning or development work. Treat it as agreement with the immediately
preceding concrete proposal and continue to the next appropriate step within the current
authorized scope. It does not expand that proposal's scope or satisfy unrelated open
approvals, readiness gates or permission requirements.

## Implementation approval for Leave continuation

For Leave delivery and the accompanying Access proof work, proceed with implementation
within the authorized scope once its applicable BMAD readiness criteria are met. The
user withdrew the blanket requirement for a separate implementation approval on
2026-11-18. On 2026-11-22 the user gave standing native execution approval for
the local synthetic Leave editor-opening performance investigation, including the
short and full-window dedicated 500-employee diagnostics, the matched
dedicated-versus-pooled comparison, the ordinary 500- and 1,000-employee proof,
and corrected successors within those local proof scopes. For each eligible run,
record the standing approval against its verified packet digest and fresh one-use
nonce and proceed without another chat confirmation. Keep the existing workloads,
isolation, stop conditions and custody requirements. Native work outside the standing
scopes documented here requires separate authority. Phase 1 Leave product readiness
and existing release authority continue to apply.

On 2026-11-23 the user approved one invocation of the PostgreSQL overlap worker
packet `f4d89e30476f864db8a04983` and gave standing approval for corrected
successors of this same isolated local PostgreSQL overlap diagnostic. Apply it
only to the synthetic two-request Access control with its existing isolation,
workload, resource limits, stop conditions and custody rules. Bind the standing
approval to each verified packet digest and fresh one-use nonce before execution.
Proceed without another chat confirmation for eligible packets. Execution
environment approval, other native scopes and release authority still apply.

On 2026-11-25 the user authorized E1-D4 packet `proof-lqycf3hp` and gave
standing approval across future sessions for equivalent bounded local synthetic
Leave implementation acceptance. For a BMAD-ready story within authorized Leave
delivery, apply this to the guarded local correctness fixture and corrected
successors using synthetic data, isolated owner services, the restricted runtime,
and reviewed resource limits, stop conditions and custody. Verify each packet and
record the standing authorization against its exact digest and fresh one-use nonce
before execution. Proceed without another chat confirmation for eligible packets.
Preserve execution-environment approval, epic-end human review, hosted and device
verification, and release authority. Materially different native targets, workloads
or resource scopes require their own authority.

On 2026-11-25 the user approved local image-build packet
`e0c9ebc8a6acfaebe7a380140b28d06b` and gave standing approval across future
sessions for equivalent build-only runs for Leave and its pilot owner images.
Verify the exact source, tools and cached base, then record the standing
approval against each verified packet digest and fresh one-use nonce.
Proceed without another chat confirmation for eligible packets. Keep the local
daemon, build-step network isolation, reviewed resource and disk bounds,
stop conditions and custody. This scope covers building local images.
Execution-environment approval, workload qualification, registry publication,
hosted activation and other release authority continue to apply.

On 2026-11-25 the user approved the packaged migration qualification packet
`43b8affb7ef183c5c655d2d69996c849` and gave standing approval for future bounded
local packet runs within authorized Leave delivery and its pilot-owner verification.
This covers the local synthetic hosted-profile migration, packaged HTTP and Studies
qualification and their corrected successors when the reviewed packet uses fresh
isolated workstation fixtures, synthetic data, and scoped owner credentials. Bind
standing approval to each verified digest and fresh one-use nonce before executing.
Run eligible packets without another chat confirmation. Preserve reviewed workloads,
network and resource limits, disk admission, stop conditions, and evidence custody.
Execution-environment approval, BMAD readiness, production data or services, hosted
verification, publication, and release authority retain their existing scope.

### Leave epic delivery cadence

On 2026-11-25 the user asked to minimize stops during an epic. Continue across
story boundaries, sprint review status, routine test failures, repairs and eligible
native proofs. Record material checkpoints and give brief progress updates while
continuing the work. The normal stopping point is the integrated epic-end human
review. When an existing gate requires user action, continue independent authorized
work and batch remaining requests where practical. Stop early only when a required
decision, authority or external dependency prevents further meaningful work.
Keep BMAD readiness, ATDD, independent verification, custody, hosted and device
verification, and release gates in effect.

On 2026-11-25 the user accepted Chrome DevTools Device Mode for Leave's
iPhone and Samsung mobile verification before production rollout. Test on
physical mobile devices with the user after rollout. Record emulated and
physical results separately. The existing hosted provider, assistive,
migration, recovery and release gates continue to apply.

## Organization terminology and shared employment

Follow [ADR-0039](platform/docs/architecture/decisions/0039-organization-neutral-tenancy.md):
use organization/Organization and established `org_id` conventions for the general
tenant; NGO describes a type of organization, not the generic code entity. Support
for-profit organizations under the same isolation and authorization contracts.
Historical NGO wording in existing decisions denotes the organization tenant.

Follow [ADR-0040](platform/docs/architecture/decisions/0040-shared-employment-core-and-application-settings.md):
common employment facts have one shared service owner, consumed through authorized
HTTP contracts. Applications own their domain settings; do not duplicate the employee
master or access another owner's tables. Shared employment is not authorization.
[ADR-0041](platform/docs/architecture/decisions/0041-shared-supervisor-department-and-location.md)
places optional manual supervisor, department and location assignments with shared
employment; preserve organization scope, history and application workflow snapshots.
Shared location does not replace Leave work profiles.
[ADR-0060](platform/docs/architecture/decisions/0060-application-owned-pending-supervisor-approval-transfer.md)
partially supersedes ADR-0041's Leave-routing clause: disclosed effective supervisor
changes transfer unfinished supervisor steps to the eligible replacement under Leave
ADR-0147. Preserve current authority, completed decisions, selected final approvers
and owner boundaries; use existing activity/audit and actual decision attribution.
Follow [ADR-0042](platform/docs/architecture/decisions/0042-person-account-employment-and-legacy-adoption.md):
separate person/account identity, permit accountless employment, retain one employment
relationship per person/organization with historical periods, and adopt existing
identity/Expense references through explicit compatible mappings. Employment and
account linking alone never grant application access.

## Platform-wide release safety

All application and shared-service delivery must follow
[platform ADR-0020](platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md):
controlled and coordinated migrations before release activation, compatibility with
the previous running version for ordinary releases, activation blocked on migration
failure, and explicit recovery. Do not run migrations independently on API/worker
startup or automatically reverse applied migrations after failure. Incompatible
changes require a planned maintenance window and recovery procedure. Include the
ADR's evidence requirements in BMAD delivery and shared scaffold/release tooling.

## Platform-wide transaction boundaries

Follow [platform ADR-0022](platform/docs/architecture/decisions/0022-short-transactions-and-external-service-calls.md):
keep transactions short and external service waits outside business coordination/write
locks by default. Preserve current authorization and domain validation; commit required
outbound intent atomically and deliver it after releasing locks. Document justified
exceptions with bounded timeouts, consistency and failure/retry behavior in the owning
design; no separate user approval flow is introduced.

## Platform-wide draft input freshness

Follow [ADR-0044](platform/docs/architecture/decisions/0044-bounded-shared-input-observations-for-draft-saves.md):
fresh shared inputs may support one short, bounded executing draft-preservation save.
Declare workflow scope, total deadline and observation evidence; new/restarted execution
rechecks. This does not relax submission, approval, reservation or other consequential
action consistency. Keep local revision/lifecycle checks and current authorization.

## Platform-wide operational logging

Follow [platform ADR-0023](platform/docs/architecture/decisions/0023-structured-operational-logs-and-sensitive-data.md):
use selected structured diagnostic fields and operation/trace links. Never log sensitive
business content, credentials, full signed URLs or request/response payload dumps,
including through exception paths or debug settings. Keep authorized business audit
separate; expose only safe references in optional user-facing support details.

## Platform-wide record attribution

Follow [platform ADR-0025](platform/docs/architecture/decisions/0025-record-attribution-and-audit-provenance.md)
when designing or scaffolding tables: mutable business records use server-managed
creation/update actor IDs and UTC timestamps; immutable records use creation attribution.
Actors may be people or services; preserve initiator/executor distinctions. Last-change
fields do not replace immutable consequential audit. Operational audit records command
and release identifiers; source line numbers belong to diagnostics.

## Platform-wide worker operations

Follow [ADR-0026](platform/docs/architecture/decisions/0026-worker-service-identity-and-ngo-scope.md)
for owner-specific restricted worker identity, narrow discovery and per-item NGO scope;
no universal platform credential or default per-NGO keys. Follow
[ADR-0027](platform/docs/architecture/decisions/0027-bounded-worker-shutdown-and-deployment-reporting.md)
for bounded recoverable shutdown and supervisor-recorded warnings. Claim recovery or
resumed processing only when verified; preserve evidence of forced termination.

## Platform-wide durable event compatibility

Follow [ADR-0028](platform/docs/architecture/decisions/0028-event-payload-versions-and-queued-work-compatibility.md):
events carry explicit type/version; releases preserve supported interpretation of
queued, in-flight and failed/retryable work and active producers. Retain unsupported
versions for investigation. Do not remove old handlers solely because the ready queue
is empty; include payload compatibility in release verification.

## Platform-wide attachment recovery

Follow [ADR-0030](platform/docs/architecture/decisions/0030-recoverable-content-attachment-association.md):
file upload/finalization and application attachment confirmation are separate writes.
Reuse content identity on retries, verify scope/readiness, and coordinate cleanup with
association lifecycle so saved drafts, submitted records and in-flight confirmation
are protected. Do not infer abandonment solely from another service's local state.

## Platform-wide API error contracts

Follow [ADR-0031](platform/docs/architecture/decisions/0031-machine-readable-api-errors-and-localized-presentation.md):
use stable identifiers and safe typed details, never branch on English/localized error
text. Evolve existing wire formats compatibly and synchronize backend contracts,
generated frontend types, framework adapters and localized shared handling.

## Platform-wide session recovery

Follow [ADR-0032](platform/docs/architecture/decisions/0032-session-recovery-and-return-navigation.md):
after re-authentication return the same authorized user to validated prior page/NGO
and recoverable form context. Recheck access, protect prior-user data, keep sensitive
values out of return URLs, and never automatically confirm a consequential action.

## Platform-wide draft lifecycle protection

Follow [ADR-0033](platform/docs/architecture/decisions/0033-draft-lifecycle-and-late-save-protection.md):
check revision and editability together, prevent stale saves/retries from resurrecting
closed drafts, and commit finalization with its required local effects. New drafts
require explicit action; applications own lifecycle states and conflict navigation.

## Scoped single-active-draft workflows

For domains allowing one active draft, follow
[ADR-0034](platform/docs/architecture/decisions/0034-atomic-single-active-draft-creation.md):
enforce the domain-defined scope in the database and atomically create or resume without
overwriting existing values. This is opt-in per workflow, not a universal draft limit.
Keep old create retries distinct from new start actions under lifecycle safeguards.

## Platform-wide structural database integrity

Follow [ADR-0035](platform/docs/architecture/decisions/0035-database-structural-integrity-and-application-rules.md):
enforce structural invariants with appropriate database constraints alongside API
validation. Respect NGO scope and service ownership; complex business rules remain
in protected application workflows. Verify concurrency, alternate write paths and
safe constraint-error mapping rather than relying solely on frontend checks.


## Application availability and access scopes

Follow [ADR-0046](platform/docs/architecture/decisions/0046-application-availability-and-access-scopes.md):
Access owns protected app admission and organization/user grants; Directory filters
published apps using current access. Public and account-scoped apps need no synthetic
organization. Leave requires organization enablement, current membership and explicit
capabilities; direct APIs recheck even when a launcher listed the app. Disable suspends
access without deleting drafts/grants; re-enable restores only still-valid authority.
Public Scribeswell remains usable when protected discovery is unavailable.

[ADR-0047](platform/docs/architecture/decisions/0047-public-access-and-launcher-visibility.md)
separates public access from launcher visibility: Scribeswell is publicly readable at
its own URL but appears in the shared app menu only with current PtS access. Do not
show it as an anonymous or discovery-outage fallback. Public reading stays independent.


## Platform-wide lightweight draft preservation

Follow [ADR-0049](platform/docs/architecture/decisions/0049-lightweight-draft-preservation-and-compatibility.md):
keep non-consequential draft preservation independent of business setup needed only for
calculations/submission. Applications may clear explicitly identified obsolete choices
with notice while preserving useful input; outages are not proof of obsolescence. Keep
current access/ownership, structural safety and revision/lifecycle protections. Do not
relax consequential actions or release safety. Use ADR-0048's simple failure exits;
no forced administrator contact or technical recovery explanations merely to save input.


Draft failure presentation update — accepted 2026-10-05: platform ADR-0050 partially
supersedes ADR-0048; Leave ADR-0123 adopts it. Use inline Changes not saved with Retry
while editing; no Keep editing button. Prompt Stay / Close anyway only on exit when
bounded saving cannot be confirmed; switching uses Stay / Switch anyway. Confirmed saved
input closes immediately. Existing revision/lifecycle/retry and access protections stay
binding; no rollback or unsent-input survival promise. D2-B/D3 and shared scaffold/UI
fixtures must prove these cases. Earlier three-choice wording is superseded. This does
not decide whether a workflow needs a draft or change accepted draft scope.


## Saving conventions — accepted 2026-10-05

Follow [the accepted saving convention](platform/docs/architecture/decisions/0051-saving-conventions-by-workflow.md): autosave unfinished request input with
Draft saved feedback and separate explicit submission; use whole-form Save / Cancel for
business configuration; apply simple personal preferences immediately on separate surfaces.
Do not directly autosave selected fields inside an explicit-Save form. Existing Review /
Confirm and consequential action rules remain binding. E1 has no submission implementation.
No additional administrative draft system or universal draft requirement is introduced.
Prove behavior and promote reusable UI/scaffold patterns with the first consuming story.
Draft failure UX follows platform ADR-0050: inline Retry, exit-only Stay / Close anyway.


## PtS individual access

Follow [ADR-0052](platform/docs/architecture/decisions/0052-pts-account-scoped-access-and-coordinated-adoption.md):
Current PtS capabilities use account-scoped grants with no organization membership or employment requirement.
Leave remains organization-scoped. Update PtS/Access consumers together; legacy PtS
API compatibility is not a target requirement. Preserve current protection through a
controlled transition and resolve corpus/Content storage boundaries before implementation.
Scribeswell launcher visibility follows current PtS account access.

Follow [ADR-0053](platform/docs/architecture/decisions/0053-capability-scoped-access-in-mixed-scope-applications.md):
scope belongs to each capability, not exclusively to the application. PtS may add future
organization capabilities; account and organization grants never imply each other.
Scribeswell stays organization-independent. Validate typed scope at the action boundary;
never fall back to account authority after organization denial.


## Application-authorized Content access

Follow [ADR-0054](platform/docs/architecture/decisions/0054-application-authorized-content-and-enforced-ownership.md):
route browser content control-plane requests through the owning app API. The app checks
current user/domain access; Content verifies calling service policy and stored single-app
ownership plus application/organization/account resource scope. No default app callback
or duplicate domain authorization service. Signed bytes still transfer directly. Preserve
association/cleanup, sensitive metadata and finalized-byte safeguards.


## Authenticated private downloads

Follow [ADR-0055](platform/docs/architecture/decisions/0055-authenticated-private-downloads-by-default.md):
private reads default to authenticated application routes streaming via Content. Recheck
current access on each request; do not expose/redirect to browser bearer read URLs.
ADR-0054 ownership/service enforcement remains. Direct signed uploads remain; future
unauthenticated sharing needs a concrete separately designed feature. Use bounded
streaming without DB locks and no private-byte cache bypass.


## Durable actor attribution

Follow [ADR-0056](platform/docs/architecture/decisions/0056-durable-actor-registry-separate-from-login-accounts.md):
identity.users remains an Auth-account profile; a small Identity-owned actor registry
represents account and System/Migrate/service attribution. Preserve verified legacy IDs
and history, separate executor from initiator, and never derive permissions from actor
existence. New service actors need no synthetic Auth or employee records. Adopt existing
references deliberately; this is not authority to delete live system/Auth users.


## Organization onboarding

Follow [ADR-0057](platform/docs/architecture/decisions/0057-invitation-onboarding-and-trusted-tenant-enrollment.md):
normal organization onboarding uses invitations until a trusted Entra tenant mapping
is verified and automatic enrollment explicitly enabled, default off. Enrollment does
not create employment or app grants; disabling it does not retire existing memberships.
Retain verified account/tenant binding and explicit rejoin safeguards; restricted
bootstrap/adoption provisioning is separate from normal onboarding. Provider trust and
lifecycle contracts must be resolved before readiness; no arbitrary provider/Graph sync.


## Access prepared before first sign-in

Follow [ADR-0058](platform/docs/architecture/decisions/0058-administrator-prepared-access-before-first-sign-in.md):
authorized explicit role approval may be prepared before account/membership onboarding,
with no effective grant until verified target/admission and activation checks succeed.
Keep Identity/Access/People ownership, staged recovery and audit; no synthetic Auth
accounts, email-only linking, automatic tenant roles or revoked-grant resurrection.


## Structured scaffold inputs

Follow [ADR-0059](platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md):
record approved proven pattern/owner/scope/saving/history choices in thin versioned JSON
scaffold inputs, referencing authoritative specs/ADRs/contracts and actual tests. Keep
BMAD as the workflow, avoid duplicated DB/API specifications or runtime app engines,
and prove generator/shared-pattern behavior with first consumers rather than trusting
configuration claims. Exact schema/generator implementation remains gated.


## Leave MVP teams

Follow [Leave ADR-0125](apps/leave/docs/architecture/decisions/0125-supervisor-based-teams-for-mvp.md):
Leave teams derive from organization-scoped supervisor direct reports. Do not add an
independent named-team catalogue/membership or team-profile default for MVP. People owns
supervisor facts over HTTP; Leave owns authorized temporal grouping/views and workflow
snapshots. Group membership itself grants no access or approval authority.

## Platform-wide migration verification

Follow [focused migration verification](platform/docs/development/migration-verification.md)
for all applications, services and scaffolds. Keep controlled migrations, least privilege,
application ownership and focused access tests. Prefer ordinary Alembic/PostgreSQL
behavior over custom checks of internal structures; promote proven reusable fixtures
and tests with their first consumer. Add guards for concrete failure cases with
behavioral evidence. Existing release safety, authorization and tenant protections remain
binding; test doubles do not establish actual database permissions or rollback.

## Local session disk hygiene

The user authorized cleanup of disposable session resources after repeated disk-full
interruptions. For disk-intensive local proofs, check both Linux free space and the
Windows backing drive when running under WSL; Linux's virtual capacity alone is not
the available host space. Reuse the selected qualified toolchain where the qualification
contract permits, instead of retaining another payload copy for each run. Do not rerun
completed qualification for freshness.

After terminal consuming verification and recording results, container exit/OOM state
and relevant source/image identities, remove successful disposable fixtures and their
exclusively owned synthetic volumes. Retain receipts, logs, reviews and source preimages;
retain interrupted or failed
fixtures while an unresolved investigation needs them. Record cleanup explicitly so old
"stopped and retained" observations are not mistaken for current resource inventory.
This user direction supersedes indefinite retention of successful disposable fixtures.
Preserve active services, application databases/uploads, release/recovery images and
unrelated repositories' resources. Do not use blanket volume/system pruning. Report
reclaimed host space separately from Linux space or bytes reported by filesystem trim.

## Agent-driven factory improvement during Leave delivery

Use the [Machon software delivery values](platform/docs/development/software-delivery-values.md)
when evaluating SDLC improvements across client applications and the platform.

The user authorized agents to drive and report the factory-improvement investigation
alongside Leave across fresh sessions. On Leave or factory-study work, read
[the study protocol](platform/docs/development/factory-improvement-study.md) and
[current experiment/results](_bmad-output/implementation-artifacts/factory-improvement-status.md).
Resume the next authorized action, preserve session/evidence boundaries, and update the
record at material results and handoffs. Include current test, result, Leave impact and
next action in normal progress/completion reports; do not wait for user reminders.
Keep product work and its existing readiness/acceptance rules authoritative.
