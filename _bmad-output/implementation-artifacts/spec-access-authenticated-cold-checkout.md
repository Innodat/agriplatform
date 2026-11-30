---
title: 'Ordinary Access authenticated cold checkout'
type: 'chore'
created: '2026-11-20'
status: 'done'
route: 'dispatch'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
review_loop_iteration: 0
context: ['AGENTS.md', '.local/e1-access-checkout-readiness/20261120T072711Z/readiness.md']
---

<frozen-after-approval reason="User authorized preparation and inert verification only">

## Intent

Prepare a source-bound one-shot proof for the gap between authenticated Psycopg return and public SQLAlchemy checkout. Keep the qualified driver, ordinary Access adapter and Leave's 250 ms acquisition hold. Native execution needs separate explicit approval.

## Boundaries & Constraints

The SQL deadline is the earlier of the incoming deadline and start + 2 s. The acquisition cutoff is the earlier of start + 250 ms and SQL deadline minus 200 ms. The same absolute acquisition cutoff covers queue, resolution, connection, first checkout, and public admission. Disposal gets only time remaining on the original SQL deadline. No database, native proof, replay, rollout or production reads in this frame.

Use synthetic direct project hostname db.testref.supabase.co, bare access_runtime and /postgres. Use an exact-name loopback-only fixture resolver with original host preserved for SNI and verify-full, fixture CA plus DNS SAN, GSS disabled, SCRAM-SHA-256 and channel binding disabled. A disposable PostgreSQL wire peer supplies no database or real role grants. Production DNS/address ordering/failover, TLS trust, auth/channel binding, and real backend disappearance stay unverified.

</frozen-after-approval>

## Code Map

- Frame .local/e1-access-cold-checkout/20261120T080130Z/. Create checkout.py and test_checkout.py with the inert acceptance observed failing first. A real pinned SQLAlchemy engine/dialect/pool with inert driver I/O is preferred. checkout.py should expose Checkout and Attempt. Coordinate the integration API with the parent.
- Reuse the R39 dual cutoff guards in services/access/tests/probe_pool_terminal_ownership.py and qualified ownership principles. R39 owns leases after the callback. Give the pre-callback query an exact driver owner and retire it before replacement. Do not use unbounded query cancellation or touch a reused record by identity alone.
- Use original Psycopg bytes from .local/e1-access-b-feasibility/20261116T171821Z/runtime-bundle. The pin catches interruption in connection_async.py wait and may run two five-second waits. Avoid that for the acquisition-only unhanded driver. A narrowly scoped subclass using pinned waiting.wait_async can unwind watchers before the exact driver is closed. Preserve SQLAlchemy dialect initialization including first select pg_catalog.version() and implicit driver BEGIN prelude.
- peer.py provides an isolated TLS wire witness and scripted normal replies. native.py coordinates peer and adapter. partial_launch.py derives from the reviewed initialized-worker launcher with new scope, source binding and strict checkout receipt validation. Preserve containment, approval, nonce and terminal custody. Keep prior sources and receipts intact.

## Tasks & Acceptance

- [x] Given a logged-in driver whose first dialect reply is withheld, when the original cutoff expires, then there is no callback or public handoff, the expired handle is disposed and the pool slot releases by the original deadline. Given a healthy cold engine, then the three phases are ordered and happen before cutoff.
- [x] Given a replacement borrow on the same engine, when an expired-owner action is exercised during that borrow, then no stale mutation reaches it and it completes while the expired driver stays closed. Given public return at or after cutoff, then business work is refused even if a callback ran.
- [x] Given earlier request deadline or time consumed by a preceding phase, then acquisition does not gain time, and cleanup remains inside the original deadline.
- [x] Peer, launcher, receipt verification and review. Claim only release supported by attributed peer EOF and pool bookkeeping. Fail closed on missing, late or contradictory evidence. Preserve source-bound approval and one-shot handling. Verify with focused inert tests and independent BMAD review.
- [x] Update Leave and the factory current record. Issue a fresh nonce and exact bounded proposal only after readiness, with pass/nonpass/inconclusive rules and no automatic follow-up diagnostic.

## Implementation Notes

The requested fresh frame isolates a heavily dirty checkout. Existing user authorization covers preparation. Scope is one verification candidate with no scaffold, shared UI, agent context, runtime, dependency, migration or ADR impact. Documentation impact is limited to evidence and the two requested handoffs. GPT-6.2 Astra selected for implementation and review. Coordinator model selection cannot change mid-turn.

Completion covers inert verification and proposal preparation. The native and production gates remain pending. The read-only source review is scoped to the fresh frame and reviewed launcher delta. GPT-6.2 Astra/High was configured for the checkout and peer implementation slices and all review layers. Preparation and launcher assembly ran on the existing coordinator. No provider routing is inferred. No commit was created because the user asked to stop at the one-shot proposal in the existing dirty checkout.

[Verification and commands](../../.local/e1-access-cold-checkout/20261120T080130Z/verification.md) · [Packet and approval decision](../../.local/e1-access-cold-checkout/20261120T080130Z/native-approval.md).

## Review Triage Log

| Layer | Finding | Verdict and disposition |
| --- | --- | --- |
| Blind | Sentinel stall escaped into pinned cancellation and could open another session | High, patched. The exact owner remains active through bounded sentinel and rollback. Behavioral RED and GREEN cover both stalls. |
| Blind | Mounted packages could differ after the initial hash | High, patched. Check exact dependency bytes before import and recheck retained inventory before start and after evidence. |
| Blind | A common incorrect port and healthy EOF before engine disposal passed receipt | High, patched. Bind port 5432 and order EOF after disposal start. Both mutations failed the original acceptance test. |
| Blind | HSTORE or initial rollback failure was attributed to checkout callback | Medium, patched. Peer records final initial rollback response separately before callback. |
| Edge | Healthy work or rollback could use cleanup reserve and enter stock cancellation | High, patched with the same exact-driver sentinel and rollback ownership change. |
| Edge | Pool-wide count cannot identify a return when unrelated borrowers are active | Medium when generalized. Outside this sequential native cohort. Scope disclosed and exact original pool bound. R39 remains the separate concurrent acquired-lease evidence. |
| Edge | Truncated TLS record at EOF could earn credit | High, patched. Read complete bounded TLS frames before OpenSSL and reject truncated input. |
| Edge | EOF after cutoff and before failed-driver disposal passed | High, patched. Record exact disposal start and require later attributed EOF. |
| Edge | Three internally consistent but wrong fixture ports passed | High, patched. Compare each listener port to 5432 and retain a negative control. |
| Edge | Exhausted replacement budget omitted the affected row | Medium, patched. Preserve a typed attempted row with no I/O observations and no pass credit. |
| Verification | Replacement could use a fresh engine or pool and retain pass credit | High, patched. Exact original engine/pool guard plus receipt cohort, with substitution controls. |
| Verification | Mounted runtime needed before/after source checks | High, patched with worker verification and host custody. |
| Verification | Fixed server port not checked | High, patched with exact endpoint binding and mutation test. |
| Edge and Blind follow-up | Sentinel at the work cutoff could still pass the receipt | High, patched. Require sentinel and successful return strictly before SQL deadline minus 200 ms. Focused reviewer confirmed rejection of equality. |
| Blind follow-up | Stalled rollback lost the first incomplete phase after safe disposal | Medium, patched. Record successful return only after timely public close. Missing return after a successful sentinel reports healthy return. |
| Verification follow-up | No inert regression of the host post-run byte check | Medium, patched. Real supervisor with mocked effects retains the container and refuses credit on post-run drift. Reviewer confirmed the test detects a disabled recheck. |

