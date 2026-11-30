---
title: 'Isolated system-resolver ownership proof harness'
type: 'chore'
created: '2026-11-18'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - '.local/e1-access-resolver-fixture-design/20261118T164858Z/design.md'
---

<frozen-after-approval reason="human-owned intent; next implementation authorized under normal readiness">

## Intent

Implement the proof-only resolver harness described by R44 in `.local/e1-access-resolver-harness/20261118T170232Z`. R43 remains
unchanged. Deliver runnable guarded native code plus meaningful portable acceptance
coverage and review, then prepare a concrete native approval packet. The user has
explicitly directed continuation through authorized implementation; do not stop at
planning or ask for separate implementation permission. Native execution is not approved.

## Boundaries & Constraints

**Always:** preserve 250 ms acquisition from original SQL start, original SQL 2 s and
shutdown 20 s, bounded complete resource disposal and independent helper progress.
Use the retained BMAD snapshot. Use frozen per-generation synthetic target identities,
closed names, exact selected Python/carrier, one pidfd reaper and complete receipts.
Implement standard-library-only code. Observe behavioral RED before implementing each
new proof contract and run portable verification using doubles, with no real network,
process creation, signal, resolver, Docker mutation, SQL or application imports.

**Never:** replay R43 or earlier native proofs, old windows or toolchain qualification;
modify any old frame/runtime bundle/application or generated owner; change production
contracts, dependencies, accepted ADRs or configuration; run the native preflight or
matrix. Native approval must be sought only after source/tests/review/launch packet are
concrete. Do not treat a synthetic test as actual Linux permission or latency evidence.

## I/O & Edge-Case Matrix

| Given | When | Then |
| --- | --- | --- |
| Closed nonce targets and original clocks | Admit/mutate/reuse/misattribute a lookup | Frozen matching target/sequence only; consume each generation once; reject foreign or late DNS/result events without renewing deadlines. |
| Partial/invalid/oversized IPC or DNS, retries and bounded queues | Incremental read/write, parse or backpressure | Bound before allocation; no blocking parent operation; withhold every blocked A/AAAA retry; preserve healthy truth and ordered duplicate projection. |
| Two ready helpers, one actually witnessed withheld lookup | Other helper returns or first expires | Independent matching progress before its own cutoff with observed overlap; fence before signal; complete timely reap/channel/pidfd/selector disposal or a permanent failed witness. |
| Missing/denied process operation or competing reaper | Preflight or reap | Refuse; no fallback signaling, thread watcher, privilege widening or fabricated success. |
| Separate two-live shutdown cohort, then closed admission | Shutdown or later reply/admission | Reject new work/replies; retain earlier SQL deadline and common20s bound; independently dispose both live helpers. |
| Closed packet, exact image/runtime/source, absent approval or timeout | Launch attempt/supervision | Reject missing approval, drift, unsafe options or repeat nonce; native code is inert on import; forced termination remains a nonpass with exact-container cleanup only. |

</frozen-after-approval>

## Code Map

- `.local/e1-access-resolver-fixture-design/20261118T164858Z/design.md`: authoritative
  bounded design, nine incorporated planning corrections and native evidence limits.
- `.local/e1-access-resolver-controls/20261118T161044Z/resolver_controls.py`: copy
  prospectively and extend per-lease target identity; never edit/replay old files.
- `services/access/deployment/Dockerfile`: exact carrier and runtime/UID selection.
- `.local/e1-access-b-feasibility/20261116T171821Z/runtime-bundle`: retained qualified
  runtime read-only; native custody guards compare provenance inventory without replay.
- `tools/codex_usage.py`: existing metadata-only begin/report, coordinator-owned.

## Tasks & Acceptance

- [x] `.local/e1-access-resolver-harness/20261118T170232Z/resolver_controls.py` and `wire.py`: prospective controller and bounded
  native IPC/result/DNS codecs with immutable per-generation mapping.
- [x] `.local/e1-access-resolver-harness/20261118T170232Z/resolver_native.py`: inert-on-import child responder/helper entry,
  posix_spawn/pidfd owner, selector-driven nonblocking transport, actual preflight,
  reference, cohort A healthy/reuse/withheld/overlap/expiry, cohort B two-live shutdown,
  complete resource reconciliation and source-bound result writing.
- [x] `.local/e1-access-resolver-harness/20261118T170232Z/resolver_launch.py`: approval/identity/nonce/limits guard and one guarded
  Docker launch/supervision; no pull/build/provider/SQL or unscoped cleanup. Prepare
  packet/command as data without execution. Record exact native nonpass/cleanup paths.
- [x] `.local/e1-access-resolver-harness/20261118T170232Z/test_resolver_harness.py` (additional focused test modules allowed):
  meaningful portable RED then GREEN across every matrix row using fake I/O/OS/clock.
  Retain commands/logs/requirement traceability; no sockets/spawn/resolver in tests.
- [x] `.local/e1-access-resolver-harness/20261118T170232Z/verification.md`: commands/results, native non-execution, limitations,
  review repairs and exact source identities. Parent owns current docs/usage/custody.

