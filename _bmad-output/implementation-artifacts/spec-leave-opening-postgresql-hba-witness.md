---
title: 'Record the isolated PostgreSQL HBA transition stages'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-bridge-20261123/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The isolated PostgreSQL qualification passed its seed and privilege
checks, then stopped before the first HBA verifier. Prepare a private
offline successor that retains the exact owned Docker exec exit and
bounded safe evidence for postmaster identity, atomic HBA replacement
and reload dispatch. An incomplete or inconsistent witness blocks the
next step. Runtime admission still requires restricted verification and
the completed runtime-only sentinel in each logging mode.

Use a fresh packet with separate native authorization. Keep the workload,
adapter, isolation, stop limits, predecessor custody and unclassified
warmup Save. The 250 ms acquisition hold, production pooling deferral
and ordinary-repeat pause continue. Both-scale qualification and D3 stay open.

</frozen-after-approval>

## Implementation Notes

The successor is `.local/e1-opening-postgresql-overlap-hba-20261123/`.
Its changed sources are `bootstrap.sh`, `hba_witness.py` and
`launcher.py`. The focused tests are `test_hba_witness.py` and
`test_seed_witness.py`. Other fixture sources and suites were copied
from the sealed bridge frame. The launcher binds the consumed bridge
packet, invocation, setup replay, terminal receipt and custody.

The shell preserves the existing postmaster identity predicate, HBA
rules, same-directory replacement and `pg_ctl` reload. Host admission
requires three ordered, complete stage records and a zero Docker exit.
Failures retain the exact observed Docker exit and validated stage prefix
without recording arbitrary CLI or command text.

The shell check and 65 system and 74 qualified Access Python tests
passed. The sealed nonce `af06fc9cb810d5b3d2ad7a97` is unused and
requires packet-specific native authority. This changes private proof
tooling and delivery records. Product runtime, scaffold, shared UI,
agent context and accepted ADRs required no changes.
[Verification](../../.local/e1-opening-postgresql-overlap-hba-20261123/offline-result.md) ·
[Exact next invocation](../../.local/e1-opening-postgresql-overlap-hba-20261123/native-approval-proposal.md).

**Native addendum.** One approved invocation consumed
`af06fc9cb810d5b3d2ad7a97`. The seed and privilege controls passed.
The first HBA Docker exec exited 21 with `identity comm_mismatch`
before changing the file or sending a reload. Both resources exited
0 and remain stopped. The exact pinned image entry point uses the
wrapped executable. [Native result and custody](../../.local/e1-opening-postgresql-overlap-hba-20261123/native-outcome.md).

## Review Triage Log

- Medium, repaired. The CLI could return a natural exit while cleanup was
  reaping it. The receipt now records the observed exit and distinguishes
  signal termination.
- Medium, repaired. An interrupt while receiving stage records bypassed
  the checkpoint. The host now persists the received valid prefix before
  triggering containment.
- Medium, repaired. Fresh seals could adopt mismatched bridge evidence.
  The source verifier now requires fixed digests for the reconciled
  invocation, terminal, replay and custody as well as the consumed packet.
  [Red regressions](../../.local/e1-opening-postgresql-overlap-hba-20261123/offline-review-red.log).
