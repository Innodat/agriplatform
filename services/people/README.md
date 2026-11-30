# People employment foundation

People owns an enduring organization/person employment relationship and inclusive dated
periods. It stores accountless employment without creating Auth accounts, memberships
or application grants. Leave remains a downstream HTTP consumer; this delivery adds no
Leave implementation, employee directory, management screen, correction/assignment API
or E5 source-change protocol.

The approved contracts are
[shared identity/employment](../../platform/docs/architecture/contracts/identity-access-employment-e1.md)
and [controlled provisioning](../../platform/docs/architecture/contracts/e1-controlled-provisioning-and-evidence.md).
The service was generated from [people.scaffold.json](../people.scaffold.json) through the
public PostgreSQL service generator. Follow [SCAFFOLD.md](SCAFFOLD.md) for managed files,
controlled migrations, frozen packaging and regeneration. Owner modules/migrations are
create-once seeds or additions; never edit a managed copy directly.

## Own reads

`GET /v1/organizations/{org_id}/employment/me` returns discovery without a date, or an
effective interpretation for exact `as_of_date=YYYY-MM-DD`. Unknown/repeated query keys
are rejected. Discovery never substitutes today's date. The closed response variants
are defined in [contracts.py](contracts.py), exported in [openapi.json](openapi.json) and
validated by the optional [server consumer adapter](contracts/adapter.ts).

Configure `PEOPLE_DATABASE_URL` with `people_runtime`, `PEOPLE_ACCESS_ORIGIN`, a distinct
`PEOPLE_ACCESS_SERVICE_KEY` for Access's People organization-context endpoint, and
`PEOPLE_LEAVE_SERVICE_KEY` for the allowed incoming Leave consumer. Optional
`PEOPLE_LEAVE_ORG_IDS` is an explicit comma-separated organization restriction; when
present it is binding. No end-user token alone can call the route. Incoming consumer
admission precedes identity/setup disclosure. The forwarded end-user Bearer obtains
fresh current Access context on every request; no actor/person headers or positive
context cache are accepted. People checks no Leave capability. The consuming API must
separately enforce its own current application admission and business capability.

The pilot deployment uses `http://access:8000` on the private owner
bridge. Other non-loopback Access origins require HTTPS. The People
launcher and repository use the same restricted database login and accept
the hosted `sslmode=require` or `verify-full` setting. An optional
`connect_timeout` must be between 1 and 10 seconds. Each consumer keeps
its existing connection timeout.

The total executing read budget is three seconds across Access and People storage.
Access waits precede the local read transaction. The runtime uses a fresh restricted
connection, transaction-local organization/person context, and one SQL statement for
relationship revision and the complete period snapshot. Forced RLS also constrains
child periods through that same parent. Outages are unavailable outcomes, never missing
employment. Inconsistent dates/overlaps fail safely. Dates are finite Gregorian
0001-01-01..9999-12-31; null end alone denotes unbounded employment. Revisions remain
positive PostgreSQL bigint decimal strings at JSON/TypeScript boundaries.

## Controlled provisioning and recovery

[tools/prepare_roles.sql](tools/prepare_roles.sql) documents administrator-controlled
role/schema/`btree_gist` prerequisites. Passwords, verified executor actors and exact
command/org/person/employment authority bindings are protected target-specific inputs.
The API/runtime cannot provision, read private outcomes/history or select another
employee. The restricted operator can execute only approved routines; its authenticated
PostgreSQL login resolves the protected actor/authority. The private command-owner role
has no login and is not granted to runtime/operator. The migrator remains separate.

On managed Supabase PostgreSQL, role creation also records a provider-granted
`postgres` membership with ADMIN on, INHERIT off and SET off. The employment
migration accepts this exact managed role graph, including the grantors and
administrator flags, alongside the original SET-only migrator membership.
Additional role edges or changed options fail before People schema changes.

`operator_cli.py execute --target /protected/people-target.json --command-file /input.json`
accepts only version1 `employment.create` and `employment.period_add` envelopes.
`employment.create` names employment/person IDs and `expected_absent:true`;
`employment.period_add` names employment/period IDs, start/end dates and the expected
relationship revision string. Both require explicit organization scope, operation UUID,
registered reason code and optional bounded opaque evidence reference. No actor flag,
inline SQL, environment default or runtime service credential establishes operator
rights. The CLI only supports explicitly configured disposable local/CI targets in this
increment; production adoption/activation needs its approved target-specific delivery.

