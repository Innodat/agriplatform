---
title: 'FD 3 observation acceptance fixture'
type: 'chore'
created: '2026-11-20'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context: []
---

<frozen-after-approval reason="user selected next step in Leave handoff">

## Intent

Exercise the [FD 3 observation matrix](../../apps/leave/docs/activation-next-session.md#proposed-diagnostic-observations) with inert inputs in a fresh frame. Given scripted descriptor operations, inventory and construction, the copied diagnostic entry must report four ordered FD 3 checkpoints and both census states, keep safe identity and coverage evidence, preserve the original 0/1/2 and exact raw equality guards, and terminate before acquisition on every outcome. Compare census-only and outside-census observations with the same raw after map.

</frozen-after-approval>

## Implementation Notes

The frame is `.local/e1-access-fd3-fixture/20261120T051207Z/`. Start with the frozen R50 native entry and its two local dependencies. Change the frame's `partial_native.py` and add `test_fd3.py`. Use injected OS, signal, inventory, plan, context and driver operations. Check JSON evidence, incomplete observations, retained first fault, and exact calls. The fixture has no host launcher, packet or native authority. Keep the frozen proofs, launcher command, runtime pin, HEAD/index and other work in custody. This bounded implementation changes the diagnostic fixture and delivery documentation only. Scaffold, shared UI, agent context, ADRs and product runtime have no affected consumers. The user selected Astra for this continuation.

The fresh entry emits four labeled checkpoints as a JSON array. Positive integers are receipt-local stat identity tokens. Census states use the existing list and successful lookups. The raw guard and the supplemental completeness field have independent meanings. An unavailable probe can accompany raw equality or a mismatch. [Fixture source](../../.local/e1-access-fd3-fixture/20261120T051207Z/partial_native.py) · [Acceptance fixture](../../.local/e1-access-fd3-fixture/20261120T051207Z/test_fd3.py).

Both scripted histories with an extra opaque FD 3 yielded the same raw maps and the same mismatch. One showed four absent probes. The other showed absence before construction and matching open identities on both sides of the after census. The exercise demonstrates what a new observation could decide. R50's historical FD 3 and R49's unknown difference remain unresolved. The pinned subprocess import also contains a PID-descriptor capability probe which closes its own successful open before returning. That source path supplies no attribution for R50. [Pinned subprocess source](../../.local/e1-access-b-feasibility/20261116T171821Z/runtime-bundle/python/lib/python3.15/subprocess.py#L867).

## Verification

Commands below ran from the fresh frame. The initial focused command `python3 -I -B test_fd3.py Acceptance.test_same_raw_difference_has_distinct_occupancy_evidence` failed on the unmodified copy at the missing supplemental evidence in both histories. After implementation, the initial six tests passed on both interpreters. Review regressions failed before repair with `python3 -I -B test_fd3.py Acceptance.test_interruption_during_probe_stops_before_next_work Acceptance.test_same_raw_difference_has_distinct_occupancy_evidence`. [Focused RED](../../.local/e1-access-fd3-fixture/20261120T051207Z/focused-red.log) · [Review RED](../../.local/e1-access-fd3-fixture/20261120T051207Z/review-red.log).

- `python3 -I -B test_fd3.py -v` passed all eight tests on system Python 3.12.3. [Final log](../../.local/e1-access-fd3-fixture/20261120T051207Z/system-final.log).
- `../../e1-access-b-feasibility/20261116T171821Z/runtime-bundle/python/bin/python3.15 -I -B test_fd3.py -v` passed all eight tests on qualified Python 3.15.0. [Final log](../../.local/e1-access-fd3-fixture/20261120T051207Z/qualified-final.log).

Coverage includes inventory and driver boundaries, stat identity changes, census resolution versus disappearance, partial and interrupted observations, overflow, unrelated raw remap, invalid initial map, CLI exit and no subsequent driver operation. All OS proof operations and driver construction were inert. The original seven R50 source hashes, staged copies, seven linked evidence digests, launch command, packet, runtime manifest and executable matched recorded custody. [R50 terminal record](../../.local/e1-access-driver-fd-diagnostic/20261119T053643Z/continuations/20261119T185934Z/terminal-custody.json).

## Review Triage Log

- Medium, patched. A stop during a supplementary probe could start inventory, construction or the after census. The fixture now injects the stop at each boundary. The final probe preserves the existing raw mismatch precedence.
- Medium, patched. A JSON object's key order could conceal a changed checkpoint sequence from the assertions. Ordered phase/state records are checked after JSON decoding.
- Medium, patched. A silent plan stub could miss removal of plan validation from the entry. The fixture now checks the plan path, returned nonce and call order before the first census.
