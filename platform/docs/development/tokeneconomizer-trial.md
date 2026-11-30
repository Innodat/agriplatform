# TokenEconomizer pilot

Started 2026-10-31 following the user's approval of a measured repository-local trial.
This is an observational study alongside the existing
[BMAD Codex trial](bmad-codex-usage.md); BMAD, acceptance evidence, model selection,
review requirements and release rules continue to govern delivery.

## Question and settings

Does TokenEconomizer reduce total usage per accepted Agriplatform change without
increasing repairs, missed defects, interruptions or elapsed delivery time?

- Loop guard: `nudge`, default thresholds and one redirect per turn. Judge calls use
  `gpt-6.1-sol`; include their overhead. The guard never terminates work itself.
- Tool pruning: `propose`. No capability packages are disabled during this pilot.
- Micro-skills and repository map: `off`.
- Global default: disabled; this repository: enabled. Its origin-based identity also
  covers clones/worktrees with the same normalized remote. Other repositories stay off.
- Source: Microsoft TokenEconomizer `0.1.0`, pinned checkout commit
  `e428fc91b0f8ffecb5a596d56b14fe2f1485a5f9`. Do not update mid-sample.

The plugin is installed through Codex's supported marketplace commands. It requires
the user to review its exact hooks in `/hooks` in a fresh Codex session. Installation
alone is not evidence of activation. No persisted hook trust is edited by the setup.

## Baseline and measurements

The existing `tools/codex_usage.py` reader is the primary token measure. The frozen
private baseline is
`.local/tokeneconomizer-study-20261031/baseline-20261027-to-20261031.json`, observed
2026-10-31 at 12:57:28 UTC, from `report --since 2026-10-27 --write`:

| Observation | Value |
|---|---:|
| Sessions / sessions with usage | 395 / 375 |
| Per-response requests | 17,262 |
| Input tokens, including cached input | 2,314,335,879 |
| Cached input tokens | 2,266,552,832 (97.94%) |
| Uncached input tokens | 47,783,047 |
| Output tokens, including reasoning | 7,548,018 |
| Reasoning tokens, already within output | 2,886,427 |
| Unlinked subagent sessions | 111 |
| Ignored records / unreadable files | 27 / 0 |

These are repository-window observations, not usage per accepted change or an invoice.
They include mixed models, concurrent work and review. Do not compare their raw total
with a shorter pilot window or interpret cached input as uncached cost.

TokenEconomizer's pinned Codex reader uses cumulative `token_count` records and adds
reasoning to output. Its prices may use a fallback for unknown models. Its displayed
cost is therefore secondary evidence, not the source of a savings percentage.
Its judge calls are ephemeral and may not appear in our rollout reader; collect its
separate overhead ledger too, flag incomplete coverage and do not silently count it
as zero or add already-included overhead twice.

## Initial sample and decision

Observe the next five representative accepted changes across ordinary BMAD work.
Exclude this setup, synthetic probes and incomplete work from the accepted-change
denominator, while retaining abandoned attempts and repairs attributable to each
sampled change. Record the first hook-active session and at least five normally
completed tool-using turns: the loop guard needs these to learn its initial envelope.
Do not manufacture failing work to trigger it.

For each change, link its existing delivery record and record plugin state, configured
model/effort, token breakdown, separate plugin overhead, actual elapsed time when
available, repairs, hook errors, redirects, pruning proposals and later defects.
Use the existing spec start marker and completion report documented in the BMAD
Codex trial. The repository-window baseline provides context only; compare similar
accepted changes with valid task attribution, holding model/effort and verification
requirements constant. If suitable controls are unavailable, report feasibility
only; obtain matched plugin-off observations before claiming a savings effect.

| Accepted change / evidence | Plugin state and coverage | Usage + overhead | Time / repairs / defects |
|---|---|---|---|
| No accepted pilot changes recorded yet | Hooks active; warm-up in progress | Unknown | Unknown |

