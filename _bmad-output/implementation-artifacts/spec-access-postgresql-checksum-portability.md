---
title: 'Portable checksum verification for the Access PostgreSQL fixture'
type: 'bugfix'
created: '2026-11-22'
status: 'done'
route: 'oneshot'
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
review_loop_iteration: 0
context: ['AGENTS.md', '_bmad-output/implementation-artifacts/spec-access-postgresql-checkout-fixture.md']
---

<frozen-after-approval reason="The Leave handoff authorizes local preparation. A native fixture run requires separate explicit approval.">

## Intent

The pinned PostgreSQL image stopped before bootstrap because its BusyBox checksum applet rejected GNU long options. Verify the private copies with the supported short options. Observe the valid-input failure before the fix, then prove that approved copies reach an inert bootstrap and that a changed copy of each input is rejected before bootstrap.

Prepare an unused source-bound packet in a fresh proof directory. Preserve the spent packet and its stopped fixture for custody. Keep the exact witness design, image pins, source checks, and Leave's 250 ms acquisition limit. This work authorizes neither a new fixture start nor a database connection.

</frozen-after-approval>

## Implementation Notes

- Reuse the launcher, bootstrap and sealing workflow from `.local/e1-access-pg-checkout-fixture/20261122T060000Z/` in the sibling `20261122T071206Z-checksum/`. Limit the launcher change to the invocation of `sha256sum` in `DB_COPY`. Use `test_bootstrap.py` to exercise the actual shell wrapper with synthetic inputs and the pinned applet contract.
- Verify with system and qualified Python. Bind the corrected launcher, image identities, command and a fresh nonce. Update the Leave handoffs and D00. Application and service runtime, scaffold, shared UI, agent context and ADRs have no impact.
- Read-only Docker copies took `/usr/bin/sha256sum` and `/lib/ld-musl-x86_64.so.1` from the previously identified stopped container. The wrapper tests invoke only the recovered checksum applet on synthetic local files. Its help matched the retained container error. The original options failed with `unrecognized option: check` on matching files. The short options passed four scenarios. Removing the checksum from the wrapper in memory made all three altered-copy controls fail. [Failure before fix](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/checksum-red.log) · [Bypass control](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/checksum-bypass-red.log).
- Exact commands from the successor directory were `python3 -B -m unittest discover -v` and `../../e1-access-b-feasibility/20261116T171821Z/runtime-bundle/python/bin/python3.15 -B -m unittest discover -v`. Each passed 63 tests. `python3 -B seal.py` sealed nonce `53984db46c062bd36068fdc9`. Independent verification matched 23 source entries, 5,429 runtime entries and 21 predecessor hashes. The sealed launcher differs in one command, and the sealed worker plan carries the new nonce. [System suite](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/coordinator-system.log) · [Qualified suite](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/coordinator-qualified.log) · [Binding verification](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/verification.json) · [Proposal](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-approval-proposal.md).

## Review Triage Log

- The independent GPT-6.2 Sol/high Blind Hunter reran four focused tests on each interpreter and verified the successor source and command bindings, nonce and absence of an approval or receipt. It found stale D00 continuation instructions that could cause a repeat of completed preparation. The updated D00 table points to the sealed successor and the explicit approval decision. No launcher or packet issue was found.

## Approved native outcome

On 2026-11-22 the user approved the exact sealed invocation for nonce `53984db46c062bd36068fdc9`. The checksum guard passed, PostgreSQL started and the three-row witness passed. The observer confirmed that the expired checkout's backend had disappeared at 255.91 ms, within the original 2 s deadline and before teardown. The original pool handed off a healthy replacement. The command exited 0 and matched the durable receipt. Independent Docker observations confirmed both containers exited 0 without OOM and were removed. The nonce is spent. Leave acquisition stays held at 250 ms while deployed endpoint policy and both-scale opening acceptance remain open. [Run reconciliation](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-receipts/53984db46c062bd36068fdc9/native-reconciliation.json) · [Terminal custody](../../.local/e1-access-pg-checkout-fixture/20261122T071206Z-checksum/native-receipts/53984db46c062bd36068fdc9/outer-and-custody.json).
