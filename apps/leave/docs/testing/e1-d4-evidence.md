# E1-D4 draft discard evidence

The BMAD story gate passed on 2026-11-25. D1/D2 supply guarded start, Save,
receipt recovery and the editor. D3 is at sprint review based on its completed
proof. Independent readiness review verified the existing lifecycle and receipt
constraints and identified the missing discard writer and browser flow. The
existing synthetic SQL closure fixture establishes only a terminal-state
precondition. [Delivery record](../../../../_bmad-output/implementation-artifacts/spec-1-23-e1-d4-discard-draft.md) · [Draft contract](../architecture/contracts/e1-draft-persistence-and-recovery.md#d4-readiness-reconciliation--2026-11-25)

## Acceptance and witnesses

| Requirement | Controlled acceptance | Restricted-role witness |
| --- | --- | --- |
| E1-DRAFT-14 and E1-AC-10/16 | Open the confirmation by keyboard, check whole-draft wording and focus, cancel and observe the same working editor. Confirm and verify return to My Leave. | Record the real Save/discard operations and compare the active input/revision before cancellation and after the confirmed action. |
| E1-AC-06/07/10 | Hold an in-flight Save response. Confirm and observe zero discard requests until matching Save recovery. Verify the acknowledged revision, and recover a lost discard response using the original operation. | Distinguish failed evidence insertion from committed response loss. Compare the exact operation IDs and guards to retained outcomes in the clone. |
| E1-DRAFT-14 and E1-AC-10/15/17 | Validate the discard result shape and private response. Ensure My Leave renders from current authorized context. | Verify SQL NULL input, one revision advance, one scope-generation advance, immutable closure actor/time and one compact receipt. Force its insert to fail and verify rollback of the row and scope plus absence of the receipt. |
| E1-DRAFT-03/14 and E1-AC-02/10/11 | A stale tab stops with its local input and Review saved draft. Discarding newer work requires another confirmed command. Apply after discard creates a clean draft. | Prove both Save/discard lock orders. Accept historical matching receipts for their original target. Reject an unseen stale-generation start and a fresh Save to the closed draft. Verify the replacement's identity and contents after replays. Concurrent fresh starts converge. |
| E1-DRAFT-17 and E1-AC-13/15/17 | Exercise denial, read-only and account changes during scoped recovery. Clear the protected view when authority is lost. | Check revoked read/manage, non-owner and cross-organization actions through the actual owner boundaries. Ensure failures leave durable state intact. |
| E1-AC-18 | Run the same browser cases against maintained and freshly generated Leave, preserving predecessor profiles. | Verify generated and maintained API bytes and restricted runtime behavior. Reconcile observed operations on the clone and confirm their absence from the guarded source. |

## First acceptance failures

The selected Python ran the new FastAPI test. It reached the existing app
and received HTTP 404 for the expected discard command. Chromium opened the
maintained editor with its saved note and timed out waiting for the **Discard draft**
action. Both failures preceded product edits. [API red](../../../../.local/e1-d4-20261125/implementation/api-red.log) · [Browser red](../../../../.local/e1-d4-20261125/implementation/browser-red.log)

## Controlled verification

The maintained Chromium matrix passed ten cases, including Save ordering and
uncertainty, stale revision review, a lost discard acknowledgement, fresh Apply,
account replacement, and desktop and narrow confirmation. The full Leave API
suite passed 228 tests. The frontend suite passed 209 tests. The affected builder
suite passed 34 tests. The focused transaction tests inject failures in the
repository connection and verify rollback and replay against the test double.
Actual restrictions and durable state are part of the separate native proof.
[Maintained Chromium](../../../../.local/e1-d4-20261125/implementation/browser-maintained.log) · [Leave API suite](../../../../.local/e1-d4-20261125/api-full.log)

The final maintained and exact fresh packet sources each passed all ten
Chromium cases. The freshly generated owner passed all ten focused API tests.
Leave, shared UI and builder type checks passed. The maintained production
build passed with the Vite bundle-size warning. The three D4 generation and
adoption cases passed again against the final browser seeds. The existing
local test suites needed ephemeral loopback or child-process permissions for
the relevant tests. [Final maintained](../../../../.local/e1-d4-20261125/browser-maintained-final.log) · [Final fresh](../../../../.local/e1-d4-20261125/browser-fresh-final.log) · [Web regressions](../../../../.local/e1-d4-20261125/web-regressions.log) · [Builder regressions](../../../../.local/e1-d4-20261125/generation-regressions.log) · [Final generation](../../../../.local/e1-d4-20261125/generation-final.log) · [Final build](../../../../.local/e1-d4-20261125/web-build-final.log)

```sh
cd apps/leave/api
.venv/bin/python -B -m pytest -q -p no:cacheprovider
```

```sh
d4_node="$PWD/platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node"
"$d4_node" --test --test-isolation=none platform/builder-cli/tests/leave-draft-discard-browser.test.mjs
```

Independent review found a stale **Open application** action after another tab
discarded the draft. With the My Leave refresh held, Chromium found one stale
action. The repaired editor clears its known-closed background and restores a
useful My Leave focus target when current context arrives. The held-refresh
regression passed. Independent API review passed ten D4 checks and verified
the published OpenAPI. [Held-refresh failure](../../../../.local/e1-d4-20261125/browser-refresh-red.log) · [Repair verification](../../../../.local/e1-d4-20261125/browser-refresh-green.log)

## Delivery and release impact

- The optional `web.leave-draft-discard.v1` profile adds the bounded owner API
  and UI seeds and generated guidance. The maintained and fresh profiles use the
  same guarded flow. Adoption preserves existing seeds for explicit owner edits.
- Shared task UI supplies accessible modal containment and confirmation controls.
  Leave owns discard wording, sequencing, transaction and scope. The existing
  schema and accepted ADRs cover the change.
- Activate a D4-aware API before exposing D4 web. Independent review reproduced
  the predecessor API's rejection of the new `discard` outcome variant. A web
  rollback must retain D4-capable outcome recovery while issued D4 operations can
  still need it. Verify that routing and recovery under existing release authority.
  [Platform release ADR](../../../../platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md)

## Native proof boundary

The native proof binds user authority to a verified digest and unused nonce.
The 2026-11-25 standing approval covers equivalent bounded local Leave
acceptance in future sessions. The proof uses a separate isolated synthetic clone,
the pinned local toolchain and owner services, restricted Leave runtime, bounded
fault controls and independent terminal custody. Use scoped faults for failed
discard receipt insertion and lost acknowledgements. Confirm startup in both
browser arms before invoking an authorized packet. Reconcile the clone before
disposing its exclusive resources. The two
failed D3 fixtures remain in custody. Epic-end human review, hosted and device
verification, and release gates apply. [D3 terminal evidence](e1-d3-evidence.md#native-acceptance-and-verified-disposal)

### Offline packet ready for separate authority

Packet `proof-lqycf3hp` binds one isolated correctness invocation. It uses one
synthetic clone, one pinned Auth provider, two authorized test accounts, and
maintained desktop and fresh narrow Chromium arms. The active-work limit is
540 seconds, followed by bounded shutdown. PostgreSQL race and rollback
assertions require the real restricted runtime in the clone. Independent
custody will compare the witnessed outcomes and terminal rows and check the
source for matching operation IDs before any successful fixture disposal.

- SHA-256 `96a2228d2d15f5997f41f02f52d2aef37f6a8a337cba66f4cf9838eb174a5f53`
- Unused nonce `06c96d2de9964084b03f2c8e`
- [Packet](../../../../platform/deployment/.local/e1-d4/proof-lqycf3hp/packet.json) · [Offline admission and 1,592 source bindings](../../../../platform/deployment/.local/e1-d4/proof-lqycf3hp/offline-controls.json) · [Exact signed-out startup](../../../../.local/e1-d4-20261125/startup-lqycf3hp/result.json)

Both signed-out Chromium startups passed on the sealed sources. The offline
controls rejected a wrong digest, wrong nonce, cross-story packet, and
missing authority before native preflight. The packet remains unused. After
explicit authority against this exact digest and nonce, invoke once with
the selected Python and reconcile terminal custody independently.
The successful startup checks' disposable Vite caches were removed. Their
logs, source configuration and results are retained.
[Startup cleanup record](../../../../.local/e1-d4-20261125/startup-lqycf3hp/cleanup.json)

```sh
apps/leave/api/.venv/bin/python -B platform/builder-cli/scripts/prove_leave_draft_discard.py run \
  --packet platform/deployment/.local/e1-d4/proof-lqycf3hp/packet.json \
  --sha256 96a2228d2d15f5997f41f02f52d2aef37f6a8a337cba66f4cf9838eb174a5f53 \
  --nonce 06c96d2de9964084b03f2c8e
```

### First authorized invocation and fixture correction

The user authorized `proof-lqycf3hp`, then the launcher consumed its nonce once.
The invocation stopped after 33.082 seconds between its UTC receipts. It reached
the required receipt failure, both Save/discard race orders, an explicit replacement,
historical replay and Access revocation checks. The fixture's privacy assertion then
rejected the word “Synthetic” in allowed receipt metadata. Chromium remained
unstarted. The provider exited cleanly and the failed fixture stays in custody.

The correction checks for draft input fields and the two exact saved-note sentinels.
An offline replay reproduced the original failure on the allowed work-profile name.
The corrected assertions accepted that metadata and rejected four inputs that copied
protected form data. The original fixture source is preserved with the packet.
[Approval](../../../../platform/deployment/.local/e1-d4/proof-lqycf3hp/approval.json) · [Terminal receipt](../../../../platform/deployment/.local/e1-d4/proof-lqycf3hp/terminal.json) · [Native result](../../../../platform/deployment/.local/e1-d4/proof-lqycf3hp/native/result.json)

Independent read-only custody matched 1,592 packet bindings and 202 native
source preimages. Thirteen distinct operation attempts yielded six matching
receipts and one payload-null closure in the clone, with zero matches in the
source. The provider exited 0 without OOM, all owned processes stopped, and
the clone and dedicated role remain in custody. The check confirmed that
the generic word came from the allowed work-profile display name and found
neither draft input keys nor the two submitted notes in the receipts.
[Independent failed-fixture custody](../../../../platform/deployment/.local/e1-d4/proof-lqycf3hp/independent-terminal.json)

### Corrected packet under standing approval

The corrected `proof-0e52806m` verified 1,592 bindings and both signed-out
browser startups. After normalizing fresh peer paths, only the fixture's
receipt assertion source changed among bound files. The resource scope matched.
The coordinator recorded the standing approval for its digest and fresh nonce
before invoking it once.
[Packet](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/packet.json) · [Approval](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/approval.json) · [Startup result](../../../../.local/e1-d4-20261125/startup-0e52806m/result.json)

### Native acceptance and verified disposal

The corrected invocation exited 0 after 56.140 seconds between UTC receipts.
Five restricted API checks passed. They covered atomic rollback on receipt
failure, both Save/discard race orders, current authority, immutable closure
evidence, old-operation replay, and concurrent explicit starts. Maintained
desktop and freshly generated narrow Chromium each passed three checks for
confirmation and cancellation, recovery of lost Save and discard acknowledgements,
and explicitly starting an empty replacement.

Independent read-only verification matched all 1,592 packet bindings and 202
native source preimages. Of 21 distinct issued operations, 14 had matching
receipts in the clone. Three closed drafts had SQL NULL payload and exact closure
attribution, revision and generation. Three replacement drafts had empty input
at revision one. The source contained zero matching operations or synthetic
accounts. All owned processes stopped and the provider exited 0 without OOM.

Guarded cleanup removed the passing provider, clone and dedicated role.
A separate inventory confirmed their absence and the custody of the failed D4
fixture and both failed D3 fixtures. Successful disposable browser and startup
caches were removed. Linux reported 20,176,896 more free bytes immediately after
guarded cleanup. Windows C: reported 3,932,160 fewer free bytes in the same
interval. The observations establish no Windows space reclamation.

D4 is at sprint review. Epic-end human review, hosted and device verification,
and release gates remain in effect.
[Invocation](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/invocation.json) · [Native result](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/native/result.json) · [Independent terminal evidence](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/independent-terminal.json) · [Guarded cleanup](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/terminal-cleanup.json) · [Post-cleanup inventory](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/post-cleanup-inventory.json) · [Scratch cleanup](../../../../platform/deployment/.local/e1-d4/proof-0e52806m/scratch-cleanup.json)
