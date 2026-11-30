---
title: 'Leave E1 retained Access and Studies running recovery'
type: 'chore'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 1
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

In the existing isolated packaged Studies fixture, run the exact
candidate Access and retained Scribeswell images. A real synthetic
provider account saves a private note. After stopping the candidate
Access runtime, restore the exact retained Access image and restart
retained Scribeswell with Studies still enabled, on the same migrated
database. Re-prepare the retained image's schema-5 readiness artifact
with its original source qualification and fresh fixture owner logins.
The retained pair must reload the exact acknowledgement and receipt,
preserve owner data and serve a public read and a current PtS Access
decision. Keep private denial and outage behavior. Preserve existing
one-use authority, isolation, bounds and cleanup. The full gateway
topology and PtS private file recovery remain separate qualification
steps within the release sequence.

</frozen-after-approval>

## Implementation Notes

The private sources and evidence go under
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/retained-studies-recovery-20261127/`.
Use the original packaged Studies allocator, default-process inspection,
TLS setup, role-scoped data snapshot and custody. Bind the retained
Access OCI manifest and image config separately from the candidate.
The retained source qualification and its exact five stage files are
archived under the Scribeswell release custody. Its 26 runtime files
differ from the candidate on four paths. A fresh readiness artifact is
prepared separately for each source set while retaining the same
synthetic account and PostgreSQL state.

The scoped entry point is `qualify_retained_recovery.py`. Its only new
subprocess workload is `prepare_retained_readiness.py`, which uses the
archived owner source in a fresh interpreter. Both scripts are in the
private frame above. The offline negative control records that the
archived validator rejects the previously qualified candidate artifact.
Use the original fixture's nonce claim, isolated Docker namespace,
resource bounds and custody for the positive rehearsal.

## Verification and review

- The archived validator refused the exact previously qualified successor
  artifact on its runtime source hashes. The negative control pinned the
  candidate completion, the retained 338-file source map and all five
  qualification stages. An in-memory check isolated the mismatch to the
  runtime source map.
- The initial native run restored the retained pair. One blind review
  found five evidence gaps. The corrected harness compares owner and
  public rows at the outage and after recovery, carries the exact
  validated candidate note and receipt forward, rereads both retained
  readiness files, enforces the archived import sources, and checks
  stable denial codes and bounded enrollment before and after recovery.
  It verifies the expected selected-account revocation and the unaffected
  foreign grant separately. All five findings were addressed.
- The corrected packet ran for 71.261 seconds. The same PostgreSQL
  fixture served the exact retained Access and retained Scribeswell
  containers with Studies enabled. The exact acknowledged note and
  committed receipt reloaded. Checked owner and public rows matched,
  Studies remained at `scribeswell_studies_0009`, the two restricted
  SQL logins used fresh TLS 1.3 sessions, and the typed PtS decision
  remained current. Public reads stayed available during Access outage.
  Private outage and denial checks passed.
- Independent Docker readback confirmed fourteen clean container exits
  across both runs and removal of both networks and private credentials.
  The clean sparse checkout was removed. The initial source preimages,
  final scripts and both receipts are retained.
  [Independent reconciliation](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/retained-studies-recovery-20261127/retained-studies-recovery-verified.json) ·
  [Scratch disposal](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/retained-studies-recovery-20261127/scratch-disposal.json).

Use the pinned Python 3.15 interpreter with `-I -S -B` and the
packet's private `qualify_retained_recovery.py` entry point. The
executed command was
`run --nonce 698c4f4f5e1694f171d393815d17215c --digest 20ab1bd3ab8eaa73d78f247788f0a10c5461e242ef8abf23a42c5b60694706af`
after `prepare`, `verify` and the one-use standing authorization.
[Bound command and limits](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/retained-studies-recovery-20261127/packets/698c4f4f5e1694f171d393815d17215c/manifest.json).

The next release proof combines the eight-service startup and retained
six-service recovery through served TLS, the PtS private file flow, and
same-data Leave and People checks. Release and hosted verification stay
open. This increment changes delivery evidence and operational handoff.
Scaffold, shared UI, agent context and accepted ADRs consume the existing
checks without edits.
