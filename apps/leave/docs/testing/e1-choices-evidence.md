# E1 Choices construction and verification

**2026-11-08 — construction, three reviews and all repairs verified locally.**
This record does not close E1, D1/D2 persistence, hosted A1/VERIFY, Microsoft/provider
qualification or device acceptance.

Authority: [approved story](../../../../_bmad-output/implementation-artifacts/spec-1-18-e1-choices-draft-type-and-mode.md),
[choice resolution](../architecture/contracts/e1-draft-choice-resolution.md),
[input-v1](../architecture/contracts/e1-draft-persistence-and-recovery.md) and
[controlled provisioning](../../../../platform/docs/architecture/contracts/e1-controlled-provisioning-and-evidence.md).
Accepted ADRs are unchanged. Private preimages and focused receipts are retained at
`.local/e1-choices/20261108T052131Z/`.

## Delivered boundary

The private `GET /api/v1/organizations/{org_id}/draft-choices` checks current Access
own-read over HTTP without own-manage or People prerequisites. It reads explicit
published type/version pointers, fixed100-item UUID pages and an independent selected-ID
lookup from one repeatable-read local snapshot. Cursor content is versioned, canonical,
organization-bound and contains no authority. Reads do not select a policy using today,
mutate input, claim eligibility or require draft existence.

Migration0004 follows Context0003. Scoped foreign keys, stable code uniqueness,
published-version immutability, pointer-publication checks, server attribution/revision
and forced RLS protect the catalogue. Runtime has SELECT only. Separate restricted
`leave_operator` commands invoke fixed-search-path SECURITY DEFINER functions owned by
`leave_command_owner`. Protected principal/authority mappings supply durable executor
and exact command/org/optional-type authority. Create/archive, required configuration
change and compact operation outcome commit together. Replays serialize by executor/
operation and compare canonical input; outcome lookup rechecks current authority.

Configuration commands normalize only their code/name/mode ordering. Exact Python/SQL
canonical-byte agreement uses the closed RFC8785 subset for this schema: ASCII keys,
integer1, booleans/null, Unicode scalar strings and arrays. No floats or arbitrary
property names are accepted. SQL independently reconstructs and verifies bytes before
SHA256; no caller digest, HMAC key or sensitive payload snapshot is stored. Trusted
bootstrap uses an existing durable actor; no cross-owner actor table access or fake Auth
account is introduced.

Controlled `DraftChoices` receives the canonical input-v1 aggregate, generation,
editability and explicit transient first-choice eligibility from a replaceable host.
The first eligible new type initializes Full days only when offered. Restored/explicit
null and repair never refill defaults. Definitive obsolete choices clear only affected
selection fields with the contracted notice; read-only and failures preserve input.
All inactive date/duration groups and note text remain unchanged. Every request is
bound to a current Auth execution lease, organization, selected ID and input generation.
The delivered host is in-memory only; it adds no date/note editor, draft/save endpoint,
Saved feedback or submission implementation. Actual guarded save/reopen is D2 evidence.

Optional Leave-only `api.leave-choices.v1` requires Context. Public regeneration with
`--adopt-leave-choices` accepts only its exact additive recipe/contracts/file inventory,
preserves owner seeds and retains installer recovery. Maintained owner integration was
deliberate after matching Context seed preimages. Entry-only and Context-only scope is
unchanged; generated managed files were refreshed through the owning generator.

## Requirement traceability

