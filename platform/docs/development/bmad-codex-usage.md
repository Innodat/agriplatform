# BMAD Codex model-selection trial

Applies to `bmad-build` and `bmad-build-auto` through `_bmad/custom/` overrides.
BMAD remains the delivery workflow. A local observational utility reads existing Codex
usage metadata; it introduces no runtime gate or telemetry service.

An additional [TokenEconomizer pilot](tokeneconomizer-trial.md), authorized 2026-10-31,
uses this reader as its baseline. Its plugin overhead and hook coverage are recorded
separately; benchmark savings are not assumed for this repository.

## Model selection

Use **GPT-6.2 Sol High** for the coordinator when starting a session and the client supports
that selection. Instructions do not switch an existing coordinator's model.

For delegated implementation, set both model and effort explicitly:

| Task | Model | Effort |
| --- | --- | --- |
| Default, uncertain, consequential or cross-service work | `gpt-6.2-sol` | `high` |
| Bounded exploration, summaries of supplied evidence, small fixes with clear tests | `gpt-6.1-terra` | `medium` |

Use Terra only when the scope, inputs and verification are clear. Authorization,
migrations, concurrency, service contracts and release/recovery use Sol High. Do not
split a coherent risky task into cheaper fragments to qualify. Avoid delegation for
tiny tasks where the handoff would cost more than doing the work inline.

The installed oneshot route implements inline on the coordinator; the implementation
handoff override applies to dispatch. All review agents retain the coordinator's
capability under existing BMAD rules. Bounded exploration may use Terra separately.
If the selected model is unavailable, disclose it and use an available stronger
configuration or stop; never silently downgrade or claim the requested model ran.

Once the existing spec is selected, before implementation, run
`python3 tools/codex_usage.py begin --spec <existing-spec-path>` once on the coordinator.
This observational marker uses the current root thread and UTC time. Repeated calls
preserve the original marker for that spec/thread so repair attempts remain included.
If unavailable, continue normal delivery and report limited measurement coverage.

## Verification and session boundaries

Keep existing ATDD, focused tests, owner/native proofs and review triage. Read actual
verification results; agent reports and agreement alone are not proof. Reviewers may
return no supported findings. Recheck affected evidence after repairs. If repairs stop
making progress, reassess scope/inputs and use Sol before spending more attempts;
retain BMAD's existing loop limits and human decision gates.

At a story/phase boundary, before a large next step, or after compaction, choose
continue, compact or a fresh session. Do not stop healthy work just to ask permission
for routine context management. Before switching, record the task/next step, decision
references, unresolved findings, changed-file ownership, verification and fixture state
in the existing spec/checkpoint. Recheck current source on resumption. Use observed
headroom if available; otherwise mark it unknown. A fork inherits history. There is no
automatic session launcher or universal percentage threshold.

## Automatic local observations

`tools/codex_usage.py` reads only allowlisted metadata and per-response token records
from the local Codex rollouts. It never stores prompts, messages, tool arguments or
outputs. It ignores fork-inherited requests and cumulative token counters, and reports
unsupported/missing coverage. Snapshot files live under ignored `.local/factory-usage/`
with private file permissions. Collection invokes no model or network.

The user-level Codex `notify` callback refreshes a thread snapshot after a completed
turn. It does nothing for other repositories. Available descendants are included in
the explicit root-thread report. Newly rendered Build/Build Auto completion instructions
run that report once with the existing spec, correlating usage with its observed status.
Automatic completion uses `--quiet` to avoid feeding a full report back into context.
An available start marker excludes earlier work on the same thread; without it the
report explicitly says `thread_window_only` rather than claiming task attribution.
This is not independent acceptance evidence. Existing workflow snapshots do not gain
the instruction automatically; at their next natural completion use the command below.

```sh
# Repository baseline, all available sessions in the requested observation window:
python3 tools/codex_usage.py report --since 2026-10-27 --write
# Current thread and available descendants, correlated with an existing delivery spec:
python3 tools/codex_usage.py report --spec _bmad-output/implementation-artifacts/spec-example.md --write
```

The default window is seven days; use an earlier `--since` for longer work. The report
contains input/cached/uncached/output/reasoning tokens, request counts, configured
model/effort and coordinator/subagent groups, completed turn duration sums and coverage.
Unlinked subagent counts for the observed window remain visible even in a root report;
their usage is not guessed or attributed to that delivery.
Cached input is part of input; reasoning is part of output. Duration includes tool
waits and overlaps across agents: it is not model compute or elapsed project time.
Actual billing, repairs, human effort and verified acceptance remain unknown unless
separately recorded. Do not infer them from tokens or a spec marked done.

## Supported configuration

`python3 tools/install_codex_factory.py` prints a read-only installation plan. Its
explicit apply command requires the current global-config hash, preserves all other
settings, retains a private backup and refuses an existing foreign notification or
project config. Installing user/protected config requires the environment's filesystem
approval. New defaults/callbacks require a fresh client session; healthy active work
need not be restarted. Verify with `codex app-server --strict-config --print-startup-config`.

Supported project defaults use `model`, `model_reasoning_effort`, `model_verbosity`
and `[agents]` settings. Capacity permits the retained implementer plus four Auto
reviewers; lowering it to the three ordinary review layers would obstruct that workflow.
`[workers]`, `[factory_controls]`, arbitrary percentage-based
compaction and fork-inheritance settings are not supported by the installed client.
Codex defaults cannot determine domain risk. Existing BMAD dispatch still explicitly
selects Terra only for eligible bounded work, and Sol High for consequential work;
the project keeps Sol High as its safe fallback. Routine standalone work can explicitly
select `codex -m gpt-6.1-terra -c model_reasoning_effort=medium` without changing the
foundation default. Review requirements remain unchanged.

BMAD's review repair fallback, “If it cannot be continued, apply the patches yourself,”
uses the current coordinator; it has no separate fallback-model setting. An explicit
model selection still applies. Do not silently substitute a differently configured
coordinator for the selected implementation model. Configuration edits do not switch
an existing coordinator or rewrite retained workflow snapshots. New session defaults
are GPT-6.2 Sol/High; retained delivery-specific review selections remain authoritative.

Official references, checked2026-10-29:
[configuration](https://learn.chatgpt.com/docs/config-file/config-reference),
[subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

## Evaluate accepted work

Add one short line to the existing delivery record: selected model/effort, actual model
if exposed, retries, available usage and elapsed time. Separate model work from
test/build/provider waits when measured; unavailable values stay unknown. Do not log
credentials, business payloads or transcripts. Keep successful checks quiet and full
test logs out of model context. Evaluate total usage per accepted story and missed
defects after several stories; no separate telemetry service or mandatory reporting turn.

Compare total usage per accepted change and review/repair outcomes across representative
eligible tasks, including coordinator and reviewers. Do not automatically downgrade a
model or remove review based only on token volume. The previously deferred enforcement/
session-orchestration helper remains outside this rollout; the small observational
reader is the newly authorized increment. No additional reporting conversation is needed.

These settings affect newly rendered workflows. Existing snapshots do not hot-reload
overrides. Remove the completion instruction to stop spec correlation; restore the saved
user config to remove the notification, and remove only this installer-owned project
config to restore prior defaults. Generated skill files remain untouched.
