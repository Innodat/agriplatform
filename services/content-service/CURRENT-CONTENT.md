# Content ownership and private reads

E1-CONTENT-READ adds v2 alongside unchanged legacy tables/migrations. No production
activation, live adoption, browser session integration or PtS cutover is performed.
Legacy v1 uploads/finalization remain available to their configured import caller.
The legacy signed-read endpoint now fails closed with `legacy_read_disabled` (410).
The old provider signing helper is not used by that route.

Applications authorize users and domain associations before calling Content. Content
only verifies its configured service, exact application, permitted operation/scope and
stored immutable owner. No Access callback, browser cookie or user ACL engine is added.

## Server credential policy

Set CONTENT_SERVICE_POLICY_FILE to an external file owned by the API operating UID,
mode0600, regular and not a symlink. Never commit keys. Example document shape:

```json
{"version":1,"services":[{"key":"EXTERNAL_SECRET","application_id":"pts","executor_actor_id":"00000000-0000-4000-8000-000000000001","operations":["create","finalize","metadata","read"],"scope_kinds":["application"]}]}
```

Use distinct keys per caller, a pre-established durable service actor UUID, exact names,
and least operations/scope kinds. Selectors never grant access. No Identity/Auth admin
key is required. Optional X-Initiator-Actor-Id and X-Initiator-Account-Id must be paired
UUIDs asserted by the authorized caller after its own account verification. Content
records these separately from the configured executor; neither is user authority here.
X-Operation-Id may carry a UUID trace reference. No sensitive payload is logged.
Both host and runtime open the descriptor without blocking before checking its type,
owner and permissions. Policy JSON is bounded to 1MiB of UTF-8 bytes, rejects duplicate
keys at every level, and requires ASCII credentials. Malformed request credentials
receive canonical403 rather than escaping through string comparison errors.

## HTTP contract

POST `/v2/objects` accepts `{owner,sha256,size,media_type}`. Owner is one closed variant:
`{application_id,kind:"application"}`, `{application_id,kind:"organization",org_id}` or
`{application_id,kind:"account",account_id}`. Creation returns safe metadata, plus a
900-second staging-only PUT URL while pending. Equal digests deduplicate only within
exact app and scope; foreign owners receive distinct identities.

POST `/v2/objects/{id}/finalize` accepts `{owner}`. A transaction claims one candidate;
copy, bounded digest/length/media verification happen outside SQL, followed by atomic
publication and event. Concurrent finalizers cannot overwrite or take over a claim.
Ready retries resolve the same representation. Provider candidates include claim UUID.
Failed/uncertain publication requires explicit stopped-executor recovery; no blind copy
retry or startup migration is used.

GET `/v2/objects/{id}` returns metadata; GET/HEAD `/v2/objects/{id}/bytes` streams bytes.
Authorized pending/finalizing/failed byte reads return safe409 `content.not_ready` without
size/type metadata; an unknown or foreign owner identity returns404 `content.missing`.
Query parameters supply application_id, kind and applicable org_id/account_id. All use
X-Service-Key. Reads expose no provider locator, signed read URL or token. Successful
and denied private responses are private no-store. V2 errors have stable error_id,
a safe error string and typed details; caller logic must use error_id.

The stream contract supports full/single bounded/open/suffix ranges, strong ETag and
If-Range fallback, correct 200/206/416 and HEAD without bytes. Multiple/malformed ranges
are rejected before streaming after authorization. Transfer bounds: 1MiB chunks, 5s
connect, 30s upstream idle, 900s total, 16 streams per instance and two per asserted
verified account. Excess is safe429 with Retry-After. Preflight releases capacity on
failure; disconnect/failure closes upstream and aborts incomplete bytes. Never append
JSON or retry a partial response. Observations distinguish requested, started, completed
and failed; completion does not claim the browser saved a file. Inline active HTML/SVG
is not allowed. Browser/gateway qualification belongs to PTS-ADOPT/E4.

## Controlled migration and explicit adoption

Provision a content_migrator nonadministrator schema owner, separate content_runtime
with only migration-granted SQL rights, and separate content_operator. Keep the ledger
and migration credentials unavailable to runtime. Run ordinary Alembic controlled
upgrade using CONTENT_MIGRATION_DATABASE_URL; the owner wrapper serializes, checks the
expected login/schema and bounds lock/transaction waits. PostgreSQL17+ is required.
Do not run migrations during API/worker startup. A migration failure blocks activation.
Retain current schema/data, reconcile state and retry forward; never automatically undo
an applied migration.

