---
title: 'E1-P1: Generate a runnable application foundation safely'
type: 'feature'
created: '2026-10-26'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '29c36462728b527614ab23211ff33aa2e34fe900'
context:
  - 'AGENTS.md'
  - 'platform/builder-cli/AGENTS.md'
  - 'platform/docs/architecture/contracts/scaffold-environment-and-generation.md'
---

<frozen-after-approval reason="Approved E1-P1 scope; user requested next and autonomous implementation with epic-level review">

## Intent

Deliver E1-P1's documented normal application generator by completing the existing
builder, renderer and preservation installer. Generate a runnable, owned React/FastAPI
health shell into an explicit permitted workspace target, prove the output with locked
dependencies and preserve documentation-only silos such as Leave. E1-ENV supplies the
selected toolchain and shared development/disposable acceptance convention.

## Boundaries & Constraints

Reuse the approved thin version1 recipe and existing builder owners. Public generation
supports only the four proven shell patterns (API, web, safe errors, saving.none);
Auth/service profiles remain candidate and are explicitly refused. Qualify/promote
only this shell scope using actual generated-output evidence, never an Auth readiness
waiver. Keep existing internal candidate renderers and KDG parity behavior intact.

Use Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1, shared npm workspace/root lock and
independent API Python lock. No runtime imports from other application/service servers,
no business tables, grants, employee records, authentication, provider configuration,
production, migrations on startup, commits or remote operations. Preserve all unrelated
dirty/concurrent work. User autonomy supersedes routine dirty-tree/spec approval stops.

## I/O & Edge-Case Matrix

| Scenario | Expected result |
| --- | --- |
| Valid shell recipe, display name, explicit local config, permitted target | Generate deterministic owned shell, examples, tests/commands, agent guidance and empty controlled owner migration layout |
| Existing documentation-only owner | Preserve every existing doc byte; add only nonconflicting destinations |
| Invalid/secret/unfinished config or unsupported Auth/service/options | Safe actionable stable error without secret echo or production fallback, before publication |
| Escaping name/path, symlink, another owner/source overlap or destination conflict | Refuse before replacing user content; no partial output claiming success |
| --check | Validate complete prospective installation without any filesystem writes |
| --regenerate | Preserve edited seeds/custom extensions; refuse managed drift; reuse journal/recovery protections |
| Same input/template/dependencies in clean permitted copies | Identical relevant sources/config and nonsecret generation manifest; no workstation paths/credentials |
| Generated startup/browser | Local API health and shell work; no startup migration/deployment credential or unintended production call |

</frozen-after-approval>

## Code Map

- `platform/builder-cli/src/cli.ts` is read-only recipe validation; retain its behavior.
- `src/recipe.ts`, `schema/scaffold-v1.json`, `schema/patterns-v1.json` own thin
  validation/catalogue. Add an explicit shell composition without broadening legacy
  candidate behavior; version1 may add optional bounded display/local inputs, required
  by the public shell command. Use loopback-only API origin/valid ports, no secrets.
- `src/application-renderer.ts`, `src/service-renderer.ts`, templates/application and
  templates/service supply proven neutral core maps. Public shell omits inert Auth,
  offline/write/database helper candidates and their commands. Root README collides
  with Leave's existing README; generate dedicated SCAFFOLD.md and web/API guidance.
- `src/scaffold-install.ts` already owns hash manifest, seeds, extension imports,
  lock/journal/recovery and safe paths. Extract nonmutating prospective preflight for
  --check; do not implement a second installer. Preserve compatibility tests.
- `scripts/test-generation-application.mjs` supplies root-lock capsule, offline clean
  install, independent API lock, real HTTP tests, client drift, type/build and browser
  health/outage. Extend/reuse its machinery to prove actual public CLI output.
- `tests/*`, builder README/changelog and mutable generation contract change together.
  Existing candidate proof descriptions remain explicitly scoped/history.

## Tasks & Acceptance

- [x] `tests/application-public-generation.test.mjs` — observe public generation acceptance failure first; cover every matrix row through public entry and installer tests.
- [x] `src/recipe.ts`, shell renderer/templates and `src/generate.ts` — implement the bounded public generate command with strict --config/--output and optional mutually exclusive --check/--regenerate, existing installer, safe permitted owner target, deterministic nonsecret inputs manifest, display name, local config, controlled migration layout.
- [x] `src/scaffold-install.ts` — reuse/extract read-only prospective validation; preserve journals/custom/seed recovery and conflict behavior.
- [x] `package.json`, schemas/catalogue and tests — expose documented command and exact shell-only support; generate schema through its owning exporter, retain existing candidate commands and KDG parity.
- [x] Qualification script/evidence — prove actual public-generated output installs from the root workspace lock, independently locks/installs API, passes focused API/client tests, type-check/build, real loopback health and desktop/mobile browser shell/outage. Include invalid startup configuration proof and deterministic two-target comparison.
- [x] Builder README/changelog, mutable contract, Leave evidence and custom sprint tracker — record exact traceability/commands/results and impact decisions; do not mark the epic or later authenticated reference delivered.

Given generated local configuration and locked dependencies, when documented generated
commands run, then install/type-check/tests/build/API health/browser succeed using
output rather than templates. Given an invalid required startup value, when started,
then fail safely before serving rather than falling back to production. Given API
startup, then no database access/migration credentials are required or used. Given
controlled migration layout, then only this owner is declared and no application
tables/revisions are fabricated. Given completing P1, then initial failure, public
output proof, preservation, exact commands and promotion scope are recorded.

