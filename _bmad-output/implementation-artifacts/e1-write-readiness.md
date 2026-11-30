# E1-WRITE investigation and readiness — 2026-10-28

The user approved the concrete spec at BMAD checkpoint1 on 2026-10-28 and explicitly
authorized implementation in this session. The investigation below records the
pre-implementation findings as history; its prerequisite results do not themselves
claim generated/API/database acceptance. Current implementation evidence is recorded
in `apps/leave/docs/testing/e1-write-evidence.md`; independent review remains required.

Spec: [safe owned backends](spec-1-11-e1-write-safe-owned-backends.md).
Wire/schema/permission/canonicalization/retention authority:
[reference contract](../../platform/docs/architecture/contracts/generated-owned-write-reference.md).

Baseline full HEAD: `7eb27133a887b481e84b0c2f2ce2de5c5c112e55` on `main`.
The tree was already dirty, with staged/untracked and concurrent owner work. User
explicitly authorized preserving it while proceeding. No stage/commit/reset occurred.
Planning owns only the new spec, this record, the new contract, minimal current handoff/
tracker annotations and the necessary narrow epic-context refresh. Recheck HEAD/source
and changed-file ownership before implementation; do not restore the baseline wholesale.

Resume inspection found concurrent HEAD advanced to
`f77c257321fd91ef631cb40a9918637c9412df1b` (KDG synthetic administrator portal).
That commit and current on-disk planning edits are preserved; the original baseline
above remains the investigation baseline. Final `git diff --check` passed. No new
runtime proof is implied by this source recheck.

## Focused KDG/shared comparison

| Requirement | Existing evidence/source | Reuse/adapt/missing |
| --- | --- | --- |
| Bounded verified transaction context | `apps/kdg-capture/docs/WRITE_CONTEXT_EVIDENCE.md`; canonical `platform/builder-cli/templates/application/write-tools/transaction_context.py` and tests | Reuse strict/redacted context, transaction-local GUCs, READ COMMITTED, freshness and statement/lock/transaction bounds. The document describes earlier14-test extraction; current canonical helper has26tests and includes operation locking. Shapes do not establish authority. |
| Scoped retry serialization | Canonical `OutcomeKey`, `outcome_lock_key`, `outcome_lock`; builder `tests/write-context.test.mjs` | Already promoted. Stable v1 scoped lock and busy classification need no new extraction. Prove DB uniqueness independently of advisory hash and use current helper rather than older duplicates. |
| Atomic owned writes and receipts | `apps/kdg-capture/docs/NATIVE_CAPTURE_COMMIT_EVIDENCE.md`, `write-candidate/operation_outcomes.py`, `capture_create_handler.py` | Proven techniques: plain receipt INSERT inside owner transaction, explicit models, safe lookup, return after commit, restricted persistence, rollback/concurrency/reconnect proof. KDG tables/models/child/questionnaire/assignment/history remain KDG-owned; no server imports. Historical create evidence is not a claim that later KDG HTTP/recovery work is absent. |
| E1 changed-input rejection | KDG deliberately replays first committed result even for changed input; `platform/builder-cli/examples/owned-service/command_fingerprint.py`, `tests/atomic_write_sample.py`, `WRITE_ATOMIC_EVIDENCE.md` offer different proven candidates | Adapt the neutral JCS/HMAC candidate, not KDG replay semantics. Private scoped fingerprint binding, exact-input race/retry, retained keys/versions and fail-closed lookup are required. Atomic candidate historical native proof records100combined cases; not rerun or credited as E1 API proof. |
| Current HTTP authority | Delivered Access `caller_policy.py`, `capability_contract.py`, `/v2/check`; KDG handler demonstrates external checks before DB locks | Reference app/read/create permissions and key policy already exist. Adapt bounded outbound POST and closed validation using delivered People/Access techniques; no People-only context endpoint or KDG fixed-org/all-assigned policy. No employment prerequisite. |
| Restricted database/attribution | KDG native proof plus completed People/Access owner evidence | Reuse focused native assertions and role/fixture guard techniques. New reference schema, forced RLS, actor/UTC triggers, receipt account isolation, rollback/pool reuse and runtime DDL/cross-owner denial remain unproved. |
| Public generation/regeneration | Existing public shell, public PostgreSQL service, installer, generated migration/packaging tests | Application public route is health-only; internal application renderer emits write-tools but is not a public protected-write generator. Missing bounded application PostgreSQL composition, actual routes/migration/tests and two-target proof. Adapt service build-time machinery and application owner paths; no service engine or shared runtime. |
| Cancellation/recovery/diagnostics | Current KDG owner orchestration, People cancellation-safe connection work, canonical helper postcommit deadline check | Owner adapter must bound driver/cleanup waits; server timeouts alone are insufficient. New proof covers lost acknowledgement, absent-as-unresolved, safe errors, API→Access tracing and diagnostic-export failure without changing business success. |

The command contract now declares exact wire fields/statuses, operation key, ASCII
label meaning, canonical document/version, HMAC metadata and key custody, lifetime
retention, unknown-version rejection, no payload snapshot, attribution and migration
boundaries. These are technical sample choices; no unresolved product intent question
or proposed change to KDG behavior remains.

## Completed predecessor continuity

