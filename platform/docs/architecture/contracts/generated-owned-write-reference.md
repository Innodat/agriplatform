# Generated owned-write reference contract

E1-WRITE technical selection, approved with the concrete spec at checkpoint1 on
2026-10-28. This contract defines the implementation boundary; it is not itself
runtime evidence. Story authority remains E1-WRITE in
`_bmad-output/planning-artifacts/epics.md`. It fixes the declared readiness inputs
without duplicating the product specification or adding a delivery lifecycle.

## Owner and generator boundary

Use application owner `reference`, isolated Access app `reference`, schema `reference`,
runtime `reference_runtime`, migrator `reference_migrator`, and a nonlogin schema owner.
Never reuse PtS/Leave permissions. Existing Access supports exactly
`reference.record.create` and `reference.record.read` with organization scope and
`REFERENCE_SERVICE_KEY`; account capability `reference.account.read` is irrelevant here.
No new employment or Access endpoint/policy is required. Existing positive Reference
evidence establishes a usable predecessor, not proof of this new backend.

Add optional thin recipe `backend: {database: "postgresql17"}` only for application
recipes with the existing display/local shell configuration and extra opt-in pattern
`api.owned-create-read.v1` plus `db.owner-migrations.v1`. Keep existing health-only
profiles unchanged. Recipe carries references and composition choices, never SQL/DTOs,
credentials, grant records or a runtime workflow description. The pattern proves only
this reference create/read contract, not arbitrary CRUD or authorization policies.
Catalogue qualification is promoted only with passing generated proof.

Normal CLI stays `src/generate.ts --config <recipe> --output <target>` with existing
`--check`/`--regenerate`; output is two fresh run-scoped directories ending in
`apps/reference` under `platform/deployment/.local/`. Owner runtime lives in `api/`.
Reuse shell and service PostgreSQL/migration/packaging mechanisms through build-time
composition, fixing owner paths for application API layout; do not turn the sample
into a separately deployed shared service. Existing health web is untouched and is
not authenticated/browser acceptance. E1-REF later consumes the proven backend.

Owned DTOs, route wiring, migrations and policy configuration are create-once seeds;
context/lock/fingerprint helpers and their neutral tests are managed generated copies.
Use the preservation installer, not direct overwrites. Source/manifest/lock provenance,
second-target behavioral proof, seed/extension preservation and modified-managed-file
refusal are mandatory. No hand-edits of generated warnings/manifests.

## Wire contract

All IDs are canonical lowercase nonnil UUID strings. API request bodies are closed,
duplicate-key rejecting JSON, at most4096bytes with a three-second receive deadline.
Selected version1 label is1–80ASCII characters matching
`[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}`; no trimming, case folding or Unicode normalization.
Spaces and case are meaningful. Reject unknown fields, including attempted account,
actor or timestamp overrides, with422 `validation_failed` before mutation.

- `POST /v1/organizations/{org_id}/records` accepts exactly
  `{operation_id, label}`. First commit returns201; identical replay returns200 with
  the same compact receipt. The receipt contains exactly `result_version: 1`,
  `command_type: "reference.record.create"`, `operation_id`, `org_id`, `record_id`,
  `created_by_actor_id`, `created_at`. It contains no label or command snapshot.
- `GET /v1/organizations/{org_id}/records/{record_id}` requires read capability and
  returns exactly `id`, `org_id`, `label`, `created_by_actor_id`, `created_at`,
  `updated_by_actor_id`, `updated_at`;404 `record_not_found` for absent/foreign records
  after current scope authorization. This resource has no update/delete endpoint.
- `GET /v1/organizations/{org_id}/operations/{operation_id}` checks current create
  capability and the current account's exact create-operation key. Return200 with
  the compact committed receipt, or202 `{status: "unresolved", operation_id}`.
  Another account's receipt is indistinguishable from absence. This observation is
  never proof of rollback or a promise that an in-flight create cannot still commit.

Use the existing safe `{error_id, error, details}` envelope with empty safe details;
clients branch only on IDs.401 `authentication_required`;403 `access_denied` or
`service_access_denied`;409 `operation_payload_mismatch` and existing Identity setup/
verification errors retain their Access status;409 `operation_busy` means operation
lock acquisition failed before effects.503 `authorization_unavailable`,
`operation_verification_unavailable`, `execution_timeout`, or `outcome_unresolved`
preserve distinctions.500 `internal_error` is sanitized. Connection/commit transport
failure is conservatively unresolved unless rollback is actually known. Private APIs
set `Cache-Control: private, no-store`. Expose no SQL, DSNs, fingerprints, service keys
or payloads through errors, reprs, tracebacks or diagnostic export.

## Current authorization and time bounds

Forward end-user Bearer plus the server-only Reference key to real Access
`POST /v2/check` with exactly `{permission, authorization_scope: {kind:
"organization", org_id}}`. Validate the closed organization decision, matching exact
permission/org/resource scope, canonical account/actor, membership and UTC observation.
Never trust assertion headers or cache positive decisions. Read and operation lookup
each recheck authority; replay cannot disclose a receipt after revocation/disablement.
Provider-backed synthetic authentication is required in native proof, not an injected
positive decision. Service-key authority alone grants no user capability.

