# Platform deployment: production on Netlify + Hetzner

Frozen runtime preparation is now an explicit production-CI prerequisite.
`prepare-runtime-bundles.py` inventories registered PtS, Access, Content and
Directory owners and, for `hosted-retaining`, Leave and People. Each uses its
owner's frozen lock, packager and verifier.
CI acquires exact uv0.13.1 and managed standalone Python3.15.0, runs
`--prepare-cache --allow-network`, then `--package-offline`. `ci-build.py` requires
`RUNTIME_PYTHON`, `RUNTIME_UV` and `RUNTIME_CACHE` and re-verifies all bundles before
Docker. Package stages refuse existing outputs; an ignored local bundle is never a
clean-checkout prerequisite. Network/installers stay in explicit build preparation,
outside Docker and runtime. The People runtime uses its owner package and explicit
application imports. Reference retains its separate scaffold/owner prerequisites.

The legacy staging path runs the immutable Access image's restricted
one-shot `file_cleanup_preflight.py`, before application migrations or activation.
It verifies Identity0030 cleanup routines, execution boundary and forced receipt
RLS using only the existing Identity session runtime DSN. Identity retains its
separate controlled migration credential; no startup migration is introduced.
The check and failure evidence do not replace controlled upgrade/recovery proof.

The actual gateway smoke consumes the dedicated PtS file host/certificate and
narrow POST/GET/HEAD/OPTIONS fixture, including TLS renewal/recovery. API TLS
renewal selects the unique explicit API certificate and leaves each file
certificate/SNI unchanged. Keep fixture TLS trust synchronized after rotation;
never weaken certificate validation to satisfy a smoke test.

This package is preparation, not evidence that an uninspected target is ready.
Nothing here provisions accounts, DNS, Supabase branches, schemas or production data
automatically. Obtain final approval for the concrete target plan before enabling
the workflow or applying infrastructure. The current production hold and hosted
release procedure are documented below. There is no active staging workflow or
staging prerequisite.

## Architecture and inputs

The registry lists app/service-owned manifests and Dockerfiles. Initial services:
PtS, Scribeswell, directory, access and content. Frontends share one origin: PtS `/`,
Scribeswell `/scribeswell/`, unchanged `pts-auth` storage. Only APISIX publishes 443.
Access and content are reachable only on the Compose network. All browser business
requests go through explicit API origins. Supabase provides Auth, PostgreSQL and
private Storage. The current hosted production inventory adds Leave and People.
KDG retains its separate private upstreams behind the shared gateway.

Production inputs already selected: `https://scribeswell.com`,
`https://api.scribeswell.com`, Supabase Pro project
`https://gjbsnxmbhxsvcblzgfts.supabase.co` in Ireland, Dynadot DNS.
The owner chose one production environment for the initial release. Netlify and
Hetzner accounts are ready; use the existing Supabase production project. Do not
create a persistent Supabase staging branch or a second host for this setup.
Prefer Germany (evaluate `nbg1`/`fsn1`) initially; measure database roundtrip and signed
upload latency from the actual host before activation. Terraform defaults to `cpx12`
(1 shared vCPU, 2 GB RAM, 40 GB disk). This is a starting estimate, not a measured
capacity guarantee. Measure total host/container memory and CPU during realistic
reading, searches, exports, imports and release activation; check for OOM events and
leave OS/deployment headroom. Increase the size if measurements warrant it. Images
build in CI, not on this host; keep disk space for current and recovery images.

Still required per environment: Hetzner account/token, explicit region/server size,
SSH public key and restricted admin CIDRs, dedicated CI WireGuard peer, trusted SSH host key, host account,
Supabase URL/public key, runtime roles, service credentials, TLS certificate/key,
Netlify site/account/token, GHCR read credential for host, organization/account IDs,
and verified schema/Auth/Storage/import/recovery evidence. No invented UUIDs.

## Local verification (no provider credentials)

Use Node 26.11.1 and npm 12.2.0, matching CI. The frontend installer batches
registered workspace selectors into one root-locked `npm ci`; prefix-mode owners
retain their separate locked installs. From repository root:

```sh
python3 platform/deployment/release.py check
python3 -m unittest discover -s platform/deployment/tests -p 'test_*.py'
node --test platform/deployment/tests/*.test.mjs
python3 tools/py/run_compose_supabase.py --check-only
python3 platform/deployment/install-frontends.py
# Supply explicit PUBLIC_SITE_ORIGIN, PUBLIC_API_ORIGIN, DEPLOY_ENV,
# VITE_SUPABASE_URL and public VITE_SUPABASE_ANON_KEY (never server credentials).
node platform/deployment/build-release.mjs
npm run test:browser --workspace=apps/scribeswell/web
npm run test:browser --workspace=apps/pts/web
npx --prefix apps/scribeswell/web playwright test --config apps/scribeswell/web/playwright.release.config.cjs
python3 platform/deployment/tests/gateway_smoke.py
terraform -chdir=platform/deployment/terraform fmt -check
terraform -chdir=platform/deployment/terraform init -backend=false
terraform -chdir=platform/deployment/terraform validate
```

The gateway smoke creates only disposable local fixture containers and self-signed
certificates. It verifies TLS host/path allowlists, public GET/OPTIONS, forwarded
Auth/org headers, CORS, denied private/Admin/control paths and safe access logs.
`ci-build.py --sha <40-hex> --repository innodat/agriplatform --output /tmp/images.json`
builds local API and migration images; `--push` is reserved for approved CI.
Run `python3 platform/deployment/tests/container_smoke.py` against built images; it
loads each registered API's fixture environment, required artifacts and declared health path; liveness
is not database/Auth/Storage readiness. Do not substitute fixture evidence for live
permission, isolation, backup/restore or latency checks.

The static builder loads only explicit process public inputs with an empty Vite
envDir; ignored developer env files cannot bleed into releases. Only frontend dist
files are copied into `platform/deployment/public-release`, including shipped font
licenses. Never publish repository root or private source/PDF archives. Netlify
SPA fallback rules are generated from manifests in `_redirects`; root `netlify.toml`
sets the publish directory and headers. Existing assets take precedence.

### Application subdomains

Register the approved production hostname and hosting mode once in
[app-domains.json](app-domains.json). The app launch uses the same release
command to plan, inspect and apply that registration. Scaffolding and
factory CI exercise the contract offline. Apply runs in the authorized
app release after its preflight checks and before hosted verification.

```sh
python3 platform/deployment/release.py app-domain kdg-capture plan
python3 platform/deployment/release.py app-domain kdg-capture inspect
python3 platform/deployment/release.py app-domain kdg-capture apply
python3 platform/deployment/release.py app-domain leave plan --worker-package /path/to/reviewed/worker-package
python3 platform/deployment/release.py app-domain leave inspect
```

The command chooses the existing protected Machon credential by operation.
DNS inventory and record creation use the mode-0600
`.local/credentials/cloudflare-machon.token`. Worker inventory uses the
same `.local/credentials/cloudflare-machon-release.token` as the existing
Worker publication flow. For CI inject `MACHON_CLOUDFLARE_DNS_TOKEN` and,
for Worker inventory,
`MACHON_CLOUDFLARE_WORKERS_TOKEN` from the protected release environment.
These values override the corresponding file. The command injects only the
selected token into `cf`, along with the registered account and zone. Use
`cf` 0.15.0 for the verified commands.

The gateway mode creates the exact DNS-only A record and verifies it by
readback. Apply accepts an exact existing record and stops on a conflict.
If another writer adds a conflicting record during creation, the command
reconciles by its unique provider comment, verifies the exact fields and
withdraws its own record by ID. After a lost create response it checks actual
state before another write. The KDG release continues from DNS through its
Certbot and gateway lifecycle.

For a Worker, validate the reviewed prebuilt package with `plan`. Check the
hostname and existing routes in the controlled Worker publication before
it attaches the custom domain. The unattended `cf` trigger command can
replace DNS records or other domains on the Worker. The shared `inspect`
command checks the edge DNS signal and the named Worker's inventory. The
app's trusted HTTPS and artifact checks verify which Worker serves the
hostname.

