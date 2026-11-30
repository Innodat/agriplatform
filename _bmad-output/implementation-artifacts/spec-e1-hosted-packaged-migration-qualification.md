---
title: 'Leave E1 hosted-profile packaged migration qualification'
type: 'chore'
created: '2026-11-25'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '94c275d3459b454155edbf8e5514f9124598502b'
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
  - '{project-root}/.local/e1-d5-packaged-20261125.fGVFUA/qualification-path.md'
---

<frozen-after-approval reason="authorized Leave continuation; one-use native authority is separate">

## Intent

Prepare an executable local proof that the exact People and Leave
migration images can upgrade the real hosted Identity 31 and Access 20
database profile under separate restricted credentials. Use the actual
packaged entrypoints and observe the release coordinator's response to
a rejected migration. This supplies a prerequisite for packaged owner
HTTP and Studies qualification.

## Boundaries & Constraints

Consume the verified five-image inventory and frozen owner constructor.
Allocate one fresh, nonce-bound local PostgreSQL 17 and GoTrue pair
from exact cached IDs. Publish only allocator-chosen loopback ports,
share the new PostgreSQL namespace with its Auth and migration jobs,
and use synthetic data and short-lived generated credentials. Bind
the reviewed source, tool, image and resource inputs to one verified
packet digest and fresh nonce. Separate approval binds native invocation.
Preserve the existing checkout, evidence and unrelated resources.
Hosted operator work, product runtime changes and production effects
are outside this proof.

## I/O & Edge-Case Matrix

| Scenario | Expected result |
| --- | --- |
| Stale inventory or source, wrong local target, missing approval or consumed nonce | Refuse before Docker allocation. |
| Clean target | Observe the actual hosted ledgers, create People and Leave roles with owner SQL and run exact image entrypoints under UID 65532. |
| Repeat | Both ledgers remain single-head. Leave's private report agrees with before/revision and commit. People evidence comes from exit and catalog. |
| Runtime credential or cross-owner read | Original migration entrypoint rejects the runtime login. Runtime reads across owner schemas are denied. Coordinator activation callback remains uncalled and a reconciled migrator repeat passes. |
| Admission, timeout or cleanup failure | Record exact owned resources and terminal state. Stop independent owned resources. Retain unresolved or failed fixtures. |

</frozen-after-approval>

## Code Map

- `platform/builder-cli/scripts/leave_hosted_profile_fixture.py` and frozen
  `services/access/tests/qualify_hosted_e1.py` show pinned native allocation,
  the mandatory nonce/port/image witness and verified owner constructor.
  The old Leave runtime and selection-era proof stay intact.
- `platform/deployment/leave_hosted.py` supplies frozen hashes and tool pins.
  `platform/deployment/release.py:coordinate` supplies activation blocking.
- `services/people/tools/prepare_roles.sql` owns `btree_gist` installation.
  `apps/leave/api/tools/prepare_roles.sql` owns Leave roles. Existing D5
  preparation verifies role custody, public schema usage and post-migration
  command-owner CREATE revocation.
- `platform/builder-cli/scripts/leave_hosted_fixture.py` demonstrates genuine
  0600 Leave report custody across container UID. Bind the report's final
  payload to its exact job, separately from People exit/catalog results.

## Tasks & Acceptance

- [x] `platform/builder-cli/tests/test_leave_packaged_migration_fixture.py`
  covers pre-effect admission, target drift, malformed evidence and
  independent shutdown using inert command and SQL stand-ins. Observe
  the initial acceptance failure.
- [x] `platform/builder-cli/scripts/leave_packaged_migration_fixture.py`
  binds the inputs and issues an offline-verifiable packet. Its native path
  uses the selected interpreter, local daemon, exact image IDs, private
  generated connections and actual owner constructor and entrypoints.
- [x] Record input metadata checks, tests, verification, exact one-use
  invocation and remaining authority in the existing Leave handoff.

Given a fresh admitted fixture, when the migrations run, then the
catalog records `0002_employment` and `0006_draft_input_version` and
the Leave report agrees. Given a denied runtime migration, when the
coordinator invokes it, then activation stays blocked, both ledgers
remain intact and an explicit reconciled repeat can pass.

## Implementation Notes

Preserve the working checkout and write proof receipts under a private
`.local/e1-d5-packaged-20261125.fGVFUA/hosted-migration-packets` root.
Keep native code inert at import and during prepare/verify. Base the
one-use gate on the reviewed local image launcher, with a separate scope
and no inherited approval. Local metadata confirmed both exact cached
allocator images. Use the selected Python 3.15 and dependencies from the
verified Access bundle site-packages. Pin the actual package metadata,
interpreter, frozen source authority, Docker executable, inventory, role
scripts and coordinator source in the manifest. Preserve the 3 GiB
Windows and Linux floor around native stages, no pulls, fixed local
Unix daemon, and finite container resources and deadlines. Record the
chosen executable limits and cleanup behavior in the packet. A material
native scope change needs the separate user authorization already
described here. Stop short of native execution while it is pending.

Send the maintainer-facing update and exact verified packet to the
coordinator. Keep the earlier fixture, release adapter and generated
owners untouched. This pilot-specific adapter stays private to the proof
entrypoint. Runtime, shared UI, scaffold and ADR changes are unwarranted
before it has actual consuming evidence.

## Spec Change Log

## Review Triage Log

