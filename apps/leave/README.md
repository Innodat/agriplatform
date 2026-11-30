# Leave application

The approved local E1-A1 increment implements generated Microsoft entry, current
organization discovery, audited selection and a protected shell. Actual Entra/device
qualification and hosted verification remain open; requests, drafts and employment
administration are outside this increment. Product requirements live in
[features.md](./docs/features.md), delivery tracking in
[implementation-plan.md](./docs/implementation-plan.md), and accepted decisions in
the [ADR index](./docs/architecture/decisions/README.md).

## Architecture guide

The [architecture spine](./docs/architecture/ARCHITECTURE-SPINE.md) consolidates
accepted implementation boundaries, data and calculation rules, recovery targets,
and the contracts required before affected stories can start. It links existing
ADRs rather than replacing them. Story planning and the Phase 1 readiness gate
still govern implementation authorization.

## UX design handoff

The Leave UX contract is in [DESIGN.md](../../_bmad-output/planning-artifacts/ux-designs/ux-leave-2026-09-15/DESIGN.md)
and [EXPERIENCE.md](../../_bmad-output/planning-artifacts/ux-designs/ux-leave-2026-09-15/EXPERIENCE.md).
The [approved reference inventory](../../_bmad-output/planning-artifacts/ux-designs/ux-leave-2026-09-15/mockups/README.md)
separates current compositions from historical studies; the written contracts win
when a prototype simplifies an interaction. Review outcomes and source corrections
are tracked in the [resolution log](../../_bmad-output/planning-artifacts/ux-designs/ux-leave-2026-09-15/review-resolution.md).
Design approval does not establish browser accessibility or implementation readiness.

## Migration and opening-balance imports

MVP imports are consultant-operated. See the
[migration runbook](./docs/operations/migration-runbook.md) for source-balance
interpretation, validation, email approval, reconciliation, and the cutover checklist.
The runbook is a planning draft; executable tooling instructions will be added
when the import tool exists.


## Local entry implementation

`apps/leave.scaffold.json` is the bounded generator input. `SCAFFOLD.md` and the
API/web guides contain selected-toolchain commands. Browser Supabase use is Auth
only; protected business requests go through the Leave API to current Access and
restricted Leave storage. Run controlled migrations with separate credentials before
activation; API startup never migrates.

[Local A1 evidence](docs/testing/e1-a1-evidence.md) separates genuine synthetic
provider/SDK integration, controlled Microsoft callback tests and unavailable actual
Microsoft/device/hosted acceptance. No password UI or test-login route is provided.
Keep credentials in protected storage outside generated source, recipes and logs.


## Optional draft preparation context

This owner explicitly adopts `api.leave-context.v1`. `GET /api/v1/organizations/{org_id}/me/draft-context`
is a private read-only observation using current Access authority and People ownership.
The browser displays loading, setup, editable/read-only, denied and retryable unavailable
states under current execution leases. No working draft or submission action exists.
Missing or invalid work timezone does not prevent otherwise authorized preparation.

Runtime additionally needs `LEAVE_PEOPLE_ORIGIN` (the fixed compose origin is
`http://people:8000`) and the distinct `LEAVE_PEOPLE_SERVICE_KEY`; configure the paired
People caller policy deliberately. Never put service credentials in browser inputs.
Controlled fixture/deployment setup installs `btree_gist` before Leave0003; migration
never bootstraps extensions. Runtime has scoped SELECT only on the four context records.
No settings/profiles are seeded on API startup and no E2 administration surface is added.

Run `test:context` in the web workspace and
`node platform/builder-cli/scripts/prove-leave-context.mjs` with the selected tools.
Actual evidence and remaining scope are in `apps/leave/docs/testing/e1-context-evidence.md`.
A real rollout needs a new Context migration/service/source plan; the earlier A1
c76b28e/0002-only activation packet stays unchanged.

## E1 Choices

The optional `api.leave-choices.v1` composition requires Context. GET
`/api/v1/organizations/{org_id}/draft-choices` uses current own-read only, fixed
100-item UUID pages and independent selected-ID resolution in one local snapshot.
It reads the explicit published pointer without selecting a policy by today.

Protected setup adds `leave_command_owner` (NOLOGIN) and `leave_operator` (restricted
LOGIN); grant the command owner only to `leave_owner` for controlled migration.
Temporarily grant schema CREATE for function ownership transfer, then revoke CREATE.
Bootstrap `leave.operator_principal` with an existing durable actor and exact
`leave.operator_authority` command/organization/optional-type entries using protected
owner custody. Runtime has SELECT only. No browser or public administrative write.

`api/operator_cli.py execute --target PRIVATE_TARGET --command-file COMMAND` and
`outcome --target PRIVATE_TARGET --command leave_type.create --operation-id UUID
--org-id UUID --type-id UUID` support guarded local/CI disposable targets only.
Target files must be mode0600 in an owned mode0700 directory, name the guarded run,
reference its verified environment target digest and hold the restricted operator URL.
Creation uses explicit type/version IDs, normalized code/name, modes/applicability and
expected absence; archive uses exact type/revision. Retry the same operation or look up
its outcome under current authority. Receipts prove configuration commits only.

The canonical input-v1 controlled choice component has a replaceable in-memory host.
There is no date/note editor, draft/save endpoint, saved feedback or submission. D1/D2
own actual guarded save/reopen. Run API `tests/test_draft_choices.py` and
`tests/test_leave_operator.py`, web `test:choices`, builder
`tests/leave-choices-generation.test.mjs` and `scripts/prove-leave-choices.mjs`.

D2-B now provides the input-v1 editor, serialized autosave, truthful Draft saved and
safe Close/reopen using shared task/date/status/exit presentation. Run selected Node
with `npm run test:draft-editor --workspace @scaffold/leave-web` for focused scheduling
and command recovery. Run `platform/builder-cli/scripts/prove-leave-draft-editor.mjs`
for maintained/fresh real synthetic browser and agreed workload proof;
`--correctness-only` explicitly leaves performance pending. Evidence and open gates:
[docs/testing/e1-d2-b-evidence.md](docs/testing/e1-d2-b-evidence.md). No calculation,
submission or employee discard journey is supplied by this increment.

Use the short regression for latency-sensitive development changes: add
`--short-regression --reuse-prepared=proof-PUfRbt` to the editor proof command with the
retained synthetic fixture/qualified dependencies. It measures240saves and12Open/Close
at500employees after30s warmup and60s measurement, at unchanged load/latency targets.
It is a coarse screen, always performance_qualified=false;12journeys cannot reliably
characterize tail latency or longer stability. The ordinary command retains full
500/1000qualification(120s warmup/600s measurement per scale,2400saves and at least100
Open/Close each). Use full checks at performance-sensitive/qualification checkpoints,
not automatically after every edit. Exact focused commands, matched slow/current
calibration, setup/total wall times and limitations are in the linked evidence.

Known editor access denial removes protected form input and retained My Leave draft
metadata/actions. The denial task keeps Back available; a fresh authorized context
read is required before the background can return.
