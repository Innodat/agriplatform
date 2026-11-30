---
title: 'KDG production connection preflight and migration rehearsal'
type: 'chore'
created: '2026-11-25'
status: 'in-progress'
route: 'dispatch'
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
review_loop_iteration: 0
context:
  - AGENTS.md
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="owner directed connection binding and a controlled KDG-only rehearsal">

## Intent

Bind the production connection inputs available for `kdg.machon.io`. Rehearse the
existing KDG migration chain and first-release recovery on an isolated synthetic target.
The production migration, public activation and physical devices remain separate events.

## Boundaries & Constraints

Preserve the working tree and the deployed shared owner histories. Observe production
with verified transport and a read-only transaction. Keep credentials and account
data out of receipts. The rehearsal permits the KDG migration group only, with
separate migration/runtime authority and no automatic downgrade. Do not access
`apps/kdg-capture/migrations/tests/schema_fixture.py`.

## I/O & Edge-Case Matrix

| Input | Expected behavior |
| --- | --- |
| Production target and scoped inventory | Verify host and database identity, check the hosted owner heads, identify missing KDG-only inputs |
| Disposable KDG target, runtime login | Reject migration and deny ledger reads |
| Prior KDG revision, conflicting fixture table | Record migration failure, block synthetic activation, reconnect and confirm rollback |
| Reconciled target, explicit retry and repeat | Reach KDG 0003, then repeat safely with existing data and shared owner sentinels preserved |
| Synthetic first-release withdrawal | Remove only KDG routes from the rehearsal state, preserve migrated data and shared routes |

</frozen-after-approval>

## Code Map

- Use the production host's existing strict SSH route and the project's Supabase
  endpoint with the provider CA. Report observed or missing owner inputs by name.
- Use the existing `release.coordinate`, KDG Alembic environment, owned migration
  wrapper, and explicit 0001/0002/0003 files. Reuse the cached native PostgreSQL
  carrier and the retained Python dependency set.
- Write evidence under the ignored KDG production rehearsal directory. Bind the
  exact migration inputs, restricted API bundle and synthetic production frontend
  artifact. Keep the rehearsal isolated from live credentials and gateway configuration.

## Tasks & Acceptance

- [x] Observe production target, transport, KDG roles, and shared/KDG revisions.
- [x] Run a KDG-only native migration with injected DDL failure, rollback observation,
  forward retry and repeat, then rehearse first-release withdrawal.
- [x] Record observed production binding gaps and state what the rehearsal proves.
- [ ] Bind the verified Khula organization, protected runtime inputs and actual
  KDG-only release target after the missing owner prerequisites are supplied.

## Implementation Notes

The owner explicitly requested continuation with the dirty tree. Verification uses a
positive source list. The default platform deployment submits multiple owner groups
and is incompatible with this hosted predecessor. Its release profile check rejects
KDG. This scope reuses the platform coordinator's migration-before-activation
ordering for the disposable run. Gateway activation and withdrawal are modeled
as route state, with independent live database checks of migration and retained data.

The hosted production preflight verified the selected Supabase project, existing
public Auth key, direct PostgreSQL hostname and Supabase Root 2021 CA. The system
CA failed verification. The provider CA succeeded with hostname verification, PostgreSQL
17.6 and TLS 1.3. The temporary SSH forward stopped normally. The read-only
catalog confirmed the two hosted heads and the actor-display role. KDG still
needs its schema, logins, KDG app registration, Khula organization binding,
questionnaire and Access/Identity caller bindings.

Independent discovery traced the gaps to the disposable-only KDG policy, the
shared runner's multi-owner inventory and the current host's runtime env and
gateway contracts. A production migration profile needs a dedicated, source-listed
KDG path with verified transport. The generic migration fingerprint traverses
tests under the migration directory. The rehearsal's explicit migration file
list prevents access to the excluded fixture.

Scaffold and shared deployment tooling retain the existing coordinator and
migration wrapper. Shared UI and agent context require no change for the
operational rehearsal. Documentation updates the KDG readiness and handoff.
ADR-0020 governs migration and withdrawal. Production secret provisioning,
database preparation, gateway withdrawal and publication require their own
target verification. Independent discovery used GPT-6.2 Sol High.

