---
title: 'Leave E1 managed People migration role verification'
type: 'bugfix'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/docs/development/migration-verification.md'
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Allow the unpublished People migration successor to run under the managed
PostgreSQL role graph reproduced for the Leave pilot. The published
People package rolls back because it sees the unavoidable provider
creator membership. Preserve the existing one-edge role shape and
require the exact provider-created admin-only edge and the exact
managed migrator edge for the hosted shape. Other edges, flags and
grantors must still fail before People object changes. Preserve
revision ancestry, schema SQL, scope and grants. Observe the packaged
failure before applying the candidate and verify genuine restricted
migration success, repeat and managed-graph denials in isolation.
Production role preparation and registry publication retain their
existing authority.

</frozen-after-approval>

## Implementation Notes

Use the exact frozen People migration as the candidate source.
The source-only candidate and private fixture receipts live in
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/managed-administrator-qualification-20261126/`.
The published package RED rolled back from the real nonsuperuser
managed grant shape. Its isolated control reached `0002_employment`
with the same package after removing the provider edge. Preserve
the published and local prior proofs under their original digests.

The verified successor source was applied to
`services/people/migrations/versions/0002_employment.py`. The source
audit confirms identical revision ancestry and schema operations after
the guard. The prior build runner produced the new People-only local
image `sha256:852bb58bbc5c2a02c784608225b5c0939afdd9cf7708285e8f59979adbd4d95d`
under the standing build-only authority. The exact image passed managed
upgrade and repeat plus a fresh canonical upgrade, and rejected three
unsafe membership graphs with no People tables or ledger. The qualified
fixture disposed of seven owned containers. The existing SSH route timed
out. Supabase's read-only management endpoint verified the full provider
profile and extension availability in a read-only transaction.
[Source audit](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/managed-administrator-qualification-20261126/migration-source-integrity.json) ·
[Image qualification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/managed-administrator-qualification-20261126/0938d0e1b692b2d692b91d784e59f57f/result.json).

Impact decisions for scaffold, shared UI, agent context and ADRs retain
the existing owner role policy and templates. People documentation and
the controlled Leave handoff now describe the supported managed graph.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| The source-overlay control did not reach invalid two-row graphs. | Medium, patched in the exact-image fixture. A changed SET bit and a wrong grantor each failed with the graph still two rows. |
| The prior one-row proof ran the original image. | Medium, patched. The rebuilt image advanced a separate fresh canonical database to `0002_employment`. |
| Production inventory omitted the provider grantor's role attributes. | Medium, verified through the live read-only catalog. The fixed flag tuples matched both production roles. |
