---
title: 'Isolated partial PostgreSQL connection native proof harness'
type: 'chore'
created: '2026-11-19'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '.local/e1-access-partial-harness/20261119T042152Z/readiness.md'
---

<frozen-after-approval reason="in-scope implementation authorized under normal readiness; native execution requires separate explicit approval">

## Intent

Implement the source-ready three-row synthetic native witness and its portable controls in `.local/e1-access-partial-harness/20261119T042152Z`. Reuse the reviewed R47 owner and selected existing toolchain/image. Prepare a reviewable one-shot native packet; do not execute it. Actual default-driver startup, partial TLS disposal and peer closure remain unproven until a separately approved run.

## Boundaries & Constraints

**Always:** one original250ms acquisition cutoff and SQL2s per row, including synchronous calls/constructor/version/handoff; no renewed budget. All shutdown fits one original20s and earlier SQL deadlines. A prestarted independently owned fixture binds each unique loopback listener, accepted peer, nonce, row and phase. Credit peer EOF only with local explicit finish/caller-close and watcher disposal. Reconcile reaping, IPC, callbacks, buffers and descriptor identities. Safe fixed typed diagnostics; preserve first nonpass. Native launcher must bind exact sources/image/runtime/nonce, atomically consume approval once, independently bound total180s including preflight/evidence/cleanup, and record exit/OOM/forced-stop state. A receipt alone cannot establish acceptance.

**Never:** native execution/import during implementation/tests; real sockets/processes/selectors/SQL/containers in portable checks; database/provider credentials or attachment; build/download/payload duplication/requalification; replay or modify old proofs, qualification or retained runtime; integrate into Access or claim production TLS/GSS/auth, resolver recovery or full checkout. Only inert fakes in portable tests. Native execution stays unapproved.

## I/O & Edge-Case Matrix

| Scenario | Expected behavior |
| --- | --- |
| Fixed plaintext protocol3.0 startup success | Same PGconn, nonblocking1, default AsyncConnection, version30000, take before cutoff; caller close and independent attributed peer EOF before SQL2s. |
| Validated complete startup, responses withheld | Actual poll waits; expire at original cutoff; no wrapper/handoff; local finish and peer EOF before SQL2s. |
| ExactSSLRequest, S, bounded fragmented TLS1.3 ClientHello, response withheld | Independent complete ClientHello triggers timely cancel; no handoff; actual finish, watcher removal and attributed EOF before SQL2s. |
| Partial/oversized/foreign/duplicate/wrong-phase input, early EOF, SQL or unexpected teardown | Reject with fixed error and retain nonpass; no success credit or hidden parsing/buffer growth. |
| Late success/error, stale readiness, failed/late cleanup or parent/fixture interruption | Fence ownership; no late transfer; bounded disposal or explicit incomplete evidence; no false pass. |
| Missing/wrong approval, changed source/image/runtime, used nonce or failed launch | Refuse before native entry; one-use consumed authority never retried; return/exit/elapsed/receipt evidence agree or nonpass. |

</frozen-after-approval>

## Code Map

- `readiness.md`, `design-source.md`, `profile-source.md` in the frame: closed synthetic profile, public APIs, independent source screens and remaining production gaps.
- Copied `partial_connection.py`: reviewed R47 owner, preserve byte identity; old sources/tests never execute or change.
- R45 frame `.local/e1-access-resolver-harness/20261118T170232Z`: launcher/security/custody/receipt pattern as source only; use a new nonce/frame, never old runtime entry/tests.
- R47 driver custody and selected qualified runtime provenance: exact retained image and runtime; no fresh qualification.

## Tasks & Acceptance

- [x] `wire.py` — bounded pure protocol parsers, transcript and identity/phase/closure oracle; ClientHello validates fixed synthetic SNI and TLS1.3 extensions.
- [x] `partial_native.py` — lazy explicit native entry, fixture process, selector adapter and three-row witness; no import-time resources or driver imports.
- [x] `partial_launch.py` — guarded source/approval/nonce/custody launcher using inert injectable adapters for portable tests.
- [x] `test_wire.py`, `test_partial_harness.py` — meaningful acceptance RED before implementation, focused TDD, matrix coverage with inert fakes; retain preimages/logs.
- [x] `verification.md` — exact commands, hashes, traceability and honest RED/GREEN chronology; both system3.12 and selected3.15 current-frame tests.

Given portable checks and all three BMAD reviews pass, the parent binds final packet/proposal. This authorizes no native entry and establishes no native outcome. Parent owns shared docs, custody and usage. Agent edits only new frame implementation/evidence and spec implementation notes; do not edit copied controller.

## Implementation Notes

No intent gaps or irreversible action; dispatch for cross-process ownership/receipt controls. Normal readiness authorizes implementation without another permission checkpoint. Selected GPT-6.2 Sol/High implementation and Astra/High reviews follow retained user choice; routing unknown. Scaffold/shared UI/agent context/accepted ADR impact none; local proof/spec/current documentation only. HEAD/index and inherited work preserved; no commit/push.

## Verification

