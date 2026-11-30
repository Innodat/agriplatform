---
title: 'KDG gateway route withdrawal rehearsal'
type: 'chore'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue authorized release setup with the migration exclusion">

## Intent

Rehearse KDG's same-origin frontend and API paths on a disposable instance of the
production APISIX image. Exercise withdrawing the KDG routes while the shared
routes and their upstream remain available. Use the retained frontend and API
candidates, synthetic peers and isolated local state. Production, the installed
private owner carrier, app tables, DNS and physical devices stay out of this
rehearsal.

</frozen-after-approval>

## Implementation Notes

`apps/kdg-capture/deployment/gateway_routes.py` projects same-origin routes for the
candidate. `deployment/tests/gateway_rehearsal.py` uses the platform's shared route
projection, two pinned cached images, the verified frozen API bundle and nine
assets in the retained Khula frontend. The container runtime uses a private
internal bridge without published ports or a database. Switch and withdrawal
replace only the APISIX gateway using the platform's individual config bind
mounts and gateway-only Compose recreation. The shared test upstreams retain
their identities and start times. Shared endpoints were measured after each
replacement, so uninterrupted availability during replacement is unverified.

The passing fixture was removed after recording image, source, exit and OOM
evidence. Independent Docker readback confirmed its containers and bridge were
absent. Earlier failed attempts were retained through diagnosis, then their
owned stopped objects were removed after independent identity checks. The
shared release registry and the installed production owner carrier were outside
the operation. Source remained on the user's working branch with no commit.

Scaffold, shared UI and agent-context impacts are none for this KDG-specific
candidate. Record the result in the existing KDG readiness and session handoff.
Existing platform ADR-0020 governs recovery. No new ADR applies. The coordinator
and a same-capability independent reviewer performed the work. Exact model and
reasoning effort were unavailable in the session.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Early pass and first-stop-failure cleanup | Discover labeled resources independently of returned IDs, stop each one and record pass only after terminal checks and successful cleanup. The reviewer reproduced a stop timeout against the repaired code and observed all remaining stop attempts and a failed receipt. |
| Shared route checks could accept the wrong owner or path | Use separate named synthetic owners, match their response and final path, and exercise both private file route families. |
| Directory reload differed from production file mounts | Use individually mounted files and the gateway-only Compose replacement command. Document shared endpoint recovery and unchanged upstream identities rather than continuous edge availability. |
| Withdrawal sampled only shared SNI and generic status | Check that KDG SNI fails and that the gateway itself reports route absence, with shared routes still reachable. |
| HEAD body alone could accept a denial | Require successful status, expected cache header and empty body. |
| Preflight failure and incomplete diagnostics | Keep certificate and config preparation within cleanup and collect both log streams on failure. Injected second-certificate failure removed both keys and retained a failed receipt. |

## Verification

- `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_routes.py` first
  failed with `ModuleNotFoundError` on the missing route projection. The same
  command passed one test after implementation.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_owner_ingress.py` passed
  four tests. `python3 -B -m unittest discover -s platform/deployment/tests -p
  test_gateway.py` passed four tests. `python3 -B platform/deployment/release.py
  check` passed the default registry. The separate `RELEASE_PROFILE=kdg` check
  still reports `invalid release profile`.
- `python3 -B apps/kdg-capture/deployment/tests/gateway_rehearsal.py --package
  .local/kdg-production-rehearsal/khula-build.2DknMr/package --context
  .local/kdg-api-tls/proof.final.UNLMyp/context --receipt
  .local/kdg-production-rehearsal/gateway-rehearsal-08 --subnet 10.250.50.0/28`
  passed artifact, API, shared-route withdrawal and cleanup checks. This is a
  local rehearsal using the production-compatible gateway replacement mechanism.

[Gateway receipt](../../.local/kdg-production-rehearsal/gateway-rehearsal-08/result.json) ·
[Earlier cleanup receipt](../../.local/kdg-production-rehearsal/gateway-attempt-cleanup-20261126.json).
