---
title: 'Leave E1 eight-service cutover and recovery configuration'
type: 'chore'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Prepare and verify the complete eight-service Compose candidate and exact
six-service recovery configuration for Leave E1. Use the bound active host
fingerprints, exact published images and retained routes. Retain PtS file
ingress, Scribeswell and Studies configuration and existing TLS entries.
Only Access, Directory and gateway need changes among retained services.
Include the separate People and Leave runtime bindings, with restricted
roles and distinct caller keys. Keep Directory discovery disabled.
Verify the full Compose model with local synthetic configuration. Bind the
actual retained application images and both configurations for an
integrated recovery rehearsal that preserves owner data. Production
migration, service activation and publication continue through their existing
gates.

</frozen-after-approval>

## Implementation Notes

Use the isolated source reference and private artifact directory
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/eight-service-cutover-20261127/`.
The six-service archived Compose and APISIX bytes must match the current
host observations and the earlier export before any candidate projection.
The archived APISIX certificate keys and runtime environment values
remain in their existing private files. Local execution uses only
generated fixture values. The qualified packaged HTTP environment
provides the current People bindings that the frozen seven-service
preparer does not contain. The prior packaged Studies recovery used the
successor Access image with Studies disabled. It does not by itself
qualify six-service recovery with the exact retained Access image and
Studies enabled.

Changed scope in the private artifact directory above.
`cutover_configuration.py` verifies the retained and candidate source
bindings and projects the complete topology, routes and runtime
relationships. `test_cutover.py` checks refusal and preservation
cases. `qualify_compose.py` validates both topologies in the actual
Compose configuration parser. `qualify_compose_creation.py` creates
and independently inspects containers with their exact images on one
internal fixture network and removes only that project. It exercises
the candidate-to-retained image and configuration transition before
application startup. `check_live_config.py` is a read-only hash and
running-image comparison on the production host.

Fresh production read-only preflight matched the six running images,
the retained Compose and all five runtime environment fingerprints,
both APISIX configuration fingerprints, GID 636 and mode 0640. The
pending-operation list was clear. Ten focused controls and the actual
Compose parser accepted the candidate with eight services and recovery
with six. Runtime configuration kept Directory discovery disabled and
separately bound the verified one-line Studies value.

A first native packet stopped during cached APISIX image admission.
Docker's repository digest omits the tag from the pinned
tag-plus-digest reference. Normalizing the reference preserved the
manifest digest. A second attempt stopped before allocating resources.
The passing successor used explicit, conflict-checked IPv4 and IPv6
fixture subnets. The first reviewed packet
`cbc5cd2417e63b3b8afeb6811f6000b6` created all eight exact candidate
containers, then created the six-service recovery set with a fresh
retained Access container on the same private network. All containers
were observed before startup. Docker inspection verified literal raw
environment values and exact image IDs. A final inspection of the
packaged defaults found Access inherited the old health command. The
candidate now uses the exact packaged user and health command for
Access, People and Leave. The successor packet
`6c544556add9ff95c48748c816a76d93` rechecked both projections and the
retained Access recovery health command. Independent inspection verified
disposal of the projects and synthetic files.
[Configuration and local transition evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/eight-service-cutover-20261127/cutover-configuration-verified.json).

The scope finishes configuration and container creation. The next
runtime rehearsal must exercise the actual service commands and served
TLS routes. On the same migrated synthetic data, restore the exact
retained Access image with Studies still enabled and reload an
acknowledged Studies save. Verify PtS private file access and public
Scribeswell reads through recovery, and verify Leave data and ledger
preservation with Leave out of the recovery topology. Complete this
proof before binding production activation. Existing scaffold, shared
UI, agent context and ADR decisions apply.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| The fresh host preflight was separate from projection and could disagree without refusal. | High, repaired. Projection binds the live release, six running digests, environment and gateway file hashes, permissions and pending list. A mismatched live environment fingerprint refuses. |
| The static APISIX file was checked only for digest shape. | High, repaired. Match the live static configuration digest to the independently bound gateway receipt. |
| Archived Compose and APISIX were opened again after hashing. | Medium, repaired. The parser now uses the exact bytes previously verified. |
| A trailing LF prevented admission of the actual Studies artifact into raw env. | High, repaired. Verify the original private file and bind the one-line value independently. |
| A zero UUID or unsupported TLS/timeout could pass projection and stop startup. | Medium, repaired. Require canonical nonzero organization IDs and call the maintained production database URL validator. Focused controls cover these refusals. |
| Subprocess deadlines could exceed the stated aggregate limit. | Medium, repaired. The bound fixture now enforces an aggregate timeout for native creation, recovery and cleanup. |
| The Compose plugin could change after the Docker CLI fingerprint. | Medium, repaired. Invoke and fingerprint the exact Compose executable directly and bind its hash in the manifest and actual parser evidence. |
