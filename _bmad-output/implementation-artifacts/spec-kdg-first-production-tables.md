---
title: 'Create the first KDG-owned tables through the controlled owner worker'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'dispatch'
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
review_loop_iteration: 0
context:
  - AGENTS.md
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/migrations/README.md
  - platform/docs/architecture/decisions/0017-runtime-and-migration-database-authority.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="User explicitly authorized creation of the first KDG tables on 2026-11-26">

## Intent

Initialize the eight KDG tables and private Alembic ledger in the empty hosted
`kdg_capture` namespace. Qualify the exact owner-only sequence on isolated synthetic
PostgreSQL before production. Keep KDG disabled and preserve the installed private
HTTPS carrier, shared histories, runtime credentials and active release. Questionnaire
publication, admission changes, DNS, activation and devices remain separate.

## Boundaries & Constraints

Bind the reviewed packet digest `e37d659be8f8bcb253b21a8e2daacd4ae471e98f0471e9af9266ca9e8bba7cdd`.
Reuse the reviewed worker and exact revision bytes. The deployment host holds its
existing release lock, credentials never leave it, and the migration opens a bounded
direct login only for `kdg_capture_migrator`. Always reconcile and retire scoped
temporary authority. Never read the excluded `migrations/tests/schema_fixture.py`.

</frozen-after-approval>

## Code Map

- Implement `apps/kdg-capture/deployment/first_tables_control.py`, the non-root
  database-side coordinator only. The parent owns host locking, package transfer,
  container lifecycle, and native proof. Do not access Docker, SSH, production,
  or edit the reviewed worker. Use its `check` and `upgrade_first_tables` functions.
- Expose `run(job, root, packet, ca, progress) -> dict`. `progress` is a directory
  writable by the scoped worker. The parent supplies the immutable artifact paths,
  `job` keys `mode`, `operation_id`, `admin_dsn`, `runtime_dsn`, `hostaddr`,
  `packet_sha256`, `environment_sha256`. Modes are `apply`, `reconcile`, `verify`.
  CLI takes four positional paths root, packet, CA, progress and reads job JSON on
  stdin, emits one redacted JSON result. Exit 1 on failure, including uncertain
  failure with a bounded progress witness. No secrets in receipts or exception output.
- Use original `postgres` admin connection only for read-only catalog and the exact
  bounded migrator role lifecycle. Verify hostname and provider CA. Before enabling
  login, verify empty namespace, role owner/options, current hosted Identity/Access
  heads, app disabled revision 1 and runtime login assumptions. Assert packet and CA
  hashes before writes. Commit short-lived `LOGIN` with a fresh random SCRAM verifier
  and expiry. Keep the existing administrative membership `ADMIN true / INHERIT false /
  SET false`. Connect as the original migrator to run the worker. In finally restore
  `NOLOGIN PASSWORD NULL VALID UNTIL 'infinity'`, ensure no owned session is running.
- Persist operation-bound progress marker before opening the login (create-only,
  separate from stdout, no secret). Reconciliation can close a possibly opened
  credential only for that marker and after the outer host stopped its worker.
  Reconnect and distinguish exact empty, exact committed head and unknown states.
  Never retry a migration automatically. `verify` is read-only and checks the disabled
  app/shared heads, exact schema tables, forced RLS, retired credential and restricted
  runtime's denied ledger and foreign table privilege. `apply` returns success only
  with fresh verification. For an already populated namespace refuse before touching login.

## Tasks & Acceptance

- [x] Implement the database-side coordinator described in the Code Map and add
  focused pure tests for deterministic validation and redacted recovery branches.
- [x] The parent packages and exercises the integrated executor with an isolated
  empty PostgreSQL and verified TLS, wrong certificate/role or DDL rollback, repeat
  refusal, fresh verification and credential retirement before production execution.
- [x] The parent records live outcome, fresh database and unchanged host inventory.

## Implementation Notes

The database coordinator verifies the exact table, policy, trigger, routine
and privilege contract on fresh readback. The deployment host retains
an operation-specific recovery record under its release lock and runs the
worker in a separate session so an SSH disconnect cannot end its custody.
The launcher observes or reconciles the original operation ID after an
ambiguous transport result. The KDG migration runs as the actual migrator
role and contains no release activation or application data loading.

Scaffold, shared UI, agent context and accepted ADRs all have no changes.
The KDG readiness and handoff documents record the production outcome.

## Verification

- `platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python -I -B -m unittest discover -s apps/kdg-capture/deployment/tests -p 'test_*.py'`
  passed 33 tests.
- `sha256sum -c .local/kdg-production-rehearsal/proof.KtlHIS/source.sha256`
  checked all nine original bindings. `python3 -B platform/deployment/release.py check`
  validated the release manifests.
- `python3 -B .local/kdg-first-production-tables-20261126/qualify.py`
  passed eight cases in `qualification-51d24b6b531a`. Review findings were
  addressed with a narrow administrator fixture, an offline direct entry check,
  exact TLS and repeat outcomes, a fresh policy drift test and durable host
  custody.
- `python3 -B .local/kdg-first-production-tables-20261126/execute.py --apply .local/kdg-first-production-tables-20261126/qualification-51d24b6b531a/result.json`
  recorded committed and verified outcome for `b29a6b63e30a4626b871eab2596c94e1`.
- Independent read-only TLS catalog check and host terminal inventory confirmed
  the ledger and schema, retired login, cleanup of both workers, original
  private carrier, shared release and disabled KDG revision 1.
