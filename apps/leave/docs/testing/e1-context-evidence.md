# E1-CONTEXT construction and verification

**2026-11-08 — final repaired consuming proof and all three BMAD reviews complete.** The complete
maintained/fresh native/browser/package proof passed. These results do not close
full E1, hosted A1/Reference VERIFY,
Microsoft/provider qualification or device acceptance.

## Authority and delivered scope

Sources: [approved delivery spec](../../../../_bmad-output/implementation-artifacts/spec-1-17-e1-context-draft-preparation.md),
[timezone configuration](../architecture/contracts/e1-work-timezone-configuration.md),
[draft contract](../architecture/contracts/e1-draft-persistence-and-recovery.md) and
[Identity/Access/People contract](../../../../platform/docs/architecture/contracts/identity-access-employment-e1.md).
Accepted ADRs are unchanged.

`GET /api/v1/organizations/{org_id}/me/draft-context` checks current own-read and
own-manage using canonical Access decisions, verifies own People discovery, and reads
Leave configuration coherently before any dated People interpretation. Dependencies
have three-second waits inside one ten-second execution budget, including response
preparation. No HTTP runs inside the local configuration transaction. Private/no-store
responses contain typed setup/editability/notices and no draft existence or generation
claim. Missing/invalid timezone uses undated ownership without inventing employment
status; host-dependent `localtime`/`posixrules` are invalid work timezone inputs.

Leave0003 owns organization settings, stable profiles, immutable timezone versions with
retained UTC applicability and employment assignment/override history. It enforces local
organization-preserving references, nonoverlap, server attribution/revisions and forced
RLS. `leave_runtime` has SELECT only on these records. Controlled fixture setup installs
`btree_gist` explicitly before migration. There is no employee master, startup seed,
administration API, draft/scope/receipt table, start/save/submission or eligibility promise.

The optional `api.leave-context.v1` composition requires Leave entry. Public
`--regenerate --adopt-leave-context` permits exactly its additive recipe/contract transition,
preserves existing owner seeds and uses the installer journal. Caught/killed recovery
tests restore the exact entry manifest and remove only newly introduced files.
Entry-only generation retains its previous scope. Maintained owner integration was
explicit; managed output was regenerated through the public generator.

## Requirement-to-test traceability

| Context requirement / spec matrix row | Actual evidence |
| --- | --- |
| AC01: current/future/ended ownership and server business date | `test_context_current_future_ended_and_server_business_date`; actual current/ended Access→People→Leave HTTP in native receipts |
| AC02: identity setup, no employment/periods, permission precedence, denial versus outage | Focused API tests for each typed result; native current own-manage revocation and no cross-org scope disclosure |
| AC03: explicit/default/override, archived/cross-org references, retained UTC intervals and travelling browser | Resolver tests; actual native missing-default, archived explicit and valid/invalid override HTTP observations; real PostgreSQL constraint failures; Chromium timezone `Pacific/Honolulu` |
| AC04: wrong identity/scope/date, malformed/oversized response, dependency/deadline failure | Production HTTP-adapter tests, total-deadline cancellation and closed response validation; no payload logging added |
| AC05: delayed org/account response, loading/setup/read-only/denied/Retry and no draft action | Five client/controller tests; actual maintained/fresh Chromium current/ended/loading/outage/race/account-clearance/reflow journeys passed; final helper additionally asserts controlled typed setup/denial rendering |

Draft writes, lifecycle/revision mutation races, active-draft discovery and scope generation
remain D1/D2 obligations. Preparation observations grant no future write authority.

## Commands and observed results

Selected Node is
`platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node`;
selected Python is `.local/leave-content-read-20261027/owner-env/bin/python`.
The new proof records Node26.11.1, npm12.2.0, Python3.15.0 and uv0.13.1.

Private frame: `.local/e1-context/20261107T202857Z/`.

| Command / boundary | Observed result / receipt |
| --- | --- |
| Initial API, web and generator acceptance RED | `atdd-observations.json`; original 12 API failures, missing web controller, recipe/adoption rejection before implementation |
| Host-timezone and OpenAPI discriminator RED | `host-timezone-red.log`: 2 failed; `context-schema-red.log`: 1 failed |
| Selected Python `-m pytest apps/leave/api/tests/test_draft_context.py apps/leave/api/tests/test_leave_entry.py -q --tb=short` after the schema repair | **67 passed**, `context-schema-green.log` |
| Selected Node `--test --test-isolation=none apps/leave/web/scripts/test-context.mjs` | **5 passed**, `context-client-final.log`; Leave TypeScript `--noEmit` also passed |
| Coordinator affected API and bounded builder/schema/entry/context/installer suites before the final discriminator repair | **112 API passed; 42 builder passed**, no skips; `coordinator-final-tests.json`. The later focused repair has the separate 67-test receipt above |
| Export OpenAPI, regenerate types, Leave type-check | Passed after discriminator repair; generated types and owner seeds/templates synchronized |
| New explicit adoption/recovery acceptance | **4 passed**, `generator-context.log`; prior nonpass argv-limit attempt retained as `generator-installer-nonpass-argv.log` |
| Root composition plan | Coordinator passed `python3 tools/py/run_compose_supabase.py --check-only`; `coordinator-composition-check.json`; no Alembic acceptance implied |
| Complete final maintained/fresh proof | `platform/deployment/.local/e1-context/proof-S9vSlz/proof.json`: **20 commands passed**, each target **67 API/entry tests and 28 web tests**, generated types/check/build, **10 native groups and 12 rendered browser checks**; both runtime and migration images passed. Coordinator independently checked597source hashes, before/after equality and current bytes; `coordinator-consuming-terminal.json` |

