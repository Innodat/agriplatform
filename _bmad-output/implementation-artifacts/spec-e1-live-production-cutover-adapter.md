---
title: 'Execute the guarded Leave production cutover on the release host'
type: 'chore'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context: ['AGENTS.md', 'platform/deployment/LEAVE_PILOT.md']
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Run the already-approved backend cutover and compatible recovery using the reviewed coordinator, verified production inputs and real authenticated serving checks. Keep the supervised release moving through eligible stages without separate routine approvals.

## Boundaries & Constraints

Use exact reviewed models, original release lock and fixed action selectors. Preserve Content, PtS and Scribeswell container lifetimes and direct signed S3 upload compatibility. Stop new gateway traffic for the bounded maintenance step and confirm accepted work drained. Only the production gateway's mapped TLS destination is fenced. Preserve existing firewall rules and remove only the operation-owned rule when a serving variant is verified or before effects when aborting. Validate current scoped owners, discovery disabled and browser baseline before starting. Never reverse a migration, publish the frontend, enable Leave admission or replay an uncertain Docker action here.

## I/O & Edge-Case Matrix

| Scenario | Expected behavior |
| --- | --- |
| Exact approved host, current protected inputs, idle affected owners | Correlate actual fixed effects, verify candidate and publish its pointer. |
| Slow accepted stream, changed ingress, unavailable proof or incomplete event witness | Keep existing work alive under the bound, then abort before a gateway stop if drain is unverified. Record uncertain dispatched effects for readback. |
| Confirmed candidate startup failure | Roll compatible services back only after exact drain or proof of no admission. Independently verify protected retained serving and original pointer. |
| Marker, identity, receipts, protected session or role drift | Refuse the effect. Reconcile by exact operation custody. |

</frozen-after-approval>

## Code Map

- Private release directory is `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/`. `guarded-backend-cutover.py` owns the plan, apply/recovery selectors, journal and pointer. Use `execute` and its real four-method adapter. Distinguish durable local command termination from SSH result; unresolved effects stay unknown. Fixed gateway SIGQUIT30 and seven Compose selectors already passed production dry-runs. Include a read-only mode and durable host attempt-correlated witnesses.
- Refactor or reuse private `inspect-production-cutover-host.py` primitives. Standalone `inspect_host` requires six old running services, original pointer, clear markers and a shared lock. The adapter instead uses the already held exclusive lock, permits only the exact operation marker and valid pointer phases, and verifies exhaustive old/new/mixed inventory. Reuse current protected Compose, env, pinned image, mount-byte, namespace/network and process checks. Track original retained trio and pilot IDs proved operation-created. Verify fresh owner ledgers, command-owner ACL, Sagelift setup and disabled discovery using the actual restricted original-login observations and runtime configuration.
- Use `verify-retained-private-routes.py::observe` for exact authenticated note, outcome and PDF, and signed-out route contracts from `tls/renew.py::verify_served` and `retained-serving-after-staging.json`. Preserve Host/SNI and real CA validation with loopback connection during maintenance. Compare SHA-256 of the canonical baseline observations with a fresh in-memory credential handoff for the same sample. Re-run external checks after reopening ingress. Preserve signed-in inputs only in process memory.
- `platform/deployment/host-release.py:178` provides lifecycle event fields, but replay is volatile. Observe Docker events before dispatch with bounded local evidence, exact IDs, signal/exit and no OOM or forced kill. Production verified APISIX worker shutdown is 240s, 60s keepalive, Docker maps 443 to gateway 9443 only, nft and nsenter installed. A private PtS stream can run 900s, so clean drain uses a positive zero census before SIGQUIT. Qualify an operation-owned nft pre-DNAT SYN-only fence on exact local TLS addresses/interfaces, with post-fence bound namespace IPv4/IPv6 listeners/queues/active sockets and private Access/Directory work settled. Keep the fence through candidate/retained checks. Verify effective affected owner work scope incl. private PtS/Studies callers and no deployed queue workers. Treat an opaque or unknown count as unavailable. Never export raw flow or SQL details. Existing host wildcard/non-gateway port routes remain unchanged.

## Tasks & Acceptance

- [x] `production-cutover-adapter.py` and supporting operation-only host code implement the real inspection, serving, fixed effects and settlement contract. Protect dispatch/custody, isolate Docker's environment, classify uncertainty and enforce scope before any effect. Use same exact release lock for fence and ownership, with bounded reconciliation and explicit cleanup.
- [x] `test_production_cutover_adapter.py` records the initial acceptance failure and exercises matrix cases, including a long held flow, wrong namespace/marker, early candidate exit, force, unavailable work evidence and interrupted reply. Prove exact fixed command selection, preserved trio and no dispatch on missing prerequisites.
- Given qualified live inputs, when the coordinator runs the observed host operation, then production independently serves the candidate or the restored compatible variant, with the correct pointer and exact maintenance rules retired. Production dispatch follows verification and is run by the coordinator, not by the implementer.

## Implementation Notes

The user approved all staging and production and requested uninterrupted progress. No app UI, scaffold, migration or accepted ADR changes. Clean candidate checkout supplies the source baseline. Prefer reuse and the smallest defensible operation. Report any infrastructure assumption that prevents real qualification so the coordinator can finish it.

## Spec Change Log

## Review Triage Log

- Three independent reviews reproduced interrupted fence removal, read-only
  settlement, deterministic Directory failures, unavailable abort transport,
  deadline reserve and partial Compose settlement. Repairs preserve exact
  journal, rule and effect custody. The launcher now observes the running
  container and scheduler inventory and checks browser lifetime before dispatch.
- The first production apply refused before effects. The earlier inspector
  encodes receipt topology as compact JSON. The coordinator hashes its own
  canonical representation. The launcher now derives the coordinator's
  digest from the verified receipt contents, and read-only preflight checks
  that digest before apply. Independent live readback verified the retained
  pointer and serving with no fence or pending marker.

## Verification

Run targeted adapter tests, existing coordinator and entire private cutover suite. Qualify exact host readback and disposable drain/recovery observation before production dispatch. Save safe evidence and independently verify final production state.

The repaired operation tooling passed all 196 private tests. The binding
correction subsequently passed all 65 focused adapter and coordinator
tests and the refreshed production baseline. The isolated exact-image
APISIX rehearsal drained a 37.2-second response, refused new IPv4 and IPv6
connections during the hold and exited cleanly after the zero census.

The live cutover recorded all five expected Docker effects as settled.
The original call reached its deadline during serving verification.
Independent observation established open ingress and an unchanged
journal with no in-flight effect. The approved resume verified the
candidate and retained routes, then retired the pending marker.
Separate production readback matched the current candidate and
confirmed the signed-in and signed-out serving checks.
[Production completion](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-cutover-resume-140346409061.json) ·
[Independent production readback](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-cutover-read-only-140434743970.json).
