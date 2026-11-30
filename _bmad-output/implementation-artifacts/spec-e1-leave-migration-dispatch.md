---
title: 'Leave E1 guarded production migration dispatch'
type: 'chore'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Prepare and qualify the local launcher for the existing production
Leave migration coordinator. It must bind the verified production
predecessor, exact reviewed sources and one-use authority to migrate
Leave to `0006_draft_input_version`. Keep dispatch authority separate
from this implementation and from production activation.

## Boundaries & Constraints

The actual write is a separately authorized production action in a
bounded window. This work validates only with synthetic transport.
Reuse the fixed `boabab` SSH identity and the existing host coordinator.
The host keeps its restricted owner passwords. The migration scope
includes Leave and a read-only People prerequisite. A separately
qualified owner operation must remove the temporary schema CREATE grant
before the candidate is activated. Service staging, restarts, pilot
grants, Cloudflare and provider changes are separate operations.

| Situation | Required behavior |
| --- | --- |
| Missing exact authority, changed input bytes or invalid window | Refuse before SSH and before claiming an apply attempt. |
| Apply admitted | Journal the exact proposal and attempt locally before dispatch. Verify operation and complete terminal/report/ledger evidence. |
| Reply incomplete, uncertain or lost | Preserve invocation custody and refuse repeat apply. Use read-only reconciliation. |
| Matching terminal/report and independent owner readback | Report verified evidence. Any confirmation that clears a verified marker is an explicit, distinct mode. |

</frozen-after-approval>

## Code Map

- The private evidence root is
  `.local/e1-d5-hosted-precutover-20261125.3xpBkToV`.
  `hosted-leave-coordinator-20261127/read_live_preimage.py::inputs`
  verifies the worker, CA, migration carrier and original owner proofs.
  `controlled-release-readiness-20261129/reconnected-owner-result.json`
  binds the renewed production Compose hash and absence of pending markers.
- `hosted-leave-coordinator-20261127/leave_host_coordinator.py::execute`
  already verifies the exact proposal, enforces the shared host lock,
  journals container identity before the job, and distinguishes apply,
  read-only reconcile and marker confirmation.
  `host_runtime.py::serve` accepts the four-field stdin envelope.
- `hosted-people-image-staging-20261127/people-migration-phase.py`
  supplies the existing private custody and pinned SSH pattern.
  `hosted-leave-migration-qualification-20261127/qualify_leave_job.py`
  provides the verified migration and temporary-grant dependency.

## Tasks & Acceptance

- [x] `controlled-release-dispatch-20261129/dispatch_leave_migration.py`
  under the private root. Bind exact qualified inputs, UTC window, fresh
  operation UUID and SHA-256. Pass canonical proposal, exact authority
  and pinned CA over stdin. Keep effects behind explicit mode and local
  one-use claim. Persist bounded, sanitized terminal receipts.
- [x] `controlled-release-dispatch-20261129/test_dispatch_leave_migration.py`.
  Use fresh files and fake transport for permission refusal, drift,
  process interruption, duplicate and concurrent apply, and successful
  durable verification.
- Given an unauthorized or changed packet, when apply is requested,
  then no transport or claim is used.
- Given an approved unchanged packet, when two apply attempts compete,
  then only one reaches transport and a lost result never enables replay.
- Given uncertain or already settled evidence, when reconciling, then
  observe without applying, and permit confirmation only through its
  explicit mode and existing host completion predicate.

## Implementation Notes

The GPT-6.2 Sol High implementer bound the renewed production
preimage and the original coordinator's reviewed inputs. The launcher
records the exact proposal and authority before transport and checks
the UTC window locally, on the host, and before starting the migration
job. Simulated SSH verified the bounded envelope and reply handling.
Sixteen new launcher checks and seventeen existing coordinator checks
passed together. The deliberately expired offline packet refused
before claim or transport.
[Offline verification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/migration-dispatch-offline-verification-b1c61f53-c9eb-4eb9-b09b-f286020c8e44.json).

Three independent review layers completed. The repaired launcher now
distinguishes a confirmed unclaimed host operation from an uncertain
outcome. The old apply claim remains spent. The host rechecks the time
under the existing lock before recording its operation, and the launcher
requires durable terminal evidence for a matching report. The joined
synthetic test exercised the generated bootstrap, actual adapter and
coordinator. All 27 launcher and 17 coordinator checks passed on the
repaired source. The actual resolver bound an expired unsigned proposal
and the CLI refused it before claiming or connecting. Review repairs
are complete, with zero findings deferred. Production execution,
grant cleanup and activation retain their own release steps.
[Successor verification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/migration-dispatch-review-repair-verified.json).

## Spec Change Log

## Review Triage Log

| Finding | Verdict and action |
| --- | --- |
| Blind review reproduced lost SSH before a host journal exists. | High, patch. The coordinator required the journal even for read-only reconciliation. Check the unclaimed case under the release lock and preserve the local claim. |
| Blind review reproduced a late window refusal after publishing the host marker. | High, patch. Check time again after preflight and before durable host custody. Retain the final pre-start check and the existing uncertainty hold. |
| Edge review found the same expiry path before the journal or container. | High, patch. One under-lock admission check covers both reports. |
| Edge review found a renamed packet directory could permit two local claims. | Low, rejected. The trigger requires replacing the checked private owner directory during dispatch. Ordinary concurrent use preserves one directory, and the independent host lock and operation UUID still prevent duplicate effects. A second local custody protocol would increase complexity. |
| Edge review found a 300-second window left effectively no dispatch interval. | Low, patch. Require a window longer than the complete apply budget. |
| Edge review found contradictory terminal and success-report evidence could be saved. | Medium, patch. Require terminal evidence for a matching report. |
| Edge review found result publication failures could be shown as pre-dispatch refusal. | Medium, patch. Treat any lost result write after transport as unconfirmed and retain the invocation. |
| Edge review found that replacing the launcher while it is running could mix loaded code and source bytes. | Low, rejected. This requires a concurrent edit by the workstation owner inside the private evidence directory. Reviewed input bytes and the remote command are digest-bound. An independent executable bootstrap is outside the necessary fix for the approved operation. |
| Verification review found no negative test of pinned live topology evidence. | Medium, patch. Add a byte-only drift overlay to the real resolver. The original suite accepted removal of that digest guard. |
| Verification review found no joined launcher and real adapter test. | High, patch. A wrong worker-source argument passed the original suite. Test the real generated command with synthetic host state and effects. |
| Verification review found no test of a window expiring during local claim publication. | Medium, patch. A clock transition proves the durable claim blocks replay and no dispatch begins. |
| Verification review found no failure test for local file and directory synchronization. | High, patch. Inject each failure and verify no transport and retained exclusive custody. |

## Verification

Run the focused launcher tests with Python and the existing coordinator
tests without production connectivity. Inspect the private packet and
receipt hashes. Record any production confirmation that remains open.
