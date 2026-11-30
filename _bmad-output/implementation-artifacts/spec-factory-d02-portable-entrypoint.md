---
title: 'D02 isolated portable retained-toolchain entry point'
type: 'chore'
created: '2026-11-16'
status: 'done'
disposition: 'deferred'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="prepared local checkpoint authorized by current continuation; no active adoption">

## Intent

**Problem:** D02's local tasks embed absolute developer binary paths. No relocation or fail-before-dispatch witness exists. A portable task adapter must consume the existing pin and qualified payload receipt without another version authority or installer.

**Approach:** Build an isolated Python adapter and tasks-only mise configuration in `.local/e1-b-cleanup-d02/20261116T181605Z/d02/`. Accept explicit authority, retained toolchain and project roots; verify the original receipt hash, current pin/owner source binding, readiness/checks and complete payload fingerprint using the existing owner implementation before fixed Node/Python dispatch. No shell interpolation of path arguments. Move one small project across two path depths including spaces, with unchanged TS schema check and eleven synthetic usage-reader tests directly and through pinned mise. Deliberate copied schema drift must fail both routes. Given a missing root, stale receipt/pin or changed payload, refuse before child dispatch. Observe missing-adapter RED before implementation. Preserve HOME, isolate mise state/global/system config, disable automatic installs, offline/task caching, and verify actual loaded configs. Reacquire only the original mise digest under monitored bounds.

Use the declared plan's actual start/deadline and 30-minute/256MiB-new-disk/100MiB-download/90s-process/zero-external-inference bounds. Stop on first genuine control/candidate mismatch, refusal escape, source/isolation violation or cap. Retain failures and original source/evidence; later repairs are declared separately. No active Leave/runtime/lock/config, qualification replay, B0 matrix, DB/Docker/production/push/commit, toolchain installer replacement or savings/adoption claim. Existing B0 deferral and E1 performance/D3 gates stand. At the boundary record continue/defer and the next eligible independent investigation.

</frozen-after-approval>

## Implementation Notes

- Small reversible isolated mechanism, no human intent gaps or irreversible actions; oneshot route. Existing dirty main is explicitly authorized for preservation. Product cleanup design is separate planning in the existing B readiness/contract, not adapter runtime scope.
- Code map: `platform/deployment/toolchain.py:payload_fingerprint`, `expected_checks` and `load_pins` remain authority; `dev.py` supplies owner helpers. Existing receipt is toolchain-ready and runtime-unqualified. `platform/builder-cli/src/export-schema.ts`, `recipe.ts`, schema and workspace Zod4.6.7 plus `tools/codex_usage.py`/synthetic tests are copied unchanged. Never copy root Zod3 again.
- Outputs: isolated `adapter.py`, `test_adapter.py`, `run_checkpoint.py`, tasks config, logs and receipts; source preimages/usage/HEAD/index are in this frame. Research note, current factory state and Leave handoff receive results. Scaffold/shared UI/agent context/ADR: no changes; existing provisioning/version authority retained.
- Active configuration remains unchanged; actual model/provider routing and human minutes are not inferred. Review follows the rendered oneshot Blind Hunter layer; active Leave's three-layer policy is unchanged.

- Terminal mechanism disposition: **defer**, original deadline18:47:58.602648Z expired while host execution permission was pending; the host download command refused before HTTP bytes at18:59. No mise binary, tasks config, CI-like runner, direct/candidate or relocation execution occurred. This is a stopped experiment, not completed adapter feasibility. `d02/trial-result.json` and both download failure receipts retain the boundary. Do not restart or extend the original trial.
- ATDD observed missing-adapter FileNotFound RED. First synthetic control run had10setup errors because fake payload modes violated existing owner0700policy; the original `guards-GREEN.log` filename is misleading and retained as failure. Separately declared post-stop control repair fixes only fake modes;10synthetic controls pass in0.205s. This does not run the deferred mechanism trial or qualify real payloads.
- Factory effort includes initial oversized/truncated retrievals (including an avoidable full release-metadata read), failed guessed script path, initial WSL sandbox observation refusal, sandbox DNS failure, permission waiting, synthetic mode mistake and repair. No savings claimed. Original qualification/B0 runtime sources were not run or modified.
- Review scope is this new spec and isolated `d02/adapter.py`, `test_adapter.py`, `download.py`, plan/control-repair/trial/download receipts under the frame above. The adapter and downloader are retained experimental source, not production entry points.

## Review Triage Log

- R1 medium/patch: imported `dev.py` was outside the adapter's checked identities. Added required declared helper hash before import and a synthetic helper-drift refusal. Resolved.
- R2 medium/patch: downloader counted only D02 instead of the whole declared frame. Guard is now import-safe and counts the parent frame; sibling-cap/exact-cap controls pass. Resolved.
- Follow-up inspection confirmed both fixes with no additional supported findings. Original stopped trial unchanged; no mechanism replay.

## Terminal disposition

The declared experiment boundary is complete with **defer**; no portability, real
retained-payload dispatch or CI-like feasibility acceptance. Final command:
`platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/python/bin/python3.15 -I -B -m unittest discover -s .local/e1-b-cleanup-d02/20261116T181605Z/d02 -p 'test_*.py'`
passes14synthetic controls in0.221s. No application/native/dependency test applies to
this stopped isolated experiment; those verification claims remain absent.

Next independent study checkpoint is prepared D03; D02 reopens only under a new
bounded plan with pinned mise available during that window. B1 remains a separate
proof-only draft, with no native approval inferred. No commit, push or deployment.

Usage observed once: `.local/factory-usage/reports/452ef63d09bf166d02de83de.json`,
38requests/3linked sessions configured Sol High. Marker coverage excludes early setup
and includes later mixed design/review/study work and permission waiting. Billing,
human time and provider routing remain unknown. See frame outcome for exact coverage;
no overlapping sum or savings claim.
