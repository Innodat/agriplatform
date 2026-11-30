---
title: 'Guard KDG private upstream staging and recovery'
type: 'feature'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue private staging preparation from the verified upstream handoff">

## Intent

Qualify a host runner for staging the two preloaded, immutable KDG upstream
images privately. Bind the request and the existing readiness evidence before
writing. Use the shared release lock while rechecking the carrier, host-side
runtime bindings and current shared release. Persist intent before creating
the internal ingress bridge or KDG containers. Verify image identities,
network memberships, the web artifact, protected API denial and pinned
TLS connectivity from the API. Keep the public gateway, existing private
carrier and release pointer in place.

Retain intent after an interruption or failed check. Recovery is explicit
and removes only resources the operation owns after observing them. The
offline check performs no Docker or provider operation. Exercise the
controller against synthetic fixtures before requesting the live staging
operation. Archive import on the production host and execution there require
the concrete qualified invocation. There are no schema, public DNS, gateway,
renewal or application admission changes in this increment. Physical devices
follow launch.

</frozen-after-approval>

## Implementation Notes

- `deployment/host_preflight.py` exposes the existing checks for a caller
  already under the release lock. Its read-only entry point stays shared.
- `deployment/stage_upstreams.py` consumes the closed request, reuses the
  Compose renderer, guards exact image identities and tracks stage intent and
  narrowly scoped recovery. Tests use isolated control fixtures.
- Reuse the exact archived upstream candidate and published questionnaire
  receipt to form the local, checksum-pinned invocation. Keep production
  secrets on the host. Existing ADR-0020 applies. Scaffold, shared UI and
  agent context have no impact.
- Documented private staging and recovery in the platform deployment runbook,
  with the current KDG state and evidence links in the app handoff.

## Verification

- The focused staging suite first failed because the runner did not exist.
  `python3 -I -B apps/kdg-capture/deployment/tests/test_stage_upstreams.py`
  then passed all eight cases, covering exact request binding, durable intent,
  uncertain settlement, foreign membership, verified-state recovery and CA
  mismatch before connection.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_host_preflight.py`,
  `python3 -I -B apps/kdg-capture/deployment/tests/test_prepare_upstreams.py`
  and `python3 -I -B apps/kdg-capture/deployment/tests/test_owner_ingress.py`
  passed 6, 4 and 4 cases. `python3 -I -B platform/deployment/release.py check`
  passed, as did the scoped `git diff --check`.
- `python3 -I -B apps/kdg-capture/deployment/stage_upstreams.py check --request .local/kdg-private-stage-20261127/request.json --sha256 668ae168570a370a7093d8e2e58138702d7364da2565079af7f014af211bda2e`
  accepted the exact packet. Both on-disk archive checksums matched their
  package receipt.
- `timeout 160s python3 -I -B .local/kdg-private-stage-20261127/rehearse.py`
  passed using the exact images on disposable Docker bridges. The rehearsal
  checked the live private route responses, injected a post-start failure,
  and verified withdrawal by exact resource ownership, clean exits and the
  preserved carrier. It exercised the TLS invocation binding and substituted
  its outbound connection and the hosted preflight. Live in-container TLS
  remains part of the production stage.
- Read-only production inventory confirmed the healthy original carrier and
  shared release, both candidate images absent, and no pending or verified
  private stage. The local candidate indexes the exact inputs and receipts
  under `.local/kdg-private-stage-20261127/`.

## Independent review

- Ordinary Compose failure can proceed to scoped recovery. An interrupted
  Docker call requires observed settlement. Recovery reconciles exact
  operation labels in case a Docker response was lost.
- Recovery checks the stable carrier and current inactive shared deployment
  under the lock, including after a shared release or same-carrier restart.
- Stage intent precedes operation directory creation. A recording failure
  keeps the earliest recoverable marker.
- The API probe verifies the mounted CA bytes before building either TLS
  context and before any connection.
- Recovery can finish the interrupted verified state or withdraw it
  explicitly when reverification fails. A withdrawal remains recoverable
  through subsequent interruptions.
- The native rehearsal was refreshed after the recovery changes and records
  its TLS and host-preflight substitution.

## Authorized production follow-through

- The production Docker store returned OCI manifest IDs. Verified both
  original archive checksums and the manifests, configs and layer blobs
  before binding the corresponding host IDs. The imported image contents
  matched the locally qualified images.
- The first stage reached two healthy containers. Its protected PostgreSQL
  TLS probe failed OpenSSL strict verification with code 92. Diagnostic
  readback confirmed TLS 1.3 using the same pinned CA and hostname under
  the runtime's certificate policy. The original runner recovered only
  its two upstreams and ingress.
- A focused regression first failed on the extra PostgreSQL verification
  flag. The correction clears it only on the PostgreSQL probe context.
  The test verifies the exact CA inputs, server hostnames and required
  certificate validation on both contexts. The staging, preflight,
  Compose and owner ingress suites passed 9, 6, 4 and 4 cases. The
  manifest check passed.
- A fresh operation completed the private stage. Independent production
  readback reverified both TLS probes, the exact frontend, anonymous API
  denial and original carrier and release pointer. See
  `.local/kdg-private-stage-20261127/live/receipt.json`.
