# Agent-driven factory improvement alongside Leave

Authorized by the user on 2026-11-15: agents drive the investigation, preserve it across
fresh sessions, and report current tests and results throughout Leave delivery. The
coordinator owns this work; the user need not select each routine step or remind it.

Use the [Machon software delivery values](software-delivery-values.md) to choose the
question worth investigating and to interpret the result.

Read the compact [current state](../../../_bmad-output/implementation-artifacts/factory-improvement-status.md)
on entry to Leave delivery or factory investigation, after compaction when needed, and
before selecting the next experiment. Follow its links only as needed. Existing BMAD
delivery, owner specs, accepted ADRs and release rules remain authoritative.

## Resume and advance

1. Reconcile the state with Leave's current continuation and actual evidence. Record
   active experiment, hypothesis, fixed conditions, completion/stop criteria, next action
   and coordinator/session where available. Missing local receipts are coverage gaps,
   not permission to invent results or repeat expensive qualification for freshness.
2. Advance the next safe authorized action without asking the user to drive the list.
   Keep one main factory experiment active, with short bounded investigations at natural
   delivery checkpoints. Product work continues while observations accumulate; sample
   quotas and telemetry failures are not new Leave readiness gates.
3. The Leave coordinator owns application changes and performance runs. A separate
   factory session uses read-only evidence or an isolated task copy; never launch
   competing runs or edit another active delivery's files. Re-read shared state before
   updating it and preserve newer entries. A recorded session ID alone is not proof
   that a session is still running. Leave an explicit handoff, not an indefinite lease.
4. At the declared experiment boundary, record adopt/continue/defer/reject and select
   the next eligible item from the linked decision list. Give deferrals a reopening
   trigger and advance independent work where possible. Routine reversible trials
   within authorization do not need repeated permission. Respect existing external
   action, credential, spending, deployment and architecture authority; prepare the
   concrete decision before asking for genuinely missing input or authorization.
5. Preserve the active E1 configuration during its opening-performance investigation.
   Compare methodology, toolchain, model and harness changes separately at clean task
   boundaries or in isolated comparisons. An OpenSpec evaluation does not replace
   BMAD in active Leave delivery. Preserve access/lifecycle/recovery assurance.

## Capture useful evidence

Use the [existing usage reader](bmad-codex-usage.md) and delivery receipts. For a new
implementation root, create its spec start marker before actual work where the owning
workflow permits. A resumed story keeps every earlier marker/report and records the
new root as a continuation segment, not a replacement whole-story start. If the frozen
delivery forbids a new marker, record the segment timestamp and disclose thread-window
limitations. Never reset markers, backdate observations or start a marker in an advisory
session to imply earlier work was measured.

At normal completion, run the existing report once and record its path, attribution,
coverage and source/session identity in the state or linked delivery evidence. Never
sum overlapping snapshots, double-count inherited requests or guess attribution of
unlinked subagents. Whole-story totals require nonoverlapping attributable records;
otherwise show partial observations. Existing workflow snapshots do not hot-reload:
apply reporting at their next natural boundary without rerendering approved delivery.

Keep product latency/qualification separate from factory cost/time. Include retries,
repairs and review; distinguish human effort, tool waits and elapsed time. Billing and
unobserved human time remain unknown. Record actual plugin/model/tool settings, match
starting state and acceptance checks, retain failures and qualify small samples.
Setup/reporting is study overhead, not an accepted feature or a measured saving.

### Optional human-effort observations

Manual timing is optional; forgetting it does not invalidate other observations or
block delivery. Record human active review/clarification/repair minutes when available,
with the task/segment, activity scope and source. Distinguish timer measurements from
retrospective human estimates; retain uncertainty or ranges. Never infer active human
time from response gaps, agent/tool elapsed time, intervention counts or text length.
An omitted value is unknown, never zero. Record zero only when explicitly established.

Report coverage using a declared unit, for example time supplied for2of5task segments.
Do not silently extrapolate the observed subset, treat it as representative, or compare
candidates' human time without disclosing differences in coverage. A retrospective
estimate supplied later is a new dated observation, not a rewritten historical receipt.
Do not introduce routine timing questions or make the user maintain a stopwatch.

Where reliable evidence exists, track intervention counts separately by approval,
clarification and defect correction, plus text presented/input volume as interaction-
burden proxies. Presented text is not proof of reading; typed text omits thinking and
external work. Do not convert these proxies into measured minutes or extend the
metadata-only usage reader to capture conversation content for this purpose.

Usage, factory elapsed time, tool waits, correctness and rework remain useful with
missing human time. A full human-inclusive cost or overall savings result remains
incomplete. If a decision needs it, show an explicitly hypothetical sensitivity or
break-even analysis rather than inventing a point estimate. Keep proxy, estimated and
measured results separate; no retrospective total or current unknown is replaced here.

## Report and persist

At session start, a material test result, completed story/experiment, and handoff/final
response, include a concise update in normal conversation:

- **Testing:** active hypothesis and candidate/control, or baseline collection.
- **Result:** observed outcome, evidence link and material coverage limitation.
- **Effect on Leave:** delivery impact, or that evidence remains insufficient.
- **Next:** the concrete agent-owned action and any real blocker.

No mandatory reporting-only conversation. If no new result exists, say so briefly.
Update current state and append a dated entry when evidence or decisions change. Link
receipts instead of duplicating logs/specifications/ADRs. Keep sensitive payloads and
credentials out. Before handing off, leave exact unfinished work and an executable next
action so the next session can continue without repeating discovery.

This coordinates work during active agent sessions. It creates no scheduler and does
not run work while no session is active.
