---
title: 'Integrate the private PostgreSQL overlap qualification'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-readiness-20261123/offline-result.md'
  - 'apps/leave/docs/activation-next-session.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Integrate the verified seed and join into the isolated PostgreSQL 17
qualification. Prove the fresh owner migrations and restricted allow/deny
controls, and collect separate Access, driver, PostgreSQL session and bounded
startup observations for serial and 5 ms staggered offers. Verify phase
isolation, logs, stops and custody offline, then seal the exact one-use
native invocation. Execute only if authority applies to that packet.

Preserve earlier native nonpasses and the unclassified warmup Save.
Keep the 250 ms acquisition hold, production pooling deferral, and pause
on unchanged ordinary repeats. Both-scale ordinary qualification and D3
remain open.

</frozen-after-approval>

## Implementation Notes

The offline scope is private proof tooling and the existing handoff records.
Reuse the verified seed and joins, retained isolated launcher patterns,
qualified runtime and fixed provider. Native resource creation is a separate
authority decision after sealing. Established working-tree edits remain in
place while new proof files stay in a fresh private directory.

Code and verification live in `.local/e1-opening-postgresql-overlap-qualification-20261123/`.
`bootstrap.sh` and `seed_fixture.py` own the setup and runtime cutovers.
`measured.py` and `worker_control.py` own the persistent proof roles and
driver witnesses. `collector.py` and `launcher.py` own the per-arm log
boundary, native packet, stop and custody records. Focused tests exercise
the bootstrap, measured instrumentation and host sequence offline.

The offline integration passed 47 qualified and 38 system checks. The
current runner distinguishes the four requested
overlap boundaries and refuses incomplete evidence. The sealed native
qualification remains pending separate packet-specific authority. The
native authorization artifact is therefore intentionally absent and the
one-use nonce remains unused. The offline scope leaves runtime, scaffold,
shared UI, agent context and accepted ADRs intact. The Leave handoff and
D00 record the active decision.
[Verification](../../.local/e1-opening-postgresql-overlap-qualification-20261123/offline-result.md) ·
[Authority decision](../../.local/e1-opening-postgresql-overlap-qualification-20261123/native-approval-proposal.md).

**Native addendum.** One authorized execution used nonce `5c0bab12fc89b417368bbf17`
and exited 1 at `seed_runtime_session`. Both exact owned containers were
independently confirmed stopped and retained. The log witnessed one
restricted TLS/SCRAM setup connection through disconnect. Zero measured
arms started, and the failed predicate remains unresolved.
[Native outcome](../../.local/e1-opening-postgresql-overlap-qualification-20261123/native-outcome.md).

## Review Triage Log

- High, repaired. A storage error during inspection could prevent stopping
  a verified running container. Stop-time inspection now works without
  receipt storage, and the red/green regression verifies that Docker stop
  is still issued.
- Medium, repaired. Early bootstrap or worker exits could lose their
  terminal stream. Containment captures bounded Docker logs after
  verifying stopped resources.
- Medium, repaired. An already exited database could be credited as a
  clean launcher stop. Pass now requires a running database and ordered
  owned SIGINT and zero-exit events, with forced stop rejected.
- Medium, repaired. Publication failure followed by a failed checkpoint
  could leave a durable pass. The runner invalidates the pass receipt
  before attempting to persist the nonpass.