The incomplete full run `platform/deployment/.local/e1-context/proof-9ICuGB/` completed
both targets' then-current **66 API/entry tests, 28 web tests, type generation/check,
type-check and build**, plus native HTTP/configuration/RLS/constraint checks. It was
interrupted in browser qualification and is **not a passing complete proof**.
Its provider exited255; native `terminal-reconciliation.json` records actual custody,
incomplete private carriers and process/cleanup uncertainty. No graceful cleanup or
source-after reconciliation is claimed.

Earlier `proof-OHVmJO/retry-3/native/browser-result.json` and retry5's matching browser
receipt establish both actual rendered targets' current/ended, delayed response, account
clearance, retry and narrow reflow checks. Retry5 also passed local package verification
and isolated production imports for target0 before interruption. Its stopped provider
and exact runtime-container checks are recorded in its terminal reconciliation receipts.

The resumed Docker failure is retained in `package-resume-target0.log`.
`package-diagnostic-transfer.json` proves no missing or changed bundle inputs: only the
bundle root directory mode differed (private export0700 versus Docker target0755).
The fixture now exports credential-free packages in a child with explicit umask022,
retaining the private0700 fixture parent. The final S9vSlz proof establishes both runtime
and migration images, including nonroot runtime health, migration head and missing-credential
refusal. Its13shutdown observations contain no forced termination; all three containers
and the provider attachment exited0. Earlier interrupted shutdown uncertainty remains
historical and is not presented as graceful recovery.

`attempt-outcomes.json` indexes every retained nonpass/interrupted attempt and its actual
cleanup/terminal receipt. Failed artifacts and the reviewed A1 activation packet remain
preserved. Generic builder preimages reconstructed under `reconstructed-preimages/`
match the original root-before hashes exactly. External commit `ab3d667` changed
PtS/Scribeswell work; no Context action changed HEAD/index or folded that work into this scope.

## Consuming proof and release boundary

The coordinator ran the final stable source directly with a retained tool handle:

```sh
platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node platform/builder-cli/scripts/prove-leave-context.mjs
```

It created maintained/fresh-source targets and bound actual Access, People, Directory
and imported startup/custody helper source before/after. Native evidence records the
guarded template database, provider setup carrier and Auth-baseline hash; credentials
remain private fixture inputs. Real HTTP, original restricted logins, migrations/previous0002,
rendered UI, runtime/migration packages and bounded shutdown passed. Do not rerun retained
A1/adoption/profile/240-test proofs. All three BMAD reviews completed; six separately triaged findings were repaired, none deferred. The final post-repair boundary below supersedes the earlier source qualification.

The retained reviewed A1 packet is source c76b28e plus Leave0002, preserving six existing
images. Context adds People consumption and Leave0003: a later real rollout needs a
separate concrete source/service/configuration/migration/recovery plan and actual People
availability. No production activation, publication, migration, commit/push or real grant
change was authorized or performed by this local construction.

Scaffold impact: optional bounded domain composition and existing generic installer reuse.
Shared UI: existing primitives; domain messages/controllers remain Leave-owned. Agent
context: generated owner guidance. Documentation: this evidence, owner READMEs, handoff,
plan and acceptance map. ADR impact: none; existing accepted decisions govern.

## Final repaired boundary — 2026-11-08

The earlier S9vSlz boundary is pre-review evidence. Final repaired proof:
`platform/deployment/.local/e1-context/proof-8cLqQD/proof.json`.
Coordinator independently verified20commands exit0,71API/entry and29web tests per
maintained/fresh target,12native groups,12rendered checks and599source hashes equal
before/after/current bytes. Both runtime and migration image checks passed. All13shutdown
observations were unforced; three stopped containers exited0 without OOM/dead state;
provider attachment exited0. Native supervisor reports no timeout and confirmed reported
cleanup. Stopped fixture artifacts remain retained. Earlier interruption uncertainty is unchanged.

Post-repair affected suites passed117API and46builder tests. Focused repair verification
passed47API,6web,25installer/generator,1selected-Python timeout and2actual PostgreSQL
checks, plus TypeScript. The private frame's `review-fixes-01/verification.json` records
exact commands, initial failures and focused results; `coordinator-post-repair-*.json`
records final coordinator results and independent source/container checks.

The six repairs enforce strict string enums, collision-free filename inventories,
current own-read after manage denial, native timeout cleanup evidence, populated
employment-specific RLS and actual historical/current/future UTC SQL boundaries.
Every finding was classified separately (one high, five medium), all patched, none
deferred. AC03 now includes actual assignment/version selection immediately before/at
both UTC transitions. AC02 includes denied/unavailable/changed-identity read rechecks
without People/configuration disclosure. AC05 includes malformed array-enum rejection.
Context local construction/review is complete; actual hosted A1/full E1 remain open.
