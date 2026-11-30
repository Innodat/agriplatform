---
title: 'Acquisition and cleanup in an initialized Access worker'
type: 'chore'
created: '2026-11-20'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - apps/leave/docs/activation-next-session.md
  - _bmad-output/implementation-artifacts/spec-access-partial-connection-native-harness.md
---

<frozen-after-approval reason="user selected the initialized-worker proof with the qualified driver">

## Intent

Measure a physical connection attempt in a worker that has already imported the qualified driver. Charge connection start, protocol work and wrapper initialization to the acquisition. Prove timely handoff or disposal using the existing healthy, withheld-startup and partial TLS synthetic peers. This claim concerns the resources an attempt adds and the time for which it owns them. Startup resource attribution, production pool checkout, DNS and Leave latency are separate claims.

## Boundaries and constraints

Retain the historical cold proof and its first nonpass. Keep the selected Python, driver, image, non-root isolated profile, initial 0/1/2 contract, 250 ms ceiling, original SQL deadline and shutdown constraints. Record both the cold and post-import worker observations. A stable extra descriptor during driver initialization can appear in the initialized reference set. Preserve the identity of each original standard descriptor. Keep the worker alive during each disposal check. Track fixture and selector additions explicitly. Use the reviewed host lifecycle and preserve partial and failed evidence with its limits. Work in a fresh frame. Native execution requires separate explicit approval.

## Acceptance

- Given a worker with an extra stable descriptor after driver import, when all three synthetic attempts finish, then each row begins and ends with the expected live worker and fixture descriptors, and fixture teardown restores the initialized worker. The receipt shows the startup change with no claim about its cause.
- Given a changed standard descriptor, a stray resource among fixture endpoints, a before/after row mismatch, a terminated worker or an incomplete terminal check, when the witness is assessed, then it receives no pass. Preserve the first nonpass through bounded cleanup.
- Given healthy transfer, withheld startup or cancellation during TLS, when the row completes, then the existing handle, watcher, peer EOF and clock evidence supports its disposition under the original deadlines. A late handoff or disposal receives no pass.
- Given a receipt with inconsistent descriptor observations, timing, scope, nonce or source bindings, when the host assesses it, then it cannot credit acquisition. Run only inert tests and offline checks, review the candidate, and prepare a one-shot proposal for the synthetic three rows if verified. Leave remains held.

</frozen-after-approval>

## Code map and tasks

The fresh frame is `.local/e1-access-initialized-worker/20261120T065219Z/`. The preceding row harness and controls are in `.local/e1-access-partial-harness/20261119T042152Z/`. The reviewed follow-up supervisor is in `.local/e1-access-fd3-host/20261120T052613Z/`.

1. Exercise the copied native entry and matrix with fake resources before implementing the new admission rule. In `partial_native.py`, capture receipt-local descriptor identities at cold start, after driver import, around rows and at fixture shutdown. Enforce raw map equality within the live measurement. Reuse the R48 row controller, peer protocol, fixture and deadlines.
2. In `partial_launch.py`, use the reviewed host lifecycle with the R48 row evidence validator. Independently check initialized-worker evidence, qualified image, source and nonce. Require a successful terminal run and custody before pass credit. Retain failures safely. Cover actual serialized inert results and mutated receipts.
3. Run focused inert tests on system Python and the qualified interpreter. Review the diff and fix substantiated findings. Bind verified source and the synthetic-only command and limits to a fresh proposal. Update the handoff and factory record. Scaffold, shared UI, agent-context and ADR impacts are none. Documentation impact is limited to proof evidence and the two continuation records.

## Implementation notes

The coordinator handles final review, binding the packet after review, and updating the handoff and study record. Implementation covers native and host source and the required inert tests in the fresh frame. Source work must start with the observed focused acceptance failure. Report the implementation when the tests pass. Derive the active map from the initialized worker plus the actual selector and fixture socket, use one bounded target identity table across the receipt, and bind row comparison times to their deadlines. Use the updated direction here when reading historical handoff entries. The user selected Astra.

## Review triage

- Blind Hunter, medium, patch. The host could credit a first acquisition starting nine seconds after fixture readiness. Record the matrix start and enforce the startup window at admission and in the receipt.
- Blind Hunter, medium, patch. A stopped event in the final 120 ms reserve could earn graceful shutdown credit. The real IPC receiver requires an earlier event.
- Edge Case Hunter, medium, shared timing patch. An inert fixture with a 22.5 s pre-row delay exposed different first SQL deadline calculations in native and host code. A real child also has an earlier four-second initial arm bound. Bind both calculations to the recorded matrix start and refuse late admission.
- Edge Case Hunter, low, patch. A truncated partial census could claim additional entries even when its last projected FD already reached the maximum representable value. Keep the first fault and discard the impossible observation.
- Verification Gap Reviewer, medium, patch. Replacing the generated command's `run` with `diagnose` left the suite green. Drive the actual dispatcher from the generated argument vector under inert adapters.
- Verification Gap Reviewer, medium, patch. Returning an entire failed receipt in place of the bounded projection left tests green. Include a private marker in a bound failure and assert that persisted host evidence contains only the allowed fields.


## Verification and proposal

The first acceptance run stopped at the old cold-to-initialized equality check before the first row. The final suite passed 68 cases on system Python 3.12.3 and the qualified Python 3.15.0. The coordinator also compiled all seven Python sources in memory on both interpreters. The wrong-command, wrong-plan and unsafe-failure-projection mutations each fail their intended test. All three Astra review layers rechecked their repairs. Six findings closed and none were deferred. [Initial failure](../../.local/e1-access-initialized-worker/20261120T065219Z/initialized-focused-red.log) · [System test log](../../.local/e1-access-initialized-worker/20261120T065219Z/final-system.log) · [Qualified test log](../../.local/e1-access-initialized-worker/20261120T065219Z/final-qualified.log) · [Review closure and exact test invocation](../../.local/e1-access-initialized-worker/20261120T065219Z/review-closure.json).

The source-bound proposal preserves the qualified Psycopg inventory and the previous matrix's container arguments apart from the fresh proof mount, name and nonce label. The host independently verified the command and source hashes offline. The R49, R50 and FD 3 follow-up approvals each failed the new packet binding check. No native invocation occurred. The next decision is separate approval of the single synthetic run. An inconclusive result returns to the acquisition-proof decision. Leave acquisition remains held at 250 ms. [Proposal, exact command and outcome rules](../../.local/e1-access-initialized-worker/20261120T065219Z/native-approval.md).
