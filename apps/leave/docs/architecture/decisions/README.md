# Leave Architecture Decision Records

Leave ADRs record decisions whose primary consequences belong to the Leave domain.
Reusable platform decisions live in the
[platform ADR collection](../../../../../platform/docs/architecture/decisions/README.md)
and are linked rather than duplicated here.

## Rules

- Statuses are `Proposed`, `Accepted`, `Superseded`, or `Deprecated`.
- Accepted ADRs remain as history; a later change is a new ADR that supersedes one.
- Numbering is local to this directory and never reused.
- New user-visible states, balance semantics, or authorization boundaries require a
  new or superseding ADR.

## Index

| ADR | Status | Decision |
|---|---|---|
| [0170](./0170-imported-pending-work-and-resumable-employee-units.md) | Accepted | Freshly verified pending approval cycles/notices at activation and resumable atomic employee import units |
| [0169](./0169-reporting-time-basis-and-derived-team-grouping.md) | Accepted | Corrected-known historical balances and current staffing versus effective-date historical team grouping |
| [0168](./0168-cancellation-date-boundary-and-management-scope.md) | Accepted | First requested work-local date ends future cancellation; standard Approver uses current ordinary responsibility scope |
| [0001](./0001-immutable-balance-ledger.md) | Superseded in part by 0090 for derived automatic accrual | Leave balances derive from an immutable ledger |
| [0002](./0002-versioned-leave-policies.md) | Accepted | Leave types and policies are effective-dated and versioned |
| [0003](./0003-working-time-in-minutes.md) | Accepted | Working-time consumption is stored canonically in minutes |
| [0004](./0004-configurable-approval-workflows.md) | Superseded by 0007 | Approval workflows are configurable and snapshotted; original record preserved |
| [0005](./0005-jurisdiction-configured-policies.md) | Accepted | Jurisdiction is configurable metadata, not a statutory rules engine |
| [0006](./0006-sensitive-attachment-access.md) | Accepted | Sensitive attachments require separate, domain-aware authorization |
| [0007](./0007-required-approval-and-automatic-decisions.md) | Superseded in part by 0008, 0078, and 0080 | Later-step ordering, coverage gate, and optional directional absence policy qualify approval rules |
| [0008](./0008-later-step-acceptance-on-submission.md) | Superseded in part by 0078 and 0080 | Immediate later-step acceptance retained; coverage and optional absence policy qualify finalization |
| [0009](./0009-resubmit-rejected-request.md) | Accepted | Correct and resubmit the same rejected request while preserving submission history |
| [0010](./0010-cancel-and-replace-approved-leave.md) | Superseded in part by 0152 | Cancel and replace approved leave through renewed approval, with scoped on-behalf rights |
| [0011](./0011-colleague-absence-privacy.md) | Superseded in part by 0074 | Colleague type/detail privacy remains; partial days now show Part-day absence |
| [0012](./0012-assigned-approver-field-visibility.md) | Accepted | Assigned approvers see sensitive leave types and employee notes; medical documents remain separately authorized |
| [0013](./0013-leave-manager-field-visibility.md) | Accepted | Leave Managers see in-scope types, employee notes, and approval history; medical documents remain separately authorized |
| [0014](./0014-email-notification-privacy.md) | Accepted | Emails contain only name, dates, status, and a secure application link as request data |
| [0015](./0015-in-app-notification-privacy.md) | Accepted | In-app notifications use the same minimal content; opening requests rechecks role and resource permissions |
| [0016](./0016-approver-medical-document-metadata.md) | Accepted | Approvers without document permission see only provision and verification status; filenames, previews, and downloads remain separately authorized |
| [0017](./0017-leave-manager-medical-document-metadata.md) | Accepted | Leave Managers use the same medical-document metadata permission boundary as approvers |
| [0018](./0018-approval-history-visibility.md) | Accepted | Employees and assigned approvers see in-scope decision history and comments; no private approver-only comments in MVP |
| [0019](./0019-date-by-date-future-balance.md) | Accepted | Assess future balances on every requested date using earned accrual, expiry, and existing reservations |
| [0020](./0020-earliest-expiry-entitlement-allocation.md) | Accepted | Use eligible entitlement expiring soonest first within the selected balance; non-expiring entitlement last |
| [0021](./0021-inclusive-entitlement-expiry-date.md) | Accepted | Expiry date is the last usable leave date; earlier submission does not extend validity |
| [0022](./0022-accrual-effective-date-availability.md) | Accepted | Accrual is usable from the start of its policy-configured effective date, never for earlier leave |
| [0023](./0023-employee-work-timezone.md) | Accepted | Employee work timezone defines leave dates and accrual/expiry boundaries independently of viewer timezone |
| [0024](./0024-mvp-accrual-schedules.md) | Superseded in part by 0043 and 0045 | Annual/monthly/manual choices remain; annual dates follow periods and monthly dates use start/end of month |
| [0025](./0025-per-policy-calendar-day-proration.md) | Accepted | Policies choose no proration or inclusive calendar-day employment proration; manual grants remain explicit |
| [0026](./0026-prorated-grant-rounding.md) | Superseded by 0103 | Round final prorated grants once per policy: down, nearest (half up), or up to whole minutes |
| [0027](./0027-accrual-date-calendar-fallback.md) | Superseded in part by 0045 | Historical configured-date fallback; monthly dates now follow start/end of month |
| [0028](./0028-policy-carry-over-options.md) | Accepted | Policies choose no, all-unused, or capped carry-over, with optional configured expiry |
| [0029](./0029-repeated-carry-over.md) | Accepted | Policies choose once-only or repeated carry-over within limits; existing expiry dates never extend |
| [0030](./0030-non-carried-entitlement-expiry.md) | Accepted | Unused amounts excluded from carry-over expire with ledger history and employee explanation; no automatic payout or cross-type transfer |
| [0031](./0031-pending-request-rollover-shortfalls.md) | Accepted | Reservations do not bypass rollover rules; keep shortfalls pending and warn of the exact requested unpaid amount |
| [0032](./0032-protected-reservations-and-explained-changes.md) | Superseded in part by 0151 | Protect existing reservations; explain authorized unpaid increases and require employee acknowledgement before final approval |
| [0033](./0033-optional-accumulated-balance-cap.md) | Accepted | Optional balance caps limit scheduled accrual; explain excluded amounts and retain existing entitlement |
| [0034](./0034-accrual-resumption-after-cap.md) | Accepted | Resume accrual on the next scheduled date within the cap, without automatic restoration of excluded amounts |
| [0035](./0035-leave-date-funding-and-booking-horizon.md) | Accepted | Reserve entitlement valid on leave dates and enforce a per-policy advance-booking horizon |
| [0036](./0036-default-twelve-month-booking-horizon.md) | Accepted | Default booking horizon is 12 months, configurable per policy; all requested dates must fit |
| [0037](./0037-earned-reservations-count-toward-cap.md) | Accepted | Already-earned reservations count toward the cap until final approval consumes them; future accrual stays separate |
| [0038](./0038-cancellation-accrual-recalculation.md) | Accepted | Cancellation reverses extra accrual enabled by the booking, with a preview, audit corrections, and deficit review |
| [0039](./0039-cancellation-deficit-review.md) | Accepted | In-scope Leave Managers with balance-adjustment permission review cancellation deficits with reasons and employee explanations |
| [0040](./0040-schedule-based-carry-over-day-limits.md) | Accepted | Convert carry-over day limits with the employee's standard day effective at rollover; preserve the audited conversion |
| [0041](./0041-standard-day-for-variable-schedules.md) | Accepted | Configure a standard day for entitlement conversions; actual leave uses the requested date's scheduled hours |
| [0042](./0042-entitlement-period-basis.md) | Accepted | Policies choose calendar-year or employment-anniversary periods independently of accrual frequency |
| [0043](./0043-annual-grants-at-period-start.md) | Accepted | Annual grants occur at period start, with policy-prorated calendar-year joining grants; supersedes 0024's independent annual date |
| [0044](./0044-leap-day-employment-anniversaries.md) | Accepted | February 29 employment anniversaries use February 28 in non-leap years and return to February 29 in leap years |
| [0045](./0045-monthly-grant-start-or-end.md) | Superseded in part by 0099 | Monthly policies choose start or end of month, with agreed partial-month proration |
| [0046](./0046-mid-month-joining-grants.md) | Accepted | Upfront monthly policies grant mid-month joiners at employment start; month-end policies wait until month-end |
| [0047](./0047-month-end-grant-same-day-availability.md) | Accepted | Month-end grants are usable from the start of their grant date in the employee's work timezone |
| [0048](./0048-upfront-grant-departure-recalculation.md) | Accepted | Recalculate upfront grants on departure using policy proration; explain corrections and review spent deficits |
| [0049](./0049-leave-after-employment-end.md) | Accepted | Block submission/final approval beyond employment end; flag existing requests with explanations for authorized correction |
| [0050](./0050-minimum-notice-default-zero.md) | Accepted | Minimum notice defaults to zero calendar days; shorter-notice requests require an explanation and approver flag |
| [0051](./0051-backdated-requests-without-cutoff.md) | Accepted | No fixed backdating cutoff; require a reason, visible lateness, normal approval, and historical calculations |
| [0052](./0052-overlaps-and-administrative-corrections.md) | Superseded in part by 0074 | Correction authority/history remain; interval checks replaced by same-date warnings and daily duration limits |
| [0053](./0053-administrative-correction-authority.md) | Superseded in part by 0152 | Administrative corrections require a Leave Manager with scoped on-behalf permission; Organization Administrator alone is insufficient |
| [0054](./0054-administrative-correction-notifications.md) | Superseded in part by 0151 | Notify employees of corrections by email and in-app; acknowledgement only for increased requested unpaid leave |
| [0055](./0055-ngo-scoped-notifications-and-badges.md) | Accepted | Active-NGO bell/inbox with count-only badges for each active NGO membership |
| [0056](./0056-notification-read-state.md) | Accepted | Open marks read; bulk read affects only the user's active NGO; neither approves nor acknowledges leave |
| [0057](./0057-approval-reminder-interval.md) | Accepted | Policy reminder interval defaults to three calendar days; remind only currently required approvers without changing decisions or routing |
| [0058](./0058-unanswered-approval-escalation.md) | Accepted | Notify an authorized Leave Manager after seven unanswered calendar days by default; rerouting remains explicit and permissioned |
| [0059](./0059-default-language-and-localization-readiness.md) | Accepted | English default with unambiguous dates; prepare for Portuguese as the next language |
| [0060](./0060-portuguese-mozambique-and-angola.md) | Accepted | Initial Portuguese localization targets Mozambique and Angola, with regional validation for both |
| [0061](./0061-user-language-preference.md) | Accepted | User language preference follows NGO switches and personal notifications, with English fallback |
| [0062](./0062-employee-history-and-balance-views.md) | Superseded in part by 0084 | Employee year calendar and accessible history list accompany per-type balances and explanations |
| [0063](./0063-employee-home-screen.md) | Accepted | Employee home prioritizes applying, balances, pending actions, upcoming approved leave, and history navigation |
| [0064](./0064-approver-home-screen.md) | Accepted | Approver home prioritizes required decisions, exception flags, scoped team availability, and employee-workspace access |
| [0065](./0065-leave-manager-home-and-ngo-wide-scope.md) | Accepted | Leave Manager home prioritizes administrative work; MVP employee scope is NGO-wide with separate action permissions retained |
| [0066](./0066-role-sections-and-action-badges.md) | Accepted | Permission-based My Leave/Approvals/Manage Leave sections share active NGO; action badges are separate from unread counts |
| [0067](./0067-automatic-draft-saving.md) | Superseded in part by 0075 | Truthful autosave, NGO-bound drafts, no reservation, and submission revalidation retained; closing label refined by 0075 |
| [0068](./0068-ngo-switch-while-editing.md) | Accepted | Save drafts in the original NGO before switching; failed saves offer retry/stay/discard-unsaved-and-switch |
| [0069](./0069-submission-summary-and-unpaid-acknowledgement.md) | Superseded in part by 0071 and 0088 and 0151 | Exact unpaid acknowledgement and submit behavior remain; summary context simplified by 0071 |
| [0070](./0070-simple-submission-confirmation.md) | Superseded in part by 0087 | Confirm submission with dates/status; keep identifiers internal, history accessible, employee actions clear, and retries duplicate-safe |
| [0071](./0071-concise-summary-and-header-ngo-context.md) | Accepted | Keep NGO in header, show switcher only for multiple NGOs, and simplify summary without named approvers |
| [0072](./0072-mobile-employee-and-approver-workflows.md) | Accepted | Complete employee/approver workflows on phones with compact month navigation and accessible history list |
| [0073](./0073-calm-practical-visual-direction.md) | Accepted | Calm, spacious, neutral visual design with a primary-action accent, expandable detail, and familiar accessible platform controls |
| [0074](./0074-duration-only-partial-day-leave.md) | Accepted | Partial days use duration without exact times; warn on same-date requests and block daily totals above scheduled hours |
| [0075](./0075-single-draft-and-safe-close.md) | Accepted | One employee application draft per employee per NGO; Apply resumes it; safe Close and confirmed discard |
| [0076](./0076-approval-cover-and-planned-delegation.md) | Superseded in part by 0077 and 0079 | Dated approval cover; scheduled return and appointment-granted authority refined by later decisions |
| [0077](./0077-scheduled-return-of-temporary-approvals.md) | Accepted | Authorize automatic return at temporary-assignment expiry with eligibility checks, audit, notification, and unresolved-cover fallback |
| [0078](./0078-approval-coverage-before-final-approval.md) | Accepted | Require coverage before final approval, including automatic completion, with authorized explained exceptions; qualifies 0007/0008 |
| [0079](./0079-temporary-appointment-grants-scoped-authority.md) | Accepted | Authorized temporary appointment grants bounded approval authority to active NGO members without a permanent approver role |
| [0080](./0080-directional-absence-approval-policy.md) | Superseded in part by 0081 and 0146 | Directional absence policy retained; timing/return resolved in 0081; temporary final approver follows configured fallback without extra appointment flag under 0146 |
| [0081](./0081-absence-fallback-timing-and-return.md) | Accepted | Allow pending work to await supervisor return; continue reminders, restore outstanding supervisor step before final decision, and retain completed approvals |
| [0082](./0082-one-approver-role-with-workflow-steps.md) | Accepted | One Approver role; supervisor relationships and final-step authority resolved through workflow assignments |
| [0083](./0083-recurring-entitlement-period-boundaries.md) | Accepted | Recurring employee entitlement changes only at leave-period boundaries; default next boundary, immediate changes use separate adjustments |
| [0084](./0084-request-focused-balance-planning.md) | Accepted | Keep projections in Apply; defer standalone calculator/graph and explain actual policy consequences |
| [0085](./0085-period-relative-carry-over-expiry.md) | Accepted | Optional carry-over expiry in months from new period start, showing last usable date; existing expiry is never extended |
| [0086](./0086-archive-markers-and-effective-dated-versions.md) | Accepted | Archive timestamps retire records; effective-dated versions preserve calculation rules; snapshots and audit remain distinct |
| [0087](./0087-return-to-my-leave-after-submission.md) | Superseded in part by 0148 | Return to My Leave after confirmed submission; optional detail link, persistent list status and duplicate-safe recovery; recovery label simplified to Retry by 0148 |
| [0088](./0088-employee-acknowledgement-for-on-behalf-unpaid-leave.md) | Accepted | Managers may submit unpaid on-behalf requests; employee exact-amount response gates final approval and leaves the employee draft untouched |
| [0089](./0089-carry-over-month-boundary-expiry.md) | Accepted | Deterministic month-boundary carry-over expiry, inclusive last usable date and leap-year examples |
| [0090](./0090-annual-entitlement-availability-options.md) | Accepted | Annual entitlement with daily/upfront/monthly availability, manual grants retained, backend on-demand calculation |
| [0091](./0091-start-of-day-daily-entitlement.md) | Accepted | Daily entitlement includes the current eligible date from its start in the employee work timezone |
| [0092](./0092-cumulative-daily-entitlement-precision.md) | Accepted | Calculate daily entitlement cumulatively and floor usable total to whole minutes without per-day rounding loss |
| [0093](./0093-daily-cap-and-prospective-resumption.md) | Accepted | Daily earning respects historical caps; room opened after the daily boundary enables next-day earning without catch-up |
| [0094](./0094-daily-earning-employment-boundaries.md) | Accepted | Daily earning includes start/end dates and uses full leave-year length without accelerated or double prorated earning |
| [0095](./0095-precise-cap-before-usable-rounding.md) | Accepted | Apply daily cap at full precision, retain earned fractions and exclude excess before whole-minute usability rounding |
| [0096](./0096-daily-earning-across-policy-versions.md) | Accepted | Daily earning uses each date’s effective annual rate; preserve earlier earning and combine exact segments before rounding |
| [0097](./0097-cumulative-monthly-instalment-rounding.md) | Accepted | Complete monthly instalments use differences of floored cumulative annual portions, preserving annual total without cap catch-up |
| [0098](./0098-availability-method-changes-at-period-boundaries.md) | Accepted | Switch daily/monthly/upfront methods only at each employee’s next leave-period boundary |
| [0099](./0099-monthly-instalments-aligned-to-leave-year.md) | Accepted | Twelve monthly instalment periods follow calendar/anniversary leave-year boundaries; policy chooses start/end availability |
| [0100](./0100-anchored-monthly-instalment-boundaries.md) | Accepted | Anchor each monthly boundary to original anniversary day, clamp only missing dates and avoid drift |
| [0101](./0101-monthly-rate-changes-and-effective-date-notifications.md) | Accepted | Monthly annual-rate changes start next instalment; administrators and affected employees see effective and usable dates |
| [0102](./0102-upfront-entitlement-changes-next-period.md) | Accepted | Upfront annual-amount changes begin next leave period; current grant preserved, immediate additions use adjustments |
| [0103](./0103-fixed-minute-rounding-and-plain-policy-language.md) | Accepted | Fixed final whole-minute floor; remove rounding selector and explain policy settings in plain language |
| [0104](./0104-monthly-partial-employment-default.md) | Accepted | Default new monthly policies to adjustment for calendar days employed; explain partial-period allowance |
| [0105](./0105-monthly-precision-across-partial-periods-and-rate-changes.md) | Accepted | Preserve monthly precision across partial periods and annual-rate changes; no cap catch-up |
| [0106](./0106-on-demand-accrual-with-decision-evidence.md) | Accepted | On-demand automatic accrual with effective-dated history, immutable actual events and decision snapshots |
| [0107](./0107-corrected-balances-preserve-decision-evidence.md) | Accepted | Corrected balances retain original approval evidence and expose it in request history |
| [0108](./0108-measure-accrual-performance-before-checkpoints.md) | Accepted | Direct calculation first; measure performance before adding rebuildable checkpoints |
| [0109](./0109-expiry-and-rollover-before-new-earning.md) | Accepted | Resolve expiry and year-boundary carry-over before new earning and cap evaluation |
| [0110](./0110-stable-order-for-same-day-balance-events.md) | Accepted | Stable server ordering for same-effective-day balance changes, with separate effective and recorded dates |
| [0111](./0111-modest-calculation-snapshots-and-version-evidence.md) | Accepted | Modest Leave-owned immutable calculation snapshots with version evidence; no generic framework |
| [0112](./0112-revalidate-calculation-inputs-at-confirmation.md) | Accepted | Verify relevant calculation inputs through confirmation; re-confirm consequential changes only |
| [0113](./0113-bounded-wait-for-concurrent-leave-changes.md) | Accepted | Bounded coordination wait with preserved form, fresh validation and duplicate-safe retry |
| [0114](./0114-owned-outbox-worker-without-mvp-workflow-engine.md) | Accepted | Leave-owned database outbox and one initial worker; broker and workflow engine deferred |
| [0115](./0115-single-worker-identity-with-scoped-ngo-processing.md) | Accepted | One worker service identity, narrow queue discovery and explicit per-item NGO transaction scope; shared convention: [platform ADR-0026](../../../../../platform/docs/architecture/decisions/0026-worker-service-identity-and-ngo-scope.md) |
| [0116](./0116-owned-outbox-and-obsolete-notification-intent.md) | Accepted | Application-owned outbox; Leave skips obsolete unhanded action notifications with a recorded reason |
| [0117](./0117-notification-order-and-current-request-state.md) | Accepted | Notifications describe dated events; current request state is authoritative, with no guaranteed email arrival order |
| [0118](./0118-revision-safe-draft-autosaving.md) | Accepted | Revision-safe draft autosaves across tabs/devices, serialized saves and explicit conflict recovery |
| [0119](./0119-initial-production-backup-and-recovery-targets.md) | Accepted | Leave targets: one-hour recovery point, four-hour recovery time, thirty-day backups and verified restore rehearsals |
| [0120](./0120-initial-operational-alert-thresholds.md) | Accepted | Initial API, worker, notification-delay, recovery-point and integrity alert thresholds |
| [0121](./0121-simple-draft-save-failure-navigation.md) | Accepted | Adopt platform ADR-0048 simple draft failure navigation; partially supersedes 0075 exit labels |
| [0122](./0122-lightweight-draft-compatibility-and-setup.md) | Accepted | Missing timezone does not block draft preservation; obsolete selections may be cleared with notice and safe persistence |
| [0123](./0123-inline-draft-save-failure-and-exit-confirmation.md) | Accepted | Adopt platform ADR-0050 inline failure and exit-only confirmation; partially supersedes 0121 |
| [0124](./0124-saving-conventions-by-workflow.md) | Accepted | Adopt platform ADR-0051; retain request drafts, whole-form administrative Save and separate immediate preferences |
| [0125](./0125-supervisor-based-teams-for-mvp.md) | Accepted | Leave MVP teams are supervisor direct reports; independent named teams/team profile configuration deferred, current scope/privacy/history preserved |
| [0126](./0126-explicit-policy-assignment-with-employee-filters.md) | Accepted | Employee filters select an explicit policy-assignment set; automatic eligibility deferred, backend assignment enforcement and historical/effect protections retained |
| [0127](./0127-upfront-entitlement-with-calendar-day-proration-default.md) | Accepted | New automatic-entitlement policies default to upfront annual availability with calendar-day proration; editable alternatives and existing policies preserved |
| [0128](./0128-accountable-request-impacts-of-administrative-changes.md) | Superseded in part by 0151 | Change authorizers own visible request impacts; existing human coordination/permissions resolve pending issues, discretionary approved-request impacts resolved before commit, factual corrections retain deficit review |
| [0129](./0129-oldest-source-period-for-equal-expiry-allocation.md) | Accepted | Equal-expiry allocation uses oldest original source period, then stable portion identity; earliest-expiry priority and protected reservations retained |
| [0130](./0130-standard-english-notification-templates-for-mvp.md) | Accepted | Leave MVP uses standard shared English notifications with organization identification; custom branding/editable templates/Portuguese delivery deferred, localization readiness retained |
| [0131](./0131-other-organization-unread-indicator.md) | Accepted | Active-organization inbox with per-organization selector counts and discreet other-organization unread dot; single accessible organization has no selector, business responses remain separate |
| [0132](./0132-leave-type-deactivation-dependency-guards.md) | Accepted | Leave-type deactivation blocks current/scheduled assignment dependencies; preserve entitlement/request history and reviewed resolution, with backend concurrency guards |
| [0133](./0133-used-policy-leave-year-basis-fixed-for-mvp.md) | Accepted | Used-policy leave-year basis fixed for MVP; new type creation allowed but migration of existing entitlement between bases deferred, including replacement-assignment bypass |
| [0134](./0134-used-policy-entitlement-source-fixed-for-mvp.md) | Accepted | Automatic versus manual-only entitlement fixed once used for MVP; supported automatic-method changes and normal one-off adjustments retained |
| [0135](./0135-no-balance-tracking-for-mvp.md) | Accepted | Explicit No balance tracking for MVP: record duration/usage and enforce normal request gates; show Not balance-limited, independent paid/unpaid classification, no used-policy tracked/untracked conversion |
| [0136](./0136-same-type-policy-replacement-and-earned-entitlement.md) | Accepted | Replacement stays within one leave type and preserves earned entitlement/provenance; no cross-type migration, balance reset, duplicate annual grant or restricted basis/category conversion |
| [0137](./0137-ending-policy-assignment-preserves-earned-entitlement.md) | Accepted | Ending assignment stops future earning/new out-of-coverage requests, preserves earned entitlement/expiry and reviewed existing requests; separate employment-departure proration remains |
| [0138](./0138-simple-leave-type-deactivation-and-employee-explanations.md) | Accepted | Retain guarded deactivation and existing dependency-resolution actions with clear employee-facing reasons; defer separate closure/combined retirement/message workflows |
| [0139](./0139-scheduled-policy-amendment-cutoff.md) | Accepted | Amend/cancel scheduled changes only before any affected employee effect starts; afterward use a new prospective policy version preserving original effects/evidence |
| [0140](./0140-policy-in-use-from-confirmed-assignment.md) | Accepted | Confirmed employee assignment, including future-dated, makes policy in use permanently for MVP restrictions; unused publication/draft selection alone does not |
| [0141](./0141-assignment-gaps-and-resumption-without-duplicate-grants.md) | Accepted | Resumption preserves earlier portions/expiry, earns nothing for gaps and creates no duplicate upfront grant; exact monthly/upfront gap examples remain contracts |
| [0142](./0142-monthly-instalments-for-partial-assignment-coverage.md) | Accepted | Monthly partial-period choice uses employment/assignment coverage intersection; prorate eligible calendar days or grant one full nominal instalment, none without coverage |
| [0143](./0143-initial-upfront-grant-from-policy-coverage-start.md) | Accepted | Initial upfront coverage starts at later employment/assignment date; use existing adjusted/full-period choice, without duplicate grant on resumption |
| [0144](./0144-monthly-availability-after-assignment-coverage-ends.md) | Accepted | Covered monthly portion retains scheduled availability after assignment ending; no accelerated release, forfeiture solely from ending or uncovered earning |
| [0145](./0145-reconcile-start-available-monthly-coverage-changes.md) | Accepted | Review/reconcile already-available monthly portion under adjusted/full coverage choice; preserve original evidence/request safeguards, no separate manual deduction or annual-upfront clawback implied |
| [0146](./0146-temporary-final-approver-follows-configured-absence-policy.md) | Accepted | Temporary final approver follows the applicable configured absence fallback without a separate appointment flag; scope/date/self-approval and all independent finalization safeguards retained |
| [0147](./0147-current-supervisor-routing-and-concise-decision-attribution.md) | Accepted | Pending supervisor steps follow the eligible replacement at effective change; use existing change activity and actual decision/acting-for attribution, preserving completed/final steps |
| [0148](./0148-simple-retry-for-uncertain-submission.md) | Accepted | Retry resolves the original submission outcome first; no separate Check status action, duplicate submission or false outcome claim |
| [0149](./0149-standard-approver-includes-scoped-on-behalf-submission.md) | Accepted | Standard Approver role includes scoped initial on-behalf submission; custom approval-only and temporary-only authority do not imply it, with correction/funding/document rights separate |
| [0150](./0150-scoped-exceptional-funding-and-combined-confirmation.md) | Superseded in part by 0151 | One scoped exception capability covers permitted request funding sources; authorized actors may confirm funding and approval together, with distinct recorded outcomes and atomic effects |
| [0151](./0151-notify-pending-unpaid-changes-without-renewed-acknowledgement.md) | Accepted | Later pending paid/unpaid changes require explained review and employee notice without renewed acknowledgement; initial self-service/on-behalf response rules and other finalization safeguards retained |
| [0152](./0152-simple-approved-leave-cancellation-defaults.md) | Accepted | Employee own future cancellation and standard Approver scoped future cancellation; ongoing/past corrections use Leave Manager correction authority, temporary-only excluded, no extra approval round |

