---
title: 'Leave E1 hosted qualification image build packet'
type: 'chore'
created: '2026-11-25'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/.local/e1-d5-hosted-runtime-20261125.Nd2jTe/readiness.md'
  - '{project-root}/.local/e1-d5-hosted-runtime-20261125.Nd2jTe/bundle-bindings.json'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Prepare one bounded local image-build packet as the first executable step
for the packaged Leave hosted-profile proof. Bind the previously verified
Access, People and Leave sources and bundles. The resulting local image
IDs will identify the inputs to the later isolated owner proof.

## Boundaries & Constraints

The packet builds five images sequentially using the existing owner
Dockerfiles and exact cached Linux/amd64 base. Use only the local Docker
socket, an empty credential context, build networking disabled and no
requested base pulls. Use a fresh one-use nonce and unique local tags.
The build does not start an application or database, install a route,
access production, publish an image, or authorize hosted or device
validation. Native invocation requires authority scoped to this packet.

</frozen-after-approval>

## Code Map

- Place the build entry point and focused inert tests in the private
  continuation frame
  `.local/e1-d5-packaged-20261125.fGVFUA/`. The other worktree files
  belong to existing delivery. The exact input roots are the previously
  verified source exports under
  `.local/e1-d5-hosted-runtime-20261125.Nd2jTe/`. The coordinator stages
  `access-build-source`, `people-build-source`, `leave-build-source`
  and `selected-bundle-bindings.json` in the new frame. Runtime source
  bytes are preserved. The Access context admits two extra verifier
  inputs. The People and Leave bundle roots match the classic builder's
  directory copy mode.
- Read the selected bundle bindings and verify each package using
  Access `deployment/verify_runtime.py`, People and Leave
  `verify_bundle.py`, and the selected Python 3.15.0 interpreter
  from the recorded packaging commands. Bind Dockerfile, Docker ignore
  bytes and complete effective source context, including modes and links.
  Reject unsafe links, unexpected paths and changed source or tool bytes.
- The cache read observed Docker 29.9.1 Linux/amd64 and the exact
  `python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e`
  base, ID `sha256:febd0be41adb897a0ab8f1f1c693d8912669ea60c4940e076e9946b60e210ef0`.

## Tasks & Acceptance

- [x] Access private successor — reproduce the omitted-verifier-input
  failure from the retained context. Apply the existing two allowlist
  entries and repackage from the same pinned lock and interpreter.
- [x] Private `build_images.py` — prepare and verify a deterministic
  manifest with a fresh nonce. Record exact commands, local socket, tools,
  image context digests, base reference, platform, bounds and receipt
  layout. Guard the live path by packet digest and fresh scoped approval.
- [x] Private `test_build_images.py` — observe the initial missing entry
  point/guard, then prove offline preparation, input drift, invalid or
  consumed approval, local-only command scope, and stop on failed build
  using a fake Docker boundary. Prepare the real packet without executing it.

Given the exact source bundles and cached base identity, when the
packet is prepared and verified, then it binds five immutable source
contexts and produces zero Docker build calls. Given a missing approval,
wrong digest, wrong nonce, prior invocation or changed source, when the
entry point is asked to run, then no build is attempted. Given a valid
approved packet and an available local Docker daemon, when invoked once,
then it builds the five images in order and records actual local IDs.
Any base, disk, source, deadline, tag collision or build nonpass stops the
sequence and preserves the partial receipts. Do not prune shared
resources or erase failed attempts.

## Implementation Notes

The coordinator selected a build-only step because the cached base is
present and the packages already passed their owner verifiers. Prefer a
small script with explicit commands. Do not add tags in the maintained
registry. Bound each step and the full run. Check Linux and Windows
backing free space before admission. Report any assumption concerning
builder behavior or hard resource ceilings in the packet.

The filtered Access build context failed the actual owner verifier
before repair and passed afterward. All nine inert packet controls
passed. The real packet preparation and verification admitted the five
candidate contexts offline. The review checks the live command and
failure boundaries before requesting native authority.
[Preparation evidence](../../.local/e1-d5-packaged-20261125.fGVFUA/qualification-path.md).

