---
title: App, epic and story drill-down in Builder Studio
type: feature
created: '2026-11-30'
status: done
route: oneshot
---

<frozen-after-approval>

## Intent

Preserve the portfolio and its five scope-specific release circles. Applications with a mapped roadmap open to compact epic rows with outcome, tracker state, story counts and segmented bars. Expand an epic and then a story in place to inspect dependencies, checks, techniques, retries and measured time where recorded. Keep the existing delivery timeline on a second tab. Leave is the first consumer, with its published pilot and overall epic progress separately identifiable.

</frozen-after-approval>

## Implementation Notes

Use the existing sprint map, current tracker, planning register and named local evidence. The shared UI and scaffold need no changes. Studio's local README owns the operator guidance. Existing ADRs apply. Changes are scoped to platform/builder-studio, this record and the factory-study result. Retain the existing live server and portable snapshot entry points.

The portfolio and standalone Leave roadmap share the tracker join in roadmap.py. lifecycle.py and lifecycle.js select the app-scoped view and restore open epics, stories and tabs on live refresh. story_evidence.py indexes reviewed local observations and their measurements for 23 Leave stories. The planning register supplies ownership and counts of planned acceptance criteria. Styling stays local to the compact inspector. The local README documents map discovery. Existing app and service records remain authoritative.

Verification began with two failing portfolio acceptance cases (no epic rows or app-scoped tabs). The final suite passed 20 tests with `python3 -B -m unittest discover -s platform/builder-studio`. The changed Python files passed Ruff. The live HTTP view and portable HTML snapshot were exercised in Chromium with eight epics, 310 story disclosures, keyboard tab navigation, E1 and E8 expansion, named evidence, legacy roadmap links, 390px and 320px layouts. A changed refresh response retained the open epic and story. The pilot tab remained selected across another live refresh.

## Review triage

- Medium. Restricted the D2-B short-run description to its two November 8 post-review attempts and linked the November 25 editor-opening qualification at both employee scales.
- Medium. Added the earlier D4 assertion failure and interrupted D5 invocation alongside each corrected result, with owner-record witnesses.
- Medium. Malformed optional planning-register nodes now leave tracker counts and story navigation available. A regression checks the null register and missing evidence.