Run only new-frame inert tests on both interpreters with `-B` (selected `-I -B`); never old test discovery. Compile via in-memory compile/source checks, no native imports. Parent independently checks every matrix row and verifies exact source diff after agent return. Native source remains unexecuted pending explicit packet approval.

## Implementation handoff

Configured implementer GPT-6.2 Sol/High. System Python 3.12.3 and selected Python 3.15.0
each passed 32 current-frame inert cases in 0.010 s and 0.024 s. Both compiled six
sources in memory. [Verification, RED chronology and source hashes](../../.local/e1-access-partial-harness/20261119T042152Z/verification.md).
Attributable usage, provider routing, human time and billing are unavailable in this
handoff. The parent owns BMAD verification, review and final packet binding. Actual
native wire, driver, kernel and launcher operations require separate explicit approval.

Parent acceptance audit:32 current-frame inert tests passed on both interpreters. Source reviewed across protocol, row/fixture ownership, selector and guarded launcher; every matrix row has executed portable coverage. Actual native mechanisms remain unproved. Independent review open; no approval exists.

## Review Triage Log

- PN-B1 — medium / patch — Shared fixture earliest SQL deadline is not carried into later row admission, leaving no legal cleanup time.
- PN-B2 — medium / patch — Ledger/host verifier accept impossible startup9 and ClientHello10 byte witnesses; fixed startup100/minimum hello94 must agree.
- PN-B3 — medium / patch — Driver adapter witness errors become generic owner outcome and lose first fault.
- PN-E1 — medium / patch — TLS1.3 version with no TLS1.3 cipher suite is accepted as eligible ClientHello.
- PN-E2 — medium / patch — Socket identity witness error is lost at PartialConnection adapter boundary; same root PN-B3.
- PN-E3 — medium / patch — Identical cumulative watcher counts for all rows credit new activity that never occurred.
- PN-E4 — medium / patch — Presence of row.cleanup_nonpass or fixture.first_nonpass does not veto acceptance/removal.
- PN-E5 — medium / patch — Empty/malformed/reversed Docker StartedAt/FinishedAt accepted for an exited passing fixture.
- PN-E6 — medium / patch — Generic control input reads open before regular-file check; wrong-type CLI input such as FIFO may block before budget check. Fixed retained provenance remains immutable; harden the shared reader without touching it.
- PN-E7 — medium / patch — Nonfinite JSON constants survive decoding, then persistence raises repeatedly before reconciliation. Reject before checkpoint.
- PN-E8 — medium / patch — PID1 SIGTERM handler installed after inventory/driver import; setup stop can be ignored and acquisition starts.
- PN-V1 — medium / patch — Preverified: TcpFixture.flush can become no-op with32 tests still green; add actual fixture-method inert short/blocked-write coverage.
- PN-V2 — medium / patch — Preverified: removal of all ParameterStatus frames leaves32 tests green; independently decode/check complete response.
- PN-V3 — medium / patch — Preverified: image-drift test replaces verifier; actual ID/digest/layers/platform/user checks lack inert execution.
- PN-V4 — medium / patch — Contradictory nested cleanup/failure fields still permit pass/removal; same root PN-E4.
- PN-V5 — medium / patch — Final control unregister failure overwrites earlier shutdown error and omits deadline/cleanup evidence.
- PN-P1 — medium / patch — Inert first pollOK healthy case takes at10.02 then is rejected for no reader/watcher; matrix does not require a wait on healthy success.

All three review layers returned before triage.17 findings across15 roots,0 deferred. Private guards/oracles/tests are direct corrections under unchanged frozen intent; no public production surface or new native authority.

Repair closure review: all three layers returned before triage.

- PN-B4 — medium / patch — Refused next-row admission is attributed to previous completed row; preserve completed outcome and record matrix/next admission failure.
- PN-B5 — medium / patch — Healthy owner-finish timestamps and partial caller-close-return timestamps contradict ownership but are accepted for pass/removal.
- PN-E9 — medium / patch — Same demonstrated ownership-contradiction root as PN-B5.
- PN-E10 — medium / patch — Typed finish cleanup error overrides earlier owner pollFAILED initiating failure through adapter_nonpass.
- PN-E11 — medium / patch — Same demonstrated next-admission attribution root as PN-B4.
- PN-V6 — medium / patch — Preverified: digest test covers malformed string but not valid list missing pinned digest; membership comparison can be removed undetected.
- PN-V7 — medium / patch — Preverified: last pre-spawn stop guard after descriptor enumeration unexercised; drive real fork_fixture with inert endpoints/process API.

Seven findings across5 repair roots,0 deferred. Source tracing confirms attribution overwrite and missing mutual-exclusion checks; verification gaps accepted as filed.

Final closure:53 parent cases pass on both interpreters, three review layers report no remaining findings;24 findings patched across20 roots,0 deferred. Source-bound packet/proposal and static source-layout checks complete. Explicit native approval remains absent; no native entry, earlier proof or qualification replay. See local parent-completion.md, parent-final-verification.json, review-closure.json and native-approval.md. HEAD/index preserved, no commit.