The reviewed successor passed 17 inert tests. Exact verification admitted
five image contexts and the missing-authority control refused before the
invocation marker. Read-only checks through the pinned Docker descriptor
matched the base image and daemon resource support on the workstation.
At that checkpoint one native invocation awaited scoped authority.
[Final packet](../../.local/e1-d5-packaged-20261125.fGVFUA/image-packet-e0c9ebc8a6acfaebe7a380140b28d06b/manifest.json) ·
[Verification](../../.local/e1-d5-packaged-20261125.fGVFUA/image-packet-coordinator-verify.log) ·
[Read-only local checks](../../.local/e1-d5-packaged-20261125.fGVFUA/image-packet-real-readonly-preflight.json).

The user approved the first native invocation and granted standing
approval for equivalent local build-only runs in future sessions. Each
run still binds its own verified digest and one-use nonce. The first
execution exposed a Docker base inspection field that is absent on the
cached base. The corrected inspection checks base ID and platform and
continues to check the packet label on each built image. The successor
built four images before the Windows disk admission guard stopped the
fifth. Docker metadata independently confirmed the four IDs. The
narrowed retry passed 18 inert controls and exact verification against
the unchanged fifth context and execution bounds.
[Standing authority](../../AGENTS.md#implementation-approval-for-leave-continuation) ·
[Native reconciliation](../../.local/e1-d5-packaged-20261125.fGVFUA/image-packet-four-image-reconciliation.json) ·
[Retry equivalence](../../.local/e1-d5-packaged-20261125.fGVFUA/leave-migrations-retry-equivalence.json).

After scoped removal of temporary verifier stages and WSL trim, the
retry completed the Leave migration image. The five exact candidate
image IDs and the cached base were independently reconciled after
cleanup. The images are ready for the separate synthetic hosted-profile
qualification.
[Image inventory and disposition](../../.local/e1-d5-packaged-20261125.fGVFUA/local-image-inventory.json).

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Classic builder creates both `/bundle` destinations at mode 0755 | High, corrected inputs. The owner verifiers rejected an isolated root-mode change. Repacked People and Leave under umask 022 with exact original owner tools and reverified source, provenance and output. |
| Docker executable can change after manifest preflight | High, patch. Preserve the verified executable binding when invoking the client. Add an inert control for changed tool bytes after preflight. |
| File type can change after the initial metadata check | Medium, patch. Read and validate a bounded nonblocking descriptor for the bound regular file. |
| Oversized Docker inspection output can allocate memory before rejection | Medium, patch. Bound memory used to capture inspection output. |
| Daemon can lack limit enforcement | High, patch. Verify support for memory, swap, CPU period and CPU quota before any build. The selected local daemon reported all four. |
| Invocation claim write can fail after its filename is created | Medium, patch. Publish a complete exclusive claim before requesting effects. |
| Staging the archive can cross a disk floor | Medium, patch. Recheck remaining capacity after writing the archive and before Docker starts. |
| Packet SIGTERM can leave a running client and no terminal outcome | Medium, patch. Unwind the supervised client and record the stopped result when SIGTERM reaches the launcher. |
| A concurrent base eviction can trigger daemon registry resolution | Medium, recorded assumption. Require the exact base at each build boundary. The command requests no pulls and scopes build-step networking. A daemon-wide egress restriction would change the native scope. |
| A concurrent actor can reuse the packet's unpredictable local tag between checks | Low, accepted race boundary. Tags are unique to the nonce and the identity receipt checks the built ID and nonce. The runner observes collisions before each build. |
| Invocation environment, flags, disk failures, receipt identity and rechecks lacked mutation-sensitive coverage | Medium, patch. Add bounded inert controls for those specific assumptions, including changes after the first passing build. |

## Verification

Run the inert tests, then prepare and verify the actual packet with the
existing workspace sources. Report the exact packet digest, nonce,
command and resource bounds. Bind applicable scoped approval to the
verified digest and fresh nonce before Docker build execution. Equivalent
local build-only packets use the standing authority in AGENTS.md.