| Source / matrix row | Focused verification and consuming obligation |
| --- | --- |
| Features§4/7; E1-AC03/04/05/07: scoped published metadata, pagination, selected outside page, no current-date policy | `test_selected_outside_page_and_safe_obsolete`, `test_actual_page_size_and_next_position_are_explicit`, all7 mode-subset cases, native realHTTP/pointer/pagination checks |
| E1-AC05/07/13: missing/archive/foreign/unconfigured versus broken/unpublished/unavailable | `test_archived_and_unconfigured_selection_are_definitively_obsolete`, `test_broken_published_metadata_is_unavailable`; native foreign/RLS/integrity checks |
| E1-AC03/04/07: first-choice default, no restoration/repair refill, byte-preserved inactive text | `only transient first new choice can initialize full days`, all7 mode-subset test, selected independent of page; native/rendered controls; guarded persistence remains D2 |
| E1-AC05/13/15: editable repair, read-only explanation, outage preserves Retry | `repair clears only definitive obsolete selection or disallowed mode; read-only preserves`, `outage preserves current input and retry obtains a fresh observation`; rendered controls |
| E1-AC13/15/16/17: stale input/account/org/refresh result, keyboard/focus/narrow layout | controller generation/account/disposal test, current execution leases; actual Chromium acceptance pending |
| E1-AC15/17: restricted configuration, replay/concurrency/conflict/revocation/rollback and no sensitive diagnostics | `tests/test_leave_operator.py` closed-schema/Unicode/array tests; actual restricted PostgreSQL native consuming proof pending |
| Typed wire/client integrity and release compatibility | required-discriminator schema test; OpenAPI/type generation/check, typechecks/build; actual controlled0003→0004/prior runtime/repeat and both images pending |
| Scaffold first consumer and preservation | `leave-choices-generation.test.mjs`; existing Context/entry/installer regression29passed; maintained/fresh consuming proof pending |

## Commands and actual observations

Selected tools are Node26.11.1/npm12.2.0 and Python3.15.0/uv0.13.1. The implementation
used Node from
`platform/deployment/.local/kdg-toolchains/0cc4bc48-505e-41c1-8876-25b2d49b5694/payload/node/bin/node`
and the existing Leave `.venv/bin/python`, backed by the same selected CPython payload.
No root dev/build command was used as repository verification.

| Command / boundary | Actual result / private receipt |
| --- | --- |
| API `cd apps/leave/api; .venv/bin/python -m pytest tests/test_draft_choices.py` before module creation | Collection RED: missing `draft_choices`; `api-red.log`. Prior wrong-cwd/import invocation was corrected before implementation |
| Selected Node `--test apps/leave/web/scripts/test-choices.mjs` before form source | Missing `draft-input.ts` RED; `web-red.log` |
| Selected Node `--test platform/builder-cli/tests/leave-choices-generation.test.mjs` before pattern/composition | Nonpass, `generator-red.log`; subprocess-restricted sandbox returned wrapper-level output. This is not a detailed per-case unsandboxed RED receipt |
| Template API `-k discriminator` before required-tag repair |1failed/4deselected, optional `status`; `schema-red.log` |
| Actual disposable migration / canonical SQL slices | Grant-after-owner-transfer failed42501, then fixed; exact schema1.0 JCS vector failed, then fixed. Coordinator retains `focused-ed8e5dfe`, `focused-3a8f255b` and passing follow-ups under `platform/deployment/.local/e1-choices/` |
| `.venv/bin/python -m pytest tests/test_draft_choices.py tests/test_leave_operator.py tests/test_draft_context.py tests/test_leave_entry.py` |88passed before the9 later pagination/subset cases; `api-green.log` |
| Full API `pytest` in restricted sandbox |140passed/3socket setup errors (`Operation not permitted`); `api-all-green.log` is the historical filename, **not a passing full-suite claim**. Requires unsandboxed full-suite qualification |
| Actual unsandboxed selected Node Choices/Context/entry/auth plus Choices generation suites |160passed, no skips; `web-generator-final.log` |
| Actual unsandboxed selected Node existing Context/entry/installer suites |29passed, no skips; terminal result retained by implementation session |
| OpenAPI export and generated TS client |Passed; subprocess-restricted Node generation EPERM was resolved by the authorized unsandboxed generator |
| Leave and builder `type-check`; Leave `build` |Passed; Vite reports its existing large-chunk warning |

Initial boundary REDs and later concrete repair REDs were observed as listed. Individual
matrix cases were added and passed in the focused suites; a separate pre-implementation
RED for every case was not retained. Test doubles establish wire/control behavior only,
not actual database grants, commits, rollback, migrations or browser acceptance.