### Retaining an active KDG gateway

The app-owned `apps/kdg-capture/deployment/prepare_upstreams.py` renders the
private `kdg-production` Compose project from the reviewed image IDs,
staging operation IDs and published questionnaire UUID in the binding.
It writes a new document and performs no Docker operations. Inspect it
using Compose with `--no-env-resolution --no-interpolate --quiet`. The API
references the two existing root-only env fragments and verified CA files.
Keep those inputs on the host and make the existing owner preflight part
of the guarded operation before attaching the API. Before gateway attachment,
verify the KDG ingress contains only the two upstreams and the private owner
bridge contains only the existing carrier and KDG API.

`apps/kdg-capture/deployment/stage_upstreams.py check` validates the exact
request and rendered Compose definition offline. After the reviewed images
are loaded, run `stage` on the production host as root with the same
`--request` and `--sha256`. It holds the existing release lock, creates the
internal ingress and starts the private upstreams. Bind the immutable IDs
reported by the host image store. When the host reports an OCI manifest
digest, verify that the original archive manifest references the reviewed
image config and layers before binding the host request. The API's
PostgreSQL TLS probe uses the pinned CA and verifies the hostname under the
runtime's certificate policy. Use `recover` with that
request if the operation leaves a pending journal. Supply `--daemon-settled`
only after verifying Docker has finished the interrupted work. When both
pending and verified records exist, recovery tries to finalize the verified
stage. Use `--withdraw-incomplete` to withdraw the upstreams if that
verification can no longer pass. Recovery checks ownership before removing
the KDG resources and retains their terminal state.

The first coordinated KDG activation records the staged frontend's
`artifacts` list as `kdg_frontend` in the existing current release record.
An active gateway supplies the two app-owned routes, the dedicated
`kdg` certificate and the external `kdg-production-ingress` internal Docker
bridge. The KDG `web` and `api` services run in the separate
`kdg-production` Compose project under the aliases `kdg-web` and `kdg-api`.
The API also joins the existing KDG owner network. Only the public
gateway joins both the shared edge and the KDG ingress bridge.

### Compatible shared production runtime releases

The `hosted-retaining` profile builds seven runtime images. The host reuses
the eighth service, APISIX, with its exact current mounts. The release
coordinator projects the approved runtime digests onto the current Compose
model and verifies the same live services, network attachments, published
ports and healthy container images before and after activation. Omission
requires an explicit, separately approved retirement. Runtime-only rollout
leaves KDG API, web, their private network attachments, and the gateway and its
installed certificates in place.

#### Installation and release hold

Keep the existing production workflow, manual-release and saved-artifact hold
through hosted qualification. The following steps are an authorized host
installation procedure. Review the exact installed source revision. From the
reviewed `platform/deployment` directory, install this fixed host toolset.

```sh
install -d -o root -g root -m 0755 /opt/agriplatform-operations/retaining-release/tls
install -o root -g root -m 0644 retaining_release.py host-release.py registry-deploy.py \
  release.py render_gateway.py target_contract.py content_policy.py \
  /opt/agriplatform-operations/retaining-release/
install -o root -g root -m 0644 tls/renew.py \
  /opt/agriplatform-operations/retaining-release/tls/
install -o root -g root -m 0644 ../../apps/scribeswell/migrations/catalogue.py \
  /opt/agriplatform-operations/retaining-release/
```

Use the existing dedicated deploy key on the private WireGuard source. Apply
the source restriction already selected for the CI peer and this forced command
to its `authorized_keys` entry. Keep all containing directories and installed
files root-owned and free of group/other write access.

```text
from="<CI-WIREGUARD-ADDRESS>",restrict,command="/usr/bin/python3 -I -B /opt/agriplatform-operations/retaining-release/retaining_release.py" <dedicated-ci-public-key>
```

Only `retaining-release-probe` and `retaining-release` are valid SSH commands.
Before enabling the workflow, verify strict SSH host checking, the exact probe,
and refusal of no command, `true`, shell strings, SCP/SFTP, and the former
archive upload/replay command. The SSH release accepts a bounded JSON deployment
request on stdin. It accepts exact runtime inventory and optional temporary GHCR
credentials. CI also sends its public frontend target for comparison with the
canonical site, API, Supabase and PtS file origins before runtime activation.
An approved local operator uses the same installed entry and
parser. Recovery and read-only inventory inspection are local root operations.

Keep the `kdg-gateway-v1` block in canonical
`/etc/agriplatform/production.json`. Under the shared `release.lock`, add the
following sibling object to the root-owned mode 0600 config. The existing KDG
bootstrap evidence covers the gateway operation. Runtime compatibility evidence
has its own root-owned approval directory.

```json
{
  "retaining_release": {
    "version": 1,
    "repository": "ghcr.io/innodat/agriplatform",
    "approval_dir": "/etc/agriplatform/retaining-approvals",
    "ledger_credentials": "/etc/agriplatform/retaining-ledger-reader",
    "ledger_ca": "/etc/agriplatform/retaining-ledger-ca.crt",
    "ledger_ca_sha256": "<sha256 of the exact Supabase database CA file>"
  }
}
```

The mode 0600 ledger credential file contains a single canonical Supabase
PostgreSQL URL for `shared_release_ledger_reader` with `sslmode=verify-full`.
Use controlled PostgreSQL administration to create the scoped login and apply
[the private ledger view](retaining-ledger-view.sql) in one transaction. Use the
managed administrator's existing read access to all seven base ledgers and preserve
the owner grants checked by Access and Identity migrations. The login receives
`USAGE` on `release_verification` and column-level `SELECT` on the view's two
columns. Set the login without owner, inherited, migration, DDL, base-ledger or
business-data privileges. Verify the reader can observe the seven ledgers through
the view and cannot read base ledgers or business data or write through the view.
Reconcile an interrupted attempt from the database catalog and the protected
credential before repeating provisioning. A planned migration that replaces a base
ledger table must account for the view dependency. The installed `psql` probe runs a bounded, read-only
repeatable-read transaction against the canonical project. Use the verified
Supabase database CA in a root-owned file protected from group and other writes.
The coordinator passes the digest-verified bytes to `psql` and requires hostname verification.

The managed schemas are `access`, `content`, `identity`, `leave`, `people`,
`pts` and `scribeswell_studies`. Public Scribeswell still uses its legacy corpus
schema. The reader uses PostgreSQL catalog metadata to verify the schema exists
without an Alembic ledger and reports only `ledgers.scribeswell.legacy_catalogue_sha256`.
It needs no rights on the public corpus schema. A missing schema, a newly present
ledger or a changed catalog fingerprint blocks the corresponding approval or
release. Public Scribeswell adoption follows the [owner migration runbook](../../apps/scribeswell/docs/MIGRATIONS.md)
and requires a new hosted compatibility baseline once it lands. Take schema
observations and perform owner migration windows under the same host release lock
and the applicable database migration coordination.

#### Exact evidence and artifact preparation

Build with `RELEASE_PROFILE=hosted-retaining`, the pinned runtime tools and
`ci-build.py --push` under authorized registry publication. When the workflow
is available for approved build preparation, dispatch `runtime_build_only`.
It publishes immutable registry images and the seven-image
`hosted-runtime-<SHA>-<ATTEMPT>` artifact without connecting to the host or
publishing a frontend. The same CI build commands can prepare the artifact
through a separately authorized build while the workflow is disabled. Preserve
the exact `images.json`, and qualify its digests as a group with the recorded
hosted owner histories and the retained predecessor. Any necessary schema
change uses an owner-specific migration and separate compatibility evidence
before runtime activation.

With the containing approvals and evidence directories root-owned and mode
0700, obtain the baseline under the host lock using the installed tool.

```sh
printf '%s\n' '{"schema_version":1,"action":"inspect"}' |
  sudo /usr/bin/python3 -I -B /opt/agriplatform-operations/retaining-release/retaining_release.py request
```

