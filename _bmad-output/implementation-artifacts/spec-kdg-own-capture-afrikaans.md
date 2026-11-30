---
title: 'Afrikaans controls and dates for KDG own capture'
type: 'bugfix'
created: '2026-11-25'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/EXPERIENCE.md
  - apps/kdg-capture/docs/DESIGN.md
---

<frozen-after-approval reason="operator feedback during the synthetic KDG device window">

## Intent

Present the signed-in own capture navigation, buttons and observation date in
Afrikaans. Keep the date input editable and preserve the calendar value through
the existing save and history flows. Apply Afrikaans language metadata to own
capture. Keep the visual alignment pass tracked under KDG's existing platform
shadcn design contract.

</frozen-after-approval>

## Implementation Notes

- The active physical-test artifact keeps its original evidence binding. Develop
  and run the mounted check in an isolated source capsule while that window is open.
- Use provisional natural Afrikaans copy for this screen. The sign-in and separate
  administrator screen need their own copy pass. Final Khula wording review applies.
- Consume the existing own capture, save, storage and shell surfaces. No new
  scaffold pattern, shared UI, agent instruction or ADR is needed for translation.

## Verification

The pre-change mounted browser run failed at `afrikaans_capture_action`. The
applied source passed the mounted own capture proof with `--review=afrikaans
--boundary=happy`. It verifies the navigation and form actions, Afrikaans language
metadata, default and editable calendar value, and saved `27 Oktober 2026` output
bound to `2026-10-27`. The same candidate bytes passed 47 mounted workspace
groups, 583 Auth tests and 71 Auth checks, and 10 browser host groups in the isolated
source capsule. The failed tests with old English locators were corrected in the
own workspace and Auth harnesses. Scoped source binding and receipts are retained in
`.local/kdg-own-capture-afrikaans/20261125`.

Independent review identified one remaining English sync notice, a translation
that blurred denied access and an unavailable check, and an affected browser host
expectation. All were corrected and verified. The published device-window receipt
continues to describe its earlier fixed build. It closed normally and the
successful synthetic resources were disposed before the source update.