`spec-1-10-e1-people-own-employment.md` is done; tracker review is the existing epic
gate, not an unfinished People implementation. Its Code Map/task list and final Design
Notes/review log establish generated PostgreSQL ownership, current bounded HTTP,
accountless controlled provisioning, independent pins, cancellation cleanup and source-
bound proof. Reuse these patterns/contracts; do not repeat predecessor research/reviews.

People checkpoint final evidence:113People tests,143affected Access tests,41native
checks and16real provider/HTTP/CLI cases. These are retained predecessor results, not
reruns here. Studies release failure is resolved by2026-10-28 follow-up9tests/12subtests;
the historical180second broad builder sandbox timeout remains open as a verification
limitation. No root-wide verification command exists.

## Fixture and tooling custody before native checks

No native checks, Docker lifecycle, grant provisioning or migration ran in this phase.

- Approved Leave run is `88a737dd-ad7b-429a-a83c-5d103716d659`, loopback DB55582,
  with guarded topology in `services/access/tests/identity_native_guard.py` and
  `platform/deployment/environments/leave-local.json`. Predecessor says stopped,
  not live-inspected here. Recheck exact target/container/network before any native use.
- Preserve the stopped run's volume/history and every failed fixture. Never rerun
  preparers, downgrade or reset retained databases. Create fresh guarded scratch
  databases/roles and isolated output paths on that topology for each new proof.
- `.local/leave-discovery-20261027/qualified-v3/` retains a129-app intentional
  rejection fixture; it is unsuitable as positive source. Retained `review-v1-positive`
  and `.local/e1-people-20261027/positive-people-private/` provide compatible custody
  references; inspect guard/metadata privately before cloning, never dump credentials.
- KDG retained fixture/data and current `docs/next-session.md` restrictions remain
  binding. Do not read/run/copy/hash its prohibited `migrations/tests/schema_fixture.py`.
- Retained selected Node:
  `platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node`.
  Confirmed v26.11.1. Existing neutral Python:
  `platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`.
  Confirmed3.15.0, SQLAlchemy2.1.4, rfc8785 0.1.4, pytest9.1.1. People/Access owner
  virtualenvs and locks remain independently owned. uv0.13.1 is retained under
  `platform/deployment/.local/kdg-toolchains/`; select/check its exact existing binary
  before lock/build use, do not install a floating toolchain.
- New carrier keeps public-service pins: FastAPI0.143.0, uvicorn0.54.0,
  pydantic2.14.1, SQLAlchemy2.1.4, psycopg3.3.6, Alembic1.20.0, httpx0.28.1,
  pytest9.1.1; add already-proven rfc8785==0.1.4. Independent API uv.lock; no
  nested frontend lock or root npm build/test claim.

## Checks actually run here

From repository root; `N`/`P` below mean the exact selected Node/Python paths above,
not new command wrappers. All checks concern existing helpers, not new E1 acceptance.

| Exact command (with the documented executable substitution) | Observed result |
| --- | --- |
| `N --version`; `P -c 'import sys,importlib.metadata as m;print(sys.version.split()[0]);print({x:m.version(x) for x in ("SQLAlchemy","rfc8785","pytest")})'` | versions above; exit0 |
| `P -I -B platform/builder-cli/templates/application/write-tools/test_transaction_context.py` |26tests,0.013s, OK; exit0 |
| `SCAFFOLD_WRITE_TEST_PYTHON="$PWD/<P>" N --test platform/builder-cli/tests/write-context.test.mjs` |1test file passed,0fail/skip,5.96s; exit0; actual generated copies/behavior and parity protection exercised |
| `FINGERPRINT_TEST_NODE="$PWD/<N>" P -m pytest platform/builder-cli/tests/test_command_fingerprint.py -q` |63passed,5.94s; exit0 |

Existing proof tools produced fresh disposable output under their ignored run paths;
no retained fixture was reset. These are prerequisite regression checks only. Initial
E1 acceptance RED remains the first implementation task after approval; never relabel
the absence inferred during planning as an observed failing acceptance run.

## Readiness and next gate

Actionable file tasks and Given/When/Then acceptance cover dependency order, exact
scope, authority, persistence, attribution, retries/recovery, release and regeneration.
No unresolved technical selection is known. The footprint includes generator/schema/
template/test changes and a disposable application backend; dispatch is appropriate.
The only planned mutations are isolated fixture setup/controlled migrations during
authorized implementation; external/live side effects and retained data destruction
remain forbidden. No irreversible action occurs in this planning phase.

Impacts: scaffold/templates/tests/version/changelog change together; no shared UI;
generated AGENTS links existing safeguards; documentation/evidence updated in the
same item; accepted ADRs unchanged. This implements existing owner decisions rather
than creating a new shared architecture. Required three independent implementation
review gates remain after source-bound proof and before completion; none claimed run.

Coordinator model/effort actual not exposed; no model switch claimed. Two focused
investigation/context agents inherited coordinator configuration; no retries. Token
usage and model-only elapsed time unavailable; test durations above are measured.
Historical next gate at investigation close was checkpoint1 approval. That approval
and instruction to implement were subsequently recorded in the delivery spec. The
current delivery remains in progress until final source-bound proof and independent
reviews close; this history does not reset the approved checkpoint or tracker.