Review the baseline against the required eight healthy services, the supported
hosted owner ledger state, the seven shared routes, and the verified KDG binding.
Review candidate and predecessor compatibility for the exact immutable images,
observed ledgers and the legacy public Scribeswell catalog fingerprint. Include
the owner migration/readback dossier, the public reader serving check for both
image sets and protected authenticated evidence for Leave, signed-in Studies and
private PtS access.
Store three root-owned mode 0600 evidence files under
`approval_dir/evidence/<SHA256>.json`. The digest is the SHA-256 of the exact file
bytes. Store the root-authorized record as mode 0600 `approval_dir/<candidate SHA>.json`.
The approval contains these exact members.

- `schema_version` set to `1` and `environment` set to `"production"`.
- `host_config_sha256`, `model_sha256`, `routes_sha256`,
  `kdg_frontend_sha256`, `predecessor` and `ledgers` from the verified inspection.
- `candidate` containing the earlier artifact's exact `sha` and `images`.
- `evidence` containing the raw file digests under `candidate_compatibility`,
  `predecessor_compatibility` and `owner_migration_readback`.

Approval binds the retained topology and protected runtime inputs, exact images,
route configuration, KDG frontend and current ledgers. It remains valid across
verified certificate renewal that changes only the selected TLS mounts and
material. A different runtime image, host config, ledger, route or runtime input
requires a new qualification. Retain the approval and its evidence for rollback.

For CI activation, dispatch `runtime_artifact_run_id`,
`runtime_artifact_attempt` and `runtime_artifact_sha` together. The workflow
takes only `images.json` from that previously recorded artifact, verifies and
loads the digests, then submits the deployment request. This path leaves the
frontend at its current identity. CI captures that published identity before
promotion and verifies it and the public API again afterward. For approved manual use, place the unchanged
digest manifest in the `release` field of a `{"schema_version":1,"action":"deploy"}`
request and pipe it to the same installed `request` entry above. Images already
in the host cache need no registry credentials. When a digest needs pulling,
use the request's `registry` object with `actor` and `token` through a protected
stdin pipe. Keep tokens out of command arguments, saved requests and diagnostic
files. The registry session cleans its private Docker configuration.

#### Rollback, reconciliation and hold acceptance

Submit `{"schema_version":1,"action":"rollback","release_sha":"<deployed candidate SHA>"}`
to the installed `request` entry. The coordinator checks the original approval
and rereads the actual owner ledgers. It restores the approved predecessor
runtime digests with the current gateway, preserves the mounted TLS and KDG
binding, and verifies serving before updating `current.json`. Database ledgers
remain as observed. This operation uses the exact compatible predecessor.

If activation or rollback leaves `state_dir/release-pending.json`, preserve the
journal. Inspect daemon and supervisor evidence to establish that interrupted
Docker work has settled. Use the local installed `request` entry with
`{"schema_version":1,"action":"reconcile","release_sha":"<candidate SHA>","daemon_settled":true,"target":"predecessor"}`.
Select `"candidate"` to complete the compatible deployment. The coordinator
rechecks the approval, surviving service identities and ledgers. It can restore
an absent service only when the journal authorizes replacing that service.
Unknown services, missing retained services, or uncertified images leave
the intent pending. Each reconciliation preserves previous failure and
supervisor evidence in the settled record. If serving remains uncertain, retain the journal and
diagnostics and reconcile the underlying fault under the lock.

Before accepting the hold release, record the installed source identity, SSH
refusals, owner ledger/image evidence and a hosted deploy and rollback from the
eight-service baseline. Verify all shared routes, signed-in Studies, Leave and
private PtS behavior, KDG private ingress and hosted frontend continuity, and
certificate renewal with the new pointer. Record the actual recovery results and
obtain the separate authority to re-enable the workflow. Keep the historic Leave
and KDG proof scopes separate from this release qualification.

### First KDG gateway activation and recovery

Use the checksum-bound first-gateway request, frontend manifest and runner
source archive from the KDG handoff. The runner source is the gateway-only
tool and its verifier dependencies. The retaining shared release remains a
separate release candidate.

Hosted activation uses request version 3. Bind the observed production
IPv4 and IPv6 ingress interfaces and addresses in `drain_addresses`.
The request still binds the protected private stage, currently mounted
APISIX files and all retained services. The offline check can read earlier
request versions for their archived evidence.

Run the read-only check from the verified runner source tree.

```sh
python3 -I -B apps/kdg-capture/deployment/activate_gateway.py check \
  --request /protected/kdg/request.json --sha256 REQUEST_SHA256 \
  --frontend-manifest /protected/kdg/artifact.json
```

Before the authorized production activation, drain earlier shared release
jobs, install the versioned production config and matching approved
compatibility evidence, and provision the named KDG Certbot lineage. Install
separate root-owned managed certificate and key copies at the configured
`kdg_tls` destinations. Keep the private key and managed copies outside the
source archive. Verify that the copies match the current lineage and protect
the managed key with mode 0600. This certificate preparation precedes both
gateway activation and the renewal service.

Run `activate` with the same request and manifest under root custody, with
the request at mode 0600. Supply `--host-config-sha256`,
`--approval-sha256`, and `--certificate-sha256` for the exact canonical
config, protected versioned bootstrap evidence and Certbot full chain.
The runner verifies those inputs and compares the staged web image's
manifest label with the complete frontend manifest. It records fence
intent before blocking new TLS connections to the bound ingress addresses.
It confirms two empty socket observations, sends only `SIGQUIT` to the
exact gateway and verifies a clean exit before replacing it. Shared and
KDG loopback checks pass before the runner removes the firewall fence by
its verified handle and promotes the current pointer. Admission and the
KDG renewal service stay as they were during this operation.

Treat a `release-pending.json` with
`kdg_gateway.owner = kdg_first_gateway` as KDG gateway work. Use `recover`
with the same request and digest for any incomplete attempt. Supply
`--daemon-settled` only after independently confirming Docker finished the
interrupted replacement or restoration. Use `withdraw` with the same
request and digest after a completed first activation while its exact
pointer still holds. If KDG renewal has advanced the pointer, coordinate a
new withdrawal against that verified release. Stop the KDG renewal job
before withdrawal. Recovery and withdrawal restore only the exact prior
gateway, verify shared TLS and private topology, and reinstate the original
pointer bytes. They keep the private stage and versioned host config.
After an uncertain signal or replacement, keep the fence and pending
record until settlement is verified. Recovery reopens public ingress only
after it verifies the restored gateway. A drain timeout before any signal
reopens an already-serving gateway after verifying its identity and leaves
the pending record for guarded reconciliation.

An ordinary production release detects the active binding under the release
lock. It refuses an incomplete predecessor, mismatched installed certificate
pair or unexpected network membership before deployment effects. It checks the
protected KDG context response and exact frontend bytes before deployment and
again after gateway replacement, alongside the shared Directory probe.
The successful current record and any pending activation both retain the KDG
artifact inventory. A failed check after replacement leaves the existing activation
intent for forward recovery. The first activation and renewal scheduling use a
separately coordinated KDG operation. A dormant ordinary release renders the
original shared-only gateway.

First activation also needs a host-side restriction on deploying archived
release runners that predate KDG retention. CI replays use the coordinator
from the original release SHA, which can replace the active routing and
state with the shared-only version.

## Terraform and host preparation

Use one production state workspace now. If staging is added later, give it its own
host, credentials and state. Copy Terraform files into the operational workspace,
set encrypted/access-controlled remote state, locking and retention before apply.
The checked-in example tfvars is illustrative and has no valid credentials. The
provider reads `HCLOUD_TOKEN` from the operator environment only. Terraform contains
only host/firewall/public-key resources; it does not receive runtime secrets, create
DNS, generate credentials, run migrations or activate applications. Inspect and
approve the saved plan before applying. The first approved host/firewall apply is
recorded in [production status](PRODUCTION_STATUS.md); application activation remains pending.