| [0153](./0153-standard-leave-manager-includes-reassignment.md) | Accepted | Standard Leave Manager includes organization-scoped approval reassignment; restricted custom roles may omit it, separate checks and eligible-target/reason rules retained |

| [0154](./0154-reassess-finalization-when-blocking-condition-resolves.md) | Accepted | Resolution of the last blocking condition triggers fresh finalization using existing valid decisions; no repeat approval/completion button, exact trigger and recovery contracts open |

| [0155](./0155-recurring-reminders-and-single-escalation.md) | Accepted | Repeat approver reminders every configured interval (default three calendar days); notify manager once at escalation threshold (default seven), retain unresolved attention |

| [0156](./0156-preserve-approval-waiting-clock-on-transfer.md) | Accepted | Preserve the same unfinished approval step’s waiting clock across transfer, notify recipient immediately, retain existing escalation; a different actionable step starts its own clock |

| [0157](./0157-coalesced-reminder-catch-up.md) | Accepted | Coalesce missed timed reminders into at most one current catch-up; retain outbox identities and single due escalation, Leave relevance checks precede shared delivery |

| [0158](./0158-one-decision-for-consecutive-same-person-steps.md) | Accepted | One confirmation covers consecutive same-person steps with authority for each; configured two-distinct-person routes require different eligible approvers |

