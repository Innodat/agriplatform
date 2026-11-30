## First production tables preflight — 2026-11-26

The selected database is `postgres` in Supabase project `gjbsnxmbhxsvcblzgfts`.
A hostname-verified TLS 1.3 read-only session observed an empty `kdg_capture`
schema owned by `kdg_capture_migrator`, no routines, and KDG disabled at Access
revision 1. Identity is at `identity_0031_e1_hosted` and Access is at
`access_0020_hosted`. The migrator and operator have login disabled. Among the
three KDG roles, only the migrator has `CREATE` on the schema. The existing managed-owner membership has
the administrative option, with inheritance and `SET ROLE` both disabled.
[Catalog receipt](../../../.local/kdg-first-tables-preflight-20261126/production-catalog-final.json).

The reviewed migration scope is the Alembic ledger and eight KDG tables:
`questionnaire`, `questionnaire_version`, `child`, `child_assignment`,
`child_eligibility`, `capture`, `operation_outcome`, and `capture_revision`.
The chain is `0001_kdg_foundation` → `0002_kdg_capture_storage` →
`0003_kdg_provision_eligibility`. It includes the KDG-local constraints, indexes,
triggers, forced RLS and restricted grants defined in those revisions. The
active disposable discovery still ends at `0001`. The source packet binds the
exact candidate revisions. The previous PostgreSQL 17.11 rehearsal applied the
foundation before the storage and eligibility upgrade. The production 17.6
target begins with an empty namespace and no ledger.

### Before a production migration

1. Obtain explicit authority to create the KDG-owned tables and ledger in the
   selected database. Questionnaire publication, account grants, app admission,
   public activation and other owners' migration histories are outside this scope.
2. Qualify a KDG-only production executor against the exact source packet. Use
   the controlled Alembic wrapper with verified direct PostgreSQL transport and
   an explicit revision list. Exercise the empty namespace to head in a single
   controlled upgrade, including authentication, failure, readback and retry.
   The current disposable runner refuses the production target and the ordinary
   platform profile includes other owners. The API image carries no migrator.
3. Use the existing host release lock and KDG's migration transaction lock.
   Recheck disabled admission, both shared heads and the expected KDG predecessor.
   Reconcile any pending release recovery before opening migration authority.
   The hosted worker must connect directly as `kdg_capture_migrator` because
   the wrapper checks both the session and current roles. The existing managed
   owner can supervise a short-lived credential in host custody. Plan expiry,
   verified worker shutdown and restoration of `NOLOGIN` with the credential
   cleared on success or failure. Keep the existing membership options and
   runtime/operator logins and grants outside the credential operation.

### Verify and recover

Observe the committed head in a fresh PostgreSQL session, and confirm exactly
the KDG objects and roles expected by the packet. Verify that the restricted
runtime cannot alter the schema, inspect the ledger or read shared-owner tables.
Keep KDG disabled and the shared heads, gateway and private carrier intact. If
the result is uncertain, record the outcome, reconcile the ledger, objects and
temporary login, and require a controlled forward retry. Preserve any committed
KDG schema. The first-table package performs no publication or activation.
[Platform release recovery](../../../platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md).

## Controlled own provisioning candidate — 2026-10-28

`candidates/0003_provision_eligibility.py` links to0002 without changing either
predecessor or active `versions` discovery. It grants runtime eligibility INSERT on
only the eleven required input columns; `issued_at` remains excluded and uses the
existing server DEFAULT. Existing immutable UPDATE/DELETE protection and SELECT
policies remain. No role/table/DDL grant, new timestamp trigger or mutable eligibility
path is introduced.

The new INSERT policy requires own_write, exact org/account/issuer actor and matching
`app.provision_membership_id` / `app.provision_create_permission`. The provisioning
owner installs those transaction-local values from independently validated current
Access evidence under its original request budget. No local reference or GUC substitutes
for current authorization. Commit/rollback clears the local context; existing previous
capture/admin consumers need neither new settings nor new privileges.

Only controlled explicit upgrade may apply this candidate; API construction/startup
never runs migrations. Preserve applied candidate bytes as provenance. Reported upgrade
failure blocks activation, retains evidence and requires reconciliation plus explicit
forward retry; no stamp, automatic downgrade, historical re-recording or cleanup.
The fresh Story3.1 qualification is separate from the retained0002 fixture described
below. Actual restricted allow/deny, complete atomicity, latest-version/previous-consumer
and recovery proof belong to its source-bound coordinator evidence. Offline focused
checks live in `../write-tests/test_provision_migration.py`; they establish emitted
DDL/binding behavior, not native PostgreSQL permissions or rollback.