Adoption requires a planned maintenance window with previous/non-enforcing consumers
stopped or gated. Independently inventory application associations without cross-owner
SQL. Supply a closed version1 manifest with objects containing source_org_id,
source_content_id, expected sha256/size/media_type, exact owner and source association
references. An independent approved application export is required through --inventory:
`{version:1,sources:[{source_org_id,source_content_id,owner,associations}]}`. Content
compares each selected source, target owner and exact association set before any SQL or
provider work. Unknown sources and missing/unexpected references fail closed. The release
owner must verify that this inventory is the actual owning application's approved export;
Content cannot establish application associations by querying another owner's tables.
No blanket org-to-PtS mapping, provider URL or body-supplied adoption actor.

The supported historical adoption baseline is canonical UUID content IDs produced by
the retained v1 API, stored unchanged as text. Selected IDs preserve their exact canonical
UUID string. The legacy SQL column permits arbitrary text, so the global inventory must
identify any noncanonical/non-UUID IDs for explicit resolution before including them in
this baseline; parsing them into replacement UUIDs or silently skipping them is forbidden.
This delivery does not claim that every historical text identifier has been adopted.

Run `adoption.py --manifest PATH --inventory APP_EXPORT_PATH --executor-actor-id UUID
--maintenance-and-association-inventory-confirmed` with migration credentials only.
Global ID inventory rejects collisions even outside selected source partitions. Unknown,
nonready or mismatched bytes abort. Each item uses a unique verified candidate outside
SQL; publication and immutable mapping commit atomically. Source IDs, tables, original
scope/actor/event evidence and association references remain intact. Exact repeated
manifest execution resumes; changed manifests fail. Partial success is retained and
reconciled using the same manifest. Unpublished candidates remain retained for later
owner-controlled reclamation; this delivery does not run cleanup workers.

Interrupted v2 finalization has two explicit migration-only terminal recovery outcomes.
Stop the original executor first and retain its process/claim/provider inventory under
restricted operator access. Record the exact owner, content UUID, original claim UUID,
recovering durable executor actor UUID, new recovery operation UUID and the SHA256 of
the retained canonical evidence inventory. Canonicalize that inventory as UTF-8 JSON
with sorted keys, compact comma/colon separators and no trailing newline before hashing;
retain both source inventory and digest. The lowercase 64-hex digest binds the operator's
evidence; it does not replace the independent stopped-executor check.

Run the closed operator CLI with migration credentials, never the API runtime identity:

```bash
python recovery_cli.py publish --owner OWNER_JSON --content-id UUID --claim-id UUID \
  --executor-actor-id UUID --operation-id UUID --evidence-sha256 LOWERCASE_SHA256 \
  --executor-stopped-confirmed
```

`publish` uses `reconcile_finalization` to re-verify the same original candidate outside
SQL locks, then publishes it and immutable recovery evidence in one short transaction.
It never recopies staging, allocates a replacement candidate or allows another writer.
When the candidate is missing or cannot be verified, investigate and choose `fail`
explicitly with the same required inputs. `fail_finalization` atomically marks only the
still-finalizing exact claim failed and appends its evidence event. An outage alone
never selects failure. Both outcomes require `content_migrator`; runtime cannot adopt,
recover, reset or fail a claim. These tools are excluded from the runtime image.

Recovery events use fixed `finalization_recovery_published:sha256:<digest>` or
`finalization_recovery_failed:sha256:<digest>` event types, version1, with the operation
UUID and server-managed recovering executor. Exact operation/evidence/claim retries
resolve the retained terminal result. Changed evidence, owner, claim, executor or outcome
conflicts; an operation cannot be reused for another identity. Event insertion failure
rolls back the state transition. Failure retains the old ID, claim, candidate and all
history while allowing ordinary scoped-digest creation to allocate a new identity.
The failed old identity can never publish later. The legacy recovery tool stays separate.

## Coordinated release gate and diagnostics

Host preflight refuses a release containing Content and PtS unless the PtS build
manifest declares `content_read_contract: owned-private-stream-v2`. Missing, old,
unknown and nonstring values fail before image pulls, migrations or activation. No
environment boolean bypass exists. The current PtS manifest deliberately has no such
declaration: PTS-ADOPT earns it through coordinated consumer, browser and maintenance
proof. A valid Content service policy alone cannot activate the legacy reader.

Before a future coordinated release, stop or gate every old/non-enforcing consumer
during the planned maintenance window and inventory active/in-flight work. Prove actual
previous-version compatibility for any component allowed to keep running; the additive
database migration does not make the old signed-read consumer compatible with v2.
Required migration failure blocks activation. Preserve already-applied schema/data and
published bytes, reconcile actual migration/consumer state, then recover forward using
the compatible coordinated release. Never restart an incompatible reader as rollback,
undo applied migrations automatically, or restore signed-read links. No production
activation is authorized by this runbook.

