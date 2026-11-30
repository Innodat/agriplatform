---
title: 'Record separate elapsed and thread CPU costs in the Leave native observer'
type: 'chore'
created: '2026-11-22'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - 'apps/leave/docs/activation-next-session.md'
  - '.local/e1-opening-observer-cost-20261122/findings.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Extend the private synchronous native owner observer with per-request elapsed write and thread CPU measurements. Given overlapping ASGI requests and normal shutdown, completed requests must carry their own pre-terminal records' costs and retain the process shutdown evidence. Given an unfinished request, failed observer write or torn last line, preserve complete preceding records and avoid manufacturing a complete cost or changing the application response.

After verification, seal and consume one fresh standing-approved diagnostic packet. Preserve the predecessor's dedicated 500-employee workload, 25 ms sampler admission, native cadence stops and fixture custody. Reconcile through the terminal result, and update the Leave handover and D00. Keep the 250 ms acquisition hold, production pooling deferral and separate both-scale qualification checkpoint.

</frozen-after-approval>

## Implementation Notes

The private successor frame is `.local/e1-opening-native-observer-20261122/`. Its `derive.py` extends the retained full-window observer at exact sites. `observer_cost.py` reuses the concurrent writer's clock and per-trace accounting. `reconcile.py` retains the independently recoverable prefix, verifies costs against owner records and produces a request-level report with phase and owner summaries. `launch.py` binds the observer and reporting code with the existing fixture/workload inputs. Existing handover and study files carry the delivery record. This affects proof tooling and documentation. Scaffold, shared UI, agent context and ADR decisions require no edits.

Use one synchronous unbuffered file write per encoded JSON record. This prevents a close-time buffer flush from making an unconfirmed terminal record appear complete. A cost covers successful writes before the ASGI terminal record. ASGI completion requires a normally returned request, a returned final-body send and no earlier disconnect seen by the application. Browser transport completion has its own independent witness.

## Review Triage Log

- High. A process-shutdown flush could complete a failed terminal write. The reviewer reproduced the contradiction between writer and offline counts. Unbuffered writes, short-write detection and latched loss now leave the torn suffix untouched. The ASGI failure control preserves both the response and the complete prefix.
- Medium. Uvicorn may return from a final-body send after transport disconnect. The wrapper preserves receive semantics and marks a request unfinished when it observes a pre-body ASGI disconnect. The separate browser witness continues to establish transport completion for aligned requests.
- High. The cost loop shadowed the host timeline in the reconciled receipt. Distinct variables and the existing partial reconciliation regression preserve host timeline evidence.

## Verification

The two initial ASGI controls failed on the missing terminal cost. The final
implementation passed 36 Python checks on each interpreter, 40 Node checks
including three Chromium cases, and real qualified Uvicorn SIGTERM drainage.
The final seal verified 762 ordinary inputs and 54 private or retained inputs.
[Offline verification and exact commands](../../.local/e1-opening-native-observer-20261122/offline-verification.md).

The single standing-approved run reached terminal reconciliation. All 480
warmup saves passed. The measurement stopped at 94.252 seconds with 357
acknowledged saves and 18 Open/Close journeys. All 855 offered requests and
6,840 owner costs were recovered. The independent recheck verified all 837
Save receipts confined to the retained clone and a clean provider exit.
This diagnostic observation leaves ordinary both-scale qualification open.
[Packet and terminal attribution](../../.local/e1-opening-native-observer-20261122/native-outcome.md).