## Five impacts and retained gates

Scaffold: optional proven owner composition, restricted setup/packaging guidance and
exact adoption. Shared UI: domain controls stay Leave-owned; existing semantic tokens,
labels, native keyboard selectors and shell leases are reused. Agent context: generated
owner guidance records the new surface and limits. Documentation: source-linked owner
readmes, plan/handoff and this evidence. ADR: existing accepted decisions suffice.

The coordinator owns the final source-bound native/browser/package proof and independent
BMAD reviews. Add their exact receipt paths/results before marking this story done.
Preserve historical Context fixtures and isolated activation packets. No commit/push,
production/provider settings, customer data or live grant mutation is authorized here.

### Consuming outcome-lookup repair

The coordinator's `platform/deployment/.local/e1-choices/proof-V6nroS/` ran both
targets'26Choices/operator API tests,8choice web tests, generated types/typechecks/build,
then failed the initial actual operation-outcome lookup. PostgreSQL reported42804:
a record variable named `found` shadowed PL/pgSQL's boolean `FOUND`. The migration
template and owner copy now use `saved` for that row and preserve the built-in
`IF NOT FOUND` branch. Existing and missing outcome lookups require the coordinator's
expanded actual PostgreSQL regression before another complete proof is claimed.
V6nroS is not passing consuming evidence. Coordinator confirmed complete cleanup:
8unforced process observations, container exit0 and provider exit0.

### Bounded valid Unicode-page repair

After the first complete proof-TALS7W passed, the coordinator reproduced a valid
100-choice page with120nonBMP-code-point names, bigint-max revisions and all3modes:
67770UTF-8bytes exceeded the shared private client's64KiB limit. The private transport
now permits128KiB only for Choices; other routes retain64KiB. No public client/API
signature changed. Template and owner client are synchronized, and public regeneration
updated the managed choice tests.

Two focused tests failed before this repair (`choices-client-bound-red.log`). The
repaired affected Choices/Context/entry web suites passed39tests with no skips, and
Leave typecheck passed (`choices-client-bound-green.log`). Cases prove the valid maximum
Unicode page, exact128KiB success,128KiB+1 refusal, and the retained64KiB/64KiB+1
boundary for language reads. The coordinator will rerun the complete consuming proof
against these final bytes before formal review.

## Pre-review consuming boundary — 2026-11-08

Final pre-review proof: `platform/deployment/.local/e1-choices/proof-ZWowBW/proof.json`.
All20commands passed; each target passed26API/operator tests and10web cases, generated
OpenAPI/type checks, typecheck and build.11actual native groups cover controlled
Context0003→Choices0004/repeat/prior Context compatibility, current Access→Leave HTTP,
restricted SQL/CLI, all7mode subsets, Unicode canonical binding, concurrent replay,
changed fingerprints, revoked authority/outcome denial, required-history rollback,
RLS, publication/immutability/FKs and archive preservation. Both maintained/fresh CLI
adapters actually committed/looked up/replayed and rejected forged actor flags,
wrong database targets and runtime credentials before writes.

16rendered Chromium checks cover both targets' keyboard initial Full days, real
restricted-mode reset, explicit mode preservation, controlled obsolete repair with no
default refill, controlled outage and real Retry, pagination, held response/org change,
account clearance, actual loaded read-only controls and narrow200% reflow. Controlled
transport responses are labelled; they do not substitute for native archive/HTTP tests.
Actual guarded repair-save/reopen remains D2.

Both runtime and migration images passed, including production imports, offline nonroot
health, migration head0004 and missing-credential refusal.627captured source hashes
match before/after/current bytes;15owner/template source pairs match.13shutdown
observations were unforced, final three stopped containers exited0/noOOM/noDead and
provider attachment exited0. Supervisor reports no timeout and reported cleanup.
Stopped fixture artifacts and controlled disposable roles/credential custody remain
retained; no resource deletion or production effect is implied.

