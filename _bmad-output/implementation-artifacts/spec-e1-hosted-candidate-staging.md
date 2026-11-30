---
title: 'Stage the protected Leave E1 backend candidate'
type: 'chore'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Qualify the operator launcher for the approved six-file candidate
configuration on the production host. Use current retained files,
the exact local projection, protected host owner passwords, the
verified Studies artifact and the Sagelift-first scope. Verify the
returned file fingerprints and production Compose parsing while keeping
the six existing services running.

## Boundaries & Constraints

File scope and custody come from the existing approved
`production-candidate-installation-proposal.json`. Use the current
host TLS material and never transmit passwords or gateway keys.
Create six files under one new private candidate directory, with
0600 runtime files and root:636 0640 routes. Keep Directory Leave
discovery disabled. Activation uses a subsequent approved operation.
Local implementation uses synthetic inputs and transport only.

| Scenario | Result |
| --- | --- |
| Authority absent, digest drift, pending release, wrong state or occupied target | Refuse before host file staging. |
| Scratch render is complete and passes resolved Compose parsing | Publish one private directory and recheck the exact final path. |
| Failed or uncertain publication | Keep invocation evidence, refuse overwrite and verify the existing target read-only before deciding status. |

</frozen-after-approval>

## Code Map

- Work under `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/`. The approved proposal SHA-256 is
  `86c15872575a8f4a0c1bc27cad4339f7790708dbe678ef309258d0f9ce9be1c5`.
  It binds the exact candidate Compose, route delta, source receipts and host preimage.
- Reuse `eight-service-cutover-20261127/cutover_configuration.py::runtime`
  and the existing production DB URL validator in
  `platform/deployment/target_contract.py`. Assemble only four runtime
  logins and six fresh distinct caller keys. For People and Leave use
  the qualified `postgresql+psycopg` direct SSL URLs. Use verified
  Studies schema 5 bytes in the bound one-line form.
- `hosted-leave-coordinator-20261127/host_runtime.py::ProductionHost.preflight`
  and `leave_host_coordinator.py::private` supply host identity, verified
  credential provenance, exact file custody and the existing release lock.
  Read the approved operation's root-only password file on the host.
  Reuse local bind, one-use and pinned SSH patterns in
  `apply-command-owner-cleanup.py`.
- Parse retained raw environment values by splitting the first equals
  sign. Preserve exact permitted additions and active gateway TLS
  mapping. Build the candidate using the exact hashed route delta.
  Scratch Compose can rebase the four candidate env paths and
  candidate route to the temporary sibling directory. Also check
  the published exact path. Suppress raw Compose output.

## Tasks & Acceptance

- [x] `stage-protected-candidate.py` in the private root. Implement
  bounded offline verify, one-use apply, and independent read-only
  installed-file verification.
- [x] `test_stage_protected_candidate.py`. Check digest and approval
  refusal, exact protected files, live TLS copying, secret-safe output,
  Compose refusal before publication, lost reply and foreign target.
- Given an approved valid fixture, when staged, then the six files
  match the scoped definition and have the expected modes, group,
  retained routes and disabled Leave discovery.
- Given an invalid projection, credentials, pending marker or existing
  foreign target, when staged, then produce no release effects.
- Given publication already completed or the reply was lost, when
  verified separately, then confirm only that exact protected target.

## Implementation Notes

The user approved this exact staging scope, all remaining staging, and
completion of production. Qualified operations in that approved release
can proceed without a repeat staging prompt.

Implementation used GPT-6.2 Sol High. Initial verification passed 13
installer acceptance cases and 27 adjacent migration-dispatch cases.
The actual local Compose parser covered scratch, final and readback paths.
Production ownership, filesystem operations and Compose readback remain
for the authorized host invocation.

## Spec Change Log

## Review Triage Log

| Layer and finding | Verdict and route | Evidence |
| --- | --- | --- |
| Blind and edge, interrupted apply-result receipt | High, patch | A partial local file repeatedly defeats the valid independent host readback after publication. The blind layer reproduced empty and truncated receipts. |
| Blind, stale owner password file | Medium, carry into activation preflight | The host receipt binds the verified operation and owner role set. A simulated root-only credential restore passes the staging format and custody checks. Reauthenticate the staged runtime credentials before starting any service. |
| Edge, retained service continuity | Medium, patch | Image and container ID checks alone can miss paused services and restarts with the same ID. |
| Edge, offline approval binding | Medium, patch | Local apply records the current launcher inputs without requiring them to match the independently verified launcher. |
| Verification, empty late collision | Medium, patch | The original fixture's late nonempty directory also refuses ordinary rename. An empty late target distinguishes the no-replace behavior. |
| Verification, generated host command | Medium, patch | Tests compile the generated command and exercise the host method separately. Running the wrapper catches valid Python that skips or misbinds dispatch. |
| Verification, same-image replacement | Medium, patch | Container IDs never change in the original fixture, leaving the final before/after guard unchallenged. |
| Verification, successful apply receipt comparison | Medium, patch | The original local readback test follows a lost apply reply, bypassing the fingerprint comparison of two successful receipts. |
| Verification, approved Compose digest | Medium, patch | A well-formed exit-zero reply carrying the wrong Compose digest needs an explicit refusal check. |

## Verification

Run focused installer tests with synthetic files and prove local
resolved Compose and byte-preserving route validation. Production
effects require the coordinator's separately recorded approved scope.

After three independent reviews and repairs, the installer passed all
20 focused checks, 27 adjacent migration-dispatch checks and 10 cutover
checks. The exact verified command and inputs were bound to the
existing approval under a fresh UUID4. Production Compose 2.39.4
validated both the scratch and final resolution. Independent readback
confirmed the six installed SHA-256 fingerprints, effective ownership,
permissions, running retained services and disabled Leave discovery.
Reauthenticate the staged role passwords as part of startup preflight.
[Final offline qualification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/candidate-staging-offline-verification.json) ·
[Production staging completion](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-candidate-staging-completion.json).
