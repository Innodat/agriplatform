---
title: 'Leave E1 hosted migration coordinator'
type: 'chore'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Qualify the host coordinator for the already proved Leave-only migration
to `0006_draft_input_version`. Bind the retained host, exact worker and
image, current People prerequisite and the qualified Leave job to the
existing release lock and pending marker. Establish private report
custody and the durable migration journal before DDL. Capture the
operation's terminal identity and report evidence before accepting fresh
owner ledger observations. A failed or interrupted run blocks release
and can be read back safely without replaying DDL. The ledger reaching
head with a missing or untrusted report must still block release.
Qualification runs on isolated local inputs. Production dispatch and
the eight-service activation and compatible recovery retain their
separate gates.

</frozen-after-approval>

## Implementation Notes

The clean sparse base checkout and private sources are under
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-coordinator-20261127/`.
Reuse the People operation's durable host lock and evidence pattern and the
already qualified Leave job's exact report, TLS login and ledger contract.
The shared host release and TLS paths already check `release-pending.json`.
The existing Leave entrypoint commits before replacing the report, making
head plus missing report an explicit uncertain outcome. Keep observation
and completion separate and bind approvals to the canonical proposal bytes.

Changed scope in the private directory above. `leave_host_coordinator.py`
owns the lock, durable operation and pending evidence, exact completion
predicate and read-only or confirmation-only recovery. `host_runtime.py`
binds the production host, protected credentials, pinned worker and
container evidence. `test_coordinator.py` exercises the host protocol
locally. `read_live_preimage.py` calls only the read-only host adapter
after digest-verified image staging. The five staging scripts adapt the
already proved People archive path to the Leave migration image and
retain its scoped registry, Docker and disk checks.

Seventeen local coordinator and adapter tests passed. The maintained
TLS renewal test also confirmed that its existing consumer blocks on
`release-pending.json` before effects. The exact published Leave image
was staged through a content-verified OCI archive without passing
registry credentials to production. Read-only host preflight verified
both original migration logins over certificate-checked TLS. Leave
was empty, People was at `0002_employment`, and release and Compose
fingerprints matched with a clear pending-operation list.
[Qualification and host evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-coordinator-20261127/coordinator-readiness.json).

The six retained images and eight candidate image bindings were
reconciled. The local archive and clean sparse checkout were disposed
after evidence capture. The real write and confirmation paths still
need a scoped dispatch launcher bound to the final production proposal.
Qualify the complete cutover and current-data recovery, including
temporary command-owner CREATE cleanup, before that decision. Existing
scaffold, shared UI, agent context and ADR contracts apply.
[Eight-service inventory](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-coordinator-20261127/eight-service-inventory.json).

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Direct writes could leave partial pending or verified records. | High, repaired. Journal publication uses a synced temporary file and atomic replacement while holding the exclusive lock. An injected publication failure started no job and left no partial pending marker. |
| Confirmation could read owner ledgers before binding terminal and report evidence. | High, repaired. Both privileged observations follow validation of the stored and actual terminal and report. The test asserts the call order. |
| Attach timeout could leave an active job without a journaled full container ID. | High, repaired. The coordinator durably records the full ID before start. An attach timeout attempts a bounded stop by that ID and preserves the marker. Reconciliation refuses a replacement. |
| Recovery could call a created or unattributed job terminal. | Medium, repaired. Terminal availability requires the recorded ID and settled Docker state. A created-only case proves it stays false. |
| A failing owner probe hid the other owner's available readback. | Medium, repaired. Read-only reconciliation preserves partial facts and confirmation requires both owner observations. |
| A staging receipt omitted invocation and archive binding, and a valid repeat blocked preflight. | Medium, repaired. Bind successful receipts to the invoked host source, archive, image, platform and retained fingerprints. Select the newest verified stage. |
| An optimized Python launcher could skip staging assertions. | Medium, repaired. The launcher refuses optimization before reading inputs. Its refusal was executed locally. The completed staging invocation used active archive verification. |
