# E1-D1 local delivery evidence

D1 implements explicit create/resume of the caller's one organization/employment
application draft. The [approved persistence contract](../architecture/contracts/e1-draft-persistence-and-recovery.md)
owns behavior; this record supplies implementation and verification references.
D2 owns editing/autosave. No save, discard, submission, reservation, Drafts area or
ordinary own-read/create audit stream is added.

The maintained owner adopts optional `api.leave-drafts.v1`, requiring Choices, through
`--regenerate --adopt-leave-drafts`. The installer accepts only that additive recipe
and file inventory; it preserves existing owner seeds and journals generated writes.
The first D1 caught/killed recovery test exposed a missing transition in journal
restore. The same exact transition now protects both installation and recovery.

Migration0005 adds scoped lifecycle, active uniqueness and immutable compact outcomes.
All three tables force tenant RLS; actual API ownership additionally binds verified
People employment. The runtime has no DDL, ledger, cross-owner or receipt mutation
rights. Start locks scope, operation and draft in that order. It resolves a matching
receipt before new-generation/editability checks, never attaches an old result to a
replacement and emits acknowledgement only after commit. Reads use one snapshot.
Creation/ordinary resume have no duplicate audit rows.

Preparation retains verified Access/People observations privately. Discovery has no
invented effective date; dated evidence retains its timezone sources. A fixed shared
configuration guard protects dated source/date comparison through commit. Configuration
writers acquire its exclusive counterpart before row locks, including writers without
an organization selector. This briefly coordinates rare settings writes across the
owner; concurrent draft starts use shared guards. Undated preservation requires no
work-profile gate. Connections have a two-second local cutoff including commit and a
one-second lock wait inside the original ten-second execution budget. Cancellation or
response loss never establishes rollback.

SHA256-JCS fingerprints use the maintained neutral helper and pinned `rfc8785==0.1.4`,
without a key surrogate or changes to existing HMAC callers. Receipts store no input
snapshot. Tagged observation and compact result shape checks explicitly reject SQL-null
loopholes. Timestamps are projected to UTC independent of database session timezone.

My Leave reads context without starting anything. Apply is explicit; an unfinished
application appears as a small note. Opening reads current persisted values with no
editors or saved/submission feedback. The validated organization/draft URL supports
reload. Original-operation recovery is serialized and bounded: up to three lookups and
one identical retry in fifteen additional seconds. Exhaustion retains the same operation
for Retry. Lease cancellation blocks late disclosure/navigation after account or
organization changes. Confirmed read-only, setup, access, outdated and closed states
remain distinct.

| D1 criterion | Implementation and focused evidence | Native/browser requirement |
| --- | --- | --- |
| AC01 explicit empty start/resume | `api/tests/test_drafts.py`, `web/scripts/test-drafts.mjs`; no default selections and no read-created draft | Maintained/fresh real Auth/HTTP/PG start and unchanged persisted input |
| AC02 one active identity under concurrency | Scope insertion plus partial unique index and fixed lock order | Two simultaneous clients against independent API processes |
| AC03 original-operation recovery | Canonical counter/v4 validation, compact outcome, same-operation Retry controller tests | Lost committed response; old successful result after closure; unseen old generation |
| AC04 authority/setup separation | Retained discovery/effective observations; existing Context tests; terminal UI tests | Current authority, ended employment, missing timezone, other employee nondisclosure |
| AC05 atomic evidence/lifecycle | Null-safe input/evidence/result checks and immutable attribution | Required receipt failure rollback, RLS/privilege denials, closed-payload absence |
| AC06 stale responses and navigation | Original-operation controller, client validation and lease tests | Actual rendered Apply/open/reload/Close, delayed org/account response and narrow reflow |

Focused results are retained under `.local/e1-d1/20261108T061812Z/`.
`implementer-checks.json` and `implementer-*.log` retain the first affected run: 151 API
passes plus three sandbox socket errors; 119 helper passes plus one missing selected-Node
fixture binding; a newly introduced root-navigation regression and type failures. These
were investigated, not dismissed. The navigation guard now preserves ordinary `/`
entry and model names preserve the prior generated `Unresolved` export.

The initial D1 API RED was observed before implementation: six failures for the absent
`drafts` injection/routes/versioned summary/fingerprint. The transcript receipt was
`035381`; `implementer-initial-red.json` records its exact command and failure classes.
The additional actual restricted-role RED (`implementer-tag-red.json`) demonstrated
that an empty receipt result and untyped observation could commit. Its repaired
check (`implementer-tag-green.json`) refused malformed evidence; both isolated clones
were dropped. An additional observation-only INSERT uses a valid compact result and fails the named observation constraint (`implementer-observation-green-final.json`); its prior assertion expected an automatic constraint name and is retained as a nonpass. All these clones were dropped. These focused checks are not the final maintained/fresh qualification.

