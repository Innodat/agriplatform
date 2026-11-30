---
title: Automatically report application delivery progress to Builder Studio
type: feature
created: '2026-11-30'
status: in-review
baseline_commit: 023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c
route: dispatch
review_loop_iteration: 0
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/builder-cli/AGENTS.md'
  - '{project-root}/platform/builder-studio/README.md'
---

<frozen-after-approval>

## Intent

The approved convention gives each app automatic reporting from its first story. BMAD owns story state. Build, test and release commands report what actually ran, how long it took, attempts and explicit approval waits, with production readback attached to its rollout. The operator follows progress in the existing compact Studio view.

## Boundaries

Use the existing app-prefixed sprint tracker, rollout snapshot and app/epic milestone conventions. Preserve existing records and known historical evidence at its original scope. A single test or pilot cannot complete a whole epic or application. Emit safe status fields. Keep command exit status, release authority and existing verification gates intact. Run all proofs on temporary local fixtures. This change does not require publication or live activation.

</frozen-after-approval>

## Code Map

- `_bmad/custom/bmad-build.toml` and `bmad-build-auto.toml` own local BMAD customization. Build's stock tracker hook assumes an unsuffixed file. Existing Leave specs declare exact story keys. A tracker can contain the same key in several applications. Preserve comments and existing states. Use a durable repo-owned hook for both routes, including inline builds.
- `platform/builder-studio/studio.py`, `roadmap.py` and `lifecycle.py` read saved scopes. A source map currently gates drill-down even when the tracker already has enough information to display progress. An unmapped app also has to surface newly recorded activity. The shell generator permits underscores in application IDs. Keep the live and exported views consistent.
- `platform/builder-cli/src/shell-renderer.ts` underlies the public application profiles. Its web package provides ordinary client/browser checks and some profiles override them later. Exercise a real generated command, including ownership and preservation on regeneration. A scoped check can report partial testing and a failure/retry without promoting an entire scope.
- `.github/workflows/production.yml` has browser suites, controlled activation and distinct public verification steps. Its default publication serves PtS/Scribeswell. `record-production.py` checks public identity and the shared API. Leave's limited pilot and KDG have independent operator workflows. Report at existing command/receipt boundaries, distinguishing hosted public readback from authenticated app verification. For CI runner evidence, provide a bounded read-only route into the local view (for example syncing allowlisted workflow job step outcomes and times using existing job metadata with configured access). Label actual approval request/grant intervals only. A queue interval is insufficient evidence. Owner workflows can reuse the same reporter.

## Tasks & Acceptance

- [ ] Connect BMAD start and review to exactly one app tracker. Verify real Leave-shaped inputs, two apps, retries, concurrency and absent/ambiguous story resolution.
- [ ] Implement an app-scoped progress reporter and connect ordinary scaffolded tests and existing release tooling. Preserve measurements across stages, isolate separate releases and attempts, and protect concurrent writes. Handle partial scopes and incomplete operations. Report evidence without copying command output or secrets.
- [ ] Surface the results at the appropriate level of the current Studio view, with elapsed checks, observed retry counts and approval waits. Document local agent and hosted reporting in the existing Studio README and scaffold guidance.
- [ ] Verify from the outer entry points. Given a new app with an ordinary test run, when it fails then passes, the visible measurements describe the actual attempts and scope. Given two overlapping scopes or runs, when they complete out of order their evidence remains correctly attributed. Given an explicit gate request then grant, when released and verified, the rollout records wait separately from execution and the parent roadmap retains its independent state. Given existing Leave data, when Studio refreshes, its historical Sagelift verification and other epic states are preserved.

## Verification

Observe a failing acceptance check first. Run Studio tests, affected builder generation and workflow/owner integration checks using the selected toolchain. Include a local end-to-end witness across producer and visible Studio output. Record actual results, relevant limitations and scaffold, shared-UI, agent-context, documentation and ADR impacts. Existing unrelated working tree changes belong to other work.

## Implementation Notes

## Review Triage Log
