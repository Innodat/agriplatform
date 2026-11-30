# Platform Architecture Decision Records

Platform ADRs record decisions that apply to the platform, common services, builder
scaffolding, or more than one application.

## Rules

- Statuses are `Proposed`, `Accepted`, `Superseded`, or `Deprecated`.
- Accepted ADRs are immutable historical records. Change a decision with a new ADR
  that links to and supersedes the old one.
- Numbering is local to this directory and never reused.
- Application ADRs link here rather than copying platform decisions.
- Each builder-impacting ADR must be represented in templates, validation, tests,
  and documentation when implemented.

## Index

| ADR | Status | Decision |
|---|---|---|
| [0001](./0001-fastapi-openapi-api-boundary.md) | Accepted | FastAPI/OpenAPI is the application API boundary |
| [0002](./0002-supabase-auth-and-entra.md) | Accepted | Retain Supabase Auth and federate Microsoft Entra ID for MVP |
| [0003](./0003-application-silo-architecture.md) | Accepted | Applications are self-contained silos with explicit platform/service boundaries |
| [0004](./0004-shared-fastapi-content-service.md) | Accepted | Content control is a shared FastAPI runtime service |
| [0005](./0005-direct-to-storage-uploads.md) | Accepted | File bytes use signed direct-to-storage transfer |
| [0006](./0006-common-notification-capability.md) | Accepted | Notifications are a common capability with domain-owned events |
| [0007](./0007-continuous-scaffold-evolution.md) | Accepted | Builder scaffolding evolves continuously with proven patterns |
| [0008](./0008-selective-structured-prompt-driven-development.md) | Superseded | Use governed SPDD selectively and evolve prompts continuously |
| [0009](./0009-atdd-and-tdd-development-loop.md) | Accepted | Use ATDD as the outer loop and TDD as the inner loop |
| [0010](./0010-bmad-as-delivery-workflow.md) | Accepted | Use BMAD as the generic delivery workflow with project-owned quality gates |
| [0011](./0011-application-roles-and-business-permissions.md) | Accepted | Application-maintained default roles, explicit business permissions, and advanced custom roles with reviewed grants |
| [0012](./0012-operation-identity-idempotency-and-tracing.md) | Superseded in part by 0061 (KDG only) | Stable operation IDs for safe retries, application-owned atomic records, downstream event identities and separate causal tracing |
| [0013](./0013-explicit-revisions-for-reviewed-changes.md) | Accepted | Explicit record revisions and atomic checks protect reviewed changes; stale confirmations require renewed review |
| [0014](./0014-python-database-access-and-api-models.md) | Accepted | SQLAlchemy/Psycopg PostgreSQL access, separate Pydantic API schemas and proven opt-in CRUD scaffolding |
| [0015](./0015-alembic-migration-authority.md) | Accepted | Alembic owns project schema migrations; reviewed drafts, explicit database security changes and deliberate adoption of existing SQL assets |
| [0016](./0016-owned-migration-histories-and-coordination.md) | Accepted | Separate schema/revision/version-table ownership per app or service, with shared deployment coordination |
| [0017](./0017-runtime-and-migration-database-authority.md) | Accepted | Per-owner restricted runtime database identities; migration authority isolated in deployment |
| [0018](./0018-transaction-scoped-tenant-context.md) | Accepted | Backend-verified NGO/actor context per transaction, fail-closed tenant RLS and explicit worker identities |
| [0019](./0019-current-server-side-authorization.md) | Accepted | Current membership/permission checks per protected request; domain checks, no stale grants and fail-closed access verification |
| [0020](./0020-safe-schema-changes-and-release-recovery.md) | Accepted | Mandatory platform-wide migration coordination, compatible schema evolution, failure gates and explicit recovery |
| [0021](./0021-revocation-and-in-flight-operations.md) | Accepted | Revocation blocks subsequent authorization checks; bounded already-authorized operations may complete |
| [0022](./0022-short-transactions-and-external-service-calls.md) | Accepted | Keep transactions short and external service waits outside business locks by default; document justified exceptions |
| [0023](./0023-structured-operational-logs-and-sensitive-data.md) | Accepted | Structured operational diagnostics with safe correlation fields; exclude sensitive content and keep audit separate |
| [0024](./0024-durable-delivery-retries-and-audited-recovery.md) | Accepted | Bounded durable-delivery retries, retained failures and scoped audited operational recovery |
| [0025](./0025-record-attribution-and-audit-provenance.md) | Accepted | Stable actor/time attribution, immutable audit provenance and table-category-aware scaffolding |
| [0026](./0026-worker-service-identity-and-ngo-scope.md) | Accepted | Restricted owner-specific worker identity across NGOs with narrow discovery and per-item transaction scope |
| [0027](./0027-bounded-worker-shutdown-and-deployment-reporting.md) | Accepted | Bounded recoverable shutdown, automatic forced-stop fallback and truthful deployment warnings |
| [0028](./0028-event-payload-versions-and-queued-work-compatibility.md) | Accepted | Explicit event type/version and compatibility for queued, in-flight and retryable work across releases |
| [0029](./0029-notification-retry-expiry-and-retention.md) | Accepted | Notification-only 90-day retry window, terminal retention and expiry-safe deduplication cleanup |
| [0030](./0030-recoverable-content-attachment-association.md) | Accepted | Separate upload from confirmed domain attachment, retry without re-upload and coordinate safe abandoned-content cleanup |
| [0031](./0031-machine-readable-api-errors-and-localized-presentation.md) | Accepted | Stable machine-readable API errors, safe structured details and localized frontend presentation |
| [0032](./0032-session-recovery-and-return-navigation.md) | Accepted | Recover expired sessions and return to prior authorized page/context without data leakage or automatic submission |
| [0033](./0033-draft-lifecycle-and-late-save-protection.md) | Accepted | Draft revision/editability checks, atomic finalization and protection against resurrection by late saves |
| [0034](./0034-atomic-single-active-draft-creation.md) | Accepted | Database-enforced atomic create-or-resume for workflows allowing one active draft per defined scope |
| [0035](./0035-database-structural-integrity-and-application-rules.md) | Accepted | Database-enforced structural integrity complements application validation, policy logic and authorization |
| [0036](./0036-private-content-signed-operation-lifetimes.md) | Accepted | Private document read links default to 5 minutes and upload links to 15 minutes, with reauthorized renewal |
| [0037](./0037-operational-alerts-and-incident-grouping.md) | Accepted | Shared technical monitoring, application-specific thresholds, grouped incidents and verified recovery |
| [0038](./0038-finalized-content-byte-identity.md) | Accepted | Finalized content IDs bind verified bytes; replacement requires a new identity and authorized audited association |
| [0039](./0039-organization-neutral-tenancy.md) | Accepted | Organization is the general tenant concept for nonprofit, for-profit and other organizations |
| [0040](./0040-shared-employment-core-and-application-settings.md) | Accepted | Common employment facts have one shared HTTP service owner; applications retain their own settings and workflows |
| [0041](./0041-shared-supervisor-department-and-location.md) | Superseded in part by 0060 | Shared employment owns optional manual supervisor, department and location; application approval policies and Leave work profiles remain separate; refines 0040; Leave pending-supervisor routing refined by 0060 |
| [0042](./0042-person-account-employment-and-legacy-adoption.md) | Accepted | Platform-wide person/account separation, accountless employment, one relationship per person/organization and deliberate legacy identity/Expense adoption |
| [0043](./0043-staged-platform-deployment.md) | Proposed | Platform manifests and checked main-to-production delivery on Netlify/Hetzner |
| [0044](./0044-bounded-shared-input-observations-for-draft-saves.md) | Accepted | Bounded fresh shared-input observations for non-consequential draft saves; applications own time limits and consequential actions retain stronger checks |
| [0045](./0045-expense-preproduction-history-scope.md) | Accepted | No historical Expense receipt/purchase migration required; narrows 0042 while retaining shared-consumer compatibility and forward operation recovery |
| [0046](./0046-application-availability-and-access-scopes.md) | Accepted | Separate global availability, organization-app enablement and user grants; account-scoped apps need no synthetic organization |
| [0047](./0047-public-access-and-launcher-visibility.md) | Accepted | Scribeswell stays publicly readable but appears in the shared launcher only with current PtS access; narrows 0046 public-menu behavior |
| [0048](./0048-simple-draft-save-failure-navigation.md) | Accepted | Simple draft save-failure exits; technical recovery stays internal and consequential actions remain distinct |
| [0049](./0049-lightweight-draft-preservation-and-compatibility.md) | Accepted | Lightweight draft preservation despite missing business setup; application-defined obsolete selections may be cleared with notice and guarded persistence |
| [0050](./0050-inline-draft-save-failure-and-exit-confirmation.md) | Accepted | Inline draft failure with Retry; Stay/Close anyway only on unconfirmed exit; partially supersedes 0048 |
| [0051](./0051-saving-conventions-by-workflow.md) | Accepted | Autosave unfinished requests, explicitly save whole business forms, immediately apply separate simple preferences |
| [0052](./0052-pts-account-scoped-access-and-coordinated-adoption.md) | Accepted | PtS uses individual account access without organizations; coordinated platform adoption replaces legacy PtS API preservation |
| [0053](./0053-capability-scoped-access-in-mixed-scope-applications.md) | Accepted | Capabilities declare account or organization scope; mixed-scope apps supported, current PtS individual and future organization features separate |
| [0054](./0054-application-authorized-content-and-enforced-ownership.md) | Accepted | Application API authorizes user/resource operations; Content enforces authenticated service ownership and scope; direct signed byte transfers |
| [0055](./0055-authenticated-private-downloads-by-default.md) | Accepted | Private downloads authenticate each request through application and Content streaming; share links deferred, direct signed uploads retained |
| [0056](./0056-durable-actor-registry-separate-from-login-accounts.md) | Accepted | Separate durable actor attribution from Auth account profiles; retain System/Migrate and service actors without synthetic login requirements |
| [0057](./0057-invitation-onboarding-and-trusted-tenant-enrollment.md) | Accepted | Invitation-only normal organization onboarding unless verified tenant enrollment is explicitly enabled; Entra/Supabase retained, no implicit app grants |
| [0058](./0058-administrator-prepared-access-before-first-sign-in.md) | Accepted | Explicitly approve pending application roles before first sign-in; activate only against verified account/admission and current role policy, without automatic tenant-derived grants |
| [0059](./0059-schema-validated-scaffold-configuration.md) | Accepted | Thin validated JSON scaffold input records proven pattern/source choices; specs/ADRs remain authoritative and actual tests enforce behavior |
| [0060](./0060-application-owned-pending-supervisor-approval-transfer.md) | Accepted | Disclosed supervisor changes may transfer unfinished supervisor approvals under application policy; Leave adopts this, preserving eligibility, completed decisions, owner boundaries and existing activity/audit |
| [0061](./0061-kdg-first-committed-operation-wins.md) | Accepted | KDG MVP returns the first committed scoped operation receipt without payload fingerprints; defers HMAC/key lifecycle while retaining atomicity, current authority and immutable queued commands; partially supersedes 0012 for KDG |
| [0062](./0062-people-leave-prepared-source-change-coordination.md) | Accepted | Prepared People source attempts and Leave gates with atomic commit/cancel fencing, scoped HTTP callers, safe source-participation cutover and separate recoverable owner consequences |

| [0063](./0063-internal-people-access-registration.md) | Accepted | Reuse implemented KDG/platform Access registry/admission foundations for internal People management; explicit independent grants, no launcher/extra customer setup; People-specific current-check integration remains |

| [0064](./0064-approved-onboarding-continuity-and-content-contracts.md) | Accepted | Consolidated approved invitation/continuity, fixed-byte authenticated Content, assisted tenant trust and bounded shared foundation contracts |
| [0065](./0065-machon-platform-domain.md) | Accepted | Use machon.io in place of the earlier boabab.com platform domain; partially supersedes 0046 hostname direction and preserves the later Scribeswell/PtS routing direction |
| [0066](./0066-composed-form-opening-data.md) | Accepted | Application-owned opening supplies values, editability and bounded choices together; simple initial failure/Retry, explicit large/dependent-list exceptions and first-consumer scaffold proof |
| [0067](./0067-people-owned-work-profiles-and-calendars.md) | Proposed | People-owned reusable working arrangements; Leave retains absence/policy/calculation ownership; management and executing-draft freshness choices pending |
