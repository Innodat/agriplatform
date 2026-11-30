---
title: Builder Studio application lifecycle investigation
type: feature
created: '2026-11-30'
status: done
route: oneshot
---

<frozen-after-approval>

## Intent

Open Builder Studio on a dense portfolio timeline. Each application identifies the delivery in view and recorded progress from planning through verified production. Expanding the row reveals the stages, evidence, elapsed time, techniques and outstanding work. A developer can understand what the system did and investigate an unusual result without opening each handoff.

</frozen-after-approval>

## Implementation Notes

Local, read-only change under platform/builder-studio. Keep the server and portable HTML export, previous deep links and source allowlist. Show observed scope and unknown evidence explicitly. Support structured build output for new deliveries. Studio's charter permits direct iteration. Use its existing tests and a browser pass.

The shared read-only viewer discovers seven application directories in this checkout. Historical projections use bounded release records and owner handoffs. New scopes can publish version 1 app-owned delivery snapshots. The expanded timeline distinguishes phase intervals, individual measured operations and unobserved time. The ordinary HTTP entry and single-file export retain the earlier investigation panels. Changes cover studio.py, studio.html, lifecycle.py, lifecycle.css, lifecycle.js, delivery_evidence.py, test_lifecycle.py, and the Studio README.

Verification began with three failing lifecycle acceptance tests. The final command `python3 -B -m unittest discover -s platform/builder-studio` passed 17 tests. Ruff passed for the changed Python files. Chromium exercised real HTTP and file entry, all seven rows, blocked and verified filters, search and reset, keyboard disclosure, story navigation, local evidence links, refresh preserving open rows, and 390px and 320px layouts. One browser assertion raced hash navigation. Waiting for the destination panel resolved it. The local export was regenerated. The existing Studio baseline is untracked in this shared checkout and remains available with these changes.

The scaffold and shared UI require no change. Owner documentation describes the optional machine-readable input. The Studio reads the current repository and requires no new runtime or ADR. Existing release authority and product delivery workflows remain with their owners.

## Review triage

- Medium. KDG's handoff advanced during implementation. Added the integrated three-restoration result, current gateway dependency and a newer-handoff notice that supersedes stale next-action text.
- Medium. Handoff freshness overrode the stage filter. Kept freshness separate and added coverage of the blocked filter.
- Medium. Structured records dropped reviewed evidence keys and inherited unrelated Leave links. Honor allowlisted sources and scope the E1 drilldowns to the pilot projection.
- Medium. Missing owner records could still display a dated historical checkpoint. Require the related evidence for each displayed date.
- Medium. Unreadable private timing files could remove independent PtS public evidence. Optional reads now degrade only their own timing contribution.
- Low. Updated obsolete landing-page documentation and documented the structured delivery format.
