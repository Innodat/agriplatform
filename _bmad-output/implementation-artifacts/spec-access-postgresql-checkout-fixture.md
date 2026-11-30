---
title: 'PostgreSQL witness for an expired ordinary Access checkout'
type: 'chore'
created: '2026-11-22'
status: 'done'
route: 'dispatch'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
review_loop_iteration: 0
context: ['AGENTS.md', 'services/access/docs/testing/ordinary-checkout-postgresql-witness.md']
---

<frozen-after-approval reason="Leave continuation authorizes inert implementation. Native execution requires explicit separate approval.">

## Intent

Prepare a one-shot fixture that can establish whether PostgreSQL ends the identified open transaction when an authenticated cold Access checkout expires during the first dialect query. Keep the qualified driver, the original checkout owner and Leave's 250 ms acquisition hold.

## Boundaries & Constraints

Follow the existing PostgreSQL witness design for timing, identity and pass criteria. Keep the original 2 s SQL deadline, 200 ms disposal reserve, 20 s service shutdown ceiling and whole-attempt supervision. Use an isolated disposable same-host PostgreSQL 17 instance, a fixed byte relay, a direct already-connected same-role observer and synthetic data. Prepare and verify with in-memory transports and simulated host operations. Each native command that starts a fixture or enters the database requires the later approved one-shot. Keep earlier resources, source, receipts and nonces intact.

</frozen-after-approval>

## Code Map

- Create the fixture in the fresh directory `.local/e1-access-pg-checkout-fixture/20261122T060000Z/`. Limit tests and implementation to this proof. The current adapter and product workload are unchanged.
- The handoff design links the tested phase rules in `.local/e1-access-pg-checkout-design/20261120T145220Z/`. Use a fresh post-read, identity-bound observation for each armed downstream decision. Retain solely typed diagnostics and safe selected receipt fields.
- Reuse the original `checkout.py`, qualified packages, certificate, selected fixture hostname and client connection options from `.local/e1-access-cold-checkout/20261120T080130Z/`. Its native and launcher sources show allowed environment, package checks, exact nonce/approval, single-use, bounded cleanup, failed-resource custody and evidence validation.
- PostgreSQL runtime identity and prior local bootstrap evidence are in `.local/e1-access-b6/20261118T150600Z/provider-before.json` and `platform/deployment/ENV_POSTGRES_BOOTSTRAP_EVIDENCE.md`. Use a fresh non-root disposable DB listening only on loopback 5433 with its own initdb, TLS and restricted access_runtime login. Bind the worker to that container's isolated network namespace and use 5432 for its relay. Preserve the production-like client name and end-to-end verify-full/SCRAM settings. Bound the two containers, tmpfs, database connections, output, wall time and graceful shutdown. Inspect exact owned identities and terminal states before successful removal. A nonpass retains only the exact stopped resources needed by investigation.

## Tasks & Acceptance

- [x] `relay.py` and its tests. Given a pending read begun before arming, when encrypted bytes arrive, then a fresh observation governs that same buffer. Reproduce the failure first. Check partial BEGIN replies, version hold, bounded size, deadline equality, late observation, same-event-loop final write guard, independent upstream and bounded EOF half-close. Fail closed on transport errors.
- [x] `observer.py` and its tests. Given a driver and relay binding, when an autocommit query completes, then only the exact role/database/label/PID/start/endpoint and open transaction authorize a decision. Prove repeated fresh PID-only queries after EOF can distinguish absence from identity change, query failure, or a slow/late observation. Bound observer I/O including cancellation and disposal.
- [x] Matrix and receipt. Given healthy, withheld and original-pool replacement rows, when the matrix runs, then the worker checks and the host validates ordered positive stall evidence, exact disposal, causally propagated caller EOF, successful absence before teardown and safe replacement within the inherited deadline. Retain the first incomplete phase and safe failure evidence. Exercise the actual orchestration and receipt with inert equivalents, including failure controls.
- [x] One-shot packet and host launcher. Given sealed inputs and an unused nonce, then only the exact approved invocation can reach the selected image pair, bootstrap and matrix. Verify source bytes, exact command, isolated resources, terminal custody, strict receipt validation and prevention of replay with inert tests. Issue a reviewable packet and approval proposal once verified. Do not authorize it.
- [x] Coordinator independently checks relevant suites on system and qualified Python, records reviews, updates Leave and D00 records and captures the usage segment.

## Implementation Notes

