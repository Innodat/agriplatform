---
title: 'Retain the KDG gateway through shared releases'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue the local KDG gateway increment from the session handoff">

## Intent

Qualify a gateway projection for `kdg.machon.io` that an ordinary shared
production release can retain. Reuse the app's same-origin routes and the
dedicated certificate. Attach only the shared gateway to the KDG ingress
bridge, in addition to its existing public-edge network. The KDG web/API
endpoints belong to an independent project. The owner carrier remains private.

Given inactive KDG, an ordinary release must remain dormant. Given a complete
active KDG binding, the shared release preserves its routes and private ingress,
checks both its protected API and the exact staged frontend before and after
gateway replacement, and retains the activation intent on a failed check.
Given a partial predecessor or lost installed pair, the release stops before
deploy effects. Qualify the behavior with local synthetic fixtures. Production
activation, DNS publication, migrations, and renewal unit installation remain
outside this increment.

</frozen-after-approval>

## Implementation Notes

- `platform/deployment/render_gateway.py` and the existing app-owned
  `apps/kdg-capture/deployment/gateway_routes.py` compose the two routes, exact
  SNI and a fixed external internal ingress bridge. The host runner records
  the exact staged frontend artifact inventory in the existing current release
  record.
- `platform/deployment/host-release.py` inspects the predecessor under the
  release lock, verifies the installed KDG certificate and application
  bindings, and carries the exact frontend identity into the candidate journal.
  It uses the existing TLS coordinator to validate the certificate and the
  protected context probe for both sides of activation.
- Extend focused host and gateway tests for dormant, partial, and retained
  states. Rehearse shared gateway replacement locally if the native fixtures
  are available. The current ordinary release route and protections remain
  the operational baseline.
- Scaffold, shared UI, and agent context are unaffected. Document support in
  existing deployment and KDG handoff docs under ADR-0020. The special Leave
  hosted qualification is outside this KDG increment.

The renderer consumes the existing KDG route module, adds only the gateway's
attachment to the external ingress bridge and writes the TLS document with
restricted permissions from its first write. The active pointer carries the
staged artifact inventory. Before shared deployment effects, the host runner
matches the installed KDG certificate to the active certificate, validates its
trust, expiry and private key, and checks the actual ingress topology and
routes. After replacement it verifies Directory and repeats the full KDG
artifact and API check before advancing the pointer.

The initial focused tests failed because the renderer had no KDG projection and
the shared host runner attempted image pulls on a partial KDG predecessor.
Final checks passed:

- `python3 -B -m unittest discover -s platform/deployment/tests -p test_host.py`
  passed 28 tests. The same command with `test_gateway.py` and `test_release.py`
  passed six and nine tests.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_routes.py`
  passed one test. `python3 -I -B platform/deployment/release.py check` passed.
- `python3 -I -B apps/kdg-capture/deployment/tests/gateway_rehearsal.py` passed
  with the staged frontend, verified frozen API and two disposable internal
  bridges. All four gateway phases were distinct. The retained phase verified
  every staged KDG artifact and protected context. The shared and KDG upstream
  IDs and start times remained stable. All disposable resources were removed.
- The separate `test_hosted_leave.py` regression still fails its staging fixture
  runtime inputs and route assertions. A run instrumenting the KDG retention
  entry point confirmed zero invocations by those eight tests. The current
  change leaves that fixture and the existing shared route projector intact.

Independent discovery used GPT-6.2 Sol High. The blind reviewer used the
coordinator's capability. The coordinator's exact model and effort are not
available. Changes remain in the working tree.
[Final rehearsal receipt](../../.local/kdg-launch-20261126/gateway-retention-final/result.json).

## Review Triage Log

| Finding | Verdict and evidence |
| --- | --- |
| A matching root page could mask broken KDG assets | Medium, patched. The release record now binds the entire staged inventory. Both host probes check status, size and bytes for each artifact and for the admin entry. The native retained phase repeats the initial asset checks. |
| A compatible archived production job predating retention can erase the active KDG binding | High, deferred to first activation. The CI job invokes the host coordinator from its own archived source. The deployment runbook and KDG handoff record the need for a receiver-side restriction before activation. |