Supply exactly one SSH key input: `existing_ssh_key_id` references a registered
Hetzner key without managing or renaming it; `ssh_public_key` creates a new key.
The current owner has registered `hetzner-ck-wsl`; use its ID after verifying the
public key against the local key. The ignored root `.env` uses
`DEPLOY_SERVER_API_KEY`; the plan runner reads that value without printing it and
passes it to Terraform only as `HCLOUD_TOKEN`, never as a Terraform variable.
The host explicitly enables IPv4 and IPv6. Initial administrator SSH access uses
the approved current public IPv4 /32; changing ISP addresses requires a reviewed
firewall update. Publish an IPv6 AAAA record only after IPv6 routing is verified.
The existing Netlify site is `boabab.netlify.app`, serving `scribeswell.com`;
reuse it and verify its Git integration settings before enabling release CI.

Public SSH is limited to supplied administrator networks. Hosted GitHub runners
use the dedicated WireGuard peer below because their egress addresses change.
Never solve changing runner IPs by opening SSH to the internet.
Port 443 is public; HTTP80 is closed. Cloud-init installs host tooling only. Confirm
Docker Engine and **Compose>=2.30.0** (required for raw env files). Cloud-init installs
Compose 2.39.4 from checksum-pinned upstream binaries for x86_64/aarch64;
confirm cloud-init completed successfully, security updates, time synchronization, disk space and
firewall behavior on the resulting Ubuntu host.

Register the host key from an independent trusted console, store it as
`SSH_KNOWN_HOSTS`; CI never calls `ssh-keyscan` or disables strict verification.
The current host runner uses root for file ownership and Docker access; configure a
dedicated, reviewed root SSH key or a narrowly scoped forced-command wrapper before
enabling CI. Docker group membership is root-equivalent. CI sends its temporary
`GITHUB_TOKEN` to `registry-deploy.py` through strict SSH stdin. The wrapper logs
into GHCR in a root-only temporary `/run` Docker config, bounds login to 45 seconds,
passes that config to all release image pulls, and removes it on success or failure.
The isolated config intentionally hides user-installed Docker CLI plugins. Install
Compose >=2.30.0 system-wide (for example in `/usr/local/lib/docker/cli-plugins`);
production boabab has system-wide 2.39.4. The wrapper checks Compose using its empty
private config before login or deployment and fails closed if unavailable. Never
copy a user's plugin directory or credentials into the temporary config.
Existing host credentials are untouched; no permanent PAT is required. TERM/HUP/INT
cancellation drains the detached release coordinator under its per-stage deadlines;
it retains its lock and credentials until its final possible pull, then the wrapper
returns failure and removes its temporary config. Do not force-kill the coordinator
during a Docker migration. A hard host/process kill requires operational reconciliation;
`/run` is volatile and temporary credentials remain root-only until cleanup/reboot. Registry
package access must permit the workflow token; actual pulls require hosted evidence.

## External configuration and scoped authority

Store target configuration as `/etc/agriplatform/production.json`,
not in git. Its fields are:

```json
{
  "environment": "production",
  "site": "https://scribeswell.com",
  "api": "https://api.scribeswell.com",
  "supabase_url": "https://gjbsnxmbhxsvcblzgfts.supabase.co",
  "env_dir": "/etc/agriplatform/production",
  "state_dir": "/srv/agriplatform/state/production",
  "bootstrap_evidence": "/etc/agriplatform/production-bootstrap.json",
  "cert": "/etc/agriplatform/tls/production/fullchain.pem",
  "key": "/etc/agriplatform/tls/production/privkey.pem"
}
```

Copy each owner's `deployment/runtime.env.example` to the external env directory
as `<manifest-id>.env`, mode0600. Compose uses `format: raw`: dollar signs and
quotes are literal, with no Compose substitution. Do not add shell-style quotes
around values. The local gateway smoke checks a literal dollar credential fixture. Replace every placeholder and set exact CORS origin.
Host preflight binds every database URL to `db.<approved-ref>.supabase.co` with
the declared `<owner>_runtime`/`<owner>_migrator` role, or a Supabase pooler host
with `<role>.<approved-ref>` username. Require explicit TLS and reject undeclared
database authority and mixed-project Storage endpoints. No application receives
another owner's database login. PtS gets its own service
key; Content additionally gets its own access-check key and Storage credentials;
Access recognizes only the required service keys. Directory has only public Auth
key/JWT verification inputs, no database/service-role key. Directory verifies ES256/RS256
tokens with the configured Supabase Auth endpoint. Omit `SUPABASE_JWT_SECRET`
for asymmetric signing; supply the actual project secret only for legacy HS256.
Do not use a placeholder signing secret. Scribeswell's current Bible routes are
public and do not require that optional legacy setting. Scribeswell requires
`SCRIBESWELL_DATABASE_URL` as `scribeswell_runtime`, with explicit TLS. Host
preflight rejects obsolete Supabase service-key authority. Import uses the separate
`SCRIBESWELL_IMPORT_DATABASE_URL` as `scribeswell_import`; never place it in runtime env.
Follow the [Scribeswell transition](../../apps/scribeswell/deployment/README.md) before activation. Runtime image contexts deny everything
except required source/artifacts and exclude env/caches/tests.

`pts-migrations.env` contains the approved `SUPABASE_URL` and three migrator URLs from the PtS migration
example, with SSL. They are passed only to the separate migration image, never API
images. Import authority is a separate explicit operator process; see PtS import
example. The Content import key/org may be configured temporarily for an approved
import operation, then removed before normal release preflight. No import/reset/
seed/deploy.sh command is run by CI or container startup.

## Initial schema, data and activation gates

Review the actual project's histories and consumers first. The runtime migration
adapter coordinates **access → content → PtS** using the existing PostgreSQL advisory
lock and owner Alembic histories. It does not apply platform identity or Bible SQL.
Review/apply those histories in a separate approved initial bootstrap procedure,
with owner-specific deployment authority and compatibility/recovery tests. The root
composition currently includes Expense SQL; check-only is not approval to push that
entire composition. Inspect and approve the target-specific owner set. The app
directory uses a static catalogue and verified Auth claims, with no PostgREST
dependency on `identity`. Scribeswell uses restricted direct PostgreSQL. Neither
requires Data API schema exposure. Retain any existing exposure until all affected
consumers pass the separately approved transition; do not remove unrelated access.
Enable and verify the existing custom Auth hook, organization membership and access
bridge. Employment/account linking alone never grants application access.

Record external bootstrap JSON with `environment`, `supabase_url`,
`schema_fingerprint` and `migration_compatibility_fingerprint` from
`python3 platform/deployment/host-release.py --fingerprint`,
and explicit true fields `initial_schema_verified`, `previous_version_compatible`,
`recovery_verified`, `auth_storage_verified`, plus a nonempty `approval_reference` linking real
inspection/test evidence. This is an operator assertion backed by evidence, not an
automatic audit. A changed platform/Bible SQL fingerprint blocks automatic release
until the changed owner steps have been explicitly reviewed, applied and verified.
An owner Alembic change also invalidates the migration compatibility fingerprint;
review prior-version compatibility and recovery evidence before approving that
new fingerprint. The ordered adapter then applies those approved owner changes.
Bootstrap approval must describe this production target and actual verification.

Before first activation, test supported prior schema/data on a disposable database,
upgrade correctness, previous-image behavior against the new schema, partial failure
reporting and restore/corrective recovery. Record code/image identities, exact owner
before/after revisions and outcomes. Test Auth Site URL, recovery/invite callbacks,
mail delivery, disabled public signup, account provisioning, shared login/logout,
anonymous denial, revocation and organization isolation. Private Storage bucket and
global limits must permit128MiB; verify uploaded bytes, signed URL expiry/replay,
permission revocation and source rights/notices using the real owner APIs.

Follow the [PtS release inventory](../../apps/pts/deployment/RELEASE_PREPARATION.md)
for organization **PtS / Psalms that Sings** and import counts:312 poems,190 with text,
33 assistant-checked complete transcriptions,275 witnesses,19 source/rights pairs. Assistant checks
do not establish human verification, copyright clearance or training readiness. Follow its
Bible import/verify-only procedure for39 books,929 chapters,23,213 verses,306,785 words
and471,674 morphemes. Existing target data must be audited before writes. Conflicts
stop for review; never change expected counts to conceal unexplained discrepancies.

## TLS and renewal

