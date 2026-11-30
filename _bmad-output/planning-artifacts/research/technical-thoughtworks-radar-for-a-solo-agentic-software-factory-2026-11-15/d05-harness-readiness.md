# D05 — OpenCode harness desk readiness

2026-11-17. **Latest decision: defer after the bounded offline attempt below; live comparison
remains deferred.** The following desk observations are retained history. No OpenCode installation, inference, account
login, secret inspection, repository upload or active configuration change occurred.
Frame `.local/e1-next-design/20261117T030052Z/` retains source metadata and task pack.

The official latest stable release observed is v1.19.5 (2026-10-28), whose tag resolves
to commit `810c0eba1a7348036f8bdf61e6632d0c36c6876c`. Linux x64 archive metadata declares
79651896bytes and SHA256 `588310a336fa3b9df36b3f0225b26f679d453efaad0cf3d66c3651ef3ec1647a`.
This is a prospective pin; no payload was downloaded, checksum/signature verified or
source-to-binary equivalence established. [Official release](https://github.com/anomalyco/opencode/releases/tag/v1.19.5),
[official tag reference](https://api.github.com/repos/anomalyco/opencode/git/ref/tags/v1.19.5).

Live docs now use V2 `permissions` action/resource/effect arrays; the pinned release
uses singular `permission` tool rules and different defaults. Do not copy live V2
settings into this release. Both are documentation observations, not runtime evidence.
[Live permissions](https://opencode.ai/docs/permissions/),
[pinned permissions](https://github.com/anomalyco/opencode/blob/810c0eba1a7348036f8bdf61e6632d0c36c6876c/packages/web/src/content/docs/permissions.mdx).

Pinned CLI docs expose noninteractive run, provider/model and variant selection,
JSON events, explicit session continuation and forking. Interrupted completion,
exact effective effort and artifact custody still require local witnesses.
[Pinned CLI](https://github.com/anomalyco/opencode/blob/810c0eba1a7348036f8bdf61e6632d0c36c6876c/packages/web/src/content/docs/cli.mdx).
Pinned configuration merges multiple remote/global/project/plugin sources; setting
one custom config path does not establish isolation. An offline trial must verify
effective configuration and disable sharing/autoupdate/plugins/MCP, restrict tools,
and isolate state/credentials and network outside tool permission matching. Do not
change this repository's active config or the user's HOME.
[Pinned config](https://github.com/anomalyco/opencode/blob/810c0eba1a7348036f8bdf61e6632d0c36c6876c/packages/web/src/content/docs/config.mdx).
Live provider documentation describes explicit account connection and model selection;
that supplies no account entitlement, actual route or release-specific availability.
[Providers](https://opencode.ai/docs/providers/).

A synthetic closed-fact extraction pack and separate coordinator-only oracle are
prepared in `d05-task-pack/`. They include no repository/business secrets, completed
solution or active implementation. Neither a candidate nor incumbent ran this pack.
First compare both models in one harness; then compare harnesses with one identical
provider/model/effort route. If that cannot be held fixed, label a combined-system
comparison. One task can test plumbing, not establish factory economics or code quality.

Next executable action: declare a new bounded offline plan, obtain only the pinned
archive within declared download/disk limits, verify retained digest/source binding,
and inspect `--help`/config/state/instruction/denied-tool/resume surfaces in an isolated
sandbox with no provider access. Stop on unplanned installs/network/config reads or
version/schema mismatch; retain failure. No root/global installation or provider call.
This is not the expired desk plan. Before live D04/D05, establish explicit invocation,
project/data authority, spend cap, both exact model routes/effort and independent
acceptance/custody. Missing human minutes and billing remain unknown; no savings.


## Offline checkpoint — 2026-11-17

[Proof-only spec](../../../implementation-artifacts/spec-factory-d05-offline-harness.md)
and `.local/factory-d05-offline/20261117T031149Z/` bind the new30minute/256MiB/
100MiB/30s-process/zero-inference plan. Default sandbox bubblewrap netlink creation
failed before payload; exact host capability-only namespace/network-isolation check
passed. Linux and Windows capacity observed before transfer (Windows16201191424bytes).

One supervised transfer times out, retaining49479680partial archive bytes. **No binary
integrity acceptance, extraction or executable command occurred.** Whole orchestration
also exceeded its declared30s process cap (at least30.185544s); original overall deadline
was not exceeded. Complete network/protocol-byte accounting is unknown; persisted file
size alone supplies no full download accounting. No retry or fallback execution.

Blind Hunter identifies the process-bound defect; post-stop control repair preserves
original source/result and adds remaining absolute-checkpoint/process accounting.
Final11synthetic checks pass; repaired actual execution is unverified. Failed partial
payload retained, no successful runtime fixture to clean. No factory savings/adoption.
Reopen only under a new bounded plan with corrected whole-process supervision and
verified complete pinned payload available inside its limits. Partial-file continuation
is not implied authorization. Live provider/data/spend/harness conditions remain open.
