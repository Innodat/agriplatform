---
title: 'Bind the PostgreSQL postmaster witness to the pinned image executable'
type: 'bugfix'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-hba-20261123/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The authorized HBA run passed setup and rejected the postmaster's
process name before changing policy. The pinned image executes a
wrapped binary. Use the exact image-bound proc executable target
alongside the existing PostgreSQL user and PID-file checks. Preserve
typed refusal when the target is unavailable or different, and require
the same restricted login evidence and closed runtime sentinel before
measurement.

Verify the private successor offline. Preserve the consumed packet and
custody, the workload, isolation and stop conditions. A fresh packet
requires its own native authority. Both-scale qualification and D3 stay
open with the 250 ms acquisition hold, pooling deferral and pause on
unchanged ordinary repeats.

</frozen-after-approval>

## Implementation Notes

The successor is `.local/e1-opening-postgresql-overlap-executable-20261123/`.
The changed sources are `bootstrap.sh`, `hba_witness.py` and
`launcher.py`, with focused changes in `test_hba_witness.py`. Other
fixture code and tests were copied from the sealed HBA witness. The
launcher pins the latest consumed packet, invocation, replay, custody
and captured image evidence.

The shell verifies the PostgreSQL role, PID-file value and exact
image-bound proc executable path before atomic replacement. It emits
typed observations for a missing or mismatched proc executable. The
unchanged verifier still requires restricted scope, privilege and a
closed sentinel before admitting a measurement phase.

Seventy-one system and 80 qualified Access tests passed. The independent
review reported no supported findings. A second read-only image check
confirmed the exact target is a regular ELF with the expected hash, with
final symlink following disabled. The sealed nonce
`6adbde88658bc37b30d0262f` is unused and needs its own native authority.
This changes private proof tooling and delivery records. Product runtime,
scaffold, shared UI, agent context and accepted ADRs required no changes.
[Offline result](../../.local/e1-opening-postgresql-overlap-executable-20261123/offline-result.md) ·
[Exact next invocation](../../.local/e1-opening-postgresql-overlap-executable-20261123/native-approval-proposal.md).

**Native addendum.** One approved invocation consumed
`6adbde88658bc37b30d0262f`. The live executable check, HBA replacement
and reload passed. PostgreSQL verified the first restricted cutover
and closed sentinel. The worker failed before readiness and zero HTTP
offers ran. All four resources are stopped and retained. The staged
entry point's previous-frame import path reproduced the module error
offline. [Native evidence](../../.local/e1-opening-postgresql-overlap-executable-20261123/native-outcome.md).