The fresh proof directory isolates earlier work in the shared dirty checkout. No change to scaffold, shared UI, agent context, accepted ADRs, migration, runtime service or deployment. Documentation impact is limited to the proof, Leave handoffs and factory study. Delegated implementation uses the configured Sol High dispatch setting. Coordinator owns the final packet validation, review and handoff.

## Review Triage Log

| Layer | Disposition and reason |
| --- | --- |
| Blind, healthy TLS shutdown | High. A healthy relay can receive final server bytes after the caller sends EOF. The reproduced event ordering rejected confirmed upstream propagation. Repair the unarmed shutdown path. |
| Blind, database setup diagnostics | Medium. The single-user SQL error control leaves only a generic exit and the diagnostic is in tmpfs. Preserve a fixed phase and keep raw diagnostics private. |
| Edge, nonce durability | High. The first receipt root needs a parent-directory sync for crash durability before native effects. |
| Edge, failed custody checkpoint | High. A checkpoint failure inside retention can interrupt containment of the other container. Continue bounded shutdown and report unavailable custody. |
| Edge, late final checkpoint | High. The final write and sync can overrun the deadline after the previous pass check. Bound publication and invalidate a late candidate. |
| Edge, termination | High. SIGTERM bypassed the launcher's normal containment path. Route interruption into the reserved cleanup interval and preserve uncertain mutation state. |
| Edge, partial assembly | Medium. A failed seal could strand partial files at names required by a later seal. Recover from partial preparation while preserving prior sealed candidates. |
| Edge, accepted writer | Medium. Cancellation before the upstream coroutine starts bypasses its abort handler. Keep the accepted writer under fixture ownership until transfer. |
| Edge, transport failure | Medium. The opposite pump could forward bytes after a known relay failure. Stop further traffic on first failure and preserve the first phase. |
| Edge, positive stall receipt | High. The worker checked the second observation, but the host could verify only its timestamps. Bind the settled state, version comparison, backend and transaction to the confirmation. |
| Edge, plan-read diagnostic | Medium. Pre-binding failure with no nonce or source map lost even its safe phase. Preserve a specifically identified unbound diagnostic with zero proof credit. |
| Edge, concurrent changes to staged source | Medium for accidental replacement of the path during use. Bind ordinary source consumption to the attempt and document the trusted local operator and qualified bundle custody. Protecting against a malicious process running under the same OS account is outside this local proof. |
| Verification, launcher approval | High verification gap. The helper had coverage, but a change bypassing it at the CLI entry would have passed. Exercise a mismatched approval through main and check effects. |
| Verification, direct observer | High verification gap. An in-memory change sending the observer to the unopened relay passed all existing matrix/transport suites. Exercise actual worker orchestration with inert IO. |
| Verification, active query | High verification gap. Removing the settled-state test in a mutation left 27 cases green. Exercise an active version query against the real relay. |
| Verification, early EOF | High verification gap. Removing the disposal-to-EOF order check left 27 cases green. Exercise an impossible receipt through the actual host path. |

### First repair and closure checks

The coordinator ran all 46 tests on each interpreter and rechecked the new packet and runtime inventory. The blind reviewer closed both reports, including the original EOF interleaving. The verification reviewer confirmed by mutation that the repaired tests detect the wrong observer port, premature stall confirmation and EOF before driver disposal. The edge reviewer confirmed the bounded assembly, direct database bootstrap copy, receipt details, nonce durability and ordinary containment changes. Host and worker source and retained runtime custody assume a trusted local operator and a single writer. Three remaining points went back for focused repair.

| Closure item | Disposition |
| --- | --- |
| Approval mismatch control | High verification gap. The test's expired wall-clock window hid a removed hash-binding check. Fix the time inside the window, isolate the mismatched digest and prove the valid path reaches the intended boundary. |
| First signal during recovery entry | High. A first SIGTERM after an ordinary failure but before recovery was marked active could interrupt both stops. Exercise this delivery point and preserve custody under interruption. |
| Approval clock conversion | Medium. Parsing or preemption between the UTC sample and the monotonic anchor could extend the window. Anchor monotonic time first and consume elapsed verification time. |

### Final disposition

All three review layers closed their findings. The final approval test froze the clock inside the valid window, admitted the matching control to source verification, and rejected a hash mismatch before reserving a nonce. Bypassing the binding failed the test. The launcher now measures approval parsing against the original wall window. Its failure handler enters containment before recovery and an outer handler covers interruption at the handoff. The two focused time and signal cases passed. The edge reviewer checked the outer handoff path by inspection.