Independent evidence review confirmed the preflight and local proof. It
clarified the distinction between checking PostgreSQL and Auth and installing
KDG runtime configuration. The local proof uses shared ledger sentinels and
modeled routes. The worker executes the selected migration code using the
retained API bundle's Python interpreter. The bundle and frontend undergo
separate artifact verification.

## Verification

- Strict-host-key `ssh` through `boabab` and the read-only
  `observe-catalog.py` both completed. The Supabase Auth settings GET returned
  200 with the existing publishable key, email enabled and signup disabled.
  [Host](../../.local/kdg-production-rehearsal/host-bindings.Ia9C2H.json) ·
  [Initial TLS refusal](../../.local/kdg-production-rehearsal/catalog-20261125T194349Z.json) ·
  [PostgreSQL](../../.local/kdg-production-rehearsal/catalog-20261125T194935271923Z.json) ·
  [Auth](../../.local/kdg-production-rehearsal/auth-settings-20261125T194948609193Z.json).
- `bash .local/kdg-production-rehearsal/run-native.sh` exited 0 with six
  checks. PostgreSQL 17.11 and the non-root Python carrier ran in one isolated
  namespace. The test logs record the injected DDL conflict and normal
  PostgreSQL shutdown. The first two runs stopped normally after fixture setup
  failures involving the interpreter carrier and password quoting. Their receipts
  remain with the evidence. [Passing rehearsal](../../.local/kdg-production-rehearsal/proof.KtlHIS/result.json) ·
  [Source verification](../../.local/kdg-production-rehearsal/proof.KtlHIS/source-verification.log) ·
  [Artifact digests](../../.local/kdg-production-rehearsal/proof.KtlHIS/candidate-artifact.sha256) ·
  [Frontend inventory](../../.local/kdg-production-rehearsal/proof.KtlHIS/frontend-inventory-verification.json) ·
  [Database terminal state](../../.local/kdg-production-rehearsal/proof.KtlHIS/terminal.json) ·
  [Worker terminal state](../../.local/kdg-production-rehearsal/proof.KtlHIS/worker-terminal.json) ·
  [Cleanup](../../.local/kdg-production-rehearsal/proof.KtlHIS/cleanup.txt).
- `python3 -B -m unittest discover -s platform/deployment/tests -p test_release.py`
  passed 9 tests. `python3 -B platform/deployment/release.py check` and
  `python3 -B tools/py/run_compose_supabase.py --check-only` passed.
  `RELEASE_PROFILE=kdg python3 -B platform/deployment/release.py check`
  reproduced the missing profile boundary.