## Retained fixture transition — 2026-10-25

The specifically approved retained fixture is now durably at
`0002_kdg_capture_storage`, with complete candidate storage/RLS/grants and two synthetic datasets
of five capture/outcome/history triplets each retained. Active `versions` discovery still ends at
`0001_kdg_foundation`; candidate promotion and release activation remain gated.
See [durable commit evidence](../docs/NATIVE_CAPTURE_COMMIT_EVIDENCE.md) and its receipt.
The new app-owned `tests/capture_commit_fixture.py` supplies custody and test-only combined
revision discovery; `tests/qualify_capture_commit.py` requires separate explicit
`--migrate-retained` and `--qualify-retained` phases through the existing env/policy.
Applied candidate provenance is checked against an original successful upgrade receipt.
It never prepares resources, stamps history, bypasses migration policy or reverses DDL.

Old ledger-only inspection and rollback-only qualifiers below are historical and
inapplicable to this transitioned fixture. Preserve their files/receipts and the old
unresolved global metadata-hash discrepancy. Never run their preparers or reset/downgrade
the fixture. A reported failure blocks progress until an independent reconnect reconciles
ordinary Alembic revision and relevant effects; retain successful migration and data.
The exact known run was stopped normally with all resources retained.

# KDG controlled migration candidate

KDG owns schema kdg_capture and its separate Alembic history under ADR0015–0020.
This history contains no business tables. Controlled native execution was confined to
the isolated synthetic fixture; API startup and the release registry remain unchanged. The initial revision only lets Alembic initialize its private ledger
in an explicitly prepared schema. Native acceptance now passes for this initial-ledger foundation only.

Follow the platform-wide [focused migration verification approach](../../../platform/docs/development/migration-verification.md).
The shared helper now provides a small controlled transaction wrapper instead of an
empty-schema/exact-ledger inventory. Alembic resolves revision history; PostgreSQL
enforces privileges and transactions. Normal owned tables and new revisions do not
require editing a generic allowlist. The helper checks the exact nonadministrator
migration login/schema owner and keeps bounded waits, an owner advisory lock and safe
failures. It does not certify all role memberships, ACLs or cross-owner privileges.
Those require controlled setup and focused tests using real restricted logins.

Owner URL/command policy stays restricted to explicitly selected synthetic kdg-local
at 127.0.0.1:55482, database kdg_schema_<32 lowercase hex>, with the exact migrator and
no URL query options or ambient fallback. Only online upgrade head is permitted.
Unknown endpoint54322 is untouched. Keep ledger access private and migration credentials
separate from API/runtime/operator credentials. Runtime/operator receive only the
operations required by the consuming domain migration.

The neutral helper and behavioral tests are managed in ../database-tools. Update the
builder templates, then use selected Node26.11.1 from repository root:

```sh
"$N" platform/builder-cli/scripts/sync-kdg-database.mjs --write
"$N" platform/builder-cli/scripts/sync-kdg-database.mjs --check
```

Never hand-edit generated helpers/tests/manifest. Owners retain schema, roles, histories,
URL/command policy, domain rules and authorization. No other owner is migrated.

Using P as the approved retained migration environment's Python, from repository root:

```sh
"$P" -I -B apps/kdg-capture/database-tools/test_owned_migration.py
"$P" -I -B apps/kdg-capture/migrations/tests/test_foundation.py
```

P is platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python:
Python3.15, SQLAlchemy2.1.4, Alembic1.20.0 and psycopg3.3.6. No install, manifest, lock,
API environment or TypeScript7.0.2 baseline change. Tests are offline control-flow and
metadata evidence, not actual PostgreSQL privileges, locks or rollback.

## Native foundation acceptance

The approved retained synthetic run was resumed and one fresh template0 database plus
three restricted roles were prepared by tests/native_fixture.py. Roles already present
are refused before alteration/adoption. The earlier schema_fixture.py remains unchanged
as an unqualified failed historical draft. Do not run it, historical preparers or the
rejected broad Access verifier. All created resources and private credentials are retained.

The actual first Alembic upgrade succeeded. The reusable native suite proves separate
migrator/runtime/operator logins, upgrade/repeat, private-ledger/DDL/cross-owner/SET ROLE
denials (SQLSTATE42501), owner-lock refusal/retry, transactional DDL rollback and ordinary
unknown-history refusal/restoration/retry. A separate SELECT-only inspector verifies
retained head, absence of the rolled-back probe, foreign sentinel and unchanged
preexisting role/database metadata. Historical business rows are not rehashed. Add a
specific guard only if a reproduced failure requires it. Domain RLS and business-write
cases belong with their first table/API slice. Preserve all historical databases,
roles, data, source-bound evidence and Docker resources; stop normally after testing.
No general provisioning, real accounts/access, deployment/pilot or cleanup is authorized.