The protected target file is owned by the executing OS user with mode0600 in a mode0700
directory, with no symlink ancestry. It contains schema_version1, owner`people`,
environment_kind, run_id, database, database_url, setup_origin, setup_key,
environment_target_ref and target_sha256. It binds the exact checked-in target bytes,
run marker, local database endpoint and People operator login. This deployment binding
is separate from the database's exact command/org/person/employment authority.

Current operator authority is checked in a short local reference transaction before
calling the distinct restricted Access setup-reference HTTP contract. Its key and org
allowlist verify reference existence, including accountless people; they grant no
operator authority. Required external observations complete before local business
locks. The command serializes operation identity and relationship revision, then commits
fact/revision, the single `employment_change` event and compact `operation_outcome`
atomically. SHA256/JCS-v1 binds the bounded ASCII command input, including explicit scope
and expected state. The SQL canonicalizer sorts fixed ASCII keys and preserves exact
strings/booleans/null/schema_version1; no numeric dates/revisions or arbitrary payload
numbers are supported. This is the selected nonsecret setup fingerprint, not a secret
verification-document digest. Record no full input or payload dumps in diagnostics.

A matching replay returns its original receipt without a second event/revision. Changed
input, stale revision, wrong scope, overlapping dates and revoked operator authority
fail safely. A lost response must use `operator_cli.py outcome --target ... --command
employment.create --operation-id ... --org-id ... --employment-id ... --person-id ...`
(or `employment.period_add`, omitting person when appropriate). Current authority is
required for outcome lookup; a missing receipt is unresolved. A receipt proves its
original local commit, not current target or consumer state. Retain events/outcomes;
no automatic cleanup or rollback of another owner's setup is introduced.

Migrate before activation with the distinct `PEOPLE_MIGRATION_DATABASE_URL` and generated
`migrate.py`, never on API startup. Missing prerequisites, wrong role, unknown history or
migration failure block activation. Preserve failed artifacts, reconcile the actual
ledger/state and retry the same controlled forward upgrade. Never downgrade
on failure. Existing deployments/fixtures remain separate. E2/E5 participation gates
remain binding before these setup writers can affect consequential production workflows.

## Verification and packaging

Use pinned Python3.15.0/uv0.13.1 and Node26.11.1. From the repository root:

```
uv run --frozen --project services/people --group test pytest services/people/tests
node services/people/tests/contracts.test.ts
node node_modules/typescript/bin/tsc -p services/people/tsconfig.contracts.json
node platform/builder-cli/src/generate.ts --config services/people.scaffold.json --output services/people --check
```

Use the selected pinned executables if ambient tools differ. Public evidence records
exact selected paths/commands, source hashes, actual results, failures and recovery in
Leave's E1 People evidence. Native fixtures are new guarded disposable databases; retain
private credentials and failed attempts outside source and public evidence. The maintained
`tests/qualify_native.py` takes explicit protected `--fixture`, `--cohort` and fresh
`--output` paths; it refuses source drift and requires the guarded disposable topology.
Positive fixtures derive from the retained bounded-catalogue reference, separately from
Discovery rejection histories. Existing
Identity/Access/Discovery fixtures are not reset or reused for mutations. Root npm
build/dev is not repository verification.

For frozen production packaging pass explicit owner imports `contracts.py`,
`employment.py`, `access_client.py` and `repository.py` to the generated
`package_production.py`; use the selected Python/uv/cache inputs from the owner proof.
Operator credentials/targets, fixtures, tests and CLI are not runtime image inputs.
The generated deployment manifest is an isolated health/migration adapter, not production
registration or proof of configured cross-owner admission. Supply actual read credentials
outside the image and prove real HTTP separately before activation. The owner
[controlled migration group](deployment/migration-group.json) lists every owned migration,
lock and frozen provenance as release compatibility inputs; the generated example remains
unchanged. Neither group is registered for production by this delivery. The
migration image contains the controlled owned upgrade, never API startup migration.

## Current protected HTTP transport

The owned Access client captures the exact HTTPX default verified TLS context at process start with `trust_env=False`. Every request constructs and closes a fresh AsyncClient and retains current Bearer/owner credentials, authorization calls, bounded streaming, deadlines and redirect rejection. This reuses only TLS trust configuration, without authority/session/result caching or connection pooling. Trust changes require controlled process replacement. Existing packaging already includes access_client.py and HTTPX/certifi; no schema or wire contract changes.
