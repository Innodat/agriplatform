# E1-PEOPLE independent review round 1

Reviewed delivery diff: `/tmp/e1-people-review-9h5ez8un.diff`.
All three context-free reviewers ran at coordinator capability. No predecessor review
was reopened. All layers returned before findings were triaged.

## Blind hunter

No supported findings identified after tracing People reads, controlled provisioning,
database protections, Access setup references and runtime packaging.

## Edge-case hunter

Location: `services/people/repository.py:16-22`.
Trigger: statement cancellation succeeds, but transaction rollback stalls past the
outer request deadline. Psycopg cancellation cleanup can extend requests beyond the
three-second total read budget. The reviewer traced installed driver cancellation and
transaction cleanup; its first isolated BEGIN-stall probe returned at two seconds and
did not cover the distinct established-transaction rollback path. A second probe was
aborted at an approval wait. No native fixture was started or changed.

Coordinator verdict: **medium / patch**. Add deadline-triggered dedicated-connection
closure and a focused regression covering the actual cleanup path. No API change.

## Verification-gap reviewer

`services/people/tests/qualify_native.py` asserts receipts, counts, revisions, retries
and rollback but does not read stored `employment_change.actor_id`. A trigger assigning
an unrelated random actor would pass those assertions. Permanent attribution is a
required delivered invariant.

Coordinator verdict: **medium / patch**. Assert the protected executor's stored actor
for relationship creation, period addition and unchanged exact retries. This gap was
filed with test/search evidence and its proposed disposition was accepted.

Each finding has its own row in the spec's Review Triage Log. Both were sent together
to the original implementer for minimal repair. No findings deferred.

## Closure

Both findings are fixed and confirmed closed by their original reviewers. Root reran
the full People suite (113passed), maintained positive native qualifier (41checks),
real-provider HTTP/CLI proof (16checks), frozen packaging and hardened image checks.
Deadline regression observed2failures before the repair and2passes afterward. Stored
history assertions run on actual PostgreSQL. All source-bound final receipts match
current source. No finding deferred. Final custody is stopped with volumes/history retained.
