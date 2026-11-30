# App sprint tracking during BMAD Build

For a new approved application story, carry `application` (the directory name under
`apps/`) and its exact `story_key` into the spec frontmatter when BMAD prepares it.
Keep the story identity assigned by the owner plan. If the story is already tracked,
use its existing key. Legacy specs can use their exact key and owner context.
For app stories, replace the installed Build workflow's unsuffixed story-key lookup
and tracker reads and writes with this hook. Apply that rule in route selection
before dispatch and at every start and review transition on both Build routes.
The app tracker and selected spec supply the story key for implementation context.

At the actual start of implementation, after setting the spec to `in-progress`, run
the app tracker hook with the selected spec. The dispatch handoff includes this
command. Run it in the same position when implementing through the inline route.

```sh
python3 -B "{project-root}/platform/builder-studio/sprint_tracker.py" --spec "{spec_file}" start
```

When successful verification and review reach the normal BMAD review transition, run
the following before finalizing or committing. In Build this is the oneshot or present
step at the usual tracker sync point. In Build Auto it is the successful finalization
step before the clean checkout check. A failed or blocked review keeps the tracker state
at its last observed transition.

```sh
python3 -B "{project-root}/platform/builder-studio/sprint_tracker.py" --spec "{spec_file}" review
```

A non-story spec can produce no output. If the hook reports an absent or ambiguous
story, preserve trackers and report the diagnostic. The first ready story may create
the first app-specific tracker when both scope fields are declared, including an
approved first story that creates the app. For later stories use the app's
established tracker and planning.
The owner remains responsible for readiness and final acceptance.

Carry the resolved story key into generated build and test invocations as
`STUDIO_PROGRESS_STORY` for that app when the check exercises the story. Plain package
commands without a story still record their actual application check. Keep the variable
limited to the applicable command or session. Wrap relevant existing and native backend
build and verification commands with the [Studio reporter](README.md#report-local-builds-and-checks)
using the owning app and the actual story or epic. Use the same wrapper for legacy
browser and test entry points that lack generated reporting. Keep the original selected
toolchain, fixture custody and authorization. For release and hosted verification, follow
the [rollout commands and approval boundaries](README.md#report-approval-and-hosted-delivery).

## BMAD sprint planning

When planning or inspecting an application's sprint, establish the app directory from
the selected owner documents. Give the existing sprint planning script
`--status-file <implementation_artifacts>/<app>-sprint-status.yaml` on every generate,
regenerate, status and validate command. A confirmed repair uses the same file in
its validation, evidence gathering and regeneration. Use the selected app's epic
documents and `--stories-dir <implementation_artifacts>/<app>-stories` when generating
its plan. That refresh carries existing story states and adds the next planned story.

Run the app's normal BMAD generate command, including a confirmed fix, through the
tracker lock so a concurrent Build transition remains intact.

```sh
python3 -B "{project-root}/platform/builder-studio/sprint_tracker.py" run-plan -- \
  uv run "{skill-root}/scripts/sprint_plan.py" generate \
  --epic-file <owner-epics> --status-file <implementation_artifacts>/<app>-sprint-status.yaml \
  --stories-dir <implementation_artifacts>/<app>-stories --project "<app-name>" --date "<date>"
```

A legacy non-application sprint can use the installed skill's ordinary shared
path. Keep one tracker per app and resolve an ambiguous app before writing.
