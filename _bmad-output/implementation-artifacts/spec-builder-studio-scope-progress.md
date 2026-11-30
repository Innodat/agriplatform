---
title: Distinguish application, epic and pilot progress in Studio
type: bugfix
created: '2026-11-30'
status: done
route: oneshot
---

<frozen-after-approval>

## Intent

Show overall roadmap progress on mapped application rows and relevant lifecycle stages inside each expanded epic. Preserve compact portfolio and epic rows. Show the verified Sagelift pilot within E1 while Leave is in development. Keep staging, release and production claims scoped to their evidence.

</frozen-after-approval>

## Implementation Notes

Local changes under platform/builder-studio. Reuse the current tracker, approved planning register, observed story checks, existing delivery snapshot reader and pilot timeline. Verify scope by opening the normal live and snapshot views. Existing product records, scaffold and shared UI need no change.

The first acceptance check failed because Leave belonged to the Verified filter. The corrected row uses development across mapped epics and marks recorded story checks as partial testing. Release and production verification require evidence at the displayed scope. Each expanded epic has five compact stages. E1 links to the verified Sagelift pilot, and reopening the Epics tab preserves the drill-down.

Independent review identified two corrections. A copied or misfiled delivery snapshot could promote a pilot to a whole-application or different epic milestone. The reader now requires matching application, scope level and epic identity for optional whole-scope records. The regression exercises valid, misplaced and cross-application copies. Revised Studio documentation replaces the previous claim that Leave's portfolio circles describe only the pilot.

Verification: `python3 -B -m unittest discover -s platform/builder-studio` passed 22 tests. Ruff and JavaScript syntax checks passed. Chromium checked live HTTP and the local HTML export, including filters, separate application/E1/E2 stage states, keyboard access to pilot verification, refresh and narrow widths. The local Studio was restarted and the snapshot regenerated.