- With the selected Python and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`,
  `-I -B -m pytest -x -q -p no:cacheprovider` passed 16 tests across
  `database-tools/test_owned_migration.py` and `write-tests/test_provision_migration.py`,
  then 103 tests across `tests/test_release_entry.py` and `tests/test_release_tls.py`.
  The earlier combined run was stopped after it stalled in the network-restricted
  environment. The separate TLS run used the synthetic loopback listener permission.

### Production organization continuation

The user authorized creating the production organization and continuing with the
available binding work. The one-row Identity bootstrap and same-transaction audit
passed readback over verified TLS in a fresh connection. The public frontend now
binds the real organization and existing Auth configuration. Native migration
evidence above remains historical for this continuation.

The local candidate passed 98 source checks and nine artifact checks.
The Access `application.register` input parses, and live read-only inspection
found zero enabled operator authorities covering the requested registration.
Registration and the protected API runtime binding remain open.
[Identity operation](../../.local/kdg-production-rehearsal/khula-apply-63f72700-7328-4ade-9416-8906cb76f8b2.json) ·
[Frontend verification](../../.local/kdg-production-rehearsal/khula-build.2DknMr/verification.json) ·
[Access preflight](../../.local/kdg-production-rehearsal/khula-access-registration-preflight.json).

### Production Access registration continuation

The retained hosted owner credentials authenticated from the original
`access_migrator` and `access_operator` logins over hostname-verified TLS. The
one-shot carrier used the retained, hash-checked Access adapter. Temporary
authority was scoped to `kdg_capture` for `application.register`,
`permission.register`, and `entry_permission.register`. The documented nine
organization capabilities and one entry were registered. Every temporary
authority was retired. Independent readback confirmed disabled revision 1, all
11 immutable events and zero KDG admissions or grants. Production schema setup,
private runtime binding and activation remain open.

[Application receipt](../../.local/kdg-production-rehearsal/kdg-registration-execution.json) ·
[Capability and entry receipts](../../.local/kdg-production-rehearsal/kdg-capability-registration-execution.json) ·
[Independent production readback](../../.local/kdg-production-rehearsal/kdg-access-registration-verified.json).

### Production database namespace continuation

The next authorized step prepared an empty KDG namespace and staged the
restricted runtime connection on the production host. The original managed
owner ran this bounded transaction through the pinned non-root carrier using
verified TLS. Exact predecessor checks required absent KDG roles and namespace,
the current hosted shared heads and a disabled KDG app. Fresh readback
confirmed empty storage, login disabled for both non-runtime roles and no
remaining administrative SET edge. A fresh original-login connection verified
the staged password and mounted provider CA. The user excluded migration
execution, so application tables and the migration ledger remain pending.
Scaffold, shared UI, agent context and ADR decisions required no changes.

[Bootstrap receipt](../../.local/kdg-production-rehearsal/kdg-database-bootstrap-apply.json) ·
[Connection verification](../../.local/kdg-production-rehearsal/kdg-database-bootstrap-verified.json) ·
[Host custody](../../.local/kdg-production-rehearsal/kdg-database-bootstrap-custody.json).

### Private Access and Identity binding continuation

The production host stages two distinct KDG caller keys, the fixed Khula scope
and the first password for the existing restricted Identity display role. The
read-only preflight verified that no earlier password was assigned. A temporary
loopback HTTPS instance used the pinned running Access release image and checked
both routes, including cross-key/scope denial, bearer enforcement, provider CA
verification for both database logins, and the display round trip with a synthetic
actor UUID. The disposable certificate was used only for this verification.
Durable private routing and applying the staged owner inputs remain open.
The active production Access process retains its current configuration.

[HTTPS verification](../../.local/kdg-production-rehearsal/kdg-private-owners-verified.json) ·
[Host custody](../../.local/kdg-production-rehearsal/kdg-private-owners-custody.json).

### First-table packet prepared — 2026-11-26

Refreshed the production predecessor in a read-only, TLS 1.3 transaction through
the existing strict deployment tunnel. The catalog confirmed the empty schema,
disabled KDG revision 1, shared hosted heads and disabled migrator and operator
logins. The managed-owner role retained only its administrative membership option.
No credential changes or migrations were attempted.

`sha256sum -c .local/kdg-production-rehearsal/proof.KtlHIS/source.sha256`
matched all nine prior source bindings. The selected Alembic and driver versions
match the passing historical rehearsal. The new packet uses an explicit file
list, verifies the candidate revision graph offline, and confirms the current
disposable runner refuses a hosted connection configuration. It binds the eight
initial KDG business tables and ledger to the release candidate and records the
open production executor and authorization steps. The previous rehearsal applies
foundation first on disposable PostgreSQL 17.11. Production begins empty on
17.6, so the production-shaped executor needs an empty-to-head qualification.

The selected migration tool environment passed 26 focused offline tests and five
subtests across `migrations/tests/test_foundation.py`, `database-tools/test_owned_migration.py`
and `write-tests/test_provision_migration.py`. No scaffold, shared UI, agent-context
or ADR changes apply. The app migration README records the execution and recovery
plan under platform ADR-0017 and ADR-0020. Public activation, questionnaire setup
and physical-device timing retain their existing boundaries.

[First-table packet](../../.local/kdg-first-tables-preflight-20261126/migration-plan.json) ·
[Production catalog](../../.local/kdg-first-tables-preflight-20261126/production-catalog-final.json) ·
[Execution and recovery](../../apps/kdg-capture/migrations/README.md#first-production-tables-preflight--2026-11-26).
