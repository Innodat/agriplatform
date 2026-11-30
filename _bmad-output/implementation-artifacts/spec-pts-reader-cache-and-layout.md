---
title: Fast, stable PtS reading with versioned local caching
type: bugfix
created: 2026-11-05
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: 99d9cdc9a8ef48040f24b4057189eeffe7003ffe
context:
  - AGENTS.md
  - platform/docs/architecture/decisions/0019-current-server-side-authorization.md
  - platform/docs/architecture/decisions/0055-authenticated-private-downloads-by-default.md
  - apps/pts/docs/RESEARCH_USABILITY.md
---

<frozen-after-approval reason="user approved the concrete caching, loading and layout recommendations and instructed go ahead">

## Intent

PtS clears poems and downloads megabytes again on focus/visibility changes; loading can remain indefinite and introductory chrome displaces reading. Preserve reading state, conditionally reuse a versioned local collection, bound failed requests and compact the reader. Prove a small reusable platform caching helper with PtS, retaining application-specific policy.

## Boundaries & Constraints

Always preserve current per-request account authorization, source rights, full copy/export evidence, session/account replacement and private-file cleanup. Persist only explicitly selected corpus JSON, scoped by app/API/account/query and cache format; authorization succeeds before restored bytes become visible. Clear caches on sign-out/account loss/replacement; reject late responses/writes. Treat storage corruption/quota/unavailability as cache misses and fall back to network/memory. Keep previous rendered content during ordinary refresh; never use a persisted cache as outage authorization. No offline authority promise.

User authorizes reversible implementation in the existing dirty workspace, preserving prior changes. No deployment, migrations, corpus mutation, authentication redesign, universal caching engine or rollout to other apps. Private files, exports and auth decisions stay uncached. Accepted ADRs remain immutable.

## I/O & Edge-Case Matrix

| Scenario | Input/state | Expected behavior | Failure handling |
|---|---|---|---|
| Focus/resize | loaded poems, repeated focus/visibility/resize | retain text, scroll, filters; no repeated full transfer; deduplicate checks | current denial clears protected state |
| Reload unchanged | persisted scoped collection + matching validator | authenticated conditional response restores collection without body transfer | outage does not reveal persisted bytes |
| Changed data | modified poem/rights/source/projection or cache format | changed validator/new download; compatible cache replaces old | corrupt entries/storage failure use network |
| Account/logout | denial, replacement or sign-out during delayed request | remove cached/rendered old data; late response cannot restore or persist | preserve existing cleanup recovery |
| Slow/failing load | hung fetch/body or overlapping filter requests | bounded loading, safe Retry without click; latest selection wins | cancel obsolete reads; no unhandled errors |
| Compact reader | desktop/mobile poems and sources | one app identity, no repeated description; collapsed summary; usable filters/details | accessible status/spinner; no horizontal overflow |

</frozen-after-approval>

## Code Map

- `apps/pts/web/src/main.tsx`: destructive focus listener at 351, request at 322, data effect at 342. Keep session/file-custody machinery intact; `clear()` also serves navigation, so distinguish cache invalidation from view clearing. `copy()` already fetches full citation on demand.
- `apps/pts/backend/main.py`: authorized collection/sources/detail routes, unconditional no-store middleware, CORS. `collection.select()` injects volatile `exported_at`; weak validators must exclude it and include representation/projection version, stable data and scope. Conditional requests authorize before 304. Opt-in lean list returns `citations={}` while retaining default full contract.
- `apps/pts/backend/contracts.py`, `tools/generate_contracts.py`: generated DTO owner; regenerate only if schema changes, never hand-edit generated files.
- `apps/pts/web/src/CollectionStats.tsx`, `style.css`: collapse statistics and remove duplicate title/intro without removing per-poem rights/quality evidence.
- `platform/*` are root npm workspaces. Add dependency-free `platform/browser-cache` with scoped versioned JSON cache, bounded persistence, stale-operation guards and focused tests; wire PtS package/Vite/TS paths and lock through package tooling. Do not use shared API-client (code generator) as runtime cache.
- `apps/pts/web/tests/reader.spec.cjs`, `playwright.config.cjs`, `tests/https-fixture.mjs`: existing HTTPS desktop/mobile fixture. `apps/pts/tests/test_api.py`: native TestClient boundary; new tests may use synthetic data instead of full private corpus.

## Tasks & Acceptance