Given the prepared harness, when portable verification and independent reviews finish,
then only portable/source readiness is claimed and a concrete source-bound native
approval packet remains pending explicit approval. No actual native acceptance inferred.

## Implementation Notes

- Coordinator created the spec from R44 and user's explicit next instruction. Existing
  dirty work is inherited and scoped; preserved without staging unrelated files.
- Retained dispatch setting is Sol High; applicable prior user selection chooses
  GPT-6.2 Sol/High implementation and GPT-6.2 Astra/High reviews. Provider routing unknown.
- Read-only image inspection confirms local amd64 carrier image
  `sha256:febd0be41adb897a0ab8f1f1c693d8912669ea60c4940e076e9946b60e210ef0`
  with the exact Dockerfile repo digest. No container or native execution occurred.
- Impact decisions: scaffold none (isolated proof), shared UI none, agent context none,
  documentation current handoff/Access/factory and this proof spec, accepted ADR none.

- Source readiness corrected the proposed runtime bind: retained host Python directories
  and executable are0700/UID1002, inaccessible to65532; their modes/bytes remain untouched.
  Read-only archive comparison confirms the retained Access image
  `sha256:5c885a60c1ab3068753fcb132820b634a4bc2bdcffaab376ed4fb53dd7244d03`
  has all4155 identical selected Python entries under `/opt/python`, owned/readable by
 65532, and the exact four selected carrier layers/NSS. Reuse that existing image and
  `/opt/python/bin/python3.15`; no runtime bind, new payload copy/build or qualification
  replay. See the frame's `access-image-runtime-custody.json` and carrier NSS receipt.
- Read-only selected carrier NSS extraction preserved all categories except the one
  hosts line. Sandbox initially denied image archive access; read-only escalation
  succeeded. Source-capture failures/corrections are retained as D00 study overhead.

## Review Triage Log

- BH1 — medium / patch — resolver_launch.py:460,477: Receipt ENOSPC/OSError can interrupt checkpoint before reconcile/kill, leaving the exact owned container running. Cleanup must proceed when evidence writes fail.
- BH2 — medium / patch — resolver_native.py:971: ResolverUnavailable from time consumed between recorded start and admit is omitted by native_result; it bypasses first_nonpass/abort/reconcile and JSON.
- BH3 — medium / patch — wire.py:174: Joining DNS labels allows a literal dot within a label to alias a closed configured name; compare exact wire-label boundaries.
- BH4 — medium / patch — resolver_launch.py:226: Whole-file hashlib reads can consume approved window without intermediate checks; bounded chunks and deadline checks are needed for inventory/executable hashing.
- VG1 — medium / patch — test_resolver_launch.py:266: Preverified broken-verification gap: direct verify_sources tests cannot detect prelaunch checks moving after native execution. Exercise run with inert Docker and source drift.
- VG2 — medium / patch — test_resolver_harness.py:258,423: Preverified regression gap: UDP branch is bypassed by fixture/simulation tests; assert exact healthy bytes and blocked UDP no-send/receipts through actual DnsResponder.request.
- VG3 — medium / patch — resolver_launch.py:485: Preverified regression gap: unacknowledged daemon start branch lacks actual recovery test; verify exact-ID force removal and absence with inert adapter.
- VG4 — medium / patch — resolver_native.py:757,971: Same admission-refusal escape as BH2, independently verified by missing exception handler.
- VG5 — medium / patch — resolver_launch.py:460,477: Same receipt-write interruption as BH1, independently verified by checkpoint control flow.
- EC1 — medium / patch — resolver_launch.py:457-477: Same receipt-write cleanup interruption as BH1; reviewer reproduced with inert adapter.
- EC2 — medium / patch — resolver_native.py:599-654: Ledger retains completed generation after helper reuse and accepts its late query before old cutoff; require current generation per helper and preserve prior observations only as history.
- EC3 — medium / patch — wire.py:163-178: Same wire-label boundary alias as BH3; malformed packet is directly reachable at the parser contract.
- EC4 — medium / patch — resolver_native.py:464-485: Finish is prioritized over ready DNS input and ignores partial client state, allowing a passing close receipt that silently drops already pending queries. Refuse or reconcile pending input before pass closure.
- EC5 — medium / patch — resolver_launch.py:214-233: os.walk defaults to swallowing enumeration errors; an unreadable extra directory can hide outside-manifest files. Raising onerror must prevent an inventory pass.
- EC6 — medium / patch — resolver_native.py:1007-1013: Child startup exceptions return1 without safe operation/errno, so actual bind ineligibility cannot be attributed. Propagate bounded typed safe failure evidence through owned child path.
- EC7 — medium / patch — resolver_launch.py:451-456,531-552: A delayed final persistence has no post-write clock check and may retain/return pass beyond180s. Final returned/retained outcome must be nonpass on delayed evidence completion.

All three configured review layers ran before triage.16 findings map to12 repair roots; none deferred. Preserve the initial source/diff/packet capsule in `review-round-1/`. Existing native/qualification evidence remains closed.