The repaired affected run is indexed by `implementer-final-checks.json` and its logs:
154 API, 121 neutral fingerprint, 170 web and 11 generator checks passed; builder
schema/type checks, build and composition passed. Its first web typecheck exposed the
OpenAPI name collision; final model/type checks are recorded separately. Vite reported
its existing large-chunk advisory. Exact selected tool arguments and working directories
are in those receipts. API types use owner OpenAPI and the pinned generator; common
empty-details validation remains strict, with a separate D1 typed error envelope.

The new maintained runner is `platform/builder-cli/scripts/prove-leave-drafts.mjs`.
It generates a fresh owner and previous0004 owner, binds current source, runs focused
suites and invokes `leave_drafts_native_fixture.py`. Only fixture startup/custody is
reused; old Context/Choices qualification is not replayed. The new native helper checks
real first-scope concurrency, unchanged input, compact outcomes, closed history,
rollback, restricted SQL, null-shape boundaries, timezone source coordination, actual
non-UTC API connections, controlled previous migration compatibility and failed-DDL
activation blocking. New rendered-browser and isolated production/migration image
checks cover both targets. The coordinator runs and records this final source-bound
proof and independent BMAD reviews after implementation freezes.

Scaffold impact: optional bounded pattern, exact additive adoption/recovery, synchronized
owner seeds, package/client inputs and fresh-owner proof. Shared UI impact: domain UI
stays in Leave; only SHA support is neutral and existing HMAC tests remain. Agent-context
impact: generated owner guidance records D1 commands and boundaries. Documentation
impact: this evidence, acceptance map, plan and handoff. ADR impact: existing accepted
decisions suffice; no ADR is changed.

Hosted A1/VERIFY, actual Microsoft/provider/device qualification and full E1 remain
open. This work changes no production/provider state, grants or retained fixtures;
there is no staging, commit or push. Final proof cleanup is reported from actual
supervisor/native receipts; absence of an outcome never means failed execution.


Coordinator D1 proof repair — 2026-11-08: the first full proof `proof-M18PBG`
reached actual concurrent first starts, then both returned safe `outcome_unresolved`.
Its API diagnostic files contained no payload or traceback; native/supervisor receipts
confirm normal unforced shutdown and no timeout. The proof remains a retained failure.
A new focused actual-runtime check (`leave_drafts_guard_check.py`) isolated the cause:
Context's configuration SELECT policy admitted only `own_read`, while D1's local source
guard correctly executes in `own_write`. All four source queries therefore appeared
empty, causing repeated fresh preparation until the original deadline.

Migration0005 now adds a SELECT-only policy for `own_write` with the same organization
and employment predicates. Migration0003 and existing configuration write privileges
are unchanged. The matching owner template is synchronized and normal regeneration
has refreshed the maintained manifest. The old native compatibility label now names
previous Choices0004 after the D1 upgrade.

Focused RED: `apps/leave/api/.venv/bin/python platform/builder-cli/scripts/leave_drafts_guard_check.py --baseline platform/deployment/.local/e1-choices/proof-fj6X6h/native/provisioning-private.json --output .local/e1-d1/20261108T061812Z/guard-mode-red`
returned exit1, zero visible configuration in `own_write` and `leave.draft_preparation_changed`.
The same command with output `guard-mode-green-final` returned exit0 after repair:
all four configured sources are visible, the actual guard succeeds, two concurrent
restricted repository starts produce one identity/one draft/two receipts, missing/wrong
organization and employment cases stay isolated, and configuration UPDATE remains denied.
These are controlled fixture observations, not an HTTP/provider acceptance substitute.
Every focused clone was dropped. `guard-mode-green` retains an intervening test-budget
nonpass after successful concurrent starts; the fixture now gives each read its own
fresh preparation within that same execution budget.

Affected checks after this repair: 56 D1/Context tests and three D1 generation/adoption/
recovery tests pass (`guard-mode-api.log`, `guard-mode-generation.log`). The new
source-bound consuming proof remains coordinator-owned; no full proof was replayed by
the implementer during this repair.

Coordinator pre-review proof `platform/deployment/.local/e1-d1/proof-gQp04r/proof.json`
passes20commands,56API/7web per maintained/fresh target,17native groups and10rendered
browser checks. It includes genuine first-start concurrency, closed-history replay,
atomic receipt rollback and two real-owner source/date races. All665captured source
hashes match before/after/current;15template pairs match. Both package/runtime/migration
image compositions pass.13shutdown observations are unforced;3stopped retained containers
exit0/noOOM/noDead; provider attachment exits0. Supervisor reports no timeout and cleanup.
The coordinator inspected all four desktop/narrow screenshots. Independent receipt:
`.local/e1-d1/20261108T061812Z/coordinator-pre-review-consuming-terminal.json`.
Six matrix rows are traced in `coordinator-matrix-audit.json`. Formal reviews remain pending.

Coordinator affected checks pass154API/171web/121neutral-helper. The first neutral-helper
run omitted the required selected-Node binding; configured121-case rerun passes. The
54-case builder run found two integration defects (maintained App template selection
and D1 catalogue ordering/qualification). Both are repaired; all6affected integration
cases pass. This is not a new combined54-case rerun. Exact receipts are
`coordinator-affected-tests-reconciliation.json` and `implementer-builder-integration-repair.json`.