The coordinator separately passed143API and48builder tests (the initial builder47/48
nonpass was catalogue ordering/qualification-branch coherence, repaired). Final Unicode
page tests prove valid67770-byte metadata, exact128KiB accept/oversize reject, and
unchanged other-route64KiB boundaries; affected39web cases/typecheck passed. The final
consuming proof includes both new cases. Root composition check passed independently;
it is not Alembic acceptance.

Private frame receipts: `coordinator-consuming-terminal.json`,
`coordinator-affected-final.json`, `coordinator-matrix-audit.json` and
`coordinator-container-states.json`. The latter independently inspects all9retained
containers across attempts: stopped0/noOOM/noDead. `coordinator-consuming-attempt01/02/03.json`
records failed V6nroS/sAm48N/fq5Hui with their normal shutdown. TALS7W is passing
pre-client-size-repair evidence, not final source. All focused clone attempts retain
results/source; their clones were dropped and their original baseline preserved.
The first parity helper accidentally included compiled cache; excluding bytecode/cache
restored the intended source comparison, with no source or test expectation change.
Three independent BMAD reviews and any triaged corrections remain before story closure.

## Review boundary — 2026-11-08

All three independent layers completed. Nine layer findings and two coordinator findings were classified individually:
two high/nine medium, grouped into
seven patches, none deferred. Spec triage records exact verification. Actual fresh
clone `focused-58edfa9e` confirmed JSON-null scope acceptance, leading-NBSP SQL/API name
mismatch and archive committing after observed row-lock wait plus committed authority
revocation; that clone was dropped. Original tests/source and nonpass receipt remain.
Other patches address exact Choices journal recovery, cancelled loading, notice
persistence, FEFF whitespace alignment and a missing type-specific authority regression.
ZWowBW remains passing pre-review evidence; current repairs need new source-bound proof.

## Final post-review closure — 2026-11-08

All eleven individually triaged findings in seven repair groups are closed, none deferred.
Exact Choices adoption restores all prior owner bytes/removes all eleven additions after
caught failure and SIGKILL. Cancelled refresh feedback settles without another per-edit
request; reset notices remain through automatic reloads. FEFF and Python whitespace
semantics agree across SQL/API/client; raw JSON-null organization scope is refused.
Exact-type authority is proved with A success and same-org B execute/outcome denial.

A further raw restricted REPEATABLE READ probe confirmed that the initial row-lock fix
could retain revoked authority (`review-fixes-01/focused-9bbf32ab/repeatable-read-commit.json`).
The SQL command and outcome entrypoints now require READ COMMITTED. Twelve actual raw
nondefault-isolation create/archive/replay/stale-outcome attempts are refused before
effects; the default-isolation observed-lock revocation check also passes. Two earlier
probes hit the Python connection guard and observed no lock, so establish no commit.
All focused clones were dropped; original receipts and copied source remain retained.

Final proof: `platform/deployment/.local/e1-choices/proof-fj6X6h/proof.json`, root terminal
75973 exit0. All20commands pass:28API/operator and13web cases per maintained/fresh target,
16native groups,18rendered checks and both runtime/migration images. Browser checks
now wait for settled automatic responses before asserting notices and change duration
while a refresh is held, proving loading ends before release without another GET.
627source hashes match before/after/current;15owner/template pairs match. All13shutdown
observations are unforced; three retained stopped containers exited0/noOOM/noDead and
provider attachment exited0. Native supervision reports no timeout and reported cleanup.
Independent closure receipt: `coordinator-post-review-consuming-terminal.json`.

Affected suites pass145API,165web and49builder tests, no skips; exact commands/results:
`coordinator-post-review-tests.json` and corresponding logs. Root composition check and
browser-helper syntax check pass. This closes local Choices only. Actual guarded draft
start/save/reopen, hosted A1/VERIFY, provider/device acceptance and full E1 remain open.
The original ZWowBW proof, all nonpasses and reviewed Context closure remain unchanged.
