---
title: 'Guard the Leave E1 backend startup and compatible recovery'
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

Qualify the host-side control flow for the staged Leave beta backend.
Coordinate the gateway drain, exact service startup and compatible
six-service recovery with durable evidence and a known outcome.

## Boundaries & Constraints

Run implementation and verification against synthetic host effects.
The coordinator receives a verified host adapter and operation-bound
authorization. The actual production dispatch separately needs
fresh staged/retained identity, owner and authenticated serving
verification. Use the current live-data recovery plan, preserving
the Content, PtS and Scribeswell processes. Leave discovery remains
disabled. Data, migrations, provider settings and publication are
outside this backend transition.

| Scenario | Expected behavior |
| --- | --- |
| Current preflight, graceful drain, healthy candidate and passing served checks | Activate only the exact groups, commit candidate pointer, clear the matching pending marker after durable evidence. |
| Preflight refused, paused or foreign pending operation | Refuse before writing a journal or calling a Docker effect. |
| Confirmed candidate failure with settled effects | Restore only retained Access, Directory and gateway and retire the exact owned pilot additions. Verify actual retained serving before restoring the exact old pointer. |
| Unknown effect, expired budget or interrupted controller | Preserve operation and phase evidence. Refuse blind apply or rollback. Resume only after matching authority and independent settlement. |
| Pointer update completed before journal cleanup | Reconcile the matching verified topology and pointer, avoiding another service effect. |

</frozen-after-approval>

## Code Map

- Implement in the private cutover directory
  `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/`.
- Reuse `hosted-leave-coordinator-20261127/leave_host_coordinator.py`
  for `release_lock`, `private`, `create`, `clear_marker`. Use the
  atomic and durable pointer techniques from
  `platform/deployment/tls/renew.py`. Keep the marker's top-level
  `environment`, `candidate`, `previous` compatible with existing
  tools and identify this operation with kind `leave_e1_guarded_backend_cutover`. Preserve
  exact original pointer bytes and record the in-flight phase before
  every mutation. Standard deployment replays migrations and is outside
  this path. See `host-release.py:178–193,397–416` and
  `apps/kdg-capture/deployment/activate_gateway.py:307–434`.
- Bind the proven dry-run group order from
  `verify-cutover-selectors.py`: candidate Access, Directory + People,
  Leave, gateway. Retained recovery Access, Directory, then gateway.
  Both use the exact scoped Compose options in that verifier.
  The explicit gateway stop uses 30 seconds and the witnessed SIGQUIT.
  Require witnessed clean stop and settlement before starting other
  groups. Candidate retirement uses only separately reconciled Leave
  and People identities recorded by this operation.
- The adapter must prove exact staged inputs and current ledgers,
  uninterrupted retained trio, signed-out serving, and authenticated
  `verify-retained-private-routes.py::observe` baseline/comparisons.
  The disposable Studies note supplies a functional sample. Compare
  candidate and retained proof to the bound baseline. A returned
  command alone cannot stand in for observed lifecycle and serving.

## Tasks & Acceptance

- [x] `guarded-backend-cutover.py` — operation-bound plan, protected
  journal under the existing release lock, bounded fixed selections,
  confirmed failure recovery and interruption reconciliation. Keep the
  production adapter boundary explicit and refuse missing capability.
  Use the repository's retained topology, owner and served proof inputs.
- [x] `test_guarded_backend_cutover.py` — exercise each matrix row
  through the coordinator with isolated disk state and synthetic host
  effects. Assert exact service selection, prior journal durability, no
  progress after uncertain commands, limited cleanup, replay refusal,
  failed recovery behavior and pointer/marker ordering.
- Given a failed write or lost reply, when the authorized controller
  repeats readback, then it identifies the one operation's known state
  without altering other releases or replaying an uncertain phase.

## Implementation Notes

The user approved the release and remaining staging. The coordinator
qualification runs locally and leaves the actual launch gated.
No app runtime, shared UI, scaffold or ADR changes are required.
Implementation used GPT-6.2 Sol High. Initial verification passed
23 focused checks and 98 cutover-directory cases. Production dispatch
still requires the adapter and current protected inputs.
Nine staging and verification receipts were bound to the exact
candidate and retained hashes. A fresh protected production read
confirmed the retained pointer, staged layout, retained service
definitions and clear pending markers.
[Staged evidence binding](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/cutover-staged-evidence-binding.json) ·
[Retained pointer readback](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/cutover-retained-pointer-readback.json).

## Spec Change Log

## Review Triage Log

| Layer and finding | Verdict and route | Evidence |
| --- | --- | --- |
| Blind, failed replacement gateway can have served | High, patch | A started and exited replacement bypassed accepted-work verification and immediately restarted retained Access. |
| Blind, partial release image map | High, patch | The happy path used one image entry. Later generic release protection discovers installed Leave through the pointer's image keys. |
| Blind, journal exhaustion during activation | High, patch | An oversized preimage passed claim, then exhausted the journal after the retained gateway stopped. |
| Edge, aliased adapter observation | High, patch | Shared mutable snapshots can change both sides of a startup or continuity comparison. |
| Edge, exited candidate gateway | High, patch | A failed startup can briefly serve before exit, so container terminal state alone cannot establish work settlement. |
| Edge, drift at effect dispatch | High, patch | Persisting flight state can take time before the next effect. Refresh read preconditions and timing at that boundary. |
| Edge, drift at marker cleanup | High, patch | A pointer write and journal update can leave a window before marker cleanup. Recheck the bound inputs and topology. |
| Edge, interrupted durability at marker cleanup | High, patch | Visible pointer and journal entries can remain after both directory flushes fail. Flush state before removing the marker. |
| Edge, historical completion after a later restart | Medium, patch | A later live restart can prevent readback of an otherwise completed operation. Keep the outcome distinct from the current topology. |
| Edge, initial journal publication failure | Medium, patch | An absent journal currently obscures the never-claimed case even when the exact retained preimage and topology still match. |
| Verification, retained recovery argv | Medium, patch | Mutating the recovery Compose path or deleting isolation flags passed the original suite. |
| Verification, graceful exit with unsettled work | High, patch | An otherwise clean SIGQUIT with unsettled accepted work was untested. |
| Verification, enabled discovery | High, patch | Removing the disabled discovery check passed the original suite. |
| Verification, restart during serving | High, patch | Deleting the post-probe topology check passed the original suite. |

## Verification

Run `python3 -B -m unittest discover -s <private-cutover-directory> -p test_guarded_backend_cutover.py`.
Report synthetic coordinator behavior and actual hosted readiness separately.

After three independent reviews and repairs, 37 coordinator cases and
112 private cutover-directory cases passed. All seven action groups
matched the production Compose dry-run selections and bound paths.
The repaired local tests cover a started-then-exited gateway, complete
image and pointer metadata, late state drift, journal headroom,
interruption and verified historical readback. Production dispatch
still requires a production adapter and the open hosted proofs.
[Coordinator qualification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/guarded-backend-cutover-qualification.json).