Use Certbot standalone HTTP-01 on TCP80; API traffic remains HTTPS443. Terraform
`acme_http_enabled` defaults to false. Before live installation, review a saved plan
that adds only TCP80 and preserves the host, cloud-init and existing firewall rules.
Check A/AAAA records reach the host, port80 is free, and host firewall permits TCP80.
Do not publish application containers as part of this preparation.

Under separately approved operational installation:

1. On a new API-only host, install `tls/renew.py` at
   `/opt/agriplatform-operations/tls/renew.py` owned by root,
   `tls/agriplatform-tls.{service,timer}` under `/etc/systemd/system/`,
   and the executable `tls/deploy-hook.sh` as
   `/etc/letsencrypt/renewal-hooks/deploy/agriplatform-tls`. On the existing
   production host, retain the installed shared hook and units. For a split
   Compose and APISIX layout, use the source-bound successor of the shared
   coordinator. The recovery command below uses its mount lookup. Keep the
   verified executable preimage for recovery. The
   installed shared coordinator understands the versioned shared journal and
   optional file-origin renewal. Keep the external target JSON and TLS files
   private.
2. With Certbot >=2.3, run `certbot reconfigure --cert-name api.scribeswell.com
   --authenticator standalone --preferred-challenges http` (staging validation).
   Then run `certbot renew --cert-name api.scribeswell.com --dry-run`.
   A dry-run does not establish live gateway adoption; never install staging certs.
3. Run `systemctl daemon-reload`, enable/start `certbot.timer` and
   `agriplatform-tls.timer`, then start `agriplatform-tls.service`. The Certbot deploy
   hook starts adoption immediately. The independent 15-minute timer retries even
   after Certbot has successfully renewed the lineage, and starts after reboot.
4. Inspect `systemctl status certbot.timer agriplatform-tls.timer
   agriplatform-tls.service` and protected `state_dir/tls-*.json` evidence. Failed
   validation, expiry <=24h, route/handshake failure, or a busy release lock returns
   nonzero. Monitoring must observe failed units/evidence; no outbound alert delivery
   is claimed without an explicitly configured destination. No paid service is added.

The hook acquires the existing deployment lock, snapshots and validates hostname,
>24h validity, private-key match and system-trusted chain. Before first activation it
only installs verified copies and reports `pending_gateway_activation`. After
activation it copies the current gateway config, replacing only TLS material and
its bind-mount paths, then recreates **gateway only** with `--no-deps --pull never`.
It verifies the served fingerprint and anonymous `/directory/api/v2/me/apps` through trusted TLS
before updating the current pointer. The leaf fingerprint is extracted from the
first certificate with OpenSSL; full certificate/key comparison also adopts a changed
chain with the same leaf. No API restarts, migrations, imports, image
changes or route changes occur. Generated APISIX content contains the private key:
keep it outside git/artifacts with mode0640/group636 and directory0750/group636.

Before mutation the hook fsyncs protected recovery intent and backups of the
installed cert/key pair. Those two paths are not claimed to update atomically: any
second-write failure restores both prior copies. TERM/HUP/INT is cooperative: the
current bounded command drains, then recovery runs. The primary operation has a
180-second budget and reserves a separate 120 seconds for recovery; systemd allows
600 seconds overall and a 240-second graceful stop margin.

On failure the hook attempts the previous gateway configuration and certificate,
verifies recovery and records stable nonsecret failure codes and interruption status.
If process loss leaves `state_dir/tls-pending.json`, the next hook reconciles the prior
gateway/copies/pointer before a later timer retries adoption. The release coordinator
refuses all image pulls/migrations/activation while that intent remains, preventing
a later recovery from overwriting a newer release. Never delete pending intent just
to bypass that guard. Conversely, host-release writes `release-pending.json` before
application activation and durably clears it only after route verification and the
current-pointer update. TLS refuses to run while application activation is uncertain.
Failed application activation can leave newer APIs running while `current.json` still
names the previous release; never infer runtime identity from that pointer alone.

Unchanged certificates still receive expiry/trust/served-route checks, but do not
rewrite matching copies or create private-key backups. Completed transactions remove
unneeded pair backups after durable intent removal. Keep the newest 96 routine
polling records; failures, recovery records and evidence referenced by current/pending
state are retained for operator review rather than automatic deletion.

The coordinator also supports an explicit `--certificate-id kdg` invocation
for `/etc/letsencrypt/live/kdg.machon.io`. Production config supplies a
`kdg_tls` object with absolute `cert` and `key` destination paths distinct from
Certbot-managed storage and the shared certificate pairs. The active gateway must
already contain the `kdg` entry with the sole SNI `kdg.machon.io`. Adoption
verifies the KDG anonymous context response and shared Directory through
trusted TLS.

### KDG release cutover and renewal

Before first public gateway activation, pause shared CI dispatch and manual
release invocations. Drain any historical release coordinator that may have
read the production config before taking `release.lock`. Confirm this on the
host alongside the release, maintenance and TLS journals. Under the existing
lock, atomically replace the top-level `bootstrap_evidence` field in
`/etc/agriplatform/production.json` with this versioned object.

```json
{
  "shared_release_protocol": {
    "version": "kdg-gateway-v1",
    "bootstrap_evidence": "/absolute/path/to/approved-bootstrap-evidence.json"
  }
}
```

Preserve the existing approval checks and evidence. Requalify the migration
compatibility fingerprint for the selected retaining runner, since the
registry includes that runner's source in the fingerprint. Historical
coordinators require the top-level field and refuse the canonical config
before reaching Compose, migrations or activation. This covers ordinary CI
and documented recovery. Use the canonical file for diagnostics and
recovery instead of passing a saved pre-cutover config to a legacy runner.
Keep the versioned config through active KDG recovery. Reverting it requires
confirmed KDG gateway withdrawal and a reconciled shared baseline.

After the named Certbot lineage and the first KDG gateway have been verified,
install the KDG-capable `tls/renew.py` as
`/opt/agriplatform-operations/tls/renew-kdg.py` under root ownership. Keep the
existing shared coordinator and shared Certbot hook installed. Install the
root-owned `agriplatform-kdg-tls.service` and `.timer` from `tls/` under
`/etc/systemd/system/`, and the executable `tls/kdg-deploy-hook.sh` as
`/etc/letsencrypt/renewal-hooks/deploy/agriplatform-kdg-tls`. Run
`systemctl daemon-reload`, start the service and verify its protected adoption
evidence, then enable and start the KDG timer. It retries on quarter-hour
boundaries and after boot. The hook dispatches only for
`/etc/letsencrypt/live/kdg.machon.io`. The existing Certbot timer remains
responsible for renewing that lineage.

Both adoption commands use the same lock and journal path. The KDG
coordinator leaves the installed shared coordinator's versioned journal
for the shared job. The installed shared coordinator also refuses a KDG
journal, which the KDG job reconciles. Use the initiating job for manual
recovery. Disable the KDG timer and its deploy hook before a controlled KDG
gateway withdrawal and drain any running adoption service.

An expired/untrusted previous certificate makes automatic recovery fail closed.
Not all failures automatically heal. A timed-out or externally interrupted Docker
client does not prove the daemon stopped mutating containers. Timeout uncertainty
retains pending intent even after a recovery probe; inspect daemon events/container
state and require settled, verified state before operator reconciliation. Do not
repeatedly force-kill clients or clear markers to bypass persistent uncertainty.

For coordinated operator recovery:

1. Pause deployment dispatch and certificate adoption timers and hooks for the
   affected gateway. Let any active service finish its bounded stop and recovery.
   Inspect safe failure/recovery codes and retained
   configuration. Confirm Docker has finished prior mutations. Keep both pending
   files until their corresponding operations are reconciled.
