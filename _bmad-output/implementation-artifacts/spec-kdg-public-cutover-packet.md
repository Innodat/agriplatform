---
title: 'Bind the first KDG public gateway cutover'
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

<frozen-after-approval reason="prepare the exact public cutover after private staging and local gateway operations qualification">

## Intent

Bind a reviewable public cutover candidate to the live shared gateway
baseline and verified KDG upstreams. Provide a projection of the exact
prior Compose and APISIX files that adds only KDG routes, SNI and gateway
attachment while preserving the shared application and network definitions.
Keep certificate keys on the host. Qualify the projector offline and bind
the fresh DNS preview and hosted prerequisites into the candidate.

Select the deployed shared source as the retaining-runner base. Isolate
the KDG gateway retention and versioned config changes from unrelated
work, preserving its runtime and migration inputs. Measure both
compatibility fingerprints; a new fingerprint is a review input and
requires approval for the selected runner. The first activation is
gateway-only and runs no migrations. Hosted DNS, ACME, config installation,
gateway activation and account admission remain outside local qualification.
Physical devices follow launch.

</frozen-after-approval>

## Implementation Notes

- Reuse the existing app-owned KDG routes and platform gateway projection.
  Bind the shared gateway hashes and the healthy private stage without
  reading protected certificate contents out of the production host.
- Keep the retaining overlay off the current checkout index and preserve
  the deployed shared certificate coordinator and shared registry. Bind
  the overlay by exact source hashes and test both retention and the
  guarded host configuration.
- Update the app handoff and operational evidence. No scaffold, shared
  UI, or agent-context impact. ADR-0020 continues to apply.
- The retaining overlay contains four file changes against production
  gateway source. The old shared TLS program remains exact and the
  KDG verification code is a separate module. Its source slice is a
  review candidate. Ordinary CI requires the selected immutable release
  and matching image inventory.
- The protected approval differs from both fingerprints of the gateway
  source. The candidate preserves that source's schema fingerprint and
  changes its migration compatibility fingerprint. The packet records all
  three inputs explicitly. No approval was created or replaced.

## Verification

- `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_cutover.py`
  passed 3 tests after the initial missing-projector failure. It verifies
  equal prior inputs, exact gateway mount rewrites, refusals of stale
  gateway files and shadow mounts, and a route-body change that preserves
  route IDs.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_stage_upstreams.py`
  passed 9 tests. The `test_gateway.py` and `test_host.py` suites under
  `platform/deployment/tests` passed 6 and 33 cases using
  `python3 -I -B -m unittest discover -s platform/deployment/tests -p <suite>`.
- The in-memory production preview matched the exact prior protected files
  and verified private stage under the existing shared lock. It emitted
  only metadata and digests, retaining five shared services and six prior
  routes. Both public shared TLS checks passed on the planned IPv4. Cloudflare
  CLI read the exact empty name and verified the DNS-only A-record preview.
  Read/write capability was limited to the existing read profile.
- `python3 -I -B .local/kdg-public-cutover-20261127/build-overlay.py`
  generated the source slice. An independent Git reconstruction matched
  both fingerprint pairs. The overlay patch reproduced the four exact
  source files. `python3 -I -B .local/kdg-public-cutover-20261127/rehearse-overlay.py`
  exercised ordinary rendering, the stale approval refusal, successful
  promotion and a failed post-render KDG probe that left the prior pointer
  and journal. Docker and database effects used synthetic fixtures.
- The optimized Python rehearsal refused a changed pointer and a pending
  TLS journal. The host readback also passed with optimized Python using
  the explicit guards.
- The final evidence and scope are indexed at
  `.local/kdg-public-cutover-20261127/candidate.json`. Live activation and
  withdrawal still need the guarded host invocation. Hosted DNS, certificate
  issuance and the new compatibility approval remain pending.

## Review Triage Log

- High, fixed. The preview now binds the entire secret-free projected
  APISIX structure. A route body change moves its digest even when the route
  ID and Compose hash are identical. The host wrapper is generated from
  reviewed projector and route functions and its generator is bound.
- High, fixed. The rehearsal verifies the four source hashes and patch
  before loading code, then checks KDG routes against the independent
  app-owned definition. The receipt identifies the exact source and
  approved frontend manifest.
- Medium, fixed. The production wrapper uses explicit baseline guards,
  and fails closed when assertions are removed. Optimized pointer and
  journal refusal cases passed.
