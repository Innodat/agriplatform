# Content native proof inputs

These drivers execute only against the retained Leave acceptance run
`88a737dd-ad7b-429a-a83c-5d103716d659`. They do not provision production, start an
application, replace fixtures, or delete databases/volumes. Use the pinned owner
Python3.15 environment. The operator first restores the bound Leave fixture using its
existing `dev.py up`/foundation procedure, starts its retained isolated Storage container,
and starts the Content API using the selected scratch database and private policy.
KDG is not a target. Guard failures stop execution.

All private JSON inputs must be regular nonlinked mode0600 files owned by the invoking
UID. Paths below are operator-selected absolute paths; never put credentials on the
command line. An occupied output is refused. Each output reserves a private incomplete
result and an fsynced `.journal` before mutation. Interrupted runs retain inventories;
reconcile those before retrying with a fresh output. No automatic rollback/cleanup is
attempted. Retain failed attempts as well as passing results.

## Database and adoption

`qualify_owned.py` takes `--prepare ROLES --admin-file ADMIN --fixture NEW_FIXTURE`.
ROLES is `{roles:{content_migrator:password,content_runtime:password,
content_operator:password}}`; these restricted roles must already be provisioned by the
fixture owner. ADMIN is `{admin_url:URL}` bound to PostgreSQL on127.0.0.1:55582,
without query/fragment. The guard checks the owned Docker target before connection;
the admin URL is checked before CREATE DATABASE. Four new `crr_88a737ddad7b_` scratch
databases prove clean/previous/repeat migrations and transactional failure/retry. The
result contains their exact connection selections privately. Historical fixtures stay.

Run `--fixture FIXTURE --sql --evidence NEW_RESULT` for actual role/RLS/immutability
proofs. Run `--fixture FIXTURE --adopt --storage-file STORAGE --evidence NEW_RESULT`
for synthetic canonical-ID legacy adoption, mismatch denial and repeated execution.
STORAGE is the retained isolated Storage preparation document with `env` containing
S3_PROTOCOL_ACCESS_KEY_ID/S3_PROTOCOL_ACCESS_KEY_SECRET. Endpoints and bucket are fixed
by the driver to localhost55685 and content-read-private. It never accepts an arbitrary
provider URL. Inventory all historical text IDs before any real adoption; these proofs
are not an application export or production adoption approval.

## HTTP, races, recovery, large transfers and container

`qualify_transport.py PROOF` takes these common explicit inputs:

```sh
OWNER_PYTHON -I -B services/content-service/tests/qualify_transport.py http \
  --api http://127.0.0.1:55686 --fixture FIXTURE --auth AUTH \
  --storage STORAGE --evidence NEW_RESULT
```

AUTH is `{key,actor,account,pid}`: the service-policy key, configured executor UUID,
asserted verified fixture account UUID and the actual API process PID. The private
policy must allow `pts` create/finalize/metadata/read and the three scope kinds. The API
uses the FIXTURE native case's content_runtime URL. Byte uploads still go directly to
the fixed isolated Storage endpoint. These are synthetic identities only.

- `http`: create/upload/finalize, exact bytes and headers, seven range/If-Range cases,
  HEAD, anonymous/non-ASCII/wrong-app/scope denials, legacy410 and staging replay.
- `recovery`: add `--admin-file ADMIN`. Eight actual HTTP finalizers race; the driver
  injects a narrowly named failure trigger only in the selected scratch database,
  proves publication rollback and re-verifies the original candidate without copying.
  It also proves a missing candidate stays finalizing until explicit migration-only
  failure recovery, runtime denial, event-failure rollback, exact retry/evidence conflict,
  dedup replacement and preservation of the old failed identity. Temporary trigger
  cleanup is recorded. An interrupted trigger operation requires operator reconciliation.
  This isolated synchronous finalizer has returned and is the sole claim executor before
  recovery confirms it stopped; no production executor-stop claim is implied.
- `legacy`: add `--admin-file ADMIN`. Executes the retained PtS sealing/replay and
  atomic legacy finalization/replacement characterization against the previous-version
  scratch case; obsolete signed-read expectations are excluded explicitly.
- `large`: creates a unique128MiB PDF fixture, receives it at1MiB/s, verifies all bytes,
  asserts RSS growth under64MiB, rejects excess account/global streams at2/16 and
  verifies18 disconnects release capacity. The host PID must match Uvicorn/port55686.
- `container`: runs the HTTP proof on55687. Add `--container NAME --image-id sha256:...`.
  NAME must be `content-read-api-88a737ddad7b` or a suffixed name. Before requests the
  driver checks the exact image/run label, actual UID65532, readonly root, dropped caps,
  no-new-privileges, loopback port, readonly policy mount and absence of adoption tools.
  Use the same container arguments with `large` on55687 to bind measured RSS and bytes
  to that frozen image. Runtime launch uses the bound Leave Docker network, DB hostname
  and Storage container; it must be launched separately after frozen bundle verification.

Results contain safe IDs/statuses/counts and the image digest. Journals record planned
hashes/operations, resolved content/claim IDs and temporary trigger intent. No provider
URL, service credential, SQL URL or payload appears in public evidence or diagnostics.
Private credentials and raw signed-upload responses are never printed.

## Build and handoff limit

Use `deployment/package_runtime.py` with explicit pinned Python3.15.0/uv0.13.1,
existing qualified offline cache and a fresh output. Preserve the previous bundle;
build from a complete verified context. Owner verification and actual frozen-image
proof are required after runtime source changes. The shared `ci-build.py` currently
has no owner runtime-packaging handoff on a clean checkout (also preceding Access).
These manual native results do not claim automated production builds. A coordinated
PTS-ADOPT release must resolve that handoff and pass its Content consumer contract
gate before activation; no production activation is authorized by these commands.

Loop2 strengthens the HTTP/container proofs: supply `--admin-file ADMIN` for those
modes too. The private admin URL is validated before requests. It is used only to
inspect actual persisted GET/HEAD observations on the explicitly selected scratch
case. The configured service executor remains distinct from the synthetic asserted
initiator; all three events must retain executor, initiator actor/account and exact
operation UUID. Runtime credentials receive no extra SQL rights.

The large proof now reopens the same two account slots, then all16global slots using
the same eight affected accounts (two held streams each). Excess requests must still
return429. Initial disconnects plus verification batches close36streams; recovery is
claimed only after both complete held batches are reacquired, rather than after one
HEAD. Bounded retries accommodate asynchronous socket cleanup and fail on permanent
partial leakage. Its regression oracle deliberately leaks one permit and must reject
that qualification.


Capacity batch admission uses the existing30s upstream preflight budget for each
serial request plus10s overhead (maximum490s for16). A10s total batch deadline was
rejected after timing three successful200 admissions at3.1–4.1s each; no lost permit
was inferred from that timing failure. Each held stream retains its900s ceiling.
Per-admission status/duration and transfer metrics are journaled without credentials.
