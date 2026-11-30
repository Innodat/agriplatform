---
title: 'Rebind KDG gateway activation to the current shared production layout'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/next-session.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue the authorized production deployment after the shared release changed">

## Intent

Allow a reviewed KDG gateway-only request to bind the current shared
gateway where Compose and its APISIX mount files have different protected
directories and People and Leave are present. Keep the exact historical
private-stage receipt and the new shared pointer as separate observations.
Retain the old request contract for earlier packages and enforce the live
compatibility and certificate checks. Check that both activation and
withdrawal preserve the new shared layout. Record provider and host
prerequisites with the refreshed checkpoint.

</frozen-after-approval>

## Implementation Notes

- Scope is KDG gateway preparation. Leave and People remain retained
  services. No migration replay, product UI, scaffold, agent context or
  accepted-ADR change is needed. Update the KDG release documentation.
- This build changes `apps/kdg-capture/deployment/activate_gateway.py`,
  `apps/kdg-capture/deployment/prepare_gateway_cutover.py`, the focused
  `test_activate_gateway.py` and the KDG checkpoint docs. The version 2
  path verifies the retained Leave anonymous response and its TLS leaf
  during activation and restoration.
- The live baseline is `bd4387ea1c0a8a7f6bb7108f530942a7304fca93`.
  Cloudflare reports DNS Read only. The previous operation packet binds
  a different shared release. Production compatibility, current gateway
  replacement and certificate issuance require separate live evidence.

## Verification

- `python3 -I -B apps/kdg-capture/deployment/tests/test_activate_gateway.py GatewayActivationTests.test_current_shared_layout_uses_exact_separate_mounts_and_old_stage_pointer` failed on the version 2 loader before implementation.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_activate_gateway.py` passed 16 tests including the split-layout activation and withdrawal and rejection of the wrong historical stage pointer.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_cutover.py` passed 3 tests.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_stage_upstreams.py` passed 9 tests.
- `python3 -I -B -m unittest discover -s platform/deployment/tests -p test_gateway.py` passed 6 tests.
- `python3 -I -B platform/deployment/release.py check` passed.
- The locked [production projection](../../.local/kdg-live-cutover-20261129/current-preview.json) bound the exact live mounts and preserved all seven shared routes.
- The [live loopback probe](../../.local/kdg-live-cutover-20261129/current-live-probes.json) passed for the pinned Leave TLS response and confirmed the missing shared renewal sibling files under the current pointer.
- `python3 -I -B .local/kdg-live-cutover-20261129/rehearse-split-layout.py` passed in the isolated Docker daemon. The code-bound [receipt](../../.local/kdg-live-cutover-20261129/native.json) records the recovery and withdrawal, six pinned Leave probes and exact resource cleanup. The KDG images and owner inputs were rehearsal fixtures.

## Review Triage Log

- Verified pre-existing production prerequisite. The installed shared TLS coordinator expects `apisix.yaml` alongside Compose. The November 29 Directory publication preserved the split mounts and left the sibling file absent. Keep the exact preimage on recovery and verify a split-aware renewal path as part of deployment preparation. The independent reviewer reproduced the missing-file failure with the checksum-matched coordinator.