Activation is now confirmed in the setup evidence below; no accepted delivery change
has been measured yet. The first candidate is the unfinished E1 PTS-ADOPT work in
[Leave's current handoff](../../../apps/leave/docs/implementation-handoff.md).
Continue its existing BMAD checkpoint; do not rerender the retained workflow for this
study. Mark the resumed portion with the existing reader before implementation:

```sh
python3 tools/codex_usage.py begin --spec _bmad-output/implementation-artifacts/spec-1-15-e1-pts-account-corpus-files.md
```

At its natural completion boundary, explicitly save its report if the retained
workflow snapshot predates the completion instruction:

```sh
python3 tools/codex_usage.py report --spec _bmad-output/implementation-artifacts/spec-1-15-e1-pts-account-corpus-files.md --write
```

A pre-existing marker is preserved, never reset to remove earlier attempts. Record
any mixed plugin-on/off window and report resumed work separately where possible;
this already-started item is not a clean whole-story treatment sample.
The existing callback refreshes private usage snapshots after completed turns, and
TokenEconomizer records its own hook activity. Completion reporting calculates token
totals; repairs, acceptance, elapsed time and missed defects require the delivery
evidence. The five-change study synthesis is a later explicit agent action, not a
scheduled background report or guaranteed invoice calculation.

Retain the pilot only if coverage is adequate and reduced usage is not offset by
overhead, extra repairs, false redirects or missed defects. Check after five changes;
do not infer savings from Microsoft's benchmark results. Pruning proposals remain
proposals during this phase; enabling pruning or learned facts is a later decision.

## Local operation and recovery

Run these from the repository root after installation:

```sh
.local/tools/TokenEconomizer/plugin/scripts/te --host codex status
.local/tools/TokenEconomizer/plugin/scripts/te --host codex config show
.local/tools/TokenEconomizer/plugin/scripts/te --host codex toolprune
.local/tools/TokenEconomizer/plugin/scripts/te --host codex doctor
```

Configuration commands write to `~/.tokeneconomizer` and require filesystem approval
when run inside the agent sandbox. Temporarily disable the pilot for a control or
regression with `te --host codex config set enabled=false`; restore this repository
with `enabled=true`. `TE_DISABLE=1 codex` disables hooks for one newly started session.
Record the actual state in the delivery evidence.

To uninstall, remove `tokeneconomizer@tokeneconomizer` and its marketplace with
`codex plugin remove` and `codex plugin marketplace remove`. No capabilities were
pruned. Preserve evidence and private pre-install configuration backups under
`.local/tokeneconomizer-study-20261031/`; restore only installer-owned changes if needed,
never overwrite newer configuration with an old complete backup.

## Setup evidence and impact

- Installed Codex: `0.166.0`; upstream's published tested range ends at `0.164.0`.
- `TE_CODEX_E2E=1 python3 -m pytest -q -o addopts='' tests/test_codex_cli.py`:
  **2 passed** against the real local CLI and localhost canned model, in isolated
  Codex/state homes. No paid calls. The sandbox initially blocked the localhost
  socket; rerun with filesystem/network execution approval passed.
- `python3 -m pytest -q -o addopts='' tests/test_live_config.py
  tests/test_live_hooks.py tests/test_live_safety.py tests/test_plugin_package.py`:
  **136 passed, 1 skipped**. Commands ran in the pinned upstream checkout.
- Staged `te doctor`: Python 3.12.3; trusted project; writable private state; no errors.
- Installed 2026-10-31 at 14:41:55 UTC. Post-install status confirms the intended
  settings, zero learned sessions and no applied pruning. The approved health check
  confirms writable home state and no errors. Its initial state-migration notice
  remains for the first hook to initialize; repository mapping and aider stay off.
- `codex app-server --strict-config --print-startup-config`: exit 0, valid JSON.
  Parsed before/after configuration comparison confirms only the marketplace and
  plugin tables changed; existing entries, usage callback and project configuration
  were preserved. Installed manifest, hooks and bootstrap match the pinned source.
- **Hook activity confirmed 2026-10-31:** the user reported the intended status
  after the activation steps. Read-only inspection at 15:52 UTC independently found
  recorded sessions, one completed tool-using turn and an active turn with three
  observed tool calls; no plugin errors log was present. The earliest observed
  recorded session started at 15:51:39 UTC. This establishes real-session lifecycle
  and tool-hook activity, not comprehensive Code Mode coverage or judge efficacy.
  The reported zero folded sessions and unlearned envelope describe initial warm-up,
  not a savings result. Setup/status conversations remain outside the sample of
  accepted delivery changes; normal work supplies the remaining warm-up turns.
- These establish basic installation, lifecycle and synthetic safety compatibility.
  They do not prove real-session Code Mode tool coverage, judge efficacy, paid-call
  accounting or savings. Verify these through the pilot before an adoption decision.
- Scaffold/shared UI/database/release: no change. Agent context: plugin hooks and
  command skills only; no BMAD override or generated skill edits. Documentation:
  this pilot record and the existing usage page link. ADR: none needed.

Sources: [Microsoft repository](https://github.com/microsoft/TokenEconomizer),
[plugin design](https://github.com/microsoft/TokenEconomizer/blob/e428fc91b0f8ffecb5a596d56b14fe2f1485a5f9/docs/PLUGIN.md),
[Codex hook trust](https://learn.chatgpt.com/docs/hooks).
