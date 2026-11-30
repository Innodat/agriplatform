---
title: 'Preserve the isolated PostgreSQL owner checkpoint and runtime guard witnesses'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-postgresql-overlap-qualification-20261123/native-outcome.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Prepare the offline successor to the spent Access PostgreSQL overlap
packet. Emit the verified Identity and Access owner and migration checkpoint
before the restricted runtime guard. Make the failed guard predicate
observable without exporting credentials, identifiers outside the synthetic
fixture, or raw SQL. Count setup client backends in the isolated fixture
database and preserve independent HBA, role and sentinel checks. Qualify
both cutovers and receipt custody offline before sealing the exact successor
packet. A native invocation needs fresh authorization.

Preserve the prior nonpasses and unclassified warmup Save. Keep the 250 ms
hold, production pooling deferral, and pause on unchanged ordinary repeats.
Both-scale ordinary qualification and D3 remain open.

</frozen-after-approval>

## Implementation Notes

The new private frame is `.local/e1-opening-postgresql-overlap-seed-witness-20261123/`.
Reuse the last sealed launcher, fixed provider, dedicated adapter,
PostgreSQL log join, workload schedule and resource bounds. Only the
seed diagnostic and host receipt path need behavioral changes.

Offline verification passed 55 qualified and 46 system checks.
The exact successor is sealed for nonce `b6fe5db46dc9d03dfb641428` and
awaits fresh authority. The predecessor packet, receipts and custody
remain available. The product runtime, scaffold, shared UI, agent context
and accepted ADRs required no edits.
[Result](../../.local/e1-opening-postgresql-overlap-seed-witness-20261123/offline-result.md) ·
[Authority](../../.local/e1-opening-postgresql-overlap-seed-witness-20261123/native-approval-proposal.md).

**Native addendum.** Authorized nonce `b6fe5db46dc9d03dfb641428`
was consumed. The owner checkpoint, membership `1`, restricted guard and
both projection checks passed. The run stopped at the direct Identity
read assertion. Both containers are independently confirmed stopped and
retained. [Native outcome](../../.local/e1-opening-postgresql-overlap-seed-witness-20261123/native-outcome.md).

## Review Triage Log

- High, repaired. PostgreSQL 17 hides backend type on other roles'
  activity rows from a restricted caller. The guard now refuses known
  client backends and unclassified setup-role rows in the fixture database.
  The masking regression went red before the repair.
- Medium, repaired. The first offline tests missed the changed host
  admission path for both cutovers. Paired tests now drive that path
  with the two logging modes, membership drift and missing disconnect.
- Documentation clarified. Typed setup observations contain only safe
  fields. The existing private PostgreSQL log retains fixture statement
  text when statement durations are enabled.