- [x] `apps/pts/tests/test_reader_cache.py`, `apps/pts/web/tests/reader.spec.cjs`, `platform/browser-cache/tests/`: observe relevant red acceptance tests before implementing; protect matrix rows and current actions.
- [x] `apps/pts/backend/main.py` and optional app-local validator helper: additive conditional corpus reads, stable weak ETags, CORS; lean opt-in avoids duplicated citations. Preserve uncached default/export/private routes.
- [x] `platform/browser-cache/`, PtS package/Vite/TS config and root lock: reusable scoped JSON storage/conditional-read mechanics with bounded entries; no sensitive headers/tokens persisted.
- [x] `apps/pts/web/src/main.tsx` and optional reader request module: persistent cache integration, coalesced access revalidation without full refetch, abort/total deadline/retry, no stale races. Recheck on focus without blanking, handle token rotation without unnecessary body transfer.
- [x] `apps/pts/web/src/CollectionStats.tsx`, `style.css`, reader shell: compact header/navigation/filter spacing, collapsed summary and accessible initial/refresh progress.
- [x] `platform/docs/development/browser-caching.md`, helper README, `apps/pts/docs/VERIFICATION.md`: document opt-in shared conventions, PtS policy and exact evidence. Scaffold impact: document proven opt-in helper, no generator/schema switch. Shared UI: keep domain layout local, shared loading guidance only. Agent context unchanged; ADR impact follows existing authority decisions, no supersession. No schema/release migration needed; ordinary compatible frontend/backend release.

Acceptance: Given unchanged data, when reloading or refocusing, then network evidence proves body reuse and reading state retention. Given changed rights or denied access, when revalidating, then current data or denial wins. Given current reader actions, when copying/exporting/navigating on desktop/mobile, then citation/rights and cleanup protections remain intact.

## Implementation Notes

No intent gaps or irreversible actions. User approval applies to the above recommendations; no additional approval requested. Dispatch uses gpt-6.1-sol/high for contracts and concurrency. Preserve all unrelated existing dirty work; capture task baseline copies before edits for a scoped review diff.

## Spec Change Log

## Review Triage Log

| Finding | Verdict | Evidence and route |
| --- | --- | --- |
| Blind-1 | medium | Confirmed retained `data` survives a new query's failure while export uses the new query; patch clears old selection on selection changes, preserving same-selection refresh. |
| Blind-2 | high | Confirmed Sources decoder admits object-valued acquisition reason rendered directly as a React child; patch validates consumed acquisition/lead/contact fields and proves fallback. |
| Edge-1 | medium | Independently confirms the changed-filter/retained-result mismatch; same root as Blind-1, patch. |
| Edge-2 | high | Independently confirms persisted Sources acquisition corruption reaches React; same root as Blind-2, patch. |
| Verification-1 | medium | Pre-verified test gap: fixture returns lean data regardless of requested query, so removing browser opt-in would pass; patch fixture/assertions and fresh-copy evidence. |
| Verification-2 | medium | Pre-verified test gap: count eviction and single oversize tests do not prove aggregate-byte eviction; patch with individually admissible entries across formats/accounts and assert total. |
| Verification-other-1 | high | Reviewer executed decoder acceptance and React rejection of object reason; same Sources corruption root, patch. |
| Coordinator-1 | medium | Source trace: focus can admit a fresh corpus read while `signingOut.current` is true and logout awaits provider; effect/request admission currently check identity but not the sign-out state. Patch after reproducing held-logout focus; prevent new corpus reads/cache writes during sign-out. |


## Verification

Run focused red tests, shared-helper unit tests, PtS conditional API tests, existing affected API/contract suites, browser desktop/mobile suite, PtS frontend build, contract drift check and database composition check. Use actual installed package toolchain; report provider/live latency limits. Trace each matrix row to passing executed tests; retain commands/results here.


### Executed evidence — implementation handoff 2026-11-05

- Loaded every frontmatter context file before implementation. Dirty-file baselines:
  `/tmp/pts-reader-baseline`; task-only patch: `/tmp/pts-reader-cache.patch`.
- Red observed: conditional API 7 expected failures; desktop/mobile persistence and
  duplicate-heading checks 4 expected failures; hung-body checks 2 expected failures;
  helper module absent. Test infrastructure failures (missing psycopg, local async /
  HTTPS sandbox limits) were resolved before counting native behavioral failures.
- `npm test --workspace @platform/browser-cache`: 5 passed.
- `PYTHONPATH=/tmp/pts-reader-driver python3 -m pytest apps/pts/tests/test_reader_cache.py apps/pts/tests/test_api.py apps/pts/tests/test_research_use.py apps/pts/tests/test_collection.py apps/pts/tests/test_contracts.py apps/pts/tests/test_archive.py -q`: 38 passed.
- `npm run test:browser --prefix apps/pts/web`: final 178 passed (desktop/mobile,
  1.3 minutes). Log `/tmp/pts-reader-browser-final.log`. Targeted recovery log
  `/tmp/pts-reader-recovery.log`: 14 passed.
- `npm run build --prefix apps/pts/web`: passed; existing >500 kB bundle warning.
  Log `/tmp/pts-reader-build.log`. Helper log `/tmp/pts-reader-helper.log`.