| Finding | Verdict and route |
| --- | --- |
| Blind, adapter execution precedes digest comparison and may use cached bytecode | High, patch. The default source loader reads valid existing bytecode under `-B`. Compile the verified adapter bytes directly. |
| Blind, additional import can shadow a bound dependency | High, patch. Fixed owner file pins do not reject a new module on an active import path. Bind the executable import closure as well. |
| Blind, packaged refusal can be a connection failure | High, patch. Both owner entrypoints return the same safe failure code. Require an independent login witness for the exact job. |
| Blind, a late or stalled SQL readiness probe exceeds its budget | Medium, patch. A true result arrived after the nominal deadline in the inert reproduction. Bound the whole probe and reject late results. |
| Blind, credential lifetime in the manifest can be misread | Medium, patch. The SQL expiration applies to four People and Leave logins. Name that scope and retain the shutdown boundary for remaining generated credentials. |
| Edge, changed adapter executes during verification | High, patch with adapter custody. The stale source comparison ran after module import. |
| Edge, an in-flight Docker create can escape empty-list reconciliation | High, patch. A client timeout does not establish daemon completion. An unresolved create remains an explicit custody nonpass. |
| Edge, SQL readiness can stall after connecting | Medium, patch with the readiness deadline. A connection timeout alone leaves synchronous query execution unbounded. |
| Edge, an unsuccessful constructor leader can leave Alembic active | High, patch. Its process group requires termination on an abnormal exit before the database retires. |
| Edge, runtime refusal has no authenticated role witness | High, patch with the packaged refusal check. A refused connection matches the generic evidence. |
| Edge, combined proof is written after Docker removal | High, patch. Write the durable proof and terminal observations before disposal. |
| Edge, the manifest omits extra importable paths | High, patch with the executable closure. The qualifier's before/after comparison permits stable additional files. |
| Verification, wrong-password job remains indistinguishable from role refusal | High, patch with the authenticated role witness and focused negative control. |
| Verification, failed fixture retention can regress without a failed test | Medium, patch. Exercise the actual finish decision through an inert Docker stand-in. |
| Verification, stale adapter import produced a marker before refusal | High, patch with adapter custody. Add a control that exercises the actual adapter load boundary. |

## Verification

Run the focused inert suite and actual packet preparation and verification.
Record the selected cached images, input checks, resource limits, and
authorization state. Live database outcomes require the separate native run.

The initial `python3 -B -m unittest discover -s platform/builder-cli/tests
-p test_leave_packaged_migration_fixture.py` failed on the missing fixture
module. The Access bundle's selected Python 3.15.0 then passed all nine
focused controls with `-I -S -B -m unittest discover -s
platform/builder-cli/tests -p test_leave_packaged_migration_fixture.py`.
The same interpreter passed both existing hosted fixture controls, the
hosted profile source mapping control, and the coordinator migration
failure control. The frozen qualifier loaded its trusted Identity 31
and Access 20 reference offline. Its isolated Alembic child command
reported version 1.20.0 from the bound Access package directory.

After all three review layers, the selected interpreter passed 20
focused controls. The successor binds 5,300 interpreter and dependency
entries, 623 frozen owner paths and 267 executable import paths, as well
as the role scripts, coordinator, Docker executable and seven cached
fixture and candidate image IDs. PostgreSQL's nonce-tagged connection
authorization line provides independent evidence that the rejected job
authenticated as the intended runtime role. The fixture records this
single safe observation. [PostgreSQL 17 logging](https://www.postgresql.org/docs/17/runtime-config-logging.html#GUC-LOG-CONNECTIONS).

The successor's exact verification passed, and its absent-authority
control exited before creating an invocation. The unclaimed predecessor
remains in custody. The user approved the successor and gave standing
approval for future bounded local packets within authorized Leave delivery.
Each invocation still binds its verified digest and fresh nonce. The run
has a 900-second proof budget and 600-second cleanup
budget. The Linux and Windows admission floor is 3 GiB each.
The nonce is `43b8affb7ef183c5c655d2d69996c849` and the verified manifest
SHA-256 is `06628e0c37a3d93595b086d45ddf295be1bf7c48b3ea1cb1cad9dd0ca0c22b4e`.
[Verified packet](../../.local/e1-d5-packaged-20261125.fGVFUA/hosted-migration-packets/43b8affb7ef183c5c655d2d69996c849/manifest.json) ·
[Offline verification](../../.local/e1-d5-packaged-20261125.fGVFUA/hosted-migration-packets/43b8affb7ef183c5c655d2d69996c849/verify.log) ·
[Read-only Docker metadata](../../.local/e1-d5-packaged-20261125.fGVFUA/hosted-migration-readonly-preflight.json).
[Standing approval](../../AGENTS.md#implementation-approval-for-leave-continuation).

The final focused suite passed 25 controls after repairing bridge
allocation, one-file Docker logging, the full constructor receipt and
the packaged report initializer. The exact no-network initializer
control independently passed before the full retry. All consumed
packet manifests, result receipts and source preimages remain available.
[Native run sequence](../../.local/e1-d5-packaged-20261125.fGVFUA/migration-native-recovery-checkpoints.md).

Standing-approved successor `6acdcd18b7f65d1d0f0d179927937ab9` passed
in 63.746 seconds. The real local host-profile ledgers stayed at
`identity_0031_e1_hosted` and `access_0020_hosted`. People reached
`0002_employment` and Leave reached `0006_draft_input_version`; each
upgraded, repeated, rejected its authenticated runtime login and
repeated after reconciliation. The four Leave reports matched their
job identities and private custody. Six cross-owner reads returned
SQLSTATE 42501 and the coordinator blocked activation. Independent
checks confirmed verified disposal of all 18 containers, the bridge,
and disposable credentials. Packaged HTTP and Studies remain the
next qualification stage.
[Independent result](../../.local/e1-d5-packaged-20261125.fGVFUA/hosted-migration-packets/6acdcd18b7f65d1d0f0d179927937ab9/independent-reconciliation.json).
