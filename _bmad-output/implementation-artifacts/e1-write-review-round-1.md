# E1-WRITE independent review round 1 — 2026-10-28

All three context-free reviewers launched before collection/triage, inheriting the
coordinator capability. No layers skipped. Actual model/effort/usage not exposed.
Input: scoped baseline diff `/tmp/e1-write-implementation-review.diff`; the spec was
excluded from that diff and supplied only to the edge-case layer after path tracing.
Concurrent predecessor work in shared files remains preserved. No staging occurred.

## Blind hunter

Reported repository.py:18 raw database datetime.isoformat() preserves the session
TimeZone offset while Receipt/Record require UTC. A valid Africa/Johannesburg session
therefore breaks create/read/recovery; the generated Pydantic environment reproduces
rejection of +02:00. Normalize serialization/comparison or pin local UTC.

## Edge-case hunter

1. async_transaction_context.py:49–50: real advisory lock_timeout55P03 is caught as
   OperationalError, returning503 outcome_unresolved rather than409 operation_busy.
2. prove_owned_write_packaging.py:5–6: output mkdir precedes target-boundary validation,
   so a rejected external target still causes an out-of-boundary directory write.

## Verification-gap reviewer

1. Broken-verification gap: native replay/race assertions check receipts/statuses,
   but never exact persisted cardinality. A mutation inserting an extra record before
   the replay branch could pass. Patch exact business-row/outcome assertions.
2. Regression gap: only one authenticated account creates operations. A foreign-account
   SELECT test does not catch a primary key omitting account_id. Prove two authorized
   accounts in one organization independently create the same operation ID and recover
   only their receipts.
3. Other finding: a probe with real psycopg LockNotAvailable reproduces unresolved
   classification because it subclasses OperationalError. Add held-lock native evidence.

## Coordinator disposition

All six individual findings are recorded in the spec Review Triage Log. Five repair
groups (the two lock reports share one cause) route to direct patch; none deferred.
Coordinator independently confirmed the exception hierarchy and UTC rejection. The two
verification gaps are accepted with their pre-verified evidence. Packaging ordering is
visible directly in the code. All five groups were repaired. The same three reviewers independently rechecked
their findings and confirmed closure with no supported remaining defect/gap.
`proof-Kcbud1` binds current code:139 tests/50 subtests per generated target,50 native
checks. Final packaging passed13 checks, including the preserved extension. Nothing
deferred. Detailed closure paths and results are in the spec and delivery evidence.