### Repair closure round2

- BHC1 — medium / patch — resolver_launch.py:482: Ordinary success removes stopped fixture after terminal/log persistence fails, destroying the only durable native output. Require saved evidence before normal removal; preserve emergency exact-ID termination.
- BHC2 — medium / patch — resolver_native.py:433: Selector registration errors inherit successful bind/listen phase; record exact registration phase rather than reporting a denied bind.
- VGC1 — medium / patch — resolver_launch.py:482: Same ordinary-removal/evidence-loss regression as BHC1, reproduced through inert adapter; retain stopped failed fixture.
- ECC1 — medium / patch — resolver_launch.py:480-483: Same ordinary-removal/evidence-loss regression as BHC1.
- ECC2 — medium / patch — resolver_native.py:504-512: Clean TCP EOF with empty frame is rejected as outstanding DNS work. Consume clean EOF before distinguishing actual unread input/partial response.
- ECC3 — medium / patch — resolver_native.py:425-439: Same phase-attribution regression as BHC2; successful bind followed by selector ENOSPC must name registration.
- ECC4 — medium / patch — resolver_launch.py:580-607: If a late pass is already published and subsequent storage is read-only, correction/invalidation fail leaving canonical pass. Stage evidence and check elapsed before publishing the passing receipt.

All three closure layers returned. Parent49 passes on both interpreters;7 closure findings form4 repair roots. No native execution or deferral. Pre-repair source/diff retained in review-round-2.

### Publication repair closure round3

- BHC3 — medium / patch — resolver_launch.py:612: Late atomic publication followed by corrective-write ENOSPC returns nonpass but leaves canonical pass; prior best-effort exact-pass invalidation was lost.
- VGC2 — medium / patch — resolver_launch.py:594: Same publication-time ENOSPC repair regression as BHC3. Existing test covers slow staging, not post-publication clock overrun.

All four previous repairs are independently confirmed. One publication-time regression remains; retain source/preimages. Native acceptance requires outer return/exit and independent elapsed/receipt reconciliation; a blocked kernel operation cannot be preempted, and immutable storage may prevent corrective evidence writes.

### Final closure

- Blind Hunter confirms publication-time exact-byte invalidation, EROFS reporting and
  foreign-packet preservation; no supported repair regression remains.
- Verification Gap confirms all assigned gaps/repairs have executed portable coverage
  on both interpreters; no supported repair regression remains.
- Edge Case Hunter confirms earlier closures and raises one conditional second-writer
  replacement between invalidation read and unlink. Verdict **false / reject** for
  this supported execution: one private0700 attempt directory, atomic single-use nonce,
  synchronous sole receipt writer, and no supported competing writer. An injected
  external same-user replacement is outside that ownership contract; no reachable
  supported caller supplies it. Preserve this reasoning, not an unverified safety claim.
-26 reported items:25 patched findings across17 roots;1 conditional finding rejected
  on the concrete ownership contract; zero deferred items. All configured review
  layers complete. No native preflight/execution, SQL or qualification replay.
- Parent final full focused suite:54 passing tests on system Python3.12 and retained
  selected Python3.15. Exact final logs are parent-complete-system.log and
  parent-complete-selected.log. Kernel-blocked filesystem publication cannot be
  preempted; native acceptance requires returned status/exit, independent elapsed
  observation and receipt/source/nonce reconciliation together, never receipt alone.

## Completion observation

One normal metadata report: `.local/factory-usage/reports/cd910f74dc07b9810a847264.json`,285requests/5linked sessions (all5 expose usage),
1unlinked window session unattributed. Configured root6.1Sol/High, implementer6.2Sol/High,
reviewers6.2Astra/High; provider routing unverified. Source marker through
2026-11-18T17:52:32.891024+00:00; initial setup and post-snapshot recording/audit/final excluded.
No sums/whole-story/billing/human-time/savings inference. Native packet
`78d9d9266a84bfc7b0973983093811509d07e3eb86db6294b808132fbe172bcd` is ready for explicit execution approval; none exists.
Local proof source/evidence remain intentionally ignored; no unrelated staging or
commit is made, preserving inherited HEAD/index and shared dirty history.

## Approved native follow-through — R46,2026-11-19

The user approved the final source-bound one-shot proposal. One native invocation
passed with unchanged reviewed source and original clocks; no proof/qualification
replay. Parent independent elapsed3.977s, actual DNS withholding and overlapping healthy
progress, all7children reaped, descriptors3-to3, shutdown1.93ms and original SQL
cleanup bound satisfied. Successful exact container removed/absence verified; image
preserved. This does not promote active B or full acquisition/HTTP/qualification/E1.
[Consuming reconciliation](../../.local/e1-access-resolver-native/20261119T030821Z/parent-reconciliation.json) and
[next source-only readiness](../../.local/e1-access-resolver-native/20261119T030821Z/next-readiness.md). The native authorization
is spent and this proof remains terminal; future native execution needs new approval.
