---
title: 'Run the isolated two-request Access organization-context control'
type: 'chore'
created: '2026-11-23'
status: 'done'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '.local/e1-opening-org-check-contention-20261123/result.md'
  - 'apps/leave/docs/activation-next-session.md'
  - 'apps/leave/docs/implementation-handoff.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Compare two serial offers with two deliberately overlapping offers on the
same Access organization-context route, holding request count, reply bytes
and provider and dedicated driver wait scripts fixed. Give each request
its own observations and let provider responses make independent progress.
Verify overlap at Access and report each request's stage times and
Access runnable delay over each arm's role window. State CPU separation
at the verified WSL2 guest scope.

Preserve both nonpassing native fixtures, the unclassified warmup Save,
prior D00 receipts, the 250 ms acquisition hold, production pooling
deferral and pause on unchanged ordinary repeats. Both-scale ordinary
qualification and D3 remain open. Update the Leave handoff and D00.

</frozen-after-approval>

## Implementation Notes

Use a new private .local frame. Reuse the prior control's Access ASGI
route, provider client, fixed reply, driver waits and SQL witnesses.
Replace its single-connection provider with independently sleeping
handlers and qualify both ordered and overlapping arms. Use five
counterbalanced pairs and a 5 ms stagger, with overlap checked from
actual intervals. Capture counters inside the Access main thread at arm
boundaries and validate the binding before the measurement. Source and
custody precede the measurement. This bounded continuation works alongside
the existing dirty tree and changes only new proof files and scoped records.

The acceptance checks cover byte-equivalent responses, independent and
matched dependency scripts, serial non-overlap, concurrent Access and
provider progress, role-window identity and monotone counters, bound
qualification, and normal process exit. No native fixture operation,
runtime, scaffold, shared UI, agent guidance or ADR change is needed.

The sealed qualification and final five measured pairs completed with
normal exit for both roles. The receipt audit verified each request's
route, independent dependency witnesses and stage durations, overlapping
provider waits, and the role-window counters and bindings. Four focused
private tests and two receipt mutations passed. Earlier coverage and
native fixture evidence were preserved. Handoff records the next offline
comparison using native overlap. [Results](../../.local/e1-opening-org-check-overlap-20261123/result.md).

## Review Triage Log

- Medium, repaired. A truncated qualification with arm labels could pass.
  Qualification now verifies execution receipts against the consumed packet.
  The regression reproduces refusal.
- Medium, repaired. The binding omitted loaded Access modules and Pydantic
  runtime versions. Those sources and versions are now included. Fresh sealed
  qualification and measurement verified the expanded binding.
- Medium, repaired. Follow-up found missing provider terminal non-overlap
  and monotone role counters in the audit. Both reviewed mutations are
  refused. Fresh sealed qualification, measurement and receipt reconstruction
  verified the repaired evidence.