Use the already-promoted ten-second monotonic Budget, external authorization capped
at min(3seconds, remaining), and start local transaction within one second of the
completed verified observation. Fresh requests/restarts reauthorize. Use transaction-
local org/account/actor/mode and READ COMMITTED, statement<=5seconds, lock<=2seconds,
PostgreSQL17 transaction timeout<=remaining deadline. No HTTP/export wait under DB
locks. Reuse the canonical helper, not the older duplicate in atomic_write.py.

Server timeouts alone do not bound socket/commit acknowledgement or cancellation
cleanup. Adapt delivered cancellation-safe owner connection handling, cap connection
and transport waits by the original deadline, and close/discard the dedicated driver
connection on deadline/cancellation. Test stalled cleanup and late acknowledgement;
do not claim a deadline implies rollback. Success is emitted only after commit exits.

## Canonical binding and retention

Operation uniqueness is the exact tuple `(owner_schema, org_id, account_id,
command_type, operation_id)`, serialized by the existing transaction advisory lock
and enforced by database uniqueness, not the lock hash alone. Command type/version
and result version are1. After authorization, construct this bounded document:

```json
{"command_type":"reference.record.create","command_version":1,"org_id":"<canonical UUID>","executor_account_id":"<verified UUID>","payload":{"label":"<exact accepted label>"}}
```

Use proven `command_fingerprint.py` RFC8785/JCS and HMAC-SHA256 v1, constant-time
comparison, full32-byte digest and explicit key ID. Store fingerprint metadata privately
with the receipt. Do not fingerprint bearer tokens, trace IDs, actor observations or
the generated record ID. Operation ID belongs to the uniqueness key. Server account
and organization are already in the command. The bounded flat DTO avoids expansion.

Retain all successful outcomes, supported metadata and corresponding keys for the
entire fixture lifetime; no TTL, purge, operation reuse or cleanup command is introduced.
Resource and outcome have matching organization/resource constraints. Replay verifies
the stored key/version/digest before returning the validated stored result. Different
accepted label under a committed key is409; concurrent different labels produce one
winner and a mismatch after serialization, or busy followed by that same resolution.
Unknown historical versions, unavailable retained keys or malformed stored results
fail verification without deletion, fallback, overwrite or execution.

The first committed transaction establishes the binding; rolled-back attempts leave
no durable successful receipt/binding. Recovery retries must retain the original
operation ID and exact input snapshot. Missing lookup does not authorize a changed
command or prove no late commit. This explicitly preserves the E1 changed-input rule;
KDG's ADR-0061 first-committed-result replay is not adopted.

For this disposable owner, inject explicit active key ID and a retained keyring of
base64-encoded32-byte keys through protected runtime secret configuration, separate
from recipe, images, source and logs. Validate bounds/duplicates/encoding; no generated
or active-key fallback. Fixture setup creates synthetic keys privately and retains
them with protected fixture recovery material. Test process restart, rotation with
old-key verification and missing-key refusal. No KDG-specific secret-file loader is
copied. Production key custody/activation is outside this disposable proof.

## Database and release proof

One business table `reference.record` and one private `reference.operation_outcome`.
Use UUID identity, nonnull org/actor/time fields, label constraint, exact operation
uniqueness and same-org resource foreign key. Mutable-record attribution convention
initializes created/updated actor/time identically at creation. Verified backend
context drives server-side attribution; client values never override it. Receipts
are immutable with creation attribution. No cross-owner FK or actor-registry table
grant is required: verified durable actor IDs come from Access.

Runtime is nonowner/NOBYPASSRLS, with minimum SELECT/INSERT privileges and forced RLS
on both tables. Resource visibility is organization scoped under exact read/create
mode; receipts additionally require the verified account. No UPDATE/DELETE/TRUNCATE,
DDL, ledger access, role escalation or cross-owner table access. Missing scope denies;
success and rollback clear context on reused pooled connections. Business row and
successful outcome insert commit together; fail either insert and both roll back.
Alternate SQL must prove structural constraints independently of frontend/API checks.

Separate protected setup/migration credentials prepare roles and apply ordinary
Alembic migrations through the existing release coordinator before API startup.
Test clean/previous/repeat, failed migration blocking activation, same-target forward
retry and previous generated consumer compatibility. Preserve failed attempts; never
automatically downgrade or reset. Use focused migration verification, not a new
catalogue whitelist or custom Alembic interpreter.

Maintain source hashes before/after checks and fresh connection counts/attribution
queries. Prove identical and changed-input races, response loss after durable commit,
precommit receipt failure, auth denial/outage/disable/revocation, account/org key
isolation, pooled context clearing, direct-role denials, key recovery and second-target
regeneration. Link API→Access trace evidence and prove bounded asynchronous diagnostic
export failure does not undo business success; trace IDs never become operation IDs.
