---
title: 'Roll out and publish the first KDG questionnaire'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'dispatch'
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
review_loop_iteration: 0
context:
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/deployment/questionnaire-setup.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
  - platform/docs/development/migration-verification.md
---

<frozen-after-approval reason="User approved the authorized 0004 rollout and first publication">

## Intent

Execute KDG's first questionnaire publication using the previously qualified
`0004_kdg_questionnaire_setup` successor, one verified Identity service actor,
and the reviewed staged form. Authority is bound to operation
`b0603105dbb7416988abc75ef9d21046` in
`.local/kdg-questionnaire-production-20261126/intent.json`.

## Boundaries & Constraints

KDG remains disabled at revision 1. Preserve the private endpoint, running
production release, original 0001–0003 source bytes and the dirty worktree.
Use the existing host release lock and exact KDG-owned schema. The authorized
Identity work is one dedicated durable service actor through the existing
protected Identity owner command. Do not open application access, grant users
rights, create accounts, load child data, change DNS/TLS/gateway, or test devices.
Do not read, copy, hash or run `apps/kdg-capture/migrations/tests/schema_fixture.py`.

</frozen-after-approval>

## Code Map

- Implement `apps/kdg-capture/deployment/questionnaire_rollout.py` only for
  the non-root KDG phase. Parent owns host dispatch/custody, Identity phase,
  and qualification shell. The database target, managed and runtime login
  flags and current shared heads are in protected
  `.local/kdg-questionnaire-production-20261126/prerequisites.json`.
- Reuse the first-table helpers for pinned library imports, read-only checks,
  restricted role requirements, no inherited authority, verified libpq,
  safe errors and durable credential markers as compatible. Keep original
  first-table worker, control, env and receipts byte-identical. Non-root input
  via stdin JSON. Never print or store credentials other than transient
  process-owned memory/scratch.
- Accept `run(job, root, packet, ca, progress) -> dict` and a direct file CLI
  with four positional paths, as in `first_tables_control.py`. Job fields
  `mode` (apply, verify, reconcile), `operation_id`, `packet_sha256`,
  `hostaddr`, `admin_dsn`, `runtime_dsn`, `bound_sources` (exact path → digest).
  Production host passes verified global address and provider CA. The parent
  may substitute packet CA and synthetic service evidence only by explicit
  test bootstrap on the isolated server.
- Before mutation confirm exact expected predecessor, existing forced RLS/ACL
  and application disabled, trusted Identity actor row with exact ID/key/kind,
  matching source hashes, and no unexpected roles, bindings or sessions.
  Prepare the scoped NOLOGIN questionnaire command owner and the required
  explicit migrator SET edge, with no operator/runtime membership. Open
  short-lived host-custodied migrator and operator auth individually with
  durable digest witnesses before changes. Run 0004 using only the migration
  owner and existing owner transaction helper from exact 0003. Add the target
  binding with actual login OID and verified actor. Use the existing
  `questionnaire_setup` parser, verified option path and adapter to publish.
- Verify the immutable definition/hash, questionnaire/version IDs, service
  actor, exact committed receipt and server attribution using fresh read-only
  managed catalog access. Retire temporary operator binding and both opened
  credentials, ensure no sessions and reread all prerequisites and committed
  state. Keep durable role/objects and disabled binding. On uncertain outcome
  retire only exact witnessed authority after host proves original worker stopped,
  and report schema/binding/publication state. Never downgrade or blindly rerun.
- Use known PostgreSQL constraints. Explicit immutable receipts and source
  paths bind the approved staged envelope and safe statuses. Parent will run
  the integrated PostgreSQL qualification before any managed rollout mutation.

## Tasks & Acceptance

- [x] Implement the bounded KDG worker and add focused control tests.
- [x] Qualify the KDG release packet using isolated PostgreSQL and restricted
  identities and verify every credential retirement and write boundary.
- [x] Through Identity's protected owner command register/verify the durable
  KDG service actor and retire the exact temporary Identity command authority.
- [x] Execute the KDG phase under the host release lock, independently verify
  schema, exact publication, retired credentials and unchanged production host.

## Verification

- The 47 targeted Identity adapter tests passed before the Identity phase.
- The KDG rollout, setup CLI and first-table regression suites passed 53 tests
  and 12 subtests using the pinned interpreter.
- `services/access/.venv/bin/python -I -B .local/kdg-questionnaire-production-20261126/qualify.py`
  and its `--interrupted` form passed against PostgreSQL 17.11. Both qualification
  packets match the final exact worker digest. They verified live synthetic
  password retirement after process loss, binding retirement, source and TLS
  checks, DDL rollback, first publication and disabled admission.
- `python3 -I -B .local/kdg-questionnaire-production-20261126/check-host-recovery.py`
  passed the interrupted-recovery custody case. Prior first-table source digests
  and the current release manifests passed their checks.

## Implementation Notes

Identity registered service actor `1d8de043-bcb9-4d6f-9317-6683cfc9bb17` through
the retained owner adapter. The resulting event
`8bdd274c-bbbc-4f4c-aae0-704156f2eae6` and retired temporary authority were
independently verified while KDG still held the 0003 ledger and disabled revision 1.
The production release and installed private carrier matched the host baseline.
[Readback evidence](../../.local/kdg-questionnaire-production-20261126/identity-independent.json).

The existing generated migration transaction is reused without scaffold or
shared UI changes. Agent context and accepted ADRs have no changes. The KDG
readiness and handoff documents own the remaining production state.

## Hosted dispatch checkpoint

Automatic approval review rejected `dispatch.py kdg_apply` before process
creation. The review treated trusted authorization as limited to the first app
tables. That rejected attempt made no production schema or publication change.
The Identity actor and retired authority have independent production evidence.
Exact final native qualification receipts are preserved.

The user replied “I confirm. next” to the explicit request to apply hosted
`0004_kdg_questionnaire_setup` and publish the staged first questionnaire to
Khula for `kdg.machon.io`. The confirmation is bound to the original intent
digest and request `cd09f6ecc6114ea394913cac4388e352` in host and local custody.

The qualified `kdg_apply` completed and the subsequent `kdg_verify` request
`92828c258c914cce9e3fb9a5cfe742e3` independently read the committed state.
The separate read-only TLS check verified ledger `0004_kdg_questionnaire_setup`,
version 1, event `ebc694b8-993a-40ef-a920-d6c3fee08918`, the exact stored
definition and retired database and command authority. The host receipt verified
that the worker was removed, with the original healthy carrier and release
identity preserved. KDG admission remains disabled at revision 1.
[Independent readback](../../.local/kdg-questionnaire-production-20261126/publication-independent.json) ·
[Terminal receipt](../../.local/kdg-questionnaire-production-20261126/host-terminal.json).