Qualified initial-ledger local command: supply
KDG_MIGRATION_TARGET_ID, KDG_MIGRATION_ENVIRONMENT_KIND and
KDG_MIGRATION_DATABASE_URL privately, then run
`P -I -B -m alembic -c apps/kdg-capture/alembic.ini upgrade head`.
A reported failure blocks progress; reconcile actual state before retrying.
No automatic downgrade or claim of release readiness follows from this candidate.

The [earlier candidate evidence](../docs/SCHEMA_FOUNDATION_CANDIDATE_EVIDENCE.md) remains
historical and source-bound. Its exhaustive inventory assertions describe that version,
not the current simplified helper.


Native scenarios/tests are managed separately in ../native-database-tools. Update their
canonical templates, then use selected Node26.11.1 with
`platform/builder-cli/scripts/sync-kdg-native-database.mjs --write` and `--check`.
Never hand-edit either managed root or its manifest. The native module does not provision
anything; KDG owns its explicit fixture adapter and fixed target/role/history policy.
See [native evidence](../docs/NATIVE_SCHEMA_FOUNDATION_EVIDENCE.md) for exact retained
fixture references, proof commands, review and limitations. Only rerun native acceptance
against that retained new fixture after verifying its custody and resuming the known run.


## Separate bounded WRITE prerequisite

`../write-tools` is a separate scaffold-managed source/test inventory; it does not
change this migration or native-check inventory. See
[WRITE context evidence](../docs/WRITE_CONTEXT_EVIDENCE.md). Run optional synthetic
checks with the retained migration environment P, not the dependency-minimal API env:
`P -I -B apps/kdg-capture/write-tools/test_transaction_context.py` and
`P -I -B apps/kdg-capture/write-tests/test_owner_context.py` from repository root.
No database connection or API startup integration follows from these tests. Update
canonical write-tools templates, then selected Node26.11.1
`platform/builder-cli/scripts/sync-kdg-write.mjs --write` / `--check`; do not edit managed
copies. KDG remains responsible for current authority, exact target/mode and domain SQL.

The managed WRITE helper now also supplies OutcomeKey/outcome_lock for exact org/account/
handler-command/operation serialization. Use only inside the verified owner transaction.
This synthetic extension does not apply a migration, create an outcome table, prove native
lock timing/release or supply stored-resource authorization/replay. KDG business unique
constraints and atomic outcome/evidence/domain writes remain a separate consuming gate.

The app-owned inert outcome storage candidate adds a separate optional synthetic suite:
`P -I -B apps/kdg-capture/write-tests/test_operation_outcomes.py` using the retained
WRITE environment above. See [candidate evidence](../docs/OUTCOME_STORAGE_CANDIDATE_EVIDENCE.md).
This introduces no migration/table, connection or public recovery route; native capture/
revision/outcome linkage and atomicity still require a coordinated consuming delivery.

## Unapplied linked storage candidate

`candidates/0002_capture_storage.py` is deliberately outside active `versions` discovery;
head remains0001_kdg_foundation. Do not copy/promote it until the consuming native/writer/
release gates pass. It declares complete supporting parents and linked capture/history/
outcome, not an outcome-only migration. Optional offline smoke command from repo root:
`"$P" -I -B apps/kdg-capture/write-tests/test_capture_schema.py` with the retained WRITE env.
It calls Alembic offline Operations directly without changing env.py's --sql refusal or
connecting. See [schema evidence](../docs/LINKED_STORAGE_SCHEMA_EVIDENCE.md). No creation
of a database/schema/role, seed rows, native target operation or cleanup occurs.
Historical0001 native qualification remains tied to its old source/head; a consuming
suite must qualify the new schema/current authority without rewriting that evidence.

## Rollback-only native storage acceptance

The opt-in `tests/qualify_capture_storage.py --run` validates the exact retained fixture,
executes candidate DDL and synthetic domain SQL in one managed transaction, forces
deferred constraints, then rolls everything back. It neither promotes the candidate nor
updates active history. The fixture admin session switches current role for runtime
checks; this is separate from restricted-login identity checks. See
[native rollback evidence](../docs/NATIVE_STORAGE_ROLLBACK_EVIDENCE.md) for27 cases,
exact commands, report/source bindings and unresolved old global-hash discrepancy.
Run only with the retained P environment and known run resumed; never invoke preparers.
Current schema returns to ledger-only; durable commit/concurrency/current-authority and
release recovery remain consuming qualification. Historical inspectors/reports stay intact.
