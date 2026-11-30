# D02 retained-toolchain task entry point — 2026-11-16

**Current decision: defer the stopped portable checkpoint; no adoption or savings
claim.** The earlier local mise mechanism works with existing selected binaries.
No active Leave configuration, tooling, runtime or qualification changed.

Question: can a thin entry point run the same TypeScript/Python checks without another
version authority or installer replacement? Frame
`.local/e1-access-b-readiness/20261116T163044Z/d02/` retains the plan, scripts, release
metadata, source/dependency inventories, all attempts/logs and decision. Limits:
30minutes,1GiB new disk,100MiB downloads,90seconds per process,zero external inference
API calls,one isolated project. Retained Node26.11.1 and Python3.15.0 are reused;
npm/uv locks and active dependencies remain unchanged. No runtime installation.

## Observed mechanism

The pinned [mise2026.11.9 release](https://github.com/jdx/mise/releases/tag/v2026.11.9)
archive is36333652bytes; its SHA256 matches both GitHub release metadata and the
published manifest. Extracted binary SHA256 is
`f13f3e5ec88807e0161669b3aa07a91d84478cdf1e95b5b92b63f85a25d42395`;
actual `mise --version` reports2026.11.9. Independent signer/SLSA verification was
not performed; artifact digest identity is the verified scope. No global install.

The isolated tasks-only `mise.toml` has no tools table. `mise config ls --json`
shows only the isolated project and two explicitly empty global/system files.
Actual CLI flags disable missing-tool installation and task caching; offline mode
is set. Task arguments point at retained binaries. Configuration follows the
[run reference](https://mise.jdx.dev/cli/run.html),
[settings](https://mise.jdx.dev/configuration/settings.html) and
[config isolation reference](https://mise.jdx.dev/configuration.html).
No HOME replacement, shell hook, active repo config or runtime provisioning occurred.

Same argv/cwd/input files were run directly and through mise. TypeScript owner
`export-schema.ts --check` reports `schema_current`; the synthetic usage-reader
unit suite passes11tests through both routes. Deliberately adding a space to only
the copied schema reports `schema_drift` and nonzero exit through both; original
copied bytes are restored and verified. No real usage report was invoked by those
unit tests. Source, dependency and repaired-fixture inventories remain identical.

One ordered pair per task: direct/candidate TS0.106/0.120s; Python0.171/0.085s.
Warm caches, order and host conditions confound these tiny process intervals. They
are not factory savings, model time, human effort or application latency. Candidate
continuation invocation0.813s excludes earlier research/setup/repairs/download waits.

## Failures and repairs included

The coordinator checksum parser first rejected the manifest's `./filename` spelling
despite matching both digests. The failed script/result remain; normalizing that
spelling verified the same archive without another download.

The first baseline then failed before schema comparison: the coordinator copied
root Zod3.25.76 rather than workspace-local4.6.7, so `z.toJSONSchema` was missing.
Candidate execution stopped. A separately declared repair retained the original
failed fixture dependency and receipt, copied the correct unchanged workspace
dependency, and continued under the original time/disk bounds. No dependency install,
active source repair, expectation change or hidden candidate retry. Both failures
are setup/rework costs, not mise defects. The large unfiltered release response also
added avoidable context overhead; later metadata output was allowlisted.

## Limits and next action

This is one local Linux mechanism, not a fresh-machine or CI result, installer
equivalence, portable configuration or representative accepted-delivery comparison.
Absolute local binary paths are not an onboarding solution. Billing and human time
remain unknown; timing was optional and no human-time observation was supplied.

Next prepare a thin portable adapter consuming the existing pin/provenance record,
then test the identical entry point in an isolated CI-like environment under a new
bounded plan. Do not introduce a second version catalogue or replace installers.
Continue only if it reduces setup/maintenance work without weakening the existing
checks. BMAD/Sol High/plugin/review policy remains fixed; B0 product readiness is
separate. Retain failures, logs/source preimages; record successful payload cleanup
in the frame before handoff. No policy adoption follows from this mechanism pass.

## Portable checkpoint preparation — 2026-11-16

Desk preparation is retained in
`.local/e1-access-b-feasibility/20261116T171821Z/d02-preparation/portable-checkpoint-preparation.json`.
Both existing toolchain receipts bind the current pin hash and the same13655-entry
payload fingerprint. Their ready flag is toolchain-only; runtime remains unqualified.
The adapter will accept an explicit retained toolchain root, verify its existing
receipt/pin/payload using the owner fingerprint function, and dispatch fixed relative
Node/Python paths. Configuration will contain no developer absolute paths or tools
table. Existing provisioning and version authority remain unchanged. A relocated
project is not a relocated/requalified deployment target. No qualification replay.

Next declare the actual bounded execution start and resource observations, then build
and test only this isolated adapter. One project, two path depths (including spaces),
same TS/Python positive and deliberate schema-negative cases, plus refusal before
dispatch for missing/mismatched tools. Limit30minutes,256MiB new disk,100MiB downloads,
90seconds per subprocess, zero external inference calls. Mise payload was cleaned;
reacquisition, if needed, must retain the original digest and be included in setup
work under the new monitored budget. Stop on first genuine mismatch or any resource,
source/isolation or installation violation. No adapter or CI-like run has occurred
at this preparation boundary. This is a concrete next test, not portability, adoption
or savings evidence.

## Portable trial stopped — 2026-11-16

New frame `.local/e1-b-cleanup-d02/20261116T181605Z/d02/` declared start18:17:58Z
and deadline18:47:58.602648Z,30minutes/256MiB new disk/100MiB downloads/90s process/
zero external inference calls. Linux840947019776bytes was the continuation free-space
observation; Windows12659933184bytes was read immediately before the plan. These are
separate observations, not host-reclaim attribution.

Missing-adapter RED was observed. The initial ten synthetic controls failed during
setup: fake payload directories/executables were not private0700as required by the
existing fingerprint owner. No guard GREEN was obtained then despite that log's
filename. Separately declared proof-control repair fixes those synthetic modes;
the original setup log and source preimages are retained.

The sandbox download failed DNS before HTTP bytes. Its exact host continuation was
separately declared with the same deadline and caps. Execution became available after
that deadline, and the guard refused immediately by18:59:44Z (receipt mtime). No archive or binary was
downloaded; both recorded HTTP-body counts are0. Waiting consumed the original wall
budget; no extension or trial restart occurred. The retained failure receipts record
their own nonexclusive host-RX observations, not complete host traffic accounting.

The independent BMAD oneshot Blind Hunter found two proof-control defects: `dev.py`
identity was not checked before importing the fingerprint helper, and the disk guard
counted only the D02 subtree rather than the declared whole frame. Both were triaged
medium/patch and fixed under the separately declared post-stop control-only boundary.
Final14synthetic controls pass in0.221s; reviewer inspection confirms both repairs,
with no further supported findings. No download/main, mise or task trial was replayed.
No observed disk-cap overrun is inferred from the old accounting defect.

**Disposition: defer.** The experimental adapter/source controls exist, but no tasks
configuration, real retained-payload dispatch, direct/candidate task pair, relocation
or CI-like execution occurred. Ten fake payload guards plus disk/deadline controls
are not those missing witnesses. Nothing is adopted or retired. Setup, waiting,
oversized/truncated evidence reads, review and repairs are factory effort, not savings.
Failed artifacts and original sources remain; no successful payload needs cleanup.

Reopen D02 only with a newly declared bounded trial, pinned mise available during that
window, and the reviewed source/refusal/resource controls. Preserve this expired plan
and failures. Next independent study item is D03: one prepared foreign-org binding
mutation using existing HTTP decision tests in an isolated owner copy; no mutation has
run. Its desk plan is in this frame's sibling `d03-preparation/`. Active Leave/BMAD/
model/plugin/toolchain/review policy, B0 deferral and all E1 gates stay unchanged.