| [0159](./0159-autosave-rejected-request-corrections.md) | Accepted | Autosave corrections on the rejected request, retain submitted history and separate new-application draft; explicit Resubmit alone starts fresh approval |

| [0160](./0160-permanent-supervisor-change-during-temporary-cover.md) | Accepted | Eligible permanent replacement takes affected unfinished supervisor work during temporary cover; preserve other appointment responsibilities and prevent stale return to previous supervisor |

| [0161](./0161-employee-only-pending-withdrawal.md) | Accepted | Pending withdrawal remains employee-only; assigned authorized approvers reject with visible reason, no manager on-behalf withdrawal default |

| [0162](./0162-close-initial-response-when-unpaid-reaches-zero.md) | Accepted | Close outstanding initial on-behalf response when requested unpaid becomes zero, preserve history without fabricated consent; later same-cycle changes notify only and all other finalization gates remain |

| [0163](./0163-protected-authority-check-at-supervisor-boundaries.md) | Accepted | Final protected authority check governs a short bounded Leave transaction crossing a permanent-supervisor effective boundary; checks at/after use new facts, exact budgets remain gated |

| [0164](./0164-initial-on-behalf-employee-scope.md) | Accepted | Standard Approver initial on-behalf targets normal configured approval population; organization-wide administration requires explicit on-behalf scope, temporary appointment alone adds none |

| [0165](./0165-per-request-outcomes-for-selected-reassignment.md) | Accepted | Manual selected reassignment commits per request with truthful individual outcomes and original-item retries; within-request steps remain atomic |

| [0166](./0166-current-team-for-approval-availability.md) | Accepted | E5 advisory availability compares requested dates against current effective supervisor team; no future/as-of grouping, expanded visibility or historical-report decision |

| [0167](./0167-approved-and-pending-team-availability.md) | Accepted | Request-review availability includes approved and distinctly pending requests, excludes drafts/negative closed outcomes/self, preserves colleague privacy and advisory behavior |

| [0171](./0171-work-calendar-precision-and-retention.md) | Accepted | Nominal work-calendar/DST quotas, exact half-minute accounting, anchored timezone applicability and prospective medical-retention defaults; links platform0064 |
| [0172](./0172-people-owned-working-arrangements.md) | Proposed | Adopt People-owned work configuration under platform0067 while preserving Leave rules, evidence and draft protections; choices/cutover pending |
