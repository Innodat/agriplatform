---
title: 'Prepare the first KDG upstream Compose deployment'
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

<frozen-after-approval reason="continue the approved local KDG rollout preparation from the handoff">

## Intent

Prepare the dormant first host deployment for the exact archived KDG web and API
images. Render a standalone Compose project with the existing gateway aliases,
no published ports, and no gateway service. The API uses the staged host-only
runtime fragments and checked trust paths plus the published questionnaire
binding. The web process joins only the KDG ingress bridge. Preserve the current
owner carrier and consume its existing private network. The renderer performs no
Docker or provider action. Exercise the emitted topology and container startup
with the exact images, a synthetic carrier and credentials, and two disposable
local networks. Bind the production-shaped output to the staged receipts.

This increment preserves the production owner endpoint and existing release.
Private upstream launch, public gateway activation, renewal scheduling,
older-runner replay protection, and DNS changes continue as separate rollout
work. Physical-device testing follows launch.

</frozen-after-approval>

## Implementation Notes

- `deployment/prepare_upstreams.py` owns the closed input and the explicit
  production Compose output. Reuse the fixed host stage and CA paths from
  `deployment/host_preflight.py`. The renderer includes root-only env paths,
  so the handoff contains no credential values.
- `deployment/tests/test_prepare_upstreams.py` covers exact production shapes,
  invalid inputs, and exclusive output. The native proof consumes the same
  projection with disposable paths and names. Existing API runtime validation
  qualifies the production-profile startup and synthetic trust files.
- Future execution uses the existing read-only host preflight before attaching
  the API. The shared gateway remains outside this deployment project.
- Scaffold, shared UI, and agent context have no impact. ADR-0020 continues to
  govern coordinated preparation and activation. Record evidence in the
  existing KDG handoff and deployment runbook.

The production-shaped output contains the exact image IDs, closed network
topology, published questionnaire UUID and qualified secret source paths.
Only the API receives the raw env file references and read-only CA mounts.
The renderer creates a private output exclusively through a temporary file
and runs no Docker command. Its output passes Compose configuration validation
with env resolution disabled.

- `python3 -I -B apps/kdg-capture/deployment/tests/test_prepare_upstreams.py`
  initially reproduced the missing renderer. The four final tests passed,
  including input and output collisions. The existing host preflight and
  owner ingress suites passed six and four tests respectively.
- The isolated Compose rehearsal passed using both exact images, the production
  API profile with synthetic inputs and a synthetic carrier on a dual-stack
  internal owner bridge. Raw env metacharacters were preserved. The two
  upstreams were healthy and served the exact frontend HTML and protected
  anonymous denial. The carrier was still running at its original start time
  before fixture cleanup. The owner bridge and ingress bridge were separate.
- The first rehearsal exposed a fixture HTTP helper name collision. The
  second passed all three runtime checks and exposed SIGTERM handling in the
  synthetic carrier, which exited 137 without an OOM. The final fixture uses
  an init process for the carrier and recorded acceptable exits from all
  three services. The exact stopped fixtures from both earlier attempts were
  removed after preserving their terminal records.
- Read-only production preflight reverified the original healthy carrier,
  owner policies and trust paths. The separate topology check confirmed
  Compose 2.39.4, the unchanged shared release pointer, and absence of the
  KDG ingress network and upstream project. The independent publication
  receipt binds revision `0004_kdg_questionnaire_setup` and the selected
  published Khula questionnaire.

Independent discovery used GPT-6.2 Sol High and the blind reviewer used the
coordinator's capability. The coordinator's exact model and effort are not
available. The working tree contains the prepared source.
[Candidate](../../.local/kdg-upstream-compose-20261127/candidate.json) ·
[Synthetic proof](../../.local/kdg-upstream-compose-20261127/synthetic-compose.json) ·
[Cleanup of the earlier fixtures](../../.local/kdg-upstream-compose-20261127/fixture-cleanup.json).

## Review Triage Log

| Finding | Verdict and evidence |
| --- | --- |
| The initial native proof could omit partially created containers from a failed receipt | Medium, patched. Cleanup rediscovers the exact project containers and records terminal state, with receipt writing in an inner finally and unresolved synthetic inputs kept locally. The second failed fixture retained terminal state for all three containers. |
| The initial native proof inherited a Docker endpoint selected by the caller | High, patched. The native proof pins the local Unix socket and discards endpoint overrides. The final run passed with bogus inherited Docker host and context values. |
