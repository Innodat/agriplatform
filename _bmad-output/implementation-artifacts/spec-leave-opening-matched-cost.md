---
title: 'Measure matched context SQL cost in an isolated synthetic PostgreSQL fixture'
type: 'chore'
created: '2026-11-24'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-matched-cost-readiness-20261124/qualification.md'
  - '.local/e1-opening-postgresql-overlap-quiet-readiness-20261123/native-outcome.md'
---

<frozen-after-approval reason="user approved one separately bounded isolated calibration">

## Intent

Measure the exact Access context command and the candidate timing projection
at synthetic postmaster process populations 17, 26 and 33. Reuse the pinned
isolated PostgreSQL image and the proven fresh Identity and Access synthetic
seed. Use only unpublished private loopback, at most 24 idle unprivileged
sessions, one independent census connection and one measured connection.
Run 20 alternating command-order pairs at each population with matching
process lifetimes and PostgreSQL status membership around each arm. Verify
actual restricted context and authorization results, preserve timing and
refusals, and apply the declared 1 ms paired p95 cap per population.
Bound measurement to 180 s, owner SQL to 2 s and shutdown to 20 s. Seal and
review one exact one-use run. Preserve prior evidence and reconcile
terminal custody. This is a cost calibration with no browser workload.

</frozen-after-approval>

## Implementation Notes

Private frame is .local/e1-opening-matched-cost-20261124/.
The single authorized native invocation completed all 60 pairs in
3.814 s. The paired p95 added time was 0.782 ms at 17 processes,
1.382 ms at 26, and 1.520 ms at 33. The upper populations exceeded the
approved 1 ms limit. Four stopped resources were independently verified
and retained. The completed calibration did not qualify the projection.
[Result and custody](../../.local/e1-opening-matched-cost-20261124/result.md).

## Review Triage Log

- Added actual post-cutover authentication and plaintext refusal witnesses.
- Made terminal containment independent across owned resources and added
  recovery for an interrupted one-use invocation.
- Replaced opaque membership hashes with replayable raw process lifetimes
  and SQL backend membership.
- Rejected symlinked or incorrectly protected sealed payloads and closed
  both SQL connections at the owner deadline.