The dedicated `agriplatform.content` logger keeps its own INFO handler while Uvicorn
and third-party logging remain critical-only and access logging stays disabled. Its
JSON observations contain only fixed service/action/error-category/outcome, elapsed
milliseconds and operation UUID, plus content UUID after authorization. Selected
provider construction/preflight, transfer/cancellation, teardown and audit failures
remain observable even if business audit SQL is unavailable. No raw exceptions,
provider locations/URLs, keys, headers, account/actor fields or payloads enter those
records. Business audit remains separate. A stream completes only after the terminal
ASGI body send succeeds; a normal ASGI2.3 cancellation return is insufficient.

Restrict operational log access to authorized deployment/support operators. The existing
host Docker log rotation bounds each container to three 10MiB files. Before eventual
release, verify that rotation on the actual host and configure any external collector
with restricted access and a maximum seven-day operational retention; do not export
unbounded logs or reuse this diagnostic retention for immutable business audit.

## Delivery evidence and impact

Tests live under tests/test_owned_content.py, test_adoption.py and test_streaming.py;
root-owned native evidence must additionally prove real restricted grants/RLS, alternate
writes, clean/adopt/mismatch/failure/retry, fixed provider versions/replay/ranges, and
128MiB throttled memory/cancellation. Unit doubles do not establish those outcomes.
Repeatable isolated database/provider/HTTP/race/large/container qualification is described
in [the native proof instructions](tests/NATIVE-PROOFS.md); use only its explicitly bound
synthetic fixture targets and retain partial inventories on failure.

The review regression tests map release incompatibility to
platform/deployment/tests/test_content_consumer_contract.py; malformed credentials,
both bounded policy parsers, declared headers, ASGI2.3 cancellation, prepare/If-Range
and actual asynchronous S3 signing to tests/test_review_repairs.py; stopped-executor
recovery inputs/CLI to tests/test_adoption.py; and actual redacted diagnostic records
under critical-only hosting to tests/test_diagnostics.py. Native proofs additionally
establish recovery permissions, event-failure rollback and scoped-digest replacement.

Scaffold: local proven conventional owner migration helper reused, no new runtime
framework. Shared UI and agent context unchanged. Accepted ADRs unchanged. Owner API,
credential policy and maintenance/recovery documentation updated here. S3 is the first
supported provider; Azure, expiry/late-upload cleanup and association workers remain E4.

## Frozen runtime packaging

Content owns its Python3.15 pyproject.toml/uv.lock and does not install from PtS's
requirements. Use deployment/package_runtime.py with explicit absolute --python, --uv,
--cache and fresh --output paths. The selected Python3.15.0 and uv0.13.1 build offline
with --frozen --no-dev. Failed work is retained; an occupied output is never replaced.
The verifier binds owner source/lock inputs and the complete produced bundle inventory;
changed source, missing provider dependencies or unexpected payload blocks the build.

The pinned carrier image copies only verified interpreter, site packages and runtime
sources. It runs as UID/GID65532 with access logging disabled. Migration/adoption tools,
credentials and tests are outside runtime image input. Root owns actual frozen bundle,
image, hardened launch and release evidence; passing packaging unit tests is not image
qualification. Mount the external mode0600 policy for the runtime UID at release.

The generated owner openapi.json is produced by export_openapi.py from source DTOs.
Never hand-edit it. Metadata/session, binary200/206 and canonical error status schemas
are declared by owned_api.py; v2 request validation returns canonical400.

Host release preflight requires the fixed external envdir/content-service-policy.json,
owned by UID65532 with mode0600. content.env must select exactly
/run/secrets/content-service-policy.json. Preflight validates the private descriptor and
closed policy before migrations or activation. The owning gateway renderer adds that
single read-only bind with automatic host-file creation disabled; Content is not public.
The host release process needs authority to read this service-owned private file.
Obsolete ACCESS_URL/PTS_SERVICE_KEY/CONTENT_SERVICE_KEY inputs are rejected. Legacy v1
import key/org inputs belong only to separately gated import execution, since ordinary
host runtime preflight rejects IMPORT credentials.

## HEAD errors and observation boundary

Every v2 error carries `X-Content-Error-ID`, equal to its JSON `error_id`. HEAD has no
response body; server clients read this header and retain the HTTP status. Missing or
malformed identifiers fail safely as `content.invalid_response`. GET keeps its existing
JSON contract. Routing404/405 use the same error projection;405 retains `Allow`.
Private no-store and existing safe Retry-After/Content-Range headers remain binding.
The owner OpenAPI is regenerated from these source declarations.

HEAD records requested/started after authorization and completes only after successful
terminal ASGI send. Send failure/cancellation records failed and releases its permit;
HEAD does not open provider bytes. This remains an observed transport boundary, not a
claim that a browser saved a file. Persisted read observations retain the asserted
initiator actor/account, configured service executor and operation UUID separately.
