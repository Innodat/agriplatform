---
title: 'Use a stable staged module path for the PostgreSQL overlap worker'
type: 'bugfix'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-executable-20261123/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The approved run passed live executable verification, HBA reload and
the logging-off restricted cutover. The worker stopped before readiness.
The staged entry point searched under an earlier run's directory.
Give the worker and packager one stable staged module path. Exercise
the isolated import from the assembled payload without sockets. If a
worker exits before readiness, retain a safe typed startup stage and
stop with the existing resource containment rules.

Keep the fixed workload, pinned images and interpreter, role scope,
HBA checks, log joins and stop bounds. The fresh packet needs its own
native authority. Preserve predecessor custody, the unclassified Save,
the 250 ms hold, pooling deferral and ordinary-repeat pause.
Both-scale qualification and D3 remain open.

</frozen-after-approval>

## Implementation Notes

The successor is `.local/e1-opening-postgresql-overlap-worker-layout-20261123/`.
The changed sources are `launcher.py` and `worker_control.py` with a new
`test_worker_layout.py`. The remaining fixture sources were copied from
the sealed executable witness. One constant supplies the payload folder
and runtime lookup, and the worker checks the loaded module's origin.
The launcher binds the consumed executable packet, invocation, terminal
receipt, custody, cutover replay and import replay.

The worker emits allowlisted failure stages. Host containment preserves
the typed stage from an exact owned container, and a terminal worker
ends the readiness wait immediately. The staged import tests use the
normal packager source map and an isolated interpreter. Qualified Access
Python also builds the actual staged route with socket creation refused.

The system suite passed 79 tests with one qualified-only skip. The
qualified suite passed 89. Both the isolated worker and a fresh
multiprocessing child loaded the staged module. The sealed import
passed as well. The nonce `f4d89e30476f864db8a04983` remains unused
and needs its own native authority. This changes private proof tooling
and delivery records. Product runtime, scaffold, shared UI, agent
context and accepted ADRs required no changes.
[Verification](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/offline-result.md) ·
[Exact next invocation](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/native-approval-proposal.md).

**Native addendum.** The approved run consumed
`f4d89e30476f864db8a04983`. The first restricted cutover closed and
the worker advanced past its pinned module, runtime identity and
inputs. It exited at `start_roles` before any offers. All four
containers are stopped and retained. The user authorized corrected
successors within the same diagnostic boundary.
[Native result](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/native-outcome.md).

## Review Triage Log

- Medium, repaired. A host-side nonpass after readiness could lose
  the worker's clean role exit evidence. Containment now validates and
  retains both role PIDs, exits and forced-stop flags without copying
  unrelated text. The focused regression first failed.
  [Review regression](../../.local/e1-opening-postgresql-overlap-worker-layout-20261123/offline-review-red.log).