## Implementation Notes

Root retains orchestration, native/process safety and final evidence verification.
Implementation agent may run required focused output proof using existing pinned
local tools and caches; preserve every failed proof. No npm install in checkout.
Shared UI: existing neutral shell only. Scaffold: public shell wrapper/owner templates
and tests. Agent context: generated actual commands/authoritative links. Docs: owner
runbook/contract/evidence. ADR: no accepted decision edits; mutable P1 shell composition
refines the unimplemented Auth-requiring public path without claiming Auth readiness.

## Spec Change Log

## Review Triage Log

| Finding | Verdict and verified evidence | Route |
| --- | --- | --- |
| B1 initial install recovery | medium: CLI manifest requirement precedes recovery, whereas installer publishes manifest last; existing initial-SIGKILL test establishes the reachable journal-only state | patch: admit guarded pending initial recovery before manifest requirement |
| B2 generated development journey | medium: browser fixture deliberately uses configFile:false/replacement proxy and imports main directly; it cannot establish emitted dev wiring | patch: actual documented API/Vite development journey with bounded cleanup |
| B3 proof dependency hashes | medium: source inventory includes renderer/template/schema and the proof entry but omits its imported process-runner and dependency qualifier; those owner implementations can drift undetected | patch: capture both imported proof dependencies |
| B4 fresh command sequence | medium: emitted web README lists type-check before its later client-generation paragraph, and fresh health adapter imports missing generated types | patch: one ordered executable setup sequence |
| B5 rendered display identity | medium: browser record explicitly has expected_text_verified:false; file tests alone cannot prove actual rendered brand/title | patch: assert configured brand and title in both actual viewports |
| B6 early proof failures | low: tool/cache validation occurs before creating proof.json; README's even-on-failure wording overstates retention for preflight refusal | patch: narrow retention promise to after successful tool/cache preflight |
| B7 cross-runtime config boundaries | medium: three real config consumers exist but runtime qualification proves only the HTTPS rejection; divergence would break API/web support for identical declared inputs | patch: shared meaningful boundary cases against actual recipe/API/Vite validators |
| B8 unbounded acceptance children | low: public acceptance spawnSync omits timeout, so a blocked child has no harness bound; no causality for the unrelated broad-suite stall is established | patch: fixed child deadline with existing failure assertions |
| B9 collision path diagnostics | false: required conflict reporting already occurs as stable scaffold_conflict without payload echo; neither the story nor README promises a path-valued error wire contract. Tests establish refusal and byte preservation; adding optional path details is not required to fix a broken behavior | reject |
| B10 initial RED provenance | medium: narrative observation lacks the exact executable/command and assertion outcome needed for the repository's ATDD traceability | patch: retain exact observed RED command/result with concrete test mapping |
| V1 development proxy proof | medium: pre-verified mutation removes generated proxy while existing browser proof still passes; actual documented dev path needs coverage | group with B2 patch |
| V2 initial recovery | medium: public missing-manifest guard prevents the existing installer's proven initial-journal recovery | group with B1 patch |
| E1 initial recovery | medium: independent edge tracing confirms the same manifest-last interruption is refused before recovery | group with B1 patch |

## Verification

Selected Node: `platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node`.
Run smallest failing public acceptance, affected builder tests/type/schema checks,
then generated actual CLI runtime proof and relevant KDG managed parity checks.
Record exact selected tools/cache paths, generated source hashes and command receipts.
Use `_bmad-output/implementation-artifacts/leave-sprint-status.yaml` key
`1-2-e1-p1-generate-a-runnable-application-foundation-safely` (custom tracker override).
No root build/dev command establishes this story.

Implementation evidence: public proof Y0fTkc passed all26 expected command outcomes
with27 deterministic files,7 real API tests, documented local startup, config failure
under ordinary/-O Python and Vite, type/build/client and desktop/mobile browser proof.
Read-only preflight against actual Leave docs passed. Full builder suite was interrupted
exit130 and remains unqualified; focused affected suites are separately recorded.

Final root focused run:51tests passed54.267s across recipe/schema/references, installer
preservation/extensions, application renderer and public generation. Builder type and
schema checks passed; KDG Auth/write/database managed parity passed.

Review closeout: B1/V2/E1 fixed by expected-identity-bound public recovery and actual
initial SIGKILL acceptance, retaining live/unknown/foreign refusal. B2/V1 and B5 fixed
by actual configured API/Vite dev proxy and brand/title browser journey; built browser
also verifies brand. B3 binds both proof helper sources. B4 orders generated setup.
B6 narrows preflight artifact retention; B7 executes10 cross-runtime boundary cases;
B8 bounds acceptance children to30s; B10 records the exact observed RED and test mapping.
B9 rejected on the recorded refutation. Final shAWpc source-bound proof passed28 expected
command outcomes, including generated dev and built desktop/mobile journeys with clean
shutdown; final53 affected tests passed45.063s. Type/schema and KDG Auth/write/database
parity passed. Broad builder regression remains explicitly deferred/unqualified.
No commit performed under the handoff's explicit no-commit boundary; custom Leave
tracking uses review as the delivered-story status. Epic1 and later journeys remain open.
