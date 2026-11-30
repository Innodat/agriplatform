---
title: 'Use monotonic timing in the ordinary Leave editor proof'
type: 'bugfix'
created: '2026-11-22'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

The ordinary Leave browser proof measures some elapsed time and orders some
receipts using the host wall clock. Clock steps were observed in the retained
short diagnostics. Apply the proven monotonic timing approach to the ordinary
proof runner so the next qualification can interpret Open, Close and Save
evidence across wall-clock steps.

Keep the existing 500- and 1,000-employee workload, timing ceilings, ownership,
network shaping, acceptance rules and authorization. Native qualification
requires its own explicit authority.

</frozen-after-approval>

## Implementation Notes

- In `platform/builder-cli/scripts/leave-editor-browser.ts`, use the same Node
  monotonic clock for runner duration, request and event ordering, and
  observation deadlines. Keep session expiry on its epoch clock and
  browser-document events on their own clock. Declare the runner timestamp
  basis in diagnostic output. Preserve receipt fields and existing bounds.
- Adapt the retained synthetic clock-step controls and execute them against the
  ordinary runner before the fix. Cover Open and Close elapsed time, expected
  read selection, acknowledgement drainage and polling, and epoch expiry.
  Run the focused tests through the existing proof entry point alongside the
  cadence controls. Use the selected Node toolchain.
- This change affects proof tooling and evidence. It calls for no scaffold,
  shared UI, agent-context or ADR changes. Product authority, production pooling
  deferral and the 250 ms hold follow the existing handover.
- The two changed proof entry files are
  `platform/builder-cli/scripts/leave-editor-browser.ts` and
  `platform/builder-cli/scripts/prove-leave-draft-editor.mjs`.
  Both ordinary proof paths register
  `platform/builder-cli/scripts/leave-draft-runner-clock.test.mjs`
  with the cadence checks. Exact preimages and clock-step receipts are in the
  [continuation frame](../../.local/e1-editor-open-tail-followup/20261122/).
  The canonical preimage failed all four cases. It reported a 3,277 ms Open
  for a 600 ms action and a negative Close and drain after backward steps.
- On the selected Node 26.11.1, all 30 focused non-Chromium tests passed.
  Syntax checks and the builder type check passed. The exact runner preimage
  comparison found only clock substitutions and diagnostic clock provenance.
  [Final regression receipt](../../.local/e1-editor-open-tail-followup/20261122/ordinary-clock-final.log).
- Chromium and native acceptance await the ordinary both-scale checkpoint.
  The successful paired comparison exercised a separate private runner.
  [Qualification preparation](../../.local/e1-editor-open-tail-followup/20261122/qualification-readiness.md).
- The subsequent ordinary proof passed its Chromium observer suite and
  retained valid monotonic clock provenance. A cadence stop at 500 employees
  left both-scale qualification open.
  [Terminal ordinary proof](../../.local/e1-opening-both-scale-20261122/native-outcome.md).

## Review Triage Log

- Medium. The completed-read check now asserts the simulated Node receipt time.
  The zero-stamp mutation fails both phase cases.
- Medium. The acknowledgement check now exercises 34,999 and 35,000 ms.
  Shortened and extended deadline mutations fail.
- Medium. The expiry test now evaluates valid, exact-expiry and expired sessions.
  The reversed predicate mutation fails.
