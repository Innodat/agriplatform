---
title: 'Align the mounted KDG capture screens with the neutral visual contract'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - apps/kdg-capture/docs/DESIGN.md
  - apps/kdg-capture/docs/implementation-readiness.md
---

<frozen-after-approval reason="next authorized pre-release KDG task">

## Intent

Apply the documented shadcn visual conventions to KDG's mounted entry, capture and
administrator screens. Use KDG-local semantic tokens, fitting mobile controls,
clear primary actions, and visible keyboard focus. Keep the existing content,
native form controls and workflows. Verify the styling on the production-shaped
artifact in Chromium device emulation and repeat the affected behavioral checks.
Production activation, migration execution and physical devices stay out of scope.

</frozen-after-approval>

## Implementation Notes

The three mounted screens share local neutral roles in `entry-screen.css`. The
capture CSS adds a wrapping rating grid and preserves native radios and date
input. The admin date filter groups each input with its existing label. Existing
actions, text, save semantics and owner boundaries carry forward. Of 98 bound
source paths, only the six presentation files changed. The retained prior build
workspace matches the entire source preimage. No shared UI, scaffold, context
or ADR change applies. The KDG design, readiness and session handoff carry the
result. No commit was made.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Disabled native fields looked editable during a failed save | Shared form styling and disabled radio labels now communicate native disabled state. Both device profiles verified the changed disabled appearance on a mounted textarea. |
| Base rule specificity overrode button weight and minimum width | The base selector now has zero specificity. The measured primary controls and rating targets meet the 48 CSS pixel minimum. |

## Verification

- Chromium visual script against the previous package failed the first iPhone
  sign-in check because the fill matched the background and the border measured
  2.20:1. The rebuilt candidate passed both profiles, keyboard selection, focus,
  disabled native field styling and 200% text reflow. The browser used synthetic
  intercepted HTTP and disabled service workers for visual inspection.
- Ran the normal `npm run build:production --workspace apps/kdg-capture/web` and
  `npm run test:production --workspace apps/kdg-capture/web` in the isolated
  source workspace with Node 26.11.1 and npm 12.2.0. The offline install combined
  exact lock-integrity tarballs from the available caches. All nine output assets
  verified against the mounted candidate manifest. The production frontend
  regression passed seven groups.
- The existing `own-workspace-proof.mjs` passed the focused `--review=afrikaans`
  and full mounted runs. Only the unavailable historical tool paths were changed
  in the copied harness to use the same pinned versions from the isolated
  workspace. The full run recorded 47 check entries, including one repeated
  check label, and exercised strict types, offline and sync behavior, and focus.
- Ran `python3 -B apps/kdg-capture/deployment/tests/gateway_rehearsal.py` against
  the new package and the existing frozen API bundle. The first attempt found
  owner-only permissions on the emitted public assets. Corrected only the
  artifact's public `dist` modes and verified every byte against the manifest.
  The repeat passed and both isolated fixture inventories were cleaned after
  terminal-state verification. The private package parent remained protected.
- Removed disposable dependencies and cache after terminal proof. The cleanup
  receipt records 159,518,720 allocated Linux bytes. Windows host reclaim was
  unmeasured. Packages, source copies, browser and gateway evidence remain.

[Candidate artifact](../../.local/kdg-visual-20261126/package/artifact.json) ·
[Mobile evidence](../../.local/kdg-visual-20261126/verified/result.json) ·
[Browser regression](../../.local/kdg-visual-20261126/own-workspace-proof.log) ·
[Gateway evidence](../../.local/kdg-visual-20261126/gateway-retry/result.json).
