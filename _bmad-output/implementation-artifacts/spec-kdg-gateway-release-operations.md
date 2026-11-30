---
title: 'Qualify renewal and release protection for the KDG gateway'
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

<frozen-after-approval reason="continue local launch qualification after verified private staging">

## Intent

Qualify the operating prerequisites for activating KDG's public gateway.
Give the KDG Certbot lineage its own adoption and retry units using the
existing coordinator, release lock, journal and gateway checks. Give the
existing shared production release runner a versioned host bootstrap
configuration that historical runners cannot use to begin a deployment
through the ordinary CI or recovery entry point. Retain existing staging
and pre-KDG production behavior. A KDG-retaining release requires the
versioned configuration when the active gateway includes KDG.

Describe how to quiesce old invocations and apply the protected config
before initial gateway activation. Keep the migration compatibility
approval distinct and preserve its evidence. Verify against local fixtures
and use production readback for the installed baseline. Host installation,
live ACME, DNS, gateway activation, admission and migrations are separate
operations. Physical-device verification follows launch.

</frozen-after-approval>

## Implementation Notes

- `platform/deployment/host-release.py` owns bootstrap and release-lock
  checks. All historical ordinary coordinators require the root-level
  `bootstrap_evidence` key before their release lock and deployment effects.
  The versioned host layout carries the same approval contract under a
  nested key. The host cutover must drain any process with cached inputs.
- `platform/deployment/tls/renew.py` already supports the exact KDG
  certificate ID. Add owner-specific unit files and a filtered deploy hook.
  Install them only after the first independently verified gateway
  activation. The periodic retry uses the same coordinator.
- The host's installed shared TLS coordinator matches historical production
  source and has a versioned shared owner journal. Deploy the KDG copy at a
  different path and preserve the installed shared program and hook. Each
  job leaves the other job's current journal for its owner to recover. Both
  stay behind the same release lock. The KDG unit uses a quarter-hour calendar
  timer with a boot retry.
- Update operational documentation and KDG's next-session handoff.
  Scaffold, shared UI and agent context have no impact. Existing ADR-0020
  governs migration approval and recovery. No new ADR is needed.

## Verification

- Focused acceptance tests first failed on the historical bootstrap layout,
  the absent active-KDG floor, and the missing TLS journal and maintenance
  checks. Regression tests then passed for each repaired behavior.
- `python3 -I -B -m unittest discover -s platform/deployment/tests -p test_host.py`
  passed 33 tests. `python3 -I -B -m unittest discover -s platform/deployment/tests -p test_tls_renewal.py`
  passed 32 tests with loopback sockets available. The sandboxed attempt was
  unable to open sockets for the two real TLS tests. The gateway suite
  `python3 -I -B -m unittest discover -s platform/deployment/tests -p test_gateway.py`
  passed 6 tests. `python3 -I -B platform/deployment/release.py check` passed.
- `systemd-analyze --man=no verify platform/deployment/tls/agriplatform-kdg-tls.{service,timer}`
  passed with the repository and installed unit paths. The calendar expression
  normalized to quarter-hour boundaries. `sh -n platform/deployment/tls/kdg-deploy-hook.sh`
  passed. Hook fixtures verified the five lineage cases including unrelated names.
- The Git-archived historical production runner reached Compose with its
  original layout and stopped on the versioned layout before Compose or
  release effects. Consumer checks and fingerprint inputs used synthetic
  fixtures. The exact installed shared TLS code preserved KDG config in a
  synthetic renewal and deferred a KDG journal. The runbook's owner selection
  was exercised for legacy shared API, versioned file-origin and KDG journals
  with simulated gateway effects.
- Read-only production verified the healthy private carrier and web/API,
  original shared release pointer, and the pre-cutover config and timer
  state. Live ACME, host installation, gateway activation and the selected
  runner's migration compatibility evidence remain open.
- The source and evidence index is
  `.local/kdg-gateway-operations-20261127/qualification.json`.

## Review Triage Log

- Medium, fixed. The TLS-only operator example now selects the installed
  module for the journal owner. Three fixture paths passed.
- Medium, fixed. Existing production restoration preserves installed shared
  TLS files. Readback established the different coordinator source and the
  actual API-only hook. The local install instructions name the KDG copy
  separately.
- High, fixed. The KDG job rejects destinations inside Certbot-managed
  storage, including symlink aliases. The scoped regression confirmed no
  fixture archive file is created.
- High, fixed. The retaining shared runner preserves the installed
  maintenance exclusion and blocks under all three pending maintenance and
  forward markers before creating a release.
- Low, fixed in documentation. The TLS-only example requires a TLS journal
  and a reconciled application release. A combined expired-certificate and
  application recovery remains a distinct reviewed operation.