- `PYTHONPATH=/tmp/pts-reader-driver python3 -m apps.pts.tools.generate_contracts --check`:
  passed; no DTO schema change or generated-file edit.
- Coordinator's `python3 tools/py/run_compose_supabase.py --check-only`: passed,
  15 migrations / 2 seeds / 5 function directories; no mutation.

| Matrix row | Executed requirement-to-test evidence |
| --- | --- |
| Focus/resize and reload | Native unchanged-authorized 304 tests plus versioned browser reader: conditional headers, body reuse, delayed-check geometry, scroll/details and event-burst coalescing |
| Changed data/format | API changed text/rights/source/schema/projection tests; helper scope/format mismatch tests; browser changed representation and corrupt/quota fallback |
| Account/logout | Browser persisted-cache replacement, late collection sign-out, token rotation; existing full authentication/private-cleanup suite; helper stale completion rejection |
| Slow/failing load | Helper bounded ignored-abort work; browser virtual-clock cold read survives 30 s, fails at 60 s, retries and rejects obsolete filter response; outage keeps persisted bytes hidden |
| Compact reader/actions | Browser collapsed summary, one identity/no intro/no overflow; retained filter/drawer/copy/export/source notice/navigation assertions on desktop/mobile |

User-reported legitimate slow transfers require a generous ceiling: PtS opts into a
60-second total deadline, including refresh/body parsing and changed responses; the
shared helper default stays 15 seconds. No pagination/background prefetch added.
Token rotation retains existing read-effect admission and revalidates with ETags,
which preserves same-account recovery without transferring an unchanged body.

Initial broad failures exposed incomplete legacy cleanup response fixtures (missing
required witnesses); those mocks now match the existing empty API contract without
changing assertions. Removing token-driven revalidation caused same-account recovery
to stay blank; restoring it fixed the substantive regression. The stable final run
passes all recovery cases. No auth/custody implementation was changed.

Scaffold/shared UI/agent context/ADR/documentation decisions are recorded in the new
platform browser-caching convention and PtS verification. No generator/schema switch,
migration, corpus mutation, deploy or accepted ADR edit. Provider/live latency remains
unverified; storage removal is best effort when storage itself is unavailable. Existing
HTTP no-store, current request authorization and private-file recovery remain intact.

Selected implementation model/effort: gpt-6.1-sol/high. Actual usage and elapsed model
versus tool/provider waits are owned by coordinator observation; no billing inference.
Implementation complete; coordinator review/triage remains pending.


### Coordinator completion — 2026-11-05

All three review layers completed against the task-only diff; no layer was skipped.
Every supported finding was patched, with no deferred findings. Duplicate filter and
Sources reports were grouped after recording individual verdicts. Sign-out focus was
also reproduced red on desktop/mobile (request count 1 → 2 while provider logout was
held), then guarded at focus, corpus admission and completion. Filter/Sources repairs
were proved by 10 red browser cases before implementation, then 50 reader cases passed.
The fixture now distinguishes full/lean representations and proves persisted lean data
plus a fresh complete copy citation. Aggregate-byte eviction across account/format
entries passes its new behavioral test. Source files stayed stable during final runs.

Coordinator directly verified final source and actual tool outputs:
- `npm run test:browser --prefix apps/pts/web`: **192 passed**, 1.3 minutes, final
  coordinator run after all patches (including existing auth/private-custody recovery).
- `npm test --workspace @platform/browser-cache`: **6 passed**, final repaired tests.
- `npm run build --prefix apps/pts/web`: **passed**, existing large-chunk warning;
  built JavaScript 569.24 kB / gzip 162.03 kB.
- Native API/contract/research/collection/archive command above: **38 passed** in
  coordinator execution, unchanged by frontend-only review repairs. One installed
  Starlette TestClient deprecation warning remains.
- Generated-contract check and composition check: **passed** in coordinator execution.
- Scoped `git diff --check`: **passed**.

Final app policy remains a bounded 60-second read, no pagination or prefetch. Expanded
platform guidance explicitly requires organization partitioning before organization
consumers adopt the account-scoped PtS pattern. Live hosted latency/proxy behavior was
not measured. Existing dirty work was preserved; no deployment or migration occurred.
No local commit was created: this task builds on pre-existing uncommitted PtS adoption,
and staging whole changed files would record unrelated work. Task-only baseline/diff
artifacts preserve the reviewable boundary without changing the user's Git index.

### Release packaging correction — 2026-11-05

Release preparation found that the explicit `apps/pts/deployment/verify_runtime.py`
`SOURCES` inventory omitted the new `backend/reader_cache.py` imported by `backend.main`.
Added that one source to the existing inventory; `INPUTS` and `package_runtime.py`'s
owner-code copying inherit the correction. No generated file, runtime policy, frozen
lock, migration or deployment changed.