The coordinator observed 48 tests pass on each of system Python 3.12.3 and qualified Python 3.15.0, verified the exact command, all 23 source entries and the retained 5,429-entry runtime inventory. The qualified checkout-owner suite passed 12 earlier in this segment and the owner bytes still match. The two earlier unapproved candidates and their receipts remain archived. The final nonce is unused. Native execution, real backend disappearance and Leave performance remain pending. Prior local evidence and unrelated working-tree edits remain in place. [Verified candidate](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/verification.md) · [Proposal](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-approval-proposal.md).

The marker report at 06:37 UTC identified a configuration discrepancy. Context-free independent reviewers used the project subagent default. An additional final review at the observed coordinator setting of GPT-6.2 Astra/xhigh is in progress. The first usage snapshot is preserved and excludes this follow-up.

### Final independent review at coordinator capability

The interrupted review was resumed on the identical diff (SHA-256 `8cacefba0d14a528314c76fc5678000e756f1d3303f0309e092de4d27e12ff9a`) with three context-free GPT-6.2 Astra/xhigh reviewers. All three returned. The following are the additional findings on the unapproved candidate.

| Layer | Verified finding and disposition |
| --- | --- |
| Blind | Medium. In-memory server EOF during unarmed login left the caller waiting for the cutoff. Propagate the EOF promptly or fail the transport while preserving ordinary trailing TLS data. |
| Blind | Medium. A stalled connector returned an expired checkout before login, and the matrix nevertheless reported a binding failure. Use the completed milestones to identify the first incomplete phase. |
| Edge | Medium. Independently traced the same misattribution of a login timeout. Repair with the blind review's login-phase control. |
| Edge | Medium. An inaccessible Docker data root silently omitted its filesystem from the disk check. The selected host root is accessible. Reject inability to observe that root during preflight. |
| Verification | High verification gap. A mutation classifying every non-BEGIN statement as the version query passed 44 tests. Exercise the actual SQL CASE expression on exact and unrelated inputs. |
| Verification | High verification gap. The suite failed to detect a final stdout publisher returning without writing. Exercise the CLI's successful output and durable invalidation at a late or failed write. |
| Verification | Medium verification gap. A mutation raising the cumulative relay limit to 4 GiB passed 44 tests. Verify the two direction limits at 256 KiB and one byte over. |


The final blind and edge reviewers confirmed the server-first EOF, login-phase and Docker filesystem fixes. The verification reviewer confirmed the SQL classification and both cumulative byte ceilings. Its last remaining case was a complete stdout write returning after the deadline. The unchanged publisher rejected it, and removing only its final clock check caused the test to fail. All three layers closed their findings on the sealed source. Hard termination or blocked storage can still leave custody unresolved. Acceptance requires both timely successful exit and matching durable evidence.

The final candidate is `e94937330e34ed629d8fc61a`. The coordinator ran 62 tests on each interpreter and independently rechecked the packet, command, 23 source entries, 5,429 runtime entries and absence of a native approval or execution receipt. The current packet supersedes three unused candidates. [Final custody](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/coordinator-closure.json) · [One-shot decision](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-approval-proposal.md).


### Approved native execution — 2026-11-22

One approved invocation consumed nonce `e94937330e34ed629d8fc61a` and exited 1 at `database_ready`. The selected PostgreSQL image's BusyBox 1.37.0 checksum command rejected the GNU long-option invocation in the private-copy wrapper. The test exercising that wrapper had used GNU coreutils 9.4 on the host. The copy guard stopped before executing bootstrap. Independent inventory found only the stopped database container. Its exit was 1 with no OOM, restart or observed forced stop. The worker and checkout matrix were never entered. [Native reconciliation](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-receipts/e94937330e34ed629d8fc61a/native-reconciliation.json) · [Bootstrap log](../../.local/e1-access-pg-checkout-fixture/20261122T060000Z/native-receipts/e94937330e34ed629d8fc61a/bootstrap.log).

Keep the approved command, packet and source bytes in custody. The next preparation can verify the short checksum options with the selected CLI contract and exercise both matching and changed private copies. A successor needs a fresh source binding, nonce and explicit native approval. Leave acquisition stays held at 250 ms.

The follow-up verified the checksum applet from the stopped fixture and sealed a separate successor for approval. [Portability follow-up](spec-access-postgresql-checksum-portability.md).
