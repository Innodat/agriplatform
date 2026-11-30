---
title: 'Story 3.1 hosted-owner compatibility proof'
type: 'chore'
created: '2026-11-25'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: 'ab3d667a5b83c192750128d5a809bedc0f753641'
context:
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/next-session.md
  - apps/kdg-capture/docs/STORY31_OWN_WORKSPACE_EVIDENCE.md
  - platform/docs/development/migration-verification.md
---

<frozen-after-approval reason="user approved the next isolated synthetic KDG owner proof">

## Intent

Qualify KDG's existing Story 3.1 consumer against the recorded `hosted-e1-v1`
Identity and Access profile. Use the frozen operational reference, the published
Access image, actual local GoTrue and the approved email-code template with an
isolated SMTP sink. Apply KDG's explicit synthetic migration through 0003 to a
separate database. Use exact synthetic membership and grants and restricted owner
logins. Capture own access, administrator reads and historical actor attribution,
plus denial on wrong organization, lost grant and retired membership.

Keep the run local, synthetic and bound to its own identities. Preserve all earlier
fixtures and evidence. The prohibited KDG migration-test fixture is excluded from
all source reads and inventories. Story 3.1 physical-device and release evidence
remain separate.

</frozen-after-approval>

## Implementation Notes

- The existing November 1 hosted owner qualifier supplies the pinned preparation,
  ledger and ACL oracle. The published Access image is available locally. Use cached
  images with no pulls and loopback-only listener ports.
- Reuse the existing KDG controlled migration, ordinary API factory, selected browser
  toolchain and recorded acceptance matrix. Close owned processes and record terminal
  exit/OOM and source/image identities. Retain failed fixtures used by investigation.
- Scope includes verification fixtures and evidence. Scaffold, shared UI, agent context
  and accepted ADRs require no updates for this proof.

## Verification

`services/access/.venv/bin/python -I -B apps/kdg-capture/tests/qualify_hosted_story31.py`
passed ten groups under `kdg-hosted-0a872afffc4d4141a4282e16b153f8f8`. The run
verified the frozen 623-file shared owner closure, pinned published Access image
running as UID65532, actual hosted owner ledgers, KDG owned head and runtime ledger
denial, synthetic GoTrue/SMTP, ordinary KDG HTTP and the built Chromium UI.
The mode-0600 receipts are in `.local/kdg-hosted-story31/` under the run name.
The passing browser built from 99 source files and served nine bound assets. All
five containers exited 0 without OOM. The KDG API received SIGTERM and exited -15
without a kill fallback. Independent receipts verify terminal ownership, source
hashes and disposal of the five containers and empty dedicated network. No volume
was attached. Linux available bytes increased by 74,444,800 immediately after
cleanup. Windows C: available bytes decreased by 16,384 at that observation.
Physical host reclamation was not measured.

The existing runner refused the new fixture path with `synthetic_proof_invalid`
before resource allocation. Earlier native attempts remain nonpassing and retained.
Their stopping stages were parent seed forced RLS (42501), API wrapper startup,
automatic subnet exhaustion, internal bridge unpublished ports, and explicit subnet
collision. The first two gateway processes required forced stop and the internal
bridge PostgreSQL attempt exited 137. None of these receipts is reused as a pass.

Python compilation, Node syntax and scoped Markdown whitespace checks passed.
Device, assistive technology, true zoom and controlled application release remain
tracked in the KDG continuation. Product and shared owner implementation files were
outside this proof's change scope.

## Review Triage Log

- Repaired fixture-only seed under forced RLS, the flat capture DTO assertion, and
  daemon/config/manifest image identity handling. The passing run covered all three.
- Replaced the shared default bridge with a nonce-labelled dedicated bridge with
  loopback-only published ports and disabled masquerading. Startup reconciliation
  checks the exact attempt and nonce before stopping a discovered container.
- Added mounted SDK coverage, verified web source and served assets at completion,
  and scoped the actor-label check to the audit section.
- A forced browser watchdog fallback records a failure and can leave detached Chromium
  custody unconfirmed. The passing run's browser and static host closed normally.
  Inspect exact descendants if a future attempt reaches the forced fallback.
