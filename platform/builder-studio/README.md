# Machon Builder Studio

Machon Builder Studio is the local developer workspace for the machon software factory. Its first customer is the developer delivering Leave E1. Agents perform routine implementation, review, verification and bounded repairs. Studio gives the developer enough context to steer what will be built, inspect what was built, challenge a result, and investigate a problem during delivery or in production.

## Open the local investigation workspace

Start Studio from the repository root with

```sh
./scripts/run_studio.sh
```

Open [the local Studio](http://127.0.0.1:8786). If Studio is already running, use the same link. To run a second instance, use `./scripts/run_studio.sh --port 8787`. Press Ctrl+C in the terminal to stop the instance you started. The Python standard library is sufficient. The server binds to loopback, rereads the repository on page load, and refreshes the visible checkpoint from the factory record while the page is open.

To generate a click-to-open snapshot beside the local evidence:

```sh
./scripts/run_studio.sh --export .local/builder-studio/index.html
```

The snapshot links into this checkout. Private proof receipts and screenshots are optional local inputs. A clean checkout still shows intent, architecture, acceptance scenarios and the available owner records. Keep exports local alongside the records they reference.

Studio opens on **Application lifecycle**. A mapped application shows full-roadmap progress. Other rows name the delivery being inspected. Scan planning, development, testing, release and hosted verification across the applications in this checkout. Select a row to inspect its evidence and outstanding work. Search or filter to focus the portfolio. The loopback view reads updated records while open. An exported snapshot reflects its export time.

The vertical timeline pairs each stage with its observed outcome, method, run notes and time. The timing label identifies the measured scope. For example, PtS's image publication took about 40 seconds. With its optional hash-matched local receipt, Studio can also show the elapsed interval from publication start to hosted readback. Missing measurements appear as unmeasured. A gray filled circle marks outstanding work and a dashed circle marks missing evidence. A verified pilot can have follow-up work and an unfinished parent epic.

### Drill into an application's epics

Expand **Leave** to see its eight epics. The portfolio row and filters follow the full roadmap. Leave is in development while the Sagelift pilot has passed hosted verification. An epic’s compact bar counts its stories by tracker state. Expand the epic to see its five lifecycle stages, then select a story for its owner, dependencies, planned acceptance count and recorded checks or run times. From E1, select **Sagelift restricted pilot · Verified** to inspect that rollout. **Pilot timeline** also opens it directly.

Green marks a completed stage at the displayed scope. The half-filled circle marks partial evidence, such as checks on individual stories. An empty gray circle marks work still to do. A dashed circle marks an unreported milestone. Each stage has a description available on hover and to screen readers. Refresh preserves the open views.

Studio uses the app’s `_bmad-output/implementation-artifacts/<app>-sprint-status.yaml` for epic and story drill-down. An optional `<app>-sprint-source-map.json` in that directory adds owner titles, delivery IDs and dependencies. Optional epic titles come from `_bmad-output/planning-artifacts/<app>-sprint-input.md`. Apps without a tracker can inspect recorded checks and rollouts in their timeline. Leave also joins the planning register by delivery ID and reads selected observations from named owner evidence documents.

### Structured build output

Build tooling can atomically publish a scoped snapshot to `apps/<app>/studio-delivery.json` once its existing evidence is recorded. Studio discovers application directories on refresh. A snapshot takes precedence over its historical record projection. Older deliveries use selected owner evidence directly. Opening Studio reads both without running a build. The following is an illustrative record.

```json
{
  "version": 1,
  "scope": "Field capture pilot",
  "as_of": "2026-11-30",
  "next_action": "Verify the released pilot with a field account.",
  "stages": {
    "testing": {
      "state": "done",
      "summary": "All 12 offline save and recovery checks passed.",
      "technique": "Browser integration",
      "signal": "The reconnect check passed on the second attempt after a fixture repair.",
      "started_at": "2026-11-30T08:02:10Z",
      "finished_at": "2026-11-30T08:03:25Z"
    },
    "production": {"state": "todo", "summary": "Exercise the hosted pilot workflow."}
  }
}
```

The stage keys are `planning`, `development`, `testing`, `release` and `production`. Each reported stage requires a state and a summary. States are `done`, `active`, `partial`, `blocked`, `todo` and `unknown`. Omitted stages appear unreported. A stage can include an optional `source` key from Studio's reviewed source catalogue. Use both timezone-aware timestamps for elapsed stage time. An active or blocked stage with only a start can show time through the recorded checkpoint when `as_of` is also a timezone-aware timestamp. Record only public-safe summaries and identify the actual retry or repair when reporting repeated work. Invalid owner records display an explicit diagnostic. New sources must be registered in the viewer's allowlist before they can be linked.

An optional positive integer `epic` in a delivery snapshot associates a rollout with its parent epic. The rollout remains a separate delivery. For a full-scope milestone use the same snapshot shape under `apps/<app>/studio-milestones/`. An `application.json` record declares `"application": "<app>"` and `"scope_level": "application"` and omits `epic`. An `epic-2.json` record declares the app, `"scope_level": "epic"` and `"epic": 2`. Studio checks the target against the file location. Report only stages supported at that scope. The tracker owns development progress when available. Full-scope testing, release and hosted verification can be supplied independently.

### Report local builds and checks

Use the [BMAD Build hook](BMAD.md) for story state. Start and successful review
update only the resolved app tracker. For a new app, plan its first story with
the explicit app folder and exact story key in the spec. The first implementation
start creates its tracker when necessary.

The generated web package reports `build`, `type-check` and `test:*` operations.
Supply the story when the operation exercises it.

```sh
STUDIO_PROGRESS_STORY=1-1-first-story npm run test:client --workspace @scaffold/example_shell-web
```

Existing app and release commands can use the same reporter.

```sh
python3 -B platform/builder-studio/report_progress.py run \
  --app example-shell --stage testing --check api-contract --story 1-1-first-story \
  -- python3 -m unittest discover -s apps/example-shell/api/tests
```

Use a stable, public-safe check ID. Repeat that ID at the same scope when retrying.
Studio displays each attempt and elapsed time, and counts a retry when a later
invocation follows a failed or cancelled check or the CI runner identifies a rerun.
A command interrupted before its terminal status remains pending. Arguments,
environment variables, output, account identities and private receipt contents
stay with the owning command. A reporting write failure is diagnostic and the
command retains its exit status.

The app folder holds additive `activity` in its existing Studio JSON. Application
checks use `studio-milestones/application.json`. Epic and story checks use
`studio-milestones/epic-N.json`. Scoped rollouts use `studio-delivery.json` with a
distinct rollout ID per release and can carry a parent epic. Studio uses those
observations for the displayed checks and rollout steps. Partial checks leave
full-scope milestones and historical rollout stages with their original authority.
The scaffold installer preserves evidence files and owner seeds on regeneration.

### Report approval and hosted delivery

Agents working on a manually authorized release record each actual request and the
corresponding grant against the same rollout and gate ID. Record the request when
presented and the grant after it is received, using a fresh gate ID for a renewed
request. A resumed session uses the original IDs for its still-pending request.
Use `--at` with timezone-aware timestamps when recording known boundaries from
the owner evidence. Each stage and gate stays attributable to the same rollout.

```sh
python3 -B platform/builder-studio/report_progress.py gate \
  --app example-shell --rollout release-20261130 --epic 1 --gate activation request
python3 -B platform/builder-studio/report_progress.py gate \
  --app example-shell --rollout release-20261130 --epic 1 --gate activation grant
```

Use the command wrapper with `--stage release --check activate` for the actual
authorized activation, then use `--stage production` for the actual hosted
readback. Choose `public-readback` for public frontend and shared API checks or
`authenticated-readback` for the real authenticated app workflow. Preserve the
existing owner command, approved inputs and receipt. See the release runbooks for
[Leave](../deployment/LEAVE_PILOT.md#builder-studio-rollout-reporting) and
[KDG](../../apps/kdg-capture/docs/implementation-readiness.md#builder-studio-rollout-reporting).

To follow hosted runs automatically while Studio is open, start it with the repository
that owns the production workflow. For a private repository, supply a token with Actions
read access in `STUDIO_GITHUB_TOKEN`, `GH_TOKEN` or `GITHUB_TOKEN`. Each minute Studio
checks the latest five main-branch production runs and up to three attempts per run.
It saves the observed checks in the corresponding app folders and shows sync status
below the portfolio. Set `STUDIO_GITHUB_REPOSITORY` once in the launcher environment
to keep the normal startup command. Exports read the saved records offline.

```sh
./scripts/run_studio.sh --github-repository Innodat/agriplatform
```

To backfill an older run, select it by run ID and attempt. Both paths read workflow
and job metadata using HTTPS GET. [GitHub workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)

```sh
python3 -B platform/builder-studio/sync_github_progress.py \
  --repository OWNER/REPO --run-id 123456789 --attempt 1
```

The importer recognizes app-specific browser checks and shared build, gateway,
activation and published/retained public readback for PtS and Scribeswell. GitHub
queue and job timing do not establish an approval interval. Hosted public readback
does not establish authenticated workflow verification. Use `--metadata` with a
local fixture containing `run` and `jobs` responses to verify the import offline.
[GitHub job metadata](https://docs.github.com/en/rest/actions/workflow-jobs)

### Leave investigation tools

Open the **Leave roadmap** for the wider delivery. Select E1–E8 to see each epic's story groups and follow a dependency directly to its story. E1 opens its active and backlog work first. Delivery IDs, titles and dependencies come from the existing source map. The sprint tracker supplies delivery state, including work still in review. **E1 checkpoint** opens the current handoff. Architecture, Verification and Browser captures show the draft editor's decisions, checks and Playwright screenshots. [Delivery map](../../_bmad-output/implementation-artifacts/leave-sprint-source-map.json) · [Sprint tracker](../../_bmad-output/implementation-artifacts/leave-sprint-status.yaml)

**Quality signals** shows the measured work behind each highlight. The draft API sample uses Ruff's McCabe complexity and the fraction of branches exercised by four focused test modules. For methods above complexity 10, Studio computes `CRAP = complexity + complexity² × (1 − branch coverage)³`. A score of 30 is the Studio inspection threshold. Check the database integration evidence for methods that these test doubles bypass. A separate row counts failed and errored test cases over executed cases. Workload attempts have their own denominator. The Access resolver's independent repair verification appears alongside the configured model for its observed work. [CRAP metric background](https://testing.googleblog.com/2011/02/this-code-is-crap.html) · [Draft API evidence](../../apps/leave/docs/testing/e1-d2-a-evidence.md)

The viewer reads the saved [focused measurement](draft-quality.json) and checks the fingerprints of the three source files and four test files. To refresh it, make Ruff available on PATH and coverage.py importable by Leave's selected API interpreter, then run `python3 -B platform/builder-studio/measure_drafts.py` from the root. An external instrumentation directory on PYTHONPATH can supply coverage.py. Refreshing runs the four local test modules and records their scope and tool versions. Opening Studio only reads the result.

Open **Delivery journey** to see selected E1 checkpoints in execution order. **Performance only** keeps both short regression attempts and the later full workload visible. Expand an attempt for its scope, measurements and source. The current acceptance gate comes from the live handoff. Add a release event when a deployment record identifies the release and environment.

**Verification** groups the quality strategies by story, proof or experiment. **Strategy library** explains each method and links back to specific uses, including reviews with no supported findings. The [strategy index](assurance.json) holds names, purposes and dated review summaries linked to the owning evidence. Studio reads run outcomes from their records. For model selection, distinguish confirmed implementation defects, coverage gaps, deliberate mutations and unresolved performance failures. Repeated attributable repairs on comparable work justify trying another model under the same acceptance conditions.

## What the developer should be able to do

- **Understand intent.** Start with a customer outcome, identify its owner and acceptance criteria, explore a proposed architecture change, and see which decision or assumption requires judgment before implementation.
- **Understand delivery.** Follow factory and application design, the roadmap, the last reported checkpoint, the next action and what newly discovered work means for the milestone. A recorded checkpoint has a source and time. A live agent or run needs an actual activity signal.
- **Verify selectively.** See the strategies chosen for the specific risk and stage. Inspect planned, executed, failed, inconclusive and outstanding checks, agent review findings and resulting repairs. Preserve previous attempts and their run/source identities. A missing receipt conveys unknown evidence. Human checks capture questions such as whether an employee understands a recovery choice.
- **Investigate across environments.** Start from a symptom, identify the affected workflow, environment and build or release, then follow evidence to the first divergence. Keep observations, proposed causes, fixes and verification distinguishable. A production incident should lead back to its release, change, owner and eventual fix. Build diagnostics and production observations retain their environment and access boundaries.
- **Steer agents with context.** Ask about a selected decision, test or incident, challenge an assumption, explore a what-if, and review the proposed change to the owning record. Interrupt the developer for material decisions and genuine blockers. Routine progress belongs in the workspace.

The developer should be able to return to Leave and answer, from the same screen, “What did we intend, what changed while I was away, and does anything need my decision?” If an answer still requires reading the whole handoff, use that example to improve the view.

The Thoughtworks interview describes feedback that enables agents to catch and correct problems. The Radar suggests varying human oversight by risk. In machon, the resulting evidence and decisions should be inspectable even when agents do the review. [Thoughtworks interview in The New Stack](https://thenewstack.io/harness-engineering-coding-agents/) · [Thoughtworks Technology Radar](https://www.thoughtworks.com/en-us/radar/techniques/risk-tiered-human-oversight) · [machon’s existing factory study](../docs/development/factory-improvement-study.md)

## Product direction

| Increment | Developer outcome |
| --- | --- |
| First local slice · Leave E1 | Browse the catalogue and follow a real workflow from intent to decision, tests, reviews, screenshots and build investigation. The current checkpoint reads the existing factory study record. |
| Requirements and project decisions | Capture or import a client request. Ask an agent to identify ambiguity and propose acceptance examples. Review edits to the project’s existing specification and roadmap. Render selected approved material into client proposals or DOCX/PDF specifications with Quarto. |
| Preview and builder integration | Open the maintained app and a freshly scaffolded sample at a named revision. Provide isolated synthetic personas through normal app authorization and labelled component fixtures for failure states. Reuse shared UI components, browser traces and the builder CLI. Add the scaffold check before generation or execution controls. |
| Architecture exploration and live activity | Widen the model beyond one workflow. Trial a reusable architecture viewer with dependency diffs. Connect agent questions to the selected objects and actual run activity. List intended versus observed dependencies, including the origin and limits of each finding. |
| Delivery and operations | Begin with links to specific CI jobs, releases, issues and monitoring views in the owning tools, such as GitHub and Grafana. Follow one production issue through diagnosis, repair, release and verification. Bring repeated operations into Studio individually. Deployment, feature switching, go-live and recovery use the established release commands and operator authority. |

The broader catalogue can show the owner-recorded build or maintenance lifecycle as each project joins. Leave and Reference continue as independent products that Studio can inspect. The CLI owns generation. The project owns requirements, accepted ADRs, tests and release decisions. Studio reads and links those records. Proposed edits to them follow the owning project’s process.

### Proposed Leave pilot for an agent-maintained roadmap

Start the roadmap at the outcome the developer cares about. Expand E1 to its stories, select a story to see its acceptance conditions and outstanding work, then open the specific run or decision. Offer a “What changed since my last look?” view from the Git diff between two selected revisions. Show added work, its reason and the milestone it affects. An open-ended investigation can have a next action even when its duration is unknown.

Leave already supplies part of this view. The draft editor's spec has a title and a stable `story_key` that joins directly to its sprint entry. On November 22 the spec recorded `done`, the sprint tracker recorded `review`, and opening-performance qualification at 500 and 1,000 employees was still open. These answer different questions. Show the story state on the roadmap and the scoped results on expansion. [Editor spec](../../_bmad-output/implementation-artifacts/spec-1-21-e1-d2-b-edit-autosave-close-and-reopen.md) · [Sprint tracker](../../_bmad-output/implementation-artifacts/leave-sprint-status.yaml) · [Qualification handoff](../../apps/leave/docs/activation-next-session.md)

| Roadmap question | Who supplies the answer? |
| --- | --- |
| What outcome are we building and where is the story in delivery? | Studio reads the title and story key from the spec and the delivery state from the sprint tracker. |
| What did we discover, why does it affect this milestone, and what happens next? | The delivery agent edits one item in a small, versioned YAML file owned by the project. Use a stable item ID, its parent story or milestone, a short reason for the change, the next action and a link to the owning evidence. Add a prerequisite only when the work actually depends on it. |
| Which checks were planned, and what actually ran? | Link the acceptance plan and read machine-produced receipts for executed checks. Keep the run identity and scope visible. A planned check without a result has unknown execution. |
| Why did we choose this design? | Open the original Markdown spec or ADR from the item. The owner keeps the rationale there. |

Trial instruction for the Leave coordinator: **When the plan changes, update the affected roadmap item in the same change. Record why work was added, deferred or unblocked, and link the evidence.** A routine retry appears through the run results. Where the structured item owns a recurring next action, the handoff can link to it. This keeps one editable home for each fact.

Start with Leave as the first consumer. Validate the small YAML file against a versioned schema and check its story references. Studio can emit JSON for the browser. Use ordinary delivery feedback to refine the fields. If agents repeatedly open a separate session or copy the same update into two files, simplify how the update is written. The first Studio slice still uses the existing handoff.

### Proposed story detail for model cost and delivery time

Keep the roadmap focused on outcomes and blockers. On opening a story, offer **Cost and time** alongside verification. Read the existing usage report through its spec reference and link the corresponding acceptance evidence. Agents already produce these records during delivery. [Usage reader and model-selection trial](../docs/development/bmad-codex-usage.md) · [Factory study protocol](../docs/development/factory-improvement-study.md)

Show the configured model and reasoning effort, observed requests, cached and uncached input tokens, and output tokens. Label billed cost as unknown when the report has no charge. If an applicable dated rate is available, show an estimate with its basis. Identify the observation window and scope. Keep overlapping snapshots individually inspectable and aggregate only attributable, nonoverlapping work.

For speed, show elapsed time from the start of work to independently verified acceptance when both endpoints are recorded. During work, show time to the latest verified checkpoint if available. Completed agent-turn durations include tool waits and can overlap. Put those durations in the detail with their coverage. Leave's own Open and Save latency belongs with product performance tests.

Compare similar stories or tasks using the same acceptance standard. Include the coordinator, reviewers, failed attempts and repairs wherever observed. Show the outcome and any coverage gaps alongside cost and time so the developer can judge whether a model choice helped deliver accepted work sooner or at lower cost.

## Working on Studio

This single-user tool grows through direct changes and feedback during ordinary delivery. For Studio itself, use a short change, try it against real local evidence, and add a focused regression where a misleading status, lost context or action against the wrong target is possible. Its own iteration does not require a BMAD planning cycle. Application and service delivery continue under their existing policies.

Keep the implementation local and read-only for the first slice. Only named evidence documents and synthetic captures are available over HTTP. Adding a new evidence source means selecting the displayable fields or reviewed material explicitly. Command execution, account impersonation, production connections and release activation are outside the first implementation.

Run the Studio checks with:

```sh
python3 -B -m unittest discover -s platform/builder-studio
```