2. If `release-pending.json` has `kdg_gateway.owner = kdg_first_gateway`,
   use the first KDG gateway recovery command above with the same request.
   If it has `kind = leave_e1_guarded_backend_cutover`, follow the bound Leave
   operation and its service-specific recovery procedure. Confirm daemon
   settlement and use the candidate and retained checks in that procedure.
   [Leave recovery procedure](LEAVE_PILOT.md#compatible-release-recovery-for-leave-epic-1).
   For a `shared-retaining-runtime-v1` journal use the [installed
   reconciliation request](#rollback-reconciliation-and-hold-acceptance).
   For earlier remaining release journals, reconcile the application release first under
   `release.lock`: its `candidate` and `previous` records identify the exact Compose
   files/images/evidence. Reconcile migrations against actual database state; do not
   reverse them. Select a compatible release, restore/complete its services using
   its exact Compose file and `up -d --wait --wait-timeout 120 --pull never`, then
   verify every service's health and immutable image identity. Also verify trusted
   gateway TLS and the real API route. For a selected record with a KDG binding,
   verify its retained route, certificate, network and frontend inventory through the
   same KDG preflight checks. Durably save the verified selected record to
   `current.json` using `tls.save`, then `tls.durable_unlink(release-pending)`.
   If certificate expiry prevents verification, keep the marker and use a
   reviewed combined release and certificate recovery. Clear the release marker
   only after all application and TLS checks pass. The TLS-only example below
   requires an existing TLS journal and a reconciled application release.
3. For TLS-only recovery on the existing production host, this example uses installed helpers and
   holds the same lock across gateway, copies, current pointer and intent. Run as
   root only after step 1, with no application pending marker. Leave `use_renewed`
   false to restore a still-valid previous certificate. If previous TLS is expired,
   set it true to validate the current renewed lineage and combine it with the
   previous known routes, images and service configuration. This recreates gateway
   only. A failure preserves pending intent and backups; inspect/reconcile before
   retrying. Before first activation, the same sequence installs verified lineage
   copies without starting containers. The example selects the installed
   coordinator from the journal's owner.

```python
import fcntl, json, sys, tempfile, time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
sys.path.insert(0, '/opt/agriplatform-operations/tls')
import renew as shared_tls

config = shared_tls.strict_json(Path('/etc/agriplatform/production.json').read_text())
state = Path(config['state_dir'])
use_renewed = False  # Set true only for the validated renewed-lineage recovery path.
with (state/'release.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if any((state/name).exists() for name in ('release-pending.json', 'maintenance-pending.json',
                                              'maintenance-forward-pending.json', 'forward-pending.json')):
        raise SystemExit('Reconcile application and maintenance identity first')
    pending = shared_tls.strict_json((state/'tls-pending.json').read_text())
    kdg = pending.get('certificate_id') == 'kdg'
    if kdg:
        if 'schema_version' in pending or 'selection' in pending:
            raise SystemExit('Conflicting TLS recovery owners')
        spec = spec_from_file_location('kdg_tls_recovery', '/opt/agriplatform-operations/tls/renew-kdg.py')
        tls = module_from_spec(spec)
        spec.loader.exec_module(tls)
        selected = tls.pending_certificate_settings(config, pending)
        host = tls.KDG_HOST
        lineage = Path('/etc/letsencrypt/live') / host
    else:
        tls = shared_tls
        selected = tls.recovery_config(config, pending)
        host = tls.origin(selected['api']).hostname
        owner = selected['tls_owner']
        lineage = Path(tls.selections(config)[owner]['lineage'])
    known = pending['previous']
    evidence = state/('tls-operator-'+str(time.time_ns())+'.json')
    report = {'operation': 'operator_tls_recovery', 'outcome': 'failed'}
    tls.save(evidence, report)
    try:
        with tempfile.TemporaryDirectory(dir=state) as directory:
            cert, key = Path(directory)/'cert.pem', Path(directory)/'key.pem'
            if use_renewed or known is None:
                tls.atomic(cert, (lineage/'fullchain.pem').read_bytes())
                tls.atomic(key, (lineage/'privkey.pem').read_bytes())
            else:
                _, _, document = tls.gateway_release_inputs(Path(known['compose']))
                old = (tls.gateway_certificate(document, host, 'kdg') if kdg else
                       tls.selected_certificate(document, host, owner))
                tls.atomic(cert, old['cert'].encode())
                tls.atomic(key, old['key'].encode())
            budget = tls.Budget(seconds=300)
            fingerprint = tls.validate(cert, key, host, budget)
            if known is not None:
                compose = (tls.prepare_gateway(known, cert, key, state, host, 'kdg') if kdg else
                           tls.prepare_gateway(known, cert, key, state, host, owner=owner))
                compose = compose or Path(known['compose'])
                pending['operator_compose'] = str(compose)
                pending['operator_evidence'] = str(evidence)
                tls.save(state/'tls-pending.json', pending)
                tls.activate(compose, budget)
                if kdg:
                    tls.verify_adoption(config, selected, fingerprint, pending['shared_fingerprint'], budget)
                else:
                    tls.verify_selected(selected, fingerprint, budget)
            tls.install_pair(selected, cert, key, budget)
            if known is not None:
                tls.save(state/'current.json', {**known, 'compose': str(compose),
                                               'tls_evidence': str(evidence)})
            report.update(outcome='verified', fingerprint=fingerprint)
            tls.save(evidence, report)
            tls.durable_unlink(state/'tls-pending.json')
            tls.discard_backup(state, pending)
    except Exception as error:
        report.update(outcome='failed', code=tls.safe_code(error))
        tls.diagnostic(evidence, report)
        raise SystemExit('Operator recovery failed; retain intent and reconcile') from None
```

4. Inspect the verified current pointer, protected evidence, installed cert/key and
   served certificate/route; resume the TLS timer and deployment dispatch only after
   reconciliation. Retain previous gateway directories until operational recovery
   retention is reviewed. This procedure does not roll back database state.

## GitHub and Netlify setup

Before enabling the workflow, create a `production` GitHub environment. Private-repository
environment secrets require an eligible GitHub plan; verify required-reviewer
availability for the account/plan. Restrict the environment to protected main and
use protected-main review before merging. Do not require per-release environment
reviewers when automatic main deployment is desired; first enablement still requires
the concrete target approval. Protect workflow changes and review deployment code. Both main pushes and manual dispatch run the same checks against `github.sha`;
manual dispatch from another branch is skipped. Environment secrets: `DEPLOY_HOST`,
`DEPLOY_USER`, `SSH_PRIVATE_KEY`, `SSH_KNOWN_HOSTS`, `PUBLIC_SUPABASE_KEY`,
`NETLIFY_AUTH_TOKEN`, `NETLIFY_SITE_ID`, `WG_CLIENT_PRIVATE_KEY`,
`WG_SERVER_PUBLIC_KEY`, `WG_ENDPOINT`, `WG_SERVER_ADDRESS`, `WG_CLIENT_ADDRESS`. Variables: `PUBLIC_SITE_ORIGIN`,
`PUBLIC_API_ORIGIN`, `PUBLIC_SUPABASE_URL`.

Use one Netlify site with production domain scribeswell.com. Configure production
Auth/CORS against that exact origin. Disable Netlify native Git main auto-publishing;
CI deploys built files with `--prod --no-build`. Disable Supabase GitHub automatic
migrations so it cannot compete with this release authority. Configure Dynadot
A/AAAA/CNAME and Netlify domain/TLS only after target plan approval; verify both
IPv4/IPv6 or omit AAAA until validated.

Before any host or publishing effects, the workflow binds NETLIFY_SITE_ID to the
intended production hostname using the provider site/domain metadata.
Main serializes contract tests, frontend builds, browser/session/artifact tests,
gateway acceptance, separate image builds, immutable registry digest recording and
isolated API health tests before the host request. The installed coordinator uses
owner migration evidence and health-gated runtime activation before Netlify publishing. A production success artifact
for a newly published frontend is written only after Netlify confirms the site has
published this ready production deploy and the actual production origin serves the
exact SHA, workflow attempt and public configuration in `release-identity.json`.
Retained-frontend releases instead verify the selected existing frontend identity
and record frontend and backend SHAs separately, as described below. A public HTTPS request from CI to
Anonymous `/directory/api/v2/me/apps` must also pass DNS/TLS, status, exact-origin CORS
and exact empty `sign_in_required` body checks. The full catalogue route is removed.
For legacy staging, host preflight requires matching dedicated nonempty
`DIRECTORY_SERVICE_KEY` values in `access.env` and `directory.env`, rejecting missing,
mismatched, blank or reused caller keys before migration/activation. Access-only releases
retain their existing runtime requirements.
Failure messages identify safe verification codes without credentials or response bodies.
No staging evidence or Supabase
branch is required. GitHub release concurrency preserves running work; GitHub may coalesce
pending main pushes. A later successful main contains skipped commits.

### Frontend input selection

Production checks out full Git history and writes `frontend-plan.json` before
frontend installation. `record-production.py --select` binds the configured Netlify
site and hostname, its currently published ready production deploy, and identical
release identities at the immutable deploy URL and public origin. It compares that
published frontend SHA with the candidate SHA using `frontend-inputs.mjs`. It does
not use `push.before`, the latest attempted build, or a failed publication as the
production baseline. An unpublished frontend change therefore remains part of the
next release even when its newest commit only changes a backend.

Frontend inputs include registered frontend paths, any app `web`/`frontend` folder,
shared platform JavaScript package roots, registry/manifests, root dependency and
toolchain/configuration files, and frontend build/publish/detector tooling. Deleted
paths and both sides of renames count. Backend code, migrations, server Terraform/
WireGuard tooling and general documentation do not by themselves rebuild frontends.
The manifest/registry policy is intentionally conservative: their changes rebuild
even when a particular edit affects only backend metadata.

The builder records a deterministic SHA-256 `public_build_fingerprint` over the
explicit public environment, site/API/Supabase origins and public Supabase key.
Selection requires that fingerprint to match the intended configuration; key
rotations rebuild without source changes. Evidence contains the fingerprint,
never the key or provider credentials. Missing/invalid/old identities, unavailable
provider data, incomplete history, an unknown/nonancestor baseline, or identical
baseline/candidate revisions rebuild conservatively. The first release builds.
Choose **force_frontend_build** when manually dispatching main to deliberately
rebuild unchanged inputs.

For a verified backend-only release, installation, static build, browser tests and
Netlify publication are skipped. Contract tests, gateway smoke, API image/container
checks, strict private SSH, coordinated migrations and activation still run.
`record-production.py --retained` rechecks the exact selected provider deploy,
immutable/public identity and public configuration before and after the public
API/CORS probe. A mismatch fails the release. `production.json` records backend
`sha`/`backend_sha` separately from `frontend_sha`, `frontend_release_attempt` and
`netlify_deploy_id`; retained assets are never labelled with the new backend SHA.
The always-run upload preserves the non-secret decision plan even if a later stage
fails. A failure before selection may have no plan to upload.

The root Netlify ignore command uses the same dependency-free, Node 18 compatible
path/history detector with provider `CACHED_COMMIT_REF` and `COMMIT_REF`: exit 0
skips; exit 1 builds. Missing/unusable/equal refs build. Set
`FORCE_FRONTEND_BUILD=true` to override this native ignore decision. Native ignore
is a source-input optimization; production publication additionally verifies
provider identity and public configuration. **Explicit Netlify build hooks bypass
ignore by provider design.** The intended CI publication policy requires native Git
publishing to be disabled. The live Netlify integration is still enabled pending
separate approval; this change does not alter any live provider settings.

If retained verification fails, reconcile the actual Netlify published deploy,
public identity and API status before retrying. Do not publish the backend SHA over
old assets or manufacture a success marker. A new run selects against the actual
published baseline again; use force to request a fresh frontend candidate. Existing
partial-release recovery and approval boundaries below continue to apply. No
migration is reversed automatically.

`record-staging.py` and `verify-promotion.py` remain optional, tested helpers for a
future staging setup, but no active workflow invokes them. Reintroducing staging
requires an explicit workflow/configuration decision, not merely creating a branch.

## Dual-stack container networking

The Linux deployment host requires [Docker Engine >=27](https://docs.docker.com/engine/release-notes/27/#ipv6-network-configuration-improvements)
for automatic IPv6 subnet allocation, alongside Docker Compose >=2.30.0. It must
have working outbound IPv4 and IPv6, including
IPv6 access to the configured direct Supabase database endpoint. Host connectivity
alone does not prove container connectivity: verify a read-only database connection
from a disposable dual-stack bridge using the existing restricted role before
release. Auth HTTPS succeeding is not proof that the database is reachable.

Generated Compose declares `enable_ipv6: true` on its project-scoped default bridge;
IPv4 remains enabled. Only gateway TCP443 is published. Docker allocates an IPv6
ULA pool automatically when no pool is configured; no fixed global subnet, host
networking, daemon restart or global daemon/firewall changes are part of this fix.
See [Docker IPv6 networking](https://docs.docker.com/engine/daemon/ipv6/).

Each migration job creates its own uniquely named, labelled dual-stack bridge before
running, then removes it before activation. Creation and removal have 30-second
bounds. A migration timeout retains the existing bounded stop attempt before network
cleanup. Any creation, migration or cleanup failure blocks activation; inspect the
migration's network name, creation/cleanup outcomes and stop warning in release
`evidence.json`. An uncertain create may have left a network behind; inspect its
ownership label and attached containers before an explicit recovery action. Cleanup
never targets a network whose creation was not confirmed. Failed stop/removal may
leave a container/network requiring reconciliation; do not infer rollback or safe
retry from an error. Third-party command output remains suppressed.

An existing IPv4-only Compose network needs a planned replacement. Do not silently
recreate a network carrying a running release: arrange a maintenance/recovery window,
record the current release and compatibility evidence, stop affected containers,
replace only that project's unused network, and verify the candidate's dual-stack
connectivity and gateway checks before resuming service. There is no live stack on
boabab at the time of this preparation. No production activation is part of this fix.

Impact: this is generic deployment tooling and documentation. No application
scaffold, shared UI, agent-context or API changes; accepted ADRs remain unchanged.

## Failure, rollback and operations

Shared production recovery uses the [installed runtime coordinator](#compatible-shared-production-runtime-releases).
For the legacy staging workflow and separately controlled migrations, the
host flock and database migration lock prevent competing runs. All candidate
images, including pinned APISIX, are pulled before migrations. Every migrator URL
is validated before the first owner. Database connections are bounded to5s, lock
waits10s, statements120s, and each Alembic process180s. The container supervisor
has a1500s outer bound and records timeout/stop uncertainty for reconciliation. Each release has
safe evidence with previous image/config pointer, current identities, owner outcomes
and activation result. Failure halts later owners and activation. Partial migration
outcomes require reconciliation against actual database histories; no automatic
SQL downgrade. Do not assume a failed migration was atomic. Migration stdout/stderr
is suppressed because third-party errors may contain sensitive parameters; use
controlled owner diagnostics with approved redaction when investigating.

Container activation is rolling/nonatomic on one host. The supervisor captures
Docker stop/kill/die/OOM events and exit codes, recording forced-termination or
unobserved-shutdown warnings even if Compose activation fails. A health failure can leave
some new services running; the failed report is not a rollback claim. Restore the
previous digest Compose configuration only after verifying compatibility with the
actual database state. Otherwise use a reviewed corrective migration or a planned
maintenance/restore procedure. If APIs succeed but Netlify fails, there is no production
success marker. The always-run artifact step retains any available digest manifest,
Netlify result, verified-success marker and built frontend even when publication or
verification fails. A marker exists only after verification passes. Preserve successful
prior deploy IDs and immutable artifacts. Never automatically reverse applied migrations.


### Retry saved artifacts after a partial release

A GitHub workflow rerun is a **new build candidate**: base images/dependencies may
produce different digests for the same source SHA. Do not use it as an exact-artifact
recovery. First inspect host `evidence.json`, actual migration revisions and Netlify
published state. Obtain approval for the specific corrective action.

Before any manual recovery, suspend new production workflow runs and wait for any
active release to finish; drain or cancel queued runs before they start. Do not
cancel an in-flight migration. For example, disable `production.yml` using GitHub's
workflow controls, then verify there are no running, queued or waiting production
runs. Keep this deployment hold through frontend/API verification. Direct operator
commands do not share GitHub concurrency; the host lock alone does not serialize
Netlify publication. Restore automatic delivery only after recording the recovered
state and reconciling any main commits that arrived during the hold.

Download the failed run's `production-<SHA>-<ATTEMPT>` artifact to an external operator
directory using `gh run download <RUN_ID> --repo Innodat/agriplatform --name <ARTIFACT_NAME> --dir <RECOVERY_DIR>`.
It contains `images.json`, the original `netlify.toml`, `frontend-plan.json` when
selection ran, any `netlify-deploy.json`, and
`platform/deployment/public-release/` only when a frontend artifact was built. If
backend activation already succeeded, leave it running. Inspect the original
`frontend-plan.json` to determine whether this release retained the frontend.
Configure the original production public inputs (including the public Supabase
key), original `RELEASE_SHA`, `GITHUB_RUN_ID`, `GITHUB_RUN_ATTEMPT` and secure Netlify
credentials in the recovery directory.

For a retained release (`build: false`), keep the original `frontend-plan.json`
in that directory and use the recorder from a checkout of the exact original
backend release SHA:

```sh
python3 <CHECKOUT>/platform/deployment/record-production.py --retained
```

This reloads the original selected frontend deploy/identity and verifies it with
the public configuration and API. If it no longer matches, reconcile the actual
provider state, identity and API before choosing an approved recovery action. Do
not publish nonexistent artifacts or stale frontend assets from another release.
Do not rewrite the retained plan to manufacture verification. A deliberate new
frontend build requires a new verified release candidate.

For a release that built a frontend (`build: true`), require its saved immutable
`platform/deployment/public-release/` artifact before republishing. Using the
recorder from a checkout of the exact original release SHA:

```sh
python3 <CHECKOUT>/platform/deployment/record-production.py --preflight
python3 <CHECKOUT>/platform/deployment/publish-frontend.py --output netlify-retry.json
# Existing output files are never overwritten.
```

The publisher copies the artifact and configuration to a temporary directory outside
the monorepo, preventing Netlify from selecting a single workspace application.
Preserve the original result; use the new result as `netlify-deploy.json` in a separate
verification working directory and run `record-production.py` there with the original
release identity inputs. If publication succeeded and only verification failed, fix
DNS/CORS/configuration as appropriate and rerun verification before republishing.

For shared runtime recovery, the saved `images.json` is the exact artifact
input. Use the installed coordinator's [rollback or reconciliation
request](#rollback-reconciliation-and-hold-acceptance). Keep incoming source
archives as evidence. The production SSH key refuses shell, SCP and archive
execution forms.

APISIX selected JSON logs include status, duration and request ID only, excluding
URI/query/body/headers/signed URLs. Raw gateway error logging is disabled because
nginx diagnostics can expose query strings. API uvicorn access logs are disabled and its raw exception logger is restricted to
critical messages; Scribeswell emits a selected structured error without exception
text. This reduces diagnostics deliberately; review monitoring before activation. Docker rotates10MiB×3 per
container; restrict Docker/log access to operators and set operational retention
policy before release. Health probes are liveness only; external authenticated and
anonymous functional verification remains required. Graceful API timeout20s and
container stop grace30s are bounded; record forced termination and don't claim
resumed work without evidence. No worker recovery is claimed because no worker runs.

## Onboarding another silo

Add an owner manifest and explicit Dockerfile/deny-default context, then register
its manifest path. Declare unique id, dependency IDs, env_file, required_env, narrow database_roles,
health_path, smoke_env/artifacts, frontend path/base/install mode and API-variable
mappings, plus public path and HTTP-method allowlists
if applicable. A frontend's `api_variables` maps public VITE names to gateway suffixes.
Add owner migration group/adapter with progress evidence when needed; uncoordinated
schema files must enter bootstrap_paths and require explicit owner evidence. Never
import another app's server implementation. Future workers need explicit worker
identity/scope, bounded shutdown, queue compatibility and owner migration contracts
before registration; this package does not pretend nonexistent workers are ready.

Scaffold impact: the builder CLI is not implemented; document this contract for its
future templates without claiming generated support. Shared UI/agent context: none.
ADR impact: proposed ADR0043 updated for the user’s production-only decision; accepted predecessors unchanged.

Official references: [APISIX deployment modes](https://apisix.apache.org/docs/apisix/deployment-modes/),
[Netlify CLI deploy](https://cli.netlify.com/commands/deploy/),
[Supabase deployment](https://supabase.com/docs/guides/deployment),
[Hetzner provider](https://registry.terraform.io/providers/hetznercloud/hcloud/latest/docs).


## Boabab private administrator access

Use [the WireGuard operator guide](wireguard/README.md) for the in-place `boabab`
rename, administrator onboarding/removal, dedicated CI credentials and console
recovery. Terraform's `wireguard_enabled` defaults to false; enabling it adds only
public IPv4 UDP51820. `server_name` changes only the existing resource name; retain
its state, disks, IPs and unchanged cloud-init. Keep restricted public TCP22 until
both private administrator and CI SSH are verified, then explicitly assert
`private_ssh_verified=true` before setting `public_ssh_enabled=false`.

Production CI requires `WG_CLIENT_PRIVATE_KEY`, `WG_SERVER_PUBLIC_KEY`, `WG_ENDPOINT`,
`WG_SERVER_ADDRESS` and `WG_CLIENT_ADDRESS` in addition to its existing secrets.
`DEPLOY_HOST` is the server's private IPv4 address and `SSH_KNOWN_HOSTS` binds that
address to the independently verified existing host key. A temporary runner tunnel
and strict SSH preflight precede the unchanged migration/activation coordinator;
always-run teardown removes its owned interface and secret files. CI retains
root-capable deployment authority. This is preparation, not evidence of a live
private path or provider activation. The Mac Mini and its Tailscale network remain
separate and unchanged.


## Authenticated download ingress — E1-PTS-ADOPT

[Content's direct application ingress design](../docs/architecture/contracts/content-ownership-and-authenticated-read.md#direct-application-download-ingress--direction-accepted-2026-10-07)
requires private file streams to bypass Netlify's proxy through configured per-app
origins on the existing gateway and owning APIs. PtS's manifest declares narrow
session POST/OPTIONS and native GET/HEAD/OPTIONS routes. The renderer validates
dedicated file hosts/certificate coverage, exact credentialed frontend CORS,
buffering/cache bypass and separate5/30/60-second stream budgets while preserving
ordinary API budgets. Set `PUBLIC_PTS_FILE_ORIGIN` consistently in release/frontend
inputs and `PTS_FILE_ORIGIN`/`PTS_FILE_FRONTEND_ORIGIN` in the owner runtime. Missing
or mismatched configuration blocks activation; no hosted hostname is inferred.

Isolated same-site TLS/browser and the128MiB source-process resource matrix are
recorded in [PtS's evidence](../../apps/leave/docs/testing/e1-pts-adopt-evidence.md).
The same frozen PtS runtime also passed fresh resource and provider-session
qualification; final delivery audit/reviews remain tracked by that delivery.
These fixtures do not verify production DNS/certificates/provider callbacks or
authorize installation. Bind and recheck the actual release configuration before
separately authorized activation. Generate gateway output from owned inputs;
Content remains private and its credentials never enter browser configuration.


## Planned independent frontend publication — approved 2026-10-08

Scribeswell's target is a separate frontend publication at `scribeswell.com`, public
without sign-in, with no Boabab alias/redirect. Eligible PtS users navigate there through
the shared launcher; this does not gate public reading. See the
[owning delivery plan](../../apps/leave/docs/testing/e1-environment-and-dependencies.md#frontend-publication-target--approved-2026-10-08).
Shared npm workspace/root-lock installation remains compatible with separate builds and
publication targets; it does not require publishing all apps together.

Current combined static artifact and manifest base paths must be reconciled through
owned release tooling and tests before transition. Use explicit per-app site/domain/API
configuration, preserve anonymous access and deep links, and verify recovery. This is a
planning target; manifests, renderer, DNS, hosting sites and live releases are unchanged.

Restricted Leave pilot preparation and exact activation blockers: [LEAVE_PILOT.md](LEAVE_PILOT.md). The default release excludes Leave; the explicit complete pilot profile does not authorize activation.
