---
title: 'Package the KDG production web upstream'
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

<frozen-after-approval reason="continue the approved local KDG packaging increment from the session handoff">

## Intent

Build an immutable, offline KDG web image from the exact staged production
frontend and its approved inventory. It serves the KDG public shell on
`kdg-web:8000` for the shared gateway, with no API or platform credentials,
runtime build step, or provider access. Serve the root and exact admin aliases,
worker, icon, manifest, and the staged assets with their documented cache
policy. Verify the approved manifest and file inventory before constructing the
runtime image. Prove the restricted runtime and repeat the isolated gateway
rehearsal with the packaged web and API upstreams. Keep production DNS,
gateways, the installed private owner endpoint, migrations, and admission
outside this increment. Physical device tests follow launch.

</frozen-after-approval>

## Implementation Notes

- `deployment/Dockerfile.web` uses the cached pinned Python base for artifact
  verification and the cached OpenResty runtime from the pinned APISIX image for
  serving only the static shell with an explicit configuration. It boots
  OpenResty directly, using non-root read-only runtime with a bounded tmpfs.
- `deployment/verify_frontend_artifact.py` verifies the digest-bound output of
  `web/scripts/build-production.mjs`. Follow the existing release's allowlist,
  size bounds and public configuration pattern. Failure output uses safe codes.
- `deployment/tests` proves the packaging boundary, exact served bytes,
  liveness and denial behavior. Extend the existing isolated gateway rehearsal
  to optionally consume the built image pair and retain the older fixture path.
- Scaffold, shared UI, and agent context have no impact. The app-specific
  deployment remains governed by ADR-0020. Record exact local image,
  verification and archive identities in the existing handoff.

The offline build consumed only the closed manifest and its nine files.
OpenResty serves the exact public route set as UID/GID 65532. The original
config-copy destination created a directory without search permission under
the selected mode. Moving the immutable config directly under `/etc` made the
non-root, read-only liveness and syntax checks pass. The inherited APISIX
entrypoint is replaced by the static OpenResty process.

- The initial `python3 -I -B apps/kdg-capture/deployment/tests/test_verify_frontend_artifact.py`
  run reproduced the missing packaging verifier. The final run passed five
  tests. The exact staged package passed verification. An actual offline
  Docker build rejected a substituted manifest digest.
- The app gateway route test and six shared gateway tests passed, as did
  `python3 -I -B platform/deployment/release.py check` and the scoped diff check.
- `deployment/tests/gateway_rehearsal.py` passed with both exact image IDs,
  verified labels, restricted liveness, expected types and cache headers,
  and four gateway phases from baseline to withdrawal. The shared and KDG
  upstream container start times and identities stayed stable. The disposable
  containers and two bridges were removed and independently checked absent.
- The compressed web archive matches its Docker image's configuration digest.
  The candidate also binds the existing verified API archive, frontend manifest
  and final gateway receipt. The outputs remain local, and source changes
  remain in the working tree.

Independent discovery used GPT-6.2 Sol High. The blind reviewer used the
coordinator's capability. The coordinator's exact model and effort are not
available.
[Candidate and archive identities](../../.local/kdg-web-package-20261127/candidate.json) ·
[Native rehearsal](../../.local/kdg-web-package-20261127/gateway-final/result.json) ·
[Digest refusal](../../.local/kdg-web-package-20261127/rejected-build.log).

## Review Triage Log

| Finding | Verdict and evidence |
| --- | --- |
| Optimized Python can remove rehearsal assertions while still recording pass | Medium, patched. The harness refuses optimized Python before creating a receipt or any Docker resource. A direct `-O` test verified the refusal. |
| The verifier admitted legacy anon JWTs rejected by the browser | Medium, patched. The verifier now requires canonical base64url and a 32-byte signature segment, alongside the same anon role and metadata checks. Synthetic one-byte and noncanonical signatures failed before the repair and are now refused. |