Added `apps/pts/tests/test_runtime_sources.py`, which derives direct relative imports
from the actual entrypoint AST and checks both packaged owner-code and provenance
input inventories. Red: `python3 -m pytest apps/pts/tests/test_runtime_sources.py -q`
failed once with exactly `{'backend/reader_cache.py'}` missing. After the inventory
repair the same command passed: **1 passed**. No broad suites were run for this repair.
This is focused manifest-closure evidence, not a frozen-package/image import claim;
coordinator packaging verification in the isolated release candidate remains separate.

### Prepared release candidate — 2026-11-05

The deployed isolated source was identified as `7293caf739390857600bafd2d9e2213fecd270ef`,
already including the account-access adoption. Composed and committed only this task
on that parent in `.local/pts-reader-release-20261105` as
`7470628602584e3d912f624171c6889b3b79d91e`; the main checkout/index remain separate.
Preserved deployed `/pts/` asset base and regenerated only the cache package's lock
entries against the published lock. The isolated checkout is clean.

Selected-toolchain verification passed: 6 helper tests, 9 cache/runtime-inventory
tests and all 192 browser tests. Actual offline runtime packaging and Docker image
verification passed; an offline Python 3.15 image probe proved health, lean reads,
bodyless 304 and denial before reuse. The owning production frontend builder and
verifier passed. Compiled-artifact browser probes at desktop/mobile sizes proved
warm reload/focus reuse, retained details and no overflow/page errors with synthetic
transport. Scribeswell static files remain byte-identical to the previous primary.

The exact target, source/image/artifact identities, evidence limitations, activation
steps and previous-image/frontend recovery are recorded in
`apps/pts/docs/READER_RELEASE_CANDIDATE.md`. Local artifacts and receipts are retained
under `.local/pts-reader-release-evidence-20261105`. No production writes, registry
publication, Git push, migration or Netlify publication have occurred for this task.
Final production approval remains pending under the existing release policy.

### Approved publication and remaining gateway acceptance — 2026-11-05

The user explicitly approved the concrete API/frontend release. Production baseline,
rollback readiness, source and artifact identities were rechecked. Published the
exact PtS image (manifest `0f7cc3a…`, configuration `9a1ceb0…`), ran its offline probe
on the host, activated only PtS, and verified five other container IDs unchanged.
Published Netlify deploy `6aec2d0ce1915d44f8a21907`, attempt `2026110501-1`, source
`7470628…`. Ten live served artifact hashes and independent desktop/mobile public
reading, Studies presentation and PtS sign-in/deep-link checks pass. All six services
remain healthy/running, with no supervisor warnings or pending release markers.

Full live acceptance remains incomplete: the actual APISIX preflight omits
`If-None-Match`, blocking browser cache validation. Preserve the failed live receipt;
do not count the independent public-only probe as a cache pass. A focused gateway
regression failed red, then nine gateway/private-file tests passed after a three-line
renderer correction. Follow-up independent review found no supported issue. Source
`7d3781317d6bd18b4ff476cb5671c5b6333db343` and the exact route-only CORS diff are staged
privately, with an execution/recovery invocation and hashed configuration. The shared
gateway restart is outside the originally approved API/frontend mutations and awaits
explicit approval; it has not been applied. The application release card records
current results, exact scope and rollback. Scaffold/shared gateway renderer and
platform cache guidance improve in place; private-file/shared UI/agent context and
accepted ADRs stay unchanged. No migration, corpus/grant mutation or Git push occurred.

### Production completion — 2026-11-05

The user explicitly approved the additional gateway mutation. Applied the exact
prepared PtS-only CORS diff, recreating only gateway with its existing image and
preserved TLS. All five API container IDs stayed unchanged. The gateway exited
normally (signal 3, exit 0); supervisor warnings are empty. The live preflight now
allows If-None-Match, ETag is exposed, and anonymous conditional reads still return
401. The complete live probe passes ten served artifact hashes and both desktop/
mobile public reader, Studies presentation and PtS sign-in/deep-link reload checks,
with no overflow or page errors. Fresh host observation confirms six services,
five healthy APIs, exact configuration and no pending markers.

Frontend/API reader source remains `7470628…`; backend composition/gateway source
is `7d37813…`. App release card and sanitized publication evidence record exact
image configuration/manifest IDs, Netlify deployment, recovery and receipt hashes.
Original failed live acceptance is retained. No live authorized-session timing or
private-file-transfer retest is claimed; compiled authorized browser/package probes
and the actual gateway boundary are separately evidenced. Delivery and approved
production activation are complete; live user-perceived latency remains an honest
measurement limitation, not a fabricated result.