Post-review repairs — 2026-11-08: the protected timezone guard now samples the
actual clock after awaited lock/query work, and checks that the entire remaining
selected two-second transaction deadline, including COMMIT, fits before the next
local date or applicable source boundary. It checks again after receipt writes.
Failure rolls back and returns to preparation outside locks within the original
budget. The dedicated draft connection explicitly selects READ COMMITTED before
its first transaction query, so a database default of REPEATABLE READ cannot retain
an earlier source snapshot after obtaining the shared guard. Owner seeds are
synchronized and the maintained manifest was regenerated through the owner tool.

Actual restricted-runtime RED/GREEN receipts in the same local frame:

- `review-boundaries-red/result.json` accepted all four date/source lock-wait and
  remaining commit-window cases, and accepted a numeric JSON revision receipt.
  `review-boundaries-green/result.json` rejects all four without receipt effects;
  migration0005 now requires the existing JSON string revision type and refuses the
  otherwise-valid restricted INSERT with no count change.
- `review-isolation-red/result.json` records the stale committed source revision
  under the disposable clone's REPEATABLE READ default. `review-isolation-green/result.json`
  records actual READ COMMITTED and reprepare without a receipt after a real source
  writer commits. No existing database/role default is changed.
- `review-preexisting-final/result.json` and its `focused/result.json` pass the exact
  combined boundary/isolation/numeric helper invocation used by the consuming proof
  against a controlled migrated D1 clone. Every inner/outer clone was dropped.
  `review-preexisting` retains an initial harness nonpass: raw DDL had not advanced
  the outer clone's Alembic ledger; the final setup uses the controlled migration tool.

Bookmarked current-read Retry repeats the validated draft path and never starts a
draft. `bookmark-retry-red-component/result.json` demonstrates the rendered defect
(one read, saved text absent); `bookmark-retry-cleanup-final/result.json` passes with
two reads, zero starts, unchanged URL and visible saved input. Auth/API responses are
explicit transport fixtures. The helper has bounded shutdown, handles an already
exited child, and records selected exit/signal, requested action, force and timeout.
The final browser exits0 and Vite exits143 after requested SIGTERM; both are confirmed,
unforced and without timeout. Earlier harness startup and cleanup-classification
nonpasses remain retained; they are not product RED evidence.

`manage-loss-replay-focused-2/result.json` adds genuine fresh provider sign-in and
protected Access grant revoke/restore over HTTP. With current own-read retained and
own-manage absent, an identical committed operation returns its original acknowledgement,
current saved input remains readable, input/revision/receipt counts do not change,
and a new operation remains denied. All owned services stop unforced, the provider
exits0, and the focused clone is dropped. The first focused attempt is retained as
a harness configuration nonpass (an unnecessary People setup key lacked its allowlist).

The maintained native consuming helper invokes the authority-transition regression
while services run, then the boundary/isolation/numeric and bookmarked Retry checks
after observed service shutdown. Its result stays incomplete until every post-shutdown
check passes; failures retain shutdown observations and persist failed status.
No earlier Context/Choices qualification is replayed. Focused affected checks pass
56 API tests,7 web tests,3 D1 generation/adoption/recovery tests and the web typecheck.
Exact commands, receipt paths and frozen source hashes are indexed in
`review-fixes-freeze.json`. Final consuming proof and affected regression runs remain
coordinator-owned; the implementer did not run full qualification during these repairs.

## Final local closure — 2026-11-08

Final post-review proof `proof-LtE4Y7` passes20commands,56API/7web per maintained/fresh
target,20native groups and10genuine-session browser checks.667captured source hashes
agree before/after/current;15owner/template pairs match. Both runtime/migration image
compositions pass.13native shutdown observations are unforced;3retained containers
exited0/noOOM/noDead, provider attachment0, supervisor no timeout/reported cleanup.
The separate bookmarked component regression passes2reads/0starts with its path retained;
its browser exit0 and requested-SIGTERM Vite exit143 are confirmed, unforced and bounded.
Four actual boundary cases and the nondefault-isolation/numeric-revision cases pass;
their disposable clone was dropped. Genuine own-manage removal preserves original
replay/current saved input and rejects a new operation.

All3BMAD review layers completed;6individual findings in5patch groups are repaired,
none deferred. Coordinator affected suites pass154API/172web/54builder. The unchanged
neutral helper retains121passing cases from its configured run. Exact commands/results:
`coordinator-post-review-affected-tests.json` and `coordinator-post-review-consuming-terminal.json`
in `.local/e1-d1/20261108T061812Z/`. Pre-review proof, product REDs, harness nonpasses,
preimages and original review diff remain retained. HEAD/index unchanged; no staging,
commit, push, production or provider mutation. Hosted A1/VERIFY/device/full-E1 gates
remain open. Continue D2-A, D2-B, D3, D4 and D5 under the existing local authorization.
