---
title: 'Verify the staged KDG production release inputs'
type: 'chore'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="next authorized KDG setup task within the migration exclusion">

## Intent

Verify on the production host that the existing root-only KDG runtime fragments,
the staged trust certificates and the installed carrier agree with the selected
Khula frontend. Record only safe identities and evidence. Bind the local release
inputs to a locally built immutable API image. Keep the production host unchanged
and the existing migration, publication, activation and device boundaries in force.

</frozen-after-approval>

## Implementation Notes

`apps/kdg-capture/deployment/host_preflight.py` runs read-only over the existing
host-key-pinned SSH channel. It reads the staged envs and checks their shape and
custody, ties the Khula frontend's organization to the live carrier policy and
compares the mounted CA and leaf. OpenSSL uses the same bytes for server-purpose,
trust, name and expiry checks. The PostgreSQL role, TLS options, provider CA and
current address are checked without starting a database session. The preflight
shares the existing release lock and checks its recovery journals. Credentials
remain on the host and are excluded from the receipt.

The local API image was built from the verified existing frozen bundle and pinned
base. Its production-mode liveness and anonymous denial were exercised with
synthetic settings in a no-network non-root container. The first attempt mounted
the original mode-0600 trust file and exited. The corrected test mounted a readable
copy of the public CA and retained the original trust file. Both exact fixture
containers were removed after terminal inspection. The image and compressed
archive were retained. The raw tar duplicate was removed after its digest and
image configuration verified through the compressed stream. Windows host reclaim
was unmeasured. The package binds the previously tested frontend and staged
questionnaire to these exact receipts. No production image, release configuration,
registry, app tables, enrollment or routing changed.

KDG-only tooling. Scaffold, shared UI, agent context and ADR impact are none.
KDG readiness and the next-session handoff record the verification and remaining
release steps. No commit was made.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Forward-recovery journal absent from the pending inventory | Recognize the production marker and prove it blocks preflight. |
| Bind source path could hide stale certificate bytes | Compare both container-visible files against the inspected digests and recheck carrier PID and start time. |
| Certificate verification could accept client-only purpose or default trust | Set server purpose and restrict OpenSSL to the staged CA. The independent local check distinguished server and client purpose. |
| Certificate path reopening could verify replacement bytes | Pass anonymous descriptors containing the captured bytes to both OpenSSL checks. Focused test checks descriptor contents. |
| A global address did not establish PostgreSQL target binding | Reject multicast and confirm membership in the current resolved addresses of the fixed provider hostname. |
| Splitlines recognized control-character separators | Require LF separators and printable values. Regression checks reject vertical-tab separators. |

## Verification

- `python3 -I -B apps/kdg-capture/deployment/tests/test_host_preflight.py`
  first failed on the missing preflight module. The final run passed six tests.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_owner_ingress.py` passed
  four tests. `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_routes.py`
  passed one. `python3 -B platform/deployment/release.py check` passed.
- `python3 -I -B apps/kdg-capture/deployment/verify_runtime.py --root
  apps/kdg-capture --context .local/kdg-api-tls/proof.final.UNLMyp/context` passed
  before the local `docker build --network none --pull=false`.
- Ran `python3 -B .local/kdg-staged-release-20261126/verify-host.py
  .local/kdg-staged-release-20261126/host-preflight-final.json` over the existing
  SSH alias. The final server-side preflight passed.
- Ran `python3 -B .local/kdg-staged-release-20261126/verify-api-image.py` and
  verified the image archive, 98 frontend source identities, nine assets, gateway
  and mobile receipt identities, host bindings and exact Afrikaans definition.

[Candidate](../../.local/kdg-staged-release-20261126/candidate.json) ·
[Host receipt](../../.local/kdg-staged-release-20261126/host-preflight-final.json) ·
[Archive receipt](../../.local/kdg-staged-release-20261126/api-image-archive.json) ·
[Smoke cleanup](../../.local/kdg-staged-release-20261126/api-smoke-cleanup.json).
