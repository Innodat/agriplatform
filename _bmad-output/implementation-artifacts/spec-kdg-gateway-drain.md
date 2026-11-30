---
title: 'Drain the shared gateway before KDG activation and rollback'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/next-session.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue the authorized KDG cutover without disrupting retained traffic">

## Intent

Bind the live gateway-only operation to the production ingress addresses.
Use the previously verified dual-stack ingress fence and accepted-work
observations before graceful APISIX shutdown. Preserve accepted traffic,
shared and private service lifetimes and exact rollback. Keep ownership
of the fence in durable release intent so interruption can be recovered.
Reopen public ingress only after trusted local serving checks or after a
verified no-effect refusal. Test activation, withdrawal and failure paths.

</frozen-after-approval>

## Implementation Notes

- Reuse the qualified network primitives from the November 29 production
  release as a platform deployment module. KDG has its own gateway-only
  stop and recovery policy. Retained application containers keep their
  queued work and are not recreated. No migrations or actor changes.
- Scope covers `activate_gateway.py`, its focused tests, the promoted
  `platform/deployment/gateway_drain_network.py`, KDG's `gateway_drain.py`, the runbook and KDG
  checkpoint. Scaffold, shared UI, agent context and accepted ADRs need
  no changes. Earlier archived request versions remain readable for custody.

## Verification

- `python3 -I -B apps/kdg-capture/deployment/tests/test_activate_gateway.py GatewayActivationTests.test_drain_request_is_bound_and_accepted` failed on the v3 request before implementation.
- The activation, projection, upstream and platform gateway suites passed
  24, 3, 9 and 6 tests. `python3 -I -B platform/deployment/release.py check`
  passed. The first disposable native attempt stopped during fixture startup
  before fencing. The fresh retry corrected fixture file permissions.
- The [final isolated native drain](../../.local/kdg-gateway-drain-20261130/rehearsal-final/result.json)
  retained a 37.288-second stream and used the final network and stop
  functions. It verified both families refused new connections, two empty
  TCP samples, a clean `SIGQUIT` exit, handle-verified fence removal and
  disposal. The native fixture substituted production binding inputs and did
  not exercise the complete KDG deployment.
- The [live read-only preflight](../../.local/kdg-gateway-drain-20261130/host-bound-preflight.json)
  validated the final primitives and exact current gateway bindings. The
  [runner archive](../../.local/kdg-gateway-drain-20261130/runner-binding.json)
  passed extraction and offline verifier import. It awaits the exact retaining
  compatibility evidence and integrated cutover qualification.

## Review Triage Log

- Verified and fixed listener proof. It checks both address families while
  supporting multiple APISIX worker sockets with `reuseport`.
- Verified and fixed daemon identity. The runtime and signal now share
  the explicit Unix socket used in the KDG Compose and custody paths.
- Verified and fixed old request mutation. All hosted actions require v3.
  The previous versions can still be parsed by the offline check.
- Verified and fixed late ingress drift. The runner verifies the bound
  addresses before removal and confirms the fence immediately after Compose.
- The native rehearsal now uses actual fence journaling and socket parsing.
  Its boundary and the separate fixture coverage of activation and rollback
  are recorded in the evidence.
