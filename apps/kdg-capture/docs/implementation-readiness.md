# KDG Capture — implementation planning readiness

## Public Khula pilot acceptance — 2026-11-30

The guarded gateway cutover served public HTTPS on `kdg.machon.io` and
preserved the private HTTPS endpoint. The production certificate adoption and
named ACME renewal dry run passed. The gateway retained the other seven
services on shared release `bd4387ea1c0a8a7f6bb7108f530942a7304fca93`,
including People and Leave. The archived coordinator refused replay against
the versioned layout. The host restriction on the CI key, the empty workflow
queue and the sole operator's hold on CI, direct releases and retries cover
the ordinary shared deployment path pending its qualification. The gateway
and subsequent web-only operations ran zero migrations. [Cutover and renewal evidence](../../../.local/kdg-production-resume-20261130/handoff.md)

The KDG web successor requests an eight-digit email code on both routes using
the exact KDG redirect. The Supabase template selects a code-only KDG email
for that destination. The operator confirmed receipt and verification of a
hosted code. Protected Identity and Access readback then confirmed Khula was
the sole admitted organization, both existing accounts had the approved roles,
and temporary operator authority had been retired. [Email correction and recovery](../../../.local/kdg-hosted-email-20261130/handoff.md) · [Pilot admission](../../../.local/kdg-khula-admission-20261130/handoff.md)

The operator subsequently confirmed browsing both role-specific surfaces.
The Capturer had nothing to capture and the administrator could filter an
empty list. This closes hosted pilot entry. The observation creation, sync
and populated audit path still require their own evidence. This report does
not establish fresh email delivery to both accounts. Installed Android and
iPhone checks remain open for Story 3.1. [Next session](next-session.md#public-khula-pilot-entry-accepted--2026-11-30)

Local source closeout verified all 14 files from the deployed Auth correction
against its isolated source commit `3df823a`. The following checks passed on
the reconciled source with the selected Node 26.11.1 and Python 3.15 tools.

- `node platform/builder-cli/scripts/sync-kdg-auth.mjs --check` and
  `node --test platform/builder-cli/tests/auth-pattern.test.mjs` verified generated parity.
- `node apps/kdg-capture/web/tests/auth-proof.mjs` passed 605 tests and 71 proof
  checks. The original workstation invocation stopped at a missing historical
  scaffold dependency directory. The successful run mounted the same sources
  in a fresh local fixture using retained Vite 8.3.4 and React plugin 6.1.2.
- `npm run --workspace kdg-capture-web test:production` passed all seven
  production frontend checks in local Chromium.
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 apps/reference/api/.venv/bin/python -B -m pytest -p no:cacheprovider -q apps/kdg-capture/deployment/tests`
  passed 109 tests and 55 subtests.

## Integrated gateway rehearsal and shared release gap — 2026-11-30

The full version 3 operation used pinned APISIX and KDG rehearsal images,
an isolated nftables namespace and synthetic API/TLS inputs. It verified
successful activation and withdrawal, recovery after a failed route probe
and recovery of the stopped predecessor after an injected interruption
before Compose. All three restoration receipts matched the exact original
pointer. The runner recorded five signal-only gateway stops. The original
disposal assertion rejected the isolated router's terminal signal. A
separate readback reconciled the receipts and all 12 terminal containers,
then removed precisely those containers and four fixture networks. The
daemon event history was unavailable for independent signal readback.

The exact deployed source `bd4387ea1c0a8a7f6bb7108f530942a7304fca93`
and current `leave-pilot` profile omit People. The archived host runner
uses `--remove-orphans`. The completed E1 production rollout used its
guarded path and the live pointer includes People. The ordinary runner
therefore needs a qualified shared-service inventory and matching
compatibility evidence before it can serve as the KDG retaining release.
This is a shared release follow-up to completed E1. Leave E2 is independent.

[Integrated rehearsal](../../../.local/kdg-integrated-gateway-20261130/integrated-proof.json) ·
[Exact retaining comparison](../../../.local/kdg-integrated-gateway-20261130/retaining-compatibility.json) ·
[Shared release runbook](../../../platform/deployment/LEAVE_PILOT.md).

## Guarded gateway drain runner qualified in isolation — 2026-11-30

Hosted mutation now requires request version 3. It binds the exact IPv4
and IPv6 ingress addresses and uses the local production Docker socket.
The operation journals installation and removal of its firewall fence
and verifies kernel handles. It waits for accepted sockets to settle,
sends only `SIGQUIT`, verifies a clean exit and checks the candidate or
restored gateway before reopening. Drift, foreign fences and uncertain
daemon effects remain guarded. Older requests remain readable offline.

The 24 activation tests exercised activation, withdrawal, timeouts, probe
failure, uncertain shutdown and ingress drift. The final isolated native
rehearsal used the actual fence journal, TCP census and graceful-stop
functions against the pinned APISIX image. A 37.288-second response
completed byte for byte while both address families refused new
connections. APISIX exited with code 0 following one `SIGQUIT`. The
fixture verified the fence and its owned resources were removed. Socket
namespace and public binding inputs were explicitly adapted for the
isolated network. The complete activation and rollback were covered by
operation-level tests with fixture dependencies.

Read-only production verification confirmed the local Docker socket, both
families of gateway listeners and the exact proposed nftables rules in
check-only mode. The new runner archive imported successfully after
extraction. The current gateway, private stage and release pointer
remained in service while successor compatibility and integrated hosted
qualification are still pending.

[Native drain receipt](../../../.local/kdg-gateway-drain-20261130/rehearsal-final/result.json) ·
[Production drain preflight](../../../.local/kdg-gateway-drain-20261130/host-bound-preflight.json) ·
[Runner package and digest](../../../.local/kdg-gateway-drain-20261130/runner-binding.json) ·
[Production operation runbook](../../../platform/deployment/README.md#first-kdg-gateway-activation-and-recovery).

## Split-layout shared TLS coordinator installed — 2026-11-30

The repo coordinator and a standalone successor of the installed API/PtS
program now read the exact protected APISIX file bindings from Compose.
They preserve unrelated gateway bind sources when a candidate moves to a
renewal directory. Recovery reads the certificate for the original
Compose preimage from its bound APISIX file.

The local suites passed 35 TLS and 16 KDG gateway tests. The checksum-bound
standalone successor passed API and PtS adoption, injected failure recovery
and matching-material no-op tests in a fixture. Native Compose on
production accepted both projections from the live split mounts with no
service changes. The live API and PtS lineages and protected copies matched
the served certificates. Trusted TLS serving checks passed before the
replacement executable was installed under the existing release lock.

The new executable is installed. Its protected predecessor backup, current
pointer, production config, live gateway and three private KDG container
identities were verified. The KDG projection now pins the replacement
verifier and retains all seven shared routes. Public KDG activation still
requires the exact retaining runner, matching compatibility record and
guarded gateway drain and rollback. The production KDG renewal unit follows
successful public activation.

[Standalone source binding](../../../.local/kdg-split-renewal-20261130/source-binding.json) ·
[Native projection](../../../.local/kdg-split-renewal-20261130/host-projection.json) ·
[Installation receipt](../../../.local/kdg-split-renewal-20261130/install-receipt.json) ·
[Rebound KDG projection](../../../.local/kdg-split-renewal-20261130/rebound-kdg-projection.json).

## Public DNS and TLS material verified — 2026-11-30

`python3 -I -B platform/deployment/release.py app-domain kdg-capture apply`
created and verified the registered DNS-only A record under the existing
Machon credential. Both authoritative nameservers, Cloudflare DNS and
Google Public DNS returned `138.199.217.158` with no AAAA record. Repeat
apply returned `changed: false`. The ten factory subdomain tests passed.

Certbot 2.9.0 used the production Let's Encrypt account and standalone
HTTP-01 on the verified host IP. The certificate covers only
`kdg.machon.io` and expires February 28, 2027 at 05:18:34 UTC. OpenSSL
verified the public chain, hostname, expiry and key match. Root-only copies
in `/etc/agriplatform/kdg-tls` match the Certbot lineage. Issuance ran under
the release lock with renewal directory hooks disabled.

The existing gateway and the three private KDG container lifetimes matched
their saved identities after issuance. Independent readback verified the
retained Leave anonymous origin through the running gateway. The canonical
config and current pointer are unchanged. The host's native Docker Compose
validated the projected inputs with the issued certificate. All seven shared
services and routes stayed in the projection, and the staged web image's
label matched the reviewed frontend manifest. The pointer still names
`bd4387ea1c0a8a7f6bb7108f530942a7304fca93`, and the host still presents the
legacy bootstrap approval. Bind a retaining shared release and matching
compatibility evidence and verify recovery, drain and shared renewal for
this predecessor before loading KDG routes or installing the KDG renewal
adoption service.

[DNS apply](../../../.local/kdg-production-20261130/dns-applied.json) ·
[Public DNS](../../../.local/kdg-production-20261130/dns-resolvers.json) ·
[Idempotent repeat](../../../.local/kdg-production-20261130/dns-repeat.json) ·
[Certbot verification](../../../.local/kdg-production-20261130/certbot-verified.json) ·
[Managed copies](../../../.local/kdg-production-20261130/managed-tls.json) ·
[Native gateway projection](../../../.local/kdg-production-20261130/native-projection.json) ·
[Compatibility readback](../../../.local/kdg-production-20261130/compatibility-readback.json) ·
[Shared gateway readback](../../../.local/kdg-production-20261130/shared-gateway-readback.json).

## Factory subdomain provisioning verified — 2026-11-30

The shared release command resolved the existing Machon DNS credential and
verified DNS Write on the production zone. The exact KDG name was available.
Use the registered DNS-only route through the shared command during the
authorized cutover. Certificate issuance and production gateway verification
continue under the KDG release procedure.
[Live readback](../../../.local/factory-app-domains-20261130/kdg-inspect.json) ·
[Application subdomain workflow](../../../platform/deployment/README.md#application-subdomains).

## Public gateway rebound to the current production layout — 2026-11-29

The shared production pointer is `bd4387ea1c0a8a7f6bb7108f530942a7304fca93`.
The gateway's Compose file and its read-only APISIX mounts are in separate
protected directories. The locked projection retained Access, Content,
Directory, Leave, People, PtS and Scribeswell and all seven live routes.
It added `kdg-api` and `kdg-web` in memory. The exact historical private-stage
receipt, KDG upstreams and installed owner HTTPS carrier still match their
staged identities and are healthy. An independent request to the target
IPv4 confirmed the Leave anonymous route's 401, stable error, CORS and
private no-store response.

The version 2 request binds the historical stage pointer and current shared
pointer separately, as well as the exact Compose and mount paths and seven
retained services. It checks the Leave anonymous contract with the serving
leaf at the baseline, after activation and during restoration. Withdrawal
uses the original Compose path and verifies its original mount location.
Version 1 continues to accept the earlier protected layout and inventory.

The local Docker rehearsal used the production APISIX digest, cached KDG
rehearsal images, synthetic retained services and local trust material.
It verified the Leave TLS response in both cycles, restored the split
layout after an injected post-probe failure and withdrew a completed
activation. All retained container identities and the exact prior pointer
survived both cycles. The fixture recorded its terminal state and removed
its owned containers and networks. The four focused suites passed 34 tests,
and the platform release manifest check passed.

The projection is read-only. The existing Cloudflare `kdg-machon` profile
returned `#dns_records:read` for `machon.io`, and the exact KDG record
inventory was empty. A Zone Read and DNS Write credential scoped to that
zone is needed to create the DNS-only record and issue the named Certbot
lineage. The canonical host config still uses the legacy bootstrap path.
Bind the exact retaining runner and its compatibility evidence to the
current shared release before installing the versioned config. Qualify the
gateway-only cutover and recovery against the current shared ingress drain
and authenticated PtS and Studies responses. The installed shared TLS
coordinator expects APISIX files alongside Compose. Restoring the current
split pointer restores the running routes and also restores that existing
renewal limitation. Verify a split-aware shared renewal path. Keep admission
disabled through public HTTPS verification. Physical-device testing follows
launch.

[Production inventory](../../../.local/kdg-live-cutover-20261129/current-host.json) ·
[Current projection](../../../.local/kdg-live-cutover-20261129/current-preview.json) ·
[Pinned Leave probe and renewal file check](../../../.local/kdg-live-cutover-20261129/current-live-probes.json) ·
[Local split-layout rehearsal](../../../.local/kdg-live-cutover-20261129/native.json) ·
[Exact DNS readback](../../../.local/kdg-live-cutover-20261129/dns-readback.json) ·
[Cloudflare profile permissions](../../../.local/kdg-live-cutover-20261129/dns-capabilities.json) ·
[Cloudflare DNS Write permission](https://developers.cloudflare.com/api/resources/dns/subresources/records/methods/create/) ·
[Shared gateway cutover evidence](../../leave/docs/activation-next-session.md#production-backend-cutover-completed--2026-11-29).

## Guarded first KDG gateway operation qualified locally — 2026-11-27

The gateway request binds the live pointer, prior and projected gateway
files, shared and private network identities, original runtime identities,
and the complete staged frontend. The source archive passed the offline
request check after extraction, and the exact KDG probe loaded from that
archive. The controller uses the existing lock and journals gateway
replacement before calling Compose. Promotion follows both shared TLS
checks and the full KDG artifact and anonymous authorization checks.

The local Docker rehearsal used the exact cached KDG and APISIX images,
isolated networks and synthetic certificate material and approvals. It
recovered an injected failure after real route probes. A second cycle
activated and then withdrew the gateway. Both restorations preserved
the original pointer bytes and peer identities, removed the KDG SNI, and
verified the shared routes again. The successful fixture recorded terminal
states and removed its owned containers and networks.

The production readback confirms the original shared pointer and healthy
private KDG services and carrier. The real host config, compatibility
approval and certificate digests are live inputs for the authorized
operation. The standalone certificate lineage needs protected managed
copies before activation. DNS edit access, live issuance, public gateway
activation, renewal and hosted email-code acceptance remain open.
Physical-device testing follows launch.
[Bound runner and rehearsal](../../../.local/kdg-first-gateway-20261127/qualification.json) ·
[Activation and recovery runbook](../../../platform/deployment/README.md#first-kdg-gateway-activation-and-recovery).

## First public KDG cutover packet prepared — 2026-11-27

The first-cutover projector read the three exact protected gateway files in
memory on production under the release lock. The preview bound the projected
Compose hash to the proposed gateway directory, both KDG upstream identities
and the active shared release pointer. It retained the five shared services,
six existing routes and existing gateway config bytes. It includes an
APISIX structure digest that omits certificate and key material. The only route IDs
added in the preview were `kdg-api` and `kdg-web`. No certificate contents
were exported. The independent anonymous Directory and private-file HTTPS
responses passed against the planned IPv4.

The reviewable four-file retaining overlay preserves the deployed
`7d3781317d6bd18b4ff476cb5671c5b6333db343` registry, shared TLS coordinator
and selected runtime and migration inputs. The overlay replay retained KDG
through the ordinary renderer and required its verification before promotion.
A failed check retained the prior pointer and journal. Gateway and migration
effects in that rehearsal were synthetic.

The overlay keeps its archival base's schema fingerprint and changes its
migration compatibility fingerprint. The live protected bootstrap record
also differs from both fingerprints of the archived gateway source. Its
approval belongs to its recorded evidence. Bind separate compatibility
approval to the exact retaining runner and observed database predecessor.
The first KDG gateway attachment is a gateway-only operation with zero
migrations.

The named Cloudflare profile verified zero records at the exact name. The
dry run selects a DNS-only A record at `138.199.217.158` with TTL 300.
Standalone HTTP-01 reuses the existing host's renewal model. TCP 80 was
free on the host and still needs live challenge verification for KDG.
The next increment is the guarded host command for first attachment and
withdrawal, alongside exact compatibility and DNS edit authority. Public
TLS, admission and the hosted email-code check remain pending.
[Cutover packet](../../../.local/kdg-public-cutover-20261127/candidate.json) ·
[Cloudflare CLI previews](https://developers.cloudflare.com/cf/get-started/resources/) ·
[Let's Encrypt HTTP-01](https://letsencrypt.org/docs/challenge-types/#http-01-challenge).

## KDG gateway renewal and replay protection qualified locally — 2026-11-27

The retaining runner accepts a versioned production host config for the
existing bootstrap approval. Active KDG requires this layout on subsequent shared
releases. A retaining runner rereads the config under lock before deployment.
Local execution of the historical production runner's preflight with
synthetic dependencies and inputs showed that the new layout stopped it
before Compose. Pause dispatch and drain any in-flight legacy runner before
replacing the canonical config. The migration compatibility fingerprint
still needs approved evidence for the exact selected retaining release.

The KDG unit checks the certificate at boot and every 15 minutes. The deploy
hook dispatches only for the exact KDG Certbot lineage. The installed shared
TLS coordinator hash matched the retained production source and was exercised
against a synthetic KDG gateway. It retained KDG routes and TLS during shared
renewal and deferred a KDG journal. The KDG job defers the installed shared
job's versioned journal and blocks while maintenance is pending.

Production readback found the shared and Certbot timers active, the private
KDG stage present and no KDG lineage, active gateway route, or renewal timer.
These host changes are pending the coordinated rollout. Public DNS, live
certificate issuance and hosted email-code verification remain open.
[Qualification evidence](../../../.local/kdg-gateway-operations-20261127/qualification.json) ·
[Cutover and renewal runbook](../../../platform/deployment/README.md#kdg-release-cutover-and-renewal).

## KDG upstreams staged privately in production — 2026-11-27

Both reviewed archives were loaded and verified against their OCI manifest
digests. The production Docker store identifies the archived images by
manifest digest. Each manifest, config and layer in the original archives
was checksum-verified before rebinding the host request. The image contents
matched the local qualification.

The first startup reached healthy containers and passed owner TLS. It stopped
at the PostgreSQL probe because the pinned CA lacks the key-usage extension
required by Python's strict verification flag. The controlled recovery
removed only that operation's upstreams and ingress. The corrected probe
retains the pinned CA, certificate-chain and hostname checks under the
PostgreSQL runtime's verification policy. The owner check still uses Python's
default verification settings.

The corrected production stage completed under operation
`5249efa8-276f-4d40-a1a4-de2bebf42b70`. An independent readback matched
both container IDs and their exact private topology, the frontend response,
anonymous API denial, and both TLS probes. The existing carrier stayed
healthy with the same ID, process and start time. The shared release pointer
matched `7d3781317d6bd18b4ff476cb5671c5b6333db343`. The checksum-bound
staging and recovery receipts were retained. Public routing, DNS, renewal,
admission and hosted email-code verification remain open. Physical-device
testing follows launch.
[Production receipt and evidence](../../../.local/kdg-private-stage-20261127/live/receipt.json).

## Guarded KDG private staging qualified locally — 2026-11-27

The offline check accepted request SHA-256
`668ae168570a370a7093d8e2e58138702d7364da2565079af7f014af211bda2e`.
The request binds the production Compose definition, exact image identities,
Khula's published questionnaire, both CA digests and the existing private
carrier. The host runner checks those bindings under the release lock and
records intent before it creates the internal ingress or starts a container.

In disposable Docker, the exact images delivered the expected frontend and
protected API response. An injected failure after startup left the journal
available for recovery. Recovery removed the owned upstreams and ingress,
preserved the carrier's identity and start time, and recorded both container
exits without OOM. The rehearsal substituted the hosted TLS probe. The
production run must check the private owner and PostgreSQL TLS handshakes
from inside the API using the pinned trust anchors.

A read-only production inventory found the carrier healthy on the existing
shared release and both images absent. The next host operation is a verified
import of the two reviewed archives followed by the guarded private stage.
Production admission remains disabled. Public DNS, gateway activation,
renewal scheduling and hosted email-code acceptance remain open.
[Staging candidate and receipts](../../../.local/kdg-private-stage-20261127/candidate.json) ·
[Runner and review evidence](../../../_bmad-output/implementation-artifacts/spec-kdg-guarded-private-staging.md).

## First KDG upstream Compose deployment prepared — 2026-11-27

The prepared Compose document selects the exact archived web and API image
IDs for `kdg-production` and configures Khula's published questionnaire. It
publishes no ports. The web joins only the internal ingress network. The API
also joins the existing owner network and uses the staged raw env fragments
and two read-only CA mounts. The rendered document contains paths and
identifiers, with credential values kept in the existing host files.

The local rehearsal used the exact images, the generated service definitions
and synthetic credentials. It verified the service network memberships,
resource and filesystem restrictions, literal env values and trust mounts,
exact frontend HTML, and protected API denial. The synthetic carrier kept
its start time, and the completed fixture removed its containers and bridges.

Fresh production readback confirmed that the original private carrier is
healthy and remains the only member of the IPv6 owner bridge. The shared release
is still `7d3781317d6bd18b4ff476cb5671c5b6333db343`. The host runs Compose
2.39.4 and has no KDG ingress bridge or upstream project. Host execution still
needs the coordinated private staging operation, including verified hosted
connectivity. Public DNS, gateway activation, renewal scheduling and hosted
email-code acceptance remain open. Physical-device testing follows launch.
[Prepared Compose and binding](../../../.local/kdg-upstream-compose-20261127/candidate.json) ·
[Read-only topology](../../../.local/kdg-upstream-compose-20261127/existing-host-topology.json) ·
[Synthetic rehearsal](../../../.local/kdg-upstream-compose-20261127/synthetic-compose.json).

## Immutable KDG web and API packages verified locally — 2026-11-27

The offline web build verified the approved manifest and all nine staged
artifacts, including the production Auth configuration binding. It copied
the verified frontend into a standalone non-root OpenResty runtime. Its
restricted liveness check, exact shell and asset bytes, cache headers, MIME
types and direct route denials passed.

The disposable APISIX rehearsal ran the exact web and API images on separate
internal ingress and shared networks. It verified protected API denial,
frontend delivery, retention through shared gateway replacement, and
withdrawal with unchanged upstream container identities. The KDG pair is
archived locally. Production provisioning, public DNS and TLS, activation,
and hosted email-code acceptance are pending.
[Bound upstream package](../../../.local/kdg-web-package-20261127/candidate.json) ·
[Rehearsal receipt](../../../.local/kdg-web-package-20261127/gateway-final/result.json) ·
[Build and review evidence](../../../_bmad-output/implementation-artifacts/spec-kdg-production-web-upstream.md).

## KDG gateway retention qualified locally — 2026-11-26

The shared host release recognizes an active KDG gateway under its existing
release lock and carries forward the two KDG routes, dedicated certificate,
ingress attachment and staged frontend inventory. It validates the installed
pair and KDG endpoint ownership before deployment effects. It checks the
protected KDG API and exact frontend bytes before and after replacing the
gateway. A failed post-activation check leaves the existing recovery journal
and previous release pointer. Dormant production retains the shared-only
gateway.

The pinned APISIX rehearsal used the exact frontend and frozen KDG API bundle,
with separate internal shared and KDG bridges. It passed first attachment,
retention during a subsequent gateway replacement, and withdrawal while the
upstreams kept their identities and start times. The test removed both bridges
and all disposable containers. The host tests separately covered rejection of
partial state and preservation of pending activation evidence.

First production activation still requires the immutable KDG web and API
upstreams, the coordinated gateway installation, renewal scheduling, and a
host-side restriction on pre-retention release replays. Public DNS and hosted
email-code acceptance remain open. Physical-device testing follows launch.
[Native rehearsal receipt](../../../.local/kdg-launch-20261126/gateway-retention-final/result.json) ·
[Build evidence](../../../_bmad-output/implementation-artifacts/spec-kdg-shared-gateway-retention.md).

## KDG certificate adoption qualified locally — 2026-11-26

The existing TLS coordinator has an explicit `--certificate-id kdg` path for
an active `kdg.machon.io` gateway. It selects only KDG's certificate and
validates the KDG context route's anonymous response and the shared Directory
route with trusted TLS and pinned leaf fingerprints. The gateway replacement
preserves the routing document's shared API and file certificates and existing
routes. The same release lock and durable journal protect the change.

The recovery tests covered both directions of replay between certificate jobs,
legacy shared API journals, conflicting SNI names and changed destination paths.
Real loopback TLS tests verified chain trust and the KDG response, including the
Bearer challenge and private cache policy. The coordinator rejects truncated,
oversized and duplicate-member responses and checks its deadline on each socket
read.

This is local qualification of the certificate adoption command. Gateway
activation, preservation through later shared releases, operational renewal
scheduling and DNS publication are still open. KDG remains disabled and
physical-device testing follows launch.
[Build and review evidence](../../../_bmad-output/implementation-artifacts/spec-kdg-public-certificate-adoption.md) ·
[Deployment and operator recovery instructions](../../../platform/deployment/README.md#tls-and-renewal).

## Public gateway and DNS target verified — 2026-11-26

The strict SSH readback held the production release lock in shared mode while
it checked the current Compose document, mounted APISIX routes, active
gateway, and installed KDG carrier. The release pointer was
`7d3781317d6bd18b4ff476cb5671c5b6333db343` with no pending journal. The private
carrier was healthy and its network still contained only the carrier. The
gateway has the two existing shared route and certificate hosts. It has no
KDG route, KDG services or KDG certificate lineage.
[Host readback](../../../.local/kdg-launch-20261126/public-host.json).

The host IPv4 `138.199.217.158` matches the published shared API address.
A direct, hostname-verified HTTPS request to that address returned Directory's
expected anonymous response. Both authoritative nameservers returned an empty
CAA answer at the `machon.io` apex. The proposed Cloudflare A record uses the
verified IPv4, DNS-only mode and a 300-second TTL. The cf CLI preview passed.
IPv6 is present on the host, and its public KDG path still needs verification.
[Previewed DNS request](../../../.local/kdg-launch-20261126/cloudflare-kdg-a-preview.json).

Certbot is installed, and its renewal and gateway adoption timers are active.
The shared API lineage confirms standalone
HTTP-01 and the gateway adoption hook selects only `api.scribeswell.com`.
Reusing standalone HTTP-01 would require the KDG A record to resolve and the
public challenge on port 80 to pass. The host had no current TCP 80 listener.
In a synthetic configuration check, shared API adoption preserved an existing KDG
route and certificate. The same coordinator refused direct KDG adoption. KDG
needs its own certificate lineage and gateway adoption before launch.
[Installed TLS operations](../../../.local/kdg-launch-20261126/public-tls-operations.json) ·
[Adoption projection check](../../../.local/kdg-launch-20261126/tls-adoption-projection.json) ·
[Let's Encrypt HTTP-01 requirements](https://letsencrypt.org/docs/challenge-types/#http-01-challenge).

### Release order and recovery

1. Qualify the KDG addition through the existing production release workflow.
   Bind the exact frontend and API artifacts and verify the already applied KDG
   revision `0004_kdg_questionnaire_setup` before gateway activation. Prove that
   subsequent shared releases and certificate renewal retain KDG's routes and
   certificate while preserving the shared routes and the private carrier.
2. With the coordinated production operation authorized, obtain DNS edit access,
   recheck the exact empty name and publish the previewed A record. Verify public
   DNS and issue the KDG certificate through the selected ACME method. Keep
   application admission disabled through the gateway checks.
3. Verify the served hostname, frontend asset identity, anonymous API denial and
   shared route recovery. Use the protected Access commands for the approved
   admission and account grants. Verify hosted email-code sign-in with an
   authorized account. Test physical devices after launch.
4. If activating the gateway or verifying either origin fails, reconcile under
   the existing release lock and withdraw the KDG routes using the retained
   gateway baseline. Verify shared HTTPS and the private carrier. If abandoning
   the publication, remove only the exact record created for KDG. Retain the
   schema and published questionnaire.

[Release-policy evidence requirements](../../../platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md) ·
[Bound local release candidate](../../../.local/kdg-launch-20261126/candidate.json).

## Cloudflare read access verified — 2026-11-26

Cloudflare approved the named CLI profile `kdg-machon`. Using that profile,
the CLI identified the active `machon.io` zone and returned zero records from
the exact `kdg.machon.io` DNS lookup. The profile requested zone and DNS read
scopes. The DNS record, public TLS, coordinated activation and hosted email-code
round trip remain pending. The private HTTPS endpoint was preserved.
[Authenticated readback](../../../.local/kdg-launch-20261126/cloudflare-access.json).

## Updated KDG launch candidate verified locally — 2026-11-26

The updated frozen bundle `438ed7e3fb9747691476b4ccb1d20ee9124f326df735ec9d988d54918963b232`
built offline into image
`sha256:3644811a3c2a2ffaeee39a5434741c3fe0ec55321e1581d61ad24784c06ac57b`.
The compressed archive's configuration hashes to that image ID. The restricted
container started with production-profile validation and synthetic inputs on a
network-isolated runtime. Liveness returned 200. Anonymous context, provision
and exact questionnaire-version requests returned 401 with `private, no-store`.
The updated candidate binds the verified archive and frontend to the independent
production readback of Khula's published version 1.
[Candidate manifest](../../../.local/kdg-launch-20261126/candidate.json) ·
[Image smoke](../../../.local/kdg-launch-20261126/api-image-smoke.json).

The existing APISIX rehearsal used the updated API bundle and the exact staged
frontend. It verified TLS routing, asset integrity and cache headers, protected
API routing, and restoration of the shared routes while shared upstreams stayed
running. The first pass stopped at baseline because restrictive fixture file
permissions prevented APISIX from reading its config. The retry passed with
the fixture's normal permissions. Both attempts' disposable resources were removed.
[Gateway result](../../../.local/kdg-launch-20261126/gateway-retry/result.json) ·
[Failed fixture cleanup](../../../.local/kdg-launch-20261126/gateway-cleanup.json).

Both Cloudflare nameservers returned authoritative NXDOMAIN for A, AAAA and
CNAME. The cf CLI has no authenticated profile. Hosted Auth accepted the staged
frontend key and reports email enabled and signup disabled. This check issued
no email code. The default shared release contract passed and the registry
rejected the KDG release profile. Cloudflare zone access, public DNS and TLS,
the hosted email-code round trip and coordinated activation remain open. KDG
admission remains disabled and physical-device testing follows launch.
[DNS readback](../../../.local/kdg-launch-20261126/public-dns.json) ·
[Auth settings](../../../.local/kdg-launch-20261126/hosted-auth-settings.json).

## First Khula questionnaire published in production — 2026-11-26

The authorized operation `b0603105dbb7416988abc75ef9d21046` advanced the
hosted KDG ledger from `0003_kdg_provision_eligibility` to
`0004_kdg_questionnaire_setup` under the release lock. The exact staged
four-question Afrikaans definition became immutable version 1 at
16:43:39 UTC. The protected KDG operator recorded publication event
`ebc694b8-993a-40ef-a920-d6c3fee08918` with its dedicated Identity service actor.
[Host apply receipt](../../../.local/kdg-questionnaire-production-20261126/request-cd09f6ecc6114ea394913cac4388e352/receipt-56f4681d88.json).

The read-only host worker and an independent TLS connection verified the
definition and its digest, the single publication and receipt, server attribution,
and ten KDG tables under forced row-level security. The migrator and operator
logins were retired, their passwords cleared, and the exact setup binding disabled.
The Identity registration authority remains retired. The production operation
left no pending marker. The original private HTTPS carrier remained healthy and
the shared production release and migration heads matched the baseline.
[Independent production readback](../../../.local/kdg-questionnaire-production-20261126/publication-independent.json) ·
[Host worker cleanup](../../../.local/kdg-questionnaire-production-20261126/host-terminal.json).

KDG remains disabled at admission revision 1. Public DNS and TLS, hosted
email-code sign-in and coordinated release activation remain open.
Physical-device testing follows launch.

## Production questionnaire rollout prepared — 2026-11-26

The production Identity owner registered the dedicated questionnaire service
actor `1d8de043-bcb9-4d6f-9317-6683cfc9bb17`. A fresh read-only TLS session
verified event `8bdd274c-bbbc-4f4c-aae0-704156f2eae6` and disabled revision 2 of
its temporary Identity operator authority. KDG was disabled at revision 1.
[Identity custody](../../../.local/kdg-questionnaire-production-20261126/identity-independent.json).

The exact KDG release packet passed isolated PostgreSQL checks for verified TLS,
the `0003` predecessor, transactional DDL failure, publication, independent
readback and repeat refusal. An independent forced-stop fixture proved that
reconciliation retires both active temporary logins and the operator binding.
The host runner also passed a fault-injection check for tracking and stopping a
previous interrupted recovery before retry. Focused regressions passed 53 tests
and 12 subtests. Both final synthetic fixtures were removed.
[Rollout proof](../../../.local/kdg-questionnaire-production-20261126/qualification-a1dffa04fce5/result.json) ·
[Forced-stop proof](../../../.local/kdg-questionnaire-production-20261126/qualification-3a38c8c5aa04/result.json).

Automatic execution approval rejected the combined production migration and
publication before dispatch because it treated the trusted authorization as
limited to the first tables. The hosted ledger was still at
`0003_kdg_provision_eligibility` at that checkpoint. The user subsequently
confirmed both the `0004` production migration and the first Khula publication,
and operation `b0603105dbb7416988abc75ef9d21046` completed.
[Qualified rollout and remaining step](../../../_bmad-output/implementation-artifacts/spec-kdg-production-questionnaire-publication.md).

## Protected questionnaire setup qualified locally — 2026-11-26

The additive `0004_kdg_questionnaire_setup` candidate follows the existing
`0003_kdg_provision_eligibility` ledger. The owner command authorizes the original
operator login against a binding to a verified actor and the exact organization,
questionnaire and version. It commits both immutable published records with the
attributed receipt and change evidence. Identical authorized replay returns the
original receipt, and a different request under the same operation conflicts.
The configured `GET /api/v1/questionnaire-versions/{version_id}` checks current
entry permission for the configured organization and returns the exact version
with `Cache-Control: private, no-store`.
[Operator runbook](../deployment/questionnaire-setup.md).

The pinned PostgreSQL 17.11 fixture exercised restricted role grants, forced
rollback, lock timeout, same-operation replay, changed-input and fresh-operation
conflicts, concurrent duplicate publication, revocation, and scoped HTTP readback.
The previous frozen `/provision` consumer worked before and after the successor.
The new offline frozen API bundle returned 401 with private/no-store for anonymous
version requests and made zero upstream connections. The broader regression run
passed 333 tests and 29 subtests. OpenAPI, TypeScript, the existing release manifest
and the first-table source bindings passed their checks. The operator CLI allows
only the recorded hosted database and CA in its verified-TLS profile. That profile
was checked with synthetic credentials without contacting the hosted database.
[Native result](../../../.local/kdg-questionnaire-story12-20261126/qualification.0GWjEk/result.json) ·
[Packaged API smoke](../../../.local/kdg-questionnaire-story12-20261126/package-9fVvoaoE/package-smoke.json).

Production retains `0003_kdg_provision_eligibility`, disabled admission and the
installed private HTTPS endpoint. The successor requires its own controlled
hosted migration packet, a verified Identity executor and the exact target
binding as part of coordinated migration and publication authorization.
Public DNS and TLS, hosted email-code sign-in and
activation remain separate launch work. Physical-device testing follows launch.

## Protected questionnaire readiness — 2026-11-26

The staged four-question definition matches the reviewed SHA-256 binding and
round-trips through the existing KDG definition validator. All 56 definition
tests passed. A read-only TLS catalog check verified production revision
`0003_kdg_provision_eligibility` and disabled admission at revision 1. The
operator has no login, schema usage or questionnaire write grant. The runtime
can read questionnaire versions but cannot insert them. The schema has no
protected bootstrap routine, and its capture receipt requires a capture ID.
[Hosted permission receipt](../../../.local/kdg-initial-setup-20261126/hosted-questionnaire-readiness.json) ·
[Story 1.2 delivery draft](../../../_bmad-output/implementation-artifacts/spec-1-2-kdg-protected-questionnaire-setup.md).

The staged Auth configuration successfully read the hosted settings. Email
is enabled and signup is disabled. Email-code delivery and sign-in remain
unverified. Both authoritative Cloudflare nameservers returned NXDOMAIN for
A, AAAA and CNAME; `cf auth whoami` found no authenticated profile. The release
registry still rejects `RELEASE_PROFILE=kdg`. Publication, DNS and activation
remain pending, and physical-device testing follows launch.
[Hosted Auth settings](../../../.local/kdg-initial-setup-20261126/hosted-auth-settings.json) ·
[Authoritative DNS receipt](../../../.local/kdg-initial-setup-20261126/public-dns.json).

## First production tables verified — 2026-11-26

The explicitly authorized operation `b29a6b63e30a4626b871eab2596c94e1`
committed the eight KDG-owned tables and the private Alembic ledger at
`0003_kdg_provision_eligibility`. The production host serialized execution
under its existing release lock. The bounded migrator login was retired and
its password cleared. A separate read-only TLS 1.3 connection verified the
nine tables, 22 indexes, four routines, expected policies, application
triggers and restricted grants. All eight business tables enforce row-level
security. The migrator had zero sessions.
[Host result](../../../.local/kdg-first-production-tables-20261126/operation-b29a6b63e30a4626b871eab2596c94e1/host-apply-8a5b47c79173.json) ·
[Independent catalog](../../../.local/kdg-first-production-tables-20261126/operation-b29a6b63e30a4626b871eab2596c94e1/independent-catalog.json) ·
[Worker cleanup](../../../.local/kdg-first-production-tables-20261126/operation-b29a6b63e30a4626b871eab2596c94e1/host-terminal.json).

The isolated PostgreSQL 17.11 qualification exercised the production packet
offline and the same controller and migration bytes over synthetic TLS. A
fixture administrator with `CREATEROLE` and the managed role's narrow grants
exercised credential creation and retirement. The run also proved wrong-CA
refusal, transactional DDL rollback, empty-state reconciliation, independent
readback, refusal of a repeated apply, and rejection of a missing RLS policy.
All isolated workers exited and were removed. The hosted database runs
PostgreSQL 17.6 and passed its own post-migration checks.
[Qualification receipt](../../../.local/kdg-first-production-tables-20261126/qualification-51d24b6b531a/result.json).

KDG remains disabled at revision 1. Identity and Access retained their shared
heads, and the production release and private HTTPS carrier matched their
pre-migration identities. The migration scope ended at schema creation.
Protected questionnaire setup, public DNS and TLS, hosted email-code
verification and activation remain open. Physical-device testing follows launch.

## First-table worker offline verification — 2026-11-26

The dedicated KDG worker accepts the existing reviewed first-table packet.
It stages the exact three revisions, the verified owner transaction helper,
the separately bound Alembic environment and the pinned provider CA in private
scratch storage. Its CLI verifies input digests and the revision graph offline.
Programmatic execution is reserved for the authorized host coordinator. The
worker protocol uses verified direct libpq TLS and the restricted migrator
role, checks for an empty owned predecessor under the migration lock, and
verifies the ledger revision and nine-table inventory before the transaction
can commit. That inventory includes the ledger table.
[Worker binding](../../../.local/kdg-first-tables-worker-20261126/worker-binding.json) ·
[CLI verification](../../../.local/kdg-first-tables-worker-20261126/verification.json).

Offline tests exercised the real owner transaction wrapper with a fake engine
and Alembic call. They checked wrong receipts, source, TLS, provider CA and
environment, rejection of a nonempty namespace, redacted failure and rollback,
and a mismatched ledger or table inventory. The preflight verified the retained
packet and rejected `--apply` before opening a database connection. Shared
release metadata and disposable migration source bindings were preserved.

The authorized host coordinator still needs to implement and verify the
production release lock, shared heads and disabled app readback, credential
expiry and `NOLOGIN` restoration, and fresh reconciliation. Native empty-to-head
qualification remains pending. The first production tables, protected setup and
activation retain their existing authorization boundaries.

## First-table migration packet — 2026-11-26

The selected Supabase database was read over a hostname-verified TLS 1.3
connection with read-only transactions. KDG remains disabled at revision 1.
The KDG schema has no relations or routines, and both shared migration heads
match their hosted revisions. The migrator and operator cannot log in. The
existing managed-owner membership has only its administrative option enabled.
[Production catalog receipt](../../../.local/kdg-first-tables-preflight-20261126/production-catalog-final.json).

The packet binds the exact migration bytes for the first eight KDG tables and
their private Alembic ledger. Offline discovery verified the candidate chain
through `0003_kdg_provision_eligibility`. All nine inputs to the previous native
rehearsal still match. The existing migration policy refused a synthetic
production URL, and 26 offline tests plus five subtests passed. No migration
ran in this continuation. The rollout still needs a KDG-only executor qualified
for the empty production predecessor and explicit first-table authorization.
[Review packet](../../../.local/kdg-first-tables-preflight-20261126/migration-plan.json) ·
[Execution and recovery plan](../migrations/README.md#first-production-tables-preflight--2026-11-26).

## Staged release inputs verified — 2026-11-26

The read-only production preflight ran under the existing release lock. It
verified that the staged client and installed private carrier share the Khula
binding and distinct owner keys. The carrier was healthy, its bridge and
identity matched the installation, and it had no published ports. The running
container saw the same CA and TLS leaf bytes that were checked for server
purpose, hostname and expiry. The staged database pools agree on the restricted
runtime role, the current PostgreSQL address and the pinned provider CA. The
preflight returned safe identities and performed no database queries. The last
recorded catalog read remains the evidence for the disabled app and empty schema.
[Host preflight](../../../.local/kdg-staged-release-20261126/host-preflight-final.json) ·
[Catalog evidence](../../../.local/kdg-production-rehearsal/kdg-durable-owner-catalog.json).

The frozen API bundle was built locally against the existing pinned base with
build-step networking disabled. The non-root image started under production
settings with synthetic inputs and no network. Liveness returned 200 and anonymous
context returned 401 with private caching disabled. The image archive's digest
and configuration identity match the local image. The candidate links that
archive to the exact frontend and its mobile and isolated gateway results, the
host preflight, and the staged initial questionnaire definition.
[Release candidate](../../../.local/kdg-staged-release-20261126/candidate.json) ·
[API image archive receipt](../../../.local/kdg-staged-release-20261126/api-image-archive.json) ·
[API smoke receipt](../../../.local/kdg-staged-release-20261126/api-image-smoke.json).

Run a new host check when preparing activation, using the current host and
certificate identities. The first app tables, controlled KDG migration executor,
protected questionnaire setup, public DNS and TLS, hosted email-code proof and
coordinated activation remain pending. Physical-device testing follows launch.

## Mounted visual release candidate — 2026-11-26

The mounted entry, capture and administrator surfaces use KDG-owned neutral
shadcn roles. The production build used Node 26.11.1, npm 12.2.0 and the pinned
workspace with the verified Khula public configuration. Its artifact replaces
the earlier frontend candidate for subsequent release verification.
[Artifact](../../../.local/kdg-visual-20261126/package/artifact.json) ·
[Source binding](../../../.local/kdg-visual-20261126/candidate-sources.json).

Chromium iPhone 13 and Galaxy S24 profiles passed synthetic Auth, capture and
administrator rendering. Rating labels were at least 48 CSS pixels in both
dimensions, all five fit together at normal size, and the form reflowed at 200%
text size without horizontal scrolling. Primary text measured 17.18:1 and the
secondary control border against white measured 4.74:1. Checks also covered
visible keyboard focus and native arrow-key selection. Browser HTTP was
intercepted for the visual pass. True browser zoom, assistive-technology checks
and physical installation retain their separate device procedure.
[Emulation receipt](../../../.local/kdg-visual-20261126/verified/result.json) ·
[iPhone capture](../../../.local/kdg-visual-20261126/verified/iPhone-13-capture-details.png) ·
[Galaxy capture](../../../.local/kdg-visual-20261126/verified/Galaxy-S24-capture-details.png).

The production frontend regression passed seven groups. The mounted own-workspace
regression passed strict types, offline save and reopen, failed-save recovery,
keyboard focus restoration and synchronization. The new artifact also passed
the isolated APISIX activation and withdrawal check. The gateway rehearsal used
cached images, an internal bridge and no database. No production component was
updated.
[Frontend regression](../../../.local/kdg-visual-20261126/production-proof.log) ·
[Own-workspace regression](../../../.local/kdg-visual-20261126/own-workspace-proof.log) ·
[Candidate gateway evidence](../../../.local/kdg-visual-20261126/gateway-retry/result.json).

## Isolated gateway and mobile release checks — 2026-11-26

The pinned APISIX image served the nine verified Khula frontend assets and
`/admin`, preserved cache policy, and passed protected API requests to the
frozen KDG runtime. Anonymous reads and writes reached their API denial path.
The local bridge had no published ports and used no database. The withdrawal
used the platform's gateway-only Compose recreation with individual config
mounts. It restored the byte-identical baseline and removed KDG's SNI and HTTP
routes. PtS, Directory, Scribeswell and PtS private-file routes still reached
their expected isolated upstreams, with the original paths or existing rewrites.
All upstream identities and start times matched across the rehearsal. The edge
was recreated, so this establishes recovery after the edge returns. The
production gateway, packages and release pointer were outside the rehearsal.
[Gateway receipt](../../../.local/kdg-production-rehearsal/gateway-rehearsal-08/result.json) ·
[Earlier attempt cleanup](../../../.local/kdg-production-rehearsal/gateway-attempt-cleanup-20261126.json).

Chromium iPhone 13 and Galaxy S24 profiles passed synthetic email-code sign-in,
initial capture display and touch choices, conditional details and administrator
history on the same frontend. Both layouts fit the emulated viewport. The proof
intercepted HTTP and disabled service workers. Installed use, physical-device
behavior and provider email delivery retain their separate verification steps.
The four-question Afrikaans definition passed 56 existing validation tests and
round-tripped through the owner validator with locally allocated candidate IDs.
The staged definition grants no authority and has no associated child records.
[Mobile receipt and screenshots](../../../.local/kdg-production-rehearsal/mobile-emulation-01/result.json) ·
[Local questionnaire definition](../../../.local/kdg-production-rehearsal/initial-questionnaire-candidate.json).

The installed private carrier and bridge matched their original IDs in a fresh
read-only SSH check. The carrier was healthy with no published ports. A, AAAA
and CNAME lookups for `kdg.machon.io` returned NXDOMAIN. The cf CLI listed no
authenticated profiles. The production app remains disabled. First-table
initialization remains excluded pending explicit authority. The platform release
registry still lacks a KDG profile. The controlled KDG owner setup, public DNS
and TLS, production email-code acceptance and activation remain open.
[Private carrier readback](../../../.local/kdg-production-rehearsal/installed-owner-readback-20261126.json).

## Permanent private owner HTTPS — 2026-11-26

Production now has a KDG-only Access instance at
`https://kdg-owner.internal:8443` on the private dual-stack
`kdg-production-owners` Docker bridge. The pinned carrier runs as UID 65532
with read-only files and no published host ports. The KDG consumer joins that
bridge and uses the staged `kdg-owner-client.env` with the matching
`/run/kdg/owner-ca.pem` mount. Its two connections share an origin and retain
distinct caller keys. The ingress forwards health plus the exact Access and
Identity owner POST routes.

Before and after an explicit container restart, an independent bridge peer
used the packaged KDG TLS transport to verify DNS, owner responses, bearer and
caller-key isolation, and rejection of the wrong certificate name or CA.
The carrier connected to Supabase as both restricted owner logins over TLS 1.3.
The first installation attempt withdrew its owned carrier and bridge after a
negative TLS probe could not prove the reason for rejection. The corrected
probe used direct TLS handshakes. Independent custody verified removal of the
temporary resources, current health, mount permissions and the restart policy.
The shared deployment pointer and service inventory matched before and after.

The private leaf expires on 2027-02-24. Replace it using the staged private CA
before expiry, then verify the full HTTPS matrix from the bridge. The successful
host receipt and exact invocation are under the protected KDG HTTPS staging
directory. For withdrawal, reconcile the recorded operation label against the
recorded container and network IDs under the production release lock. Stop
and remove only the recorded private carrier, then remove the bridge when
empty. Retain the configuration and receipts for recovery.

Fresh catalog verification confirmed that KDG remains disabled and its schema
has zero relations. Current scope excludes migration execution. App tables,
initial questionnaire setup, release activation and physical-device testing
remain open.
[Installation](../../../.local/kdg-production-rehearsal/kdg-durable-owner-install.json) ·
[Independent host verification](../../../.local/kdg-production-rehearsal/kdg-durable-owner-custody.json) ·
[Database readback](../../../.local/kdg-production-rehearsal/kdg-durable-owner-catalog.json).

## Private Access and Identity binding qualification — 2026-11-26

This checkpoint predates installation of the permanent private endpoint.

The managed owner verified the restricted `identity_actor_display_runtime` role's
privileges and absence of a password before its first credential assignment.
The production host holds the new credential and distinct Access and Identity
service keys in root-only staging files bound to the verified Khula UUID.
Fresh original-login connections verified both hosted database roles with the
Supabase provider CA. The display role could call its projection and lacked
direct read access to the actor table.

An isolated instance of the production Access image served `/v2/check` and
`/v2/identity/actor-displays` through loopback HTTPS. The Access route required a
bearer token. Both routes rejected the other route's key and foreign organization
IDs. Identity returned an unavailable label for a synthetic actor UUID through
the restricted production projection. Negative TLS checks rejected an untrusted
CA and the wrong hostname. The temporary instance and carriers were removed.

The proof used a disposable certificate and did not require a live KDG client.
Durable private HTTPS routing and installation of the staged inputs remain open.
KDG remains disabled. App table initialization requires the controlled KDG-only
schema migration, which remains outside the current authorization.
[First assignment](../../../.local/kdg-production-rehearsal/kdg-private-owners-staged.json) ·
[HTTPS verification](../../../.local/kdg-production-rehearsal/kdg-private-owners-verified.json) ·
[Credential custody](../../../.local/kdg-production-rehearsal/kdg-private-owners-custody.json).

## Production database namespace and runtime connection — 2026-11-26

This checkpoint predates private owner binding qualification.

The managed PostgreSQL owner created the empty `kdg_capture` namespace in a
bounded transaction. `kdg_capture_migrator` owns the namespace and both it and
`kdg_capture_operator` have login disabled. The temporary owner SET edge was
removed. `kdg_capture_runtime` has schema usage and lacks schema and database
CREATE privileges. The owned namespace contains zero relations. The existing
hosted Identity and Access heads and disabled KDG app were rechecked during
bootstrap and after commit.

The production host holds the private runtime database env and public provider
CA. The two database pools use the same verified endpoint and restricted login.
The non-root carrier read the mounted CA and independently connected as that
login with TLS 1.3, then verified denial of permission-only reads against the
three selected shared-owner relations. The temporary carriers were removed.

Application tables and the migration ledger require controlled KDG-only
initialization. Migration execution remains outside the current authorization.
Private Access/Identity caller configuration, initial questionnaire setup, and
activation remain open. [Bootstrap receipt](../../../.local/kdg-production-rehearsal/kdg-database-bootstrap-apply.json) ·
[Staged connection verification](../../../.local/kdg-production-rehearsal/kdg-database-bootstrap-verified.json) ·
[Host custody](../../../.local/kdg-production-rehearsal/kdg-database-bootstrap-custody.json).

## Production Access registration — 2026-11-25

This checkpoint predates the KDG database namespace bootstrap.

Production Access registered `kdg_capture` at disabled revision 1, nine
organization capabilities, and `kdg_capture.capture.read.own` as its entry
permission. The existing hosted Access owner and operator logins authenticated
with verified TLS through the pinned owner carrier. Three temporary authorities
were scoped to this app and to the three registration commands. Each was retired
after its commands completed.

Fresh read-only catalog verification matched all 11 business events to their
receipts and confirmed that the three authorities are retired, with zero KDG
organization admissions, grants or Khula memberships. The production KDG schema
is absent. The user excluded migration execution from this continuation.
Production API binding and activation still need initial schema setup and
private Access and Identity connections.

[Application receipt](../../../.local/kdg-production-rehearsal/kdg-registration-execution.json) ·
[Capability and entry receipts](../../../.local/kdg-production-rehearsal/kdg-capability-registration-execution.json) ·
[Independent production readback](../../../.local/kdg-production-rehearsal/kdg-access-registration-verified.json).

## Khula production organization and frontend binding — 2026-11-25

This checkpoint predates the Access registration above.

The authorized Identity bootstrap created one active organization with slug
`khula-development-group`. The same transaction recorded the audit event.
The organization uses the existing System identity for its legacy attribution
fields. A fresh read-only connection verified both records and zero memberships.
[Identity receipt](../../../.local/kdg-production-rehearsal/khula-apply-63f72700-7328-4ade-9416-8906cb76f8b2.json).

The isolated frontend build used Node 26.11.1, npm 12.2.0, the pinned offline
workspace lock, the verified Khula UUID and the production public Auth key. All
98 source inputs and nine output files passed independent verification. The
artifact is a local release candidate for `kdg.machon.io`.
[Build verification](../../../.local/kdg-production-rehearsal/khula-build.2DknMr/verification.json) ·
[Artifact manifest](../../../.local/kdg-production-rehearsal/khula-build.2DknMr/package/artifact.json).

The exact `application.register` input passed the protected Access parser.
Production has no enabled registration authority scoped to KDG or covering all
applications. Its KDG app row, schema, restricted database logins and private
caller bindings are still absent. Access registration, protected runtime binding
and publication remain open. The user's migration exclusion applies to this
continuation. [Access authority preflight](../../../.local/kdg-production-rehearsal/khula-access-registration-preflight.json) ·
[Prepared request](../../../.local/kdg-production-rehearsal/kdg-application-register-intent.json) ·
[Database binding preflight](../../../.local/kdg-production-rehearsal/khula-connection-preflight.json).

## Production binding and migration rehearsal — 2026-11-25

This checkpoint records the state before the Khula organization was created.

| Binding | Verified state |
| --- | --- |
| App destination | `https://kdg.machon.io` selected. The running production release lists Access, Content, Directory, Gateway, PtS and Scribeswell. No KDG host configuration was found. |
| Supabase Auth | `https://gjbsnxmbhxsvcblzgfts.supabase.co` returned 200 for the existing publishable key on `/auth/v1/settings`. Email Auth is enabled and signup is disabled. Email-code template and delivery remain to be verified. |
| PostgreSQL | The direct project endpoint verified TLS 1.3 with Supabase Root 2021 CA through the existing strict SSH path. Read-only inspection reported PostgreSQL 17.6, `identity_0031_e1_hosted`, and `access_0020_hosted`. The restricted KDG database logins and owned schema must be prepared before a runtime connection can be bound. |
| Khula and KDG admission | Zero exact active name matches for Khula Development Group and zero KDG app registration rows. Resolve the canonical organization UUID through the Identity owner and bind Access admission through its protected commands. The real questionnaire UUID is also pending. |
| Access and Identity private HTTPS | Both owner SQL routines and the restricted actor-display role are present. The active Access service has no KDG caller keys or actor-display database setting. Bind distinct caller credentials, the verified Khula UUID, and explicit CA mounts for the private endpoints. |

The isolated rehearsal ran the exact KDG Alembic foundation and two candidate
revisions on PostgreSQL 17.11 through the platform coordinator. The migration
entry refused the runtime login, and PostgreSQL denied that login ledger reads.
A real DDL conflict stopped the coordinator before activation. A new connection
confirmed that the partial DDL
rolled back and that the prior ledger was intact. Explicit forward retry reached
`0003_kdg_provision_eligibility`. Repeating at head and withdrawing the modeled KDG
routes preserved synthetic KDG data and the shared owner sentinels. The existing
frontend manifest and restricted API bundle were source-verified during the run.
All nine frontend artifact files matched the manifest in a separate check.
Both disposable containers exited normally. The passing run's containers were
removed after evidence capture.

The deployed owner ancestry requires a KDG-only production executor. The current
migrator still accepts disposable targets and the default deployment uses shared
migration groups. Before activation, qualify verified production migration
transport, install the exact published frontend and restricted API, and rehearse
withdrawing only KDG's real gateway routes while preserving its committed schema
and shared consumers. Production changes and public activation were outside this
rehearsal. Physical-device verification follows launch.

[Delivery record](../../../_bmad-output/implementation-artifacts/spec-kdg-production-binding-rehearsal.md) ·
[Host inventory](../../../.local/kdg-production-rehearsal/host-bindings.Ia9C2H.json) ·
[PostgreSQL inventory](../../../.local/kdg-production-rehearsal/catalog-20261125T194935271923Z.json) ·
[Auth settings](../../../.local/kdg-production-rehearsal/auth-settings-20261125T194948609193Z.json) ·
[Native rehearsal](../../../.local/kdg-production-rehearsal/proof.KtlHIS/result.json).

## First production release — 2026-11-25

The owner accepted Chrome's iPhone and Samsung emulation for the pre-release mobile
check and moved real-device testing to after production. Story 3.1 retains its
installed-device, true zoom and assistive-technology follow-up. Carry forward the
verified local offline and hosted-owner evidence. [Device and browser scope](testing.md#first-production-mobile-verification--2026-11-25).

The KDG workspace now builds the exact production site and Auth configuration.
The first build was verified with synthetic public inputs in Chromium. The
restricted API now has a frozen bundle and a non-root image verified on an isolated
local Docker network with synthetic runtime configuration. Its production entry
requires verified PostgreSQL TLS and explicit private HTTPS trust for Access and
Identity. Both connection paths passed local certificate checks. The release still
needs the actual endpoints, CA mounts and credentials, and publication. The
controlled KDG migrator accepts disposable targets. `RELEASE_PROFILE=kdg python3 -B
platform/deployment/release.py check` stops at `invalid release profile`.
[Frontend build](../web/README.md#production-frontend-build) ·
[Frontend verification](../../../_bmad-output/implementation-artifacts/spec-kdg-first-production-package.md#frontend-verification-evidence) ·
[Restricted API package](../../../_bmad-output/implementation-artifacts/spec-kdg-restricted-api-package.md) ·
[Verified API transport](../../../_bmad-output/implementation-artifacts/spec-kdg-release-verified-tls.md) ·
[Migration target policy](../migrations/policy.py) ·
[Release registry](../../../platform/deployment/registry.json) ·
[Release profile check](../../../platform/deployment/release.py).

The owner selected `https://kdg.machon.io` as the first production app origin for
Khula Development Group. Bind that origin, the protected KDG API, and
existing-account email-code Auth in the first production package. Qualify a KDG-owned migration group on
the selected target, with its own restricted login and exact initial schema. Keep
the deployed `hosted-e1-v1` shared histories and use the existing protected commands
for app admission and the first account grants. Run a controlled rehearsal that
proves activation stops on migration failure and records recovery, including the
first-release action to withdraw the app while preserving its data and shared
consumers. Bind the immutable frontend and API candidate to that rehearsal.
[Hosted-owner evidence](next-session.md#story-31-hosted-owner-proof-passed--2026-11-25) ·
[Platform release safety](../../../platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md).

The deployed Identity and Access contracts cover account admission. Initial KDG
setup still requires the controlled owner command for the first child, assignment
and published questionnaire. The restricted capture setup API issues eligibility
from existing records. The hosted-owner proof seeded its own synthetic child and
questionnaire under the fixture database owner. Qualify the separate KDG command
under explicit operator authority before loading initial records into production.
[Initial provisioning contract](contracts.md#initial-provisioning-and-operational-envelope) ·
[Hosted-owner fixture](../tests/qualify_hosted_story31.py).

The first production availability and use of real child records have distinct
acceptance evidence. The existing Khula privacy, retention and recovery decisions
apply before those records enter the app. [Khula pilot policy](prd.md#open-items-and-assumptions).

Earlier cross-application checkpoint — 2026-11-01: follow the
[shared ownership handoff](shared-platform-handoff.md) and
[latest local Story3.1 evidence](STORY31_OWN_WORKSPACE_EVIDENCE.md). Local capture/
sync/offline integration is delivered; actual installed-device/zoom/assistive and
reachable trusted-HTTPS target evidence remain open. Hardware availability is now
known. Reuse completed shared owner work; reconcile KDG's Identity0028 consumer with
the Scribeswell/PtS release's exact selected version, which must also address current
PtS/Leave0030 requirements. The existing release owns shared production adoption;
KDG retains app deployment/privacy/recovery gates. The user's Leave-first priority
adds no whole-E1/People/draft/Reference technical dependency. Historical checkpoint
wording below retains its original scope; no fresh runtime/readiness pass is claimed.

Current synthetic integration checkpoint, 2026-10-28: a separate explicit administrator
portal preview is implemented and browser-qualified against synthetic Auth/HTTP. See
[updated criterion matrix](admin-next-readiness.md#synthetic-portal-integration-delivered--2026-10-28).
The prior no-mounted-consumer boundary is superseded for this preview only; production
startup/real owners/native Identity permissions, devices and release remain unqualified.
Full Story3.1 is incomplete. Three review layers and independent patch verification
completed; the synthetic preview passes20 controller cases/21 browser groups.

Current delivery checkpoint, 2026-10-28: the ready inert presentation model and
caller-driven review state consumer are implemented; focused/affected synthetic proofs
pass. See the [continuous-delivery checkpoint](admin-next-readiness.md#continuous-story-31-delivery-checkpoint--2026-10-28)
for remaining AC-1–6 gates. Full Story 3.1 is incomplete and cannot be completed within
the retained no-portal/no-session-activation scope. Both independent reviews completed
with no supported findings or new deferrals.

Current bounded-delivery assessment, 2026-10-28 at `f1fd780`:
**PASS for an inert audit presentation model only.** The reviewed audit-display request
adapter is complete; the [current Story 3.1 assessment](admin-next-readiness.md#story-31-next-bounded-delivery-assessment--2026-10-28)
maps all six remaining criteria and selects the smallest synthetic consumer. Full
Story 3.1/3.2, mounted portal/session/device, native Identity projection/retention,
real authority and controlled release remain gated. Historical planning and approval
statements below retain their dated scope; this assessment implements no behavior.

Current amendment, 2026-10-22: [ADR-0061](../../../platform/docs/architecture/decisions/0061-kdg-first-committed-operation-wins.md) selects first committed request wins for capture.create/edit. Earlier HMAC/secret-key planning selections are superseded; this documentation change implements no runtime behavior. Other owner choices and ordinary business-data backup/recovery/child privacy gates remain.

2026-10-14 final successor checkpoint. Installed bmad-sprint-planning, readiness-only.
**Verdict: PASS — planning supports ordered shared foundations and the 19 approved KDG stories.**
A developer can implement this plan without inventing an unrecorded load-bearing design
choice. This is planning readiness, not completed runtime prerequisites, production/pilot
readiness or implementation permission. No sprint-status file is generated.

## Planning authority and closure

All five epics/19 stories remain approved (7/4/2/2/4); 18 FR, 5 NFR, 14 UX and
22 acceptance groups retain owning story coverage. App PRD/UX/spine/contracts/epics/
testing remain authority, with no parallel product specifications. The sole owner
acknowledged shared ownership for all efforts; existing components retain delivery items.

| Planning boundary | Selected contract / conclusion |
| --- | --- |
| Ownership, KDG capability/resource scope, membership renewal and targets | [Shared addendum](../../../platform/docs/architecture/contracts/kdg-shared-readiness.md) and [acknowledged handoff](shared-platform-handoff.md); exact nine organization capabilities/default bundles/read.own entry, own-account/all-org union, current target/setup policy, new membership ID on rejoin |
| ENV/P1/SERVICE | [Environment/generation contract](../../../platform/docs/architecture/contracts/scaffold-environment-and-generation.md) and [exact pins](../../../platform/docs/architecture/contracts/scaffold-dependency-baseline-2026-10-14.md); newest stable TypeScript 7.0.2, explicit disposable commands/targets/schema/pattern/extension/seed ownership |
| ID-A/B, ACCESS-A/B | [Execution substrate](../../../platform/docs/architecture/contracts/identity-access-execution-substrate.md); physical actor/member/registry/grant constraints, current/target projections, restricted user/setup/operator roles, pre-grant verification, entry/owner commands and source/adoption matrix |
| WRITE/security | [Owned write and secret execution](../../../platform/docs/architecture/contracts/owned-write-and-secret-execution.md) with [ADR-0061](../../../platform/docs/architecture/decisions/0061-kdg-first-committed-operation-wins.md); atomic outcome/evidence/FK/lock/role/error/recovery and first-commit-wins KDG inputs, no fingerprint-secret prerequisite |
| Application behavior/contracts | [contracts.md](contracts.md); command/receipt/noop/unknown, prior-child eligibility, bounded pagination, own-only offline/online all-admin, immutable original versions and update-first behavior |
| Dependency and impact ownership | [shared-prerequisites.md](shared-prerequisites.md), [delivery-impact.md](delivery-impact.md); existing shared items precede actual consumers, no duplicate generator/service or whole-Leave dependency |

Architecture finalization and independent reviews close semantic findings. Story coverage,
preceding dependencies and user-value increments remain valid. Existing packages/templates
and accepted designs do not masquerade as implemented KDG APIs/scaffold/current Access.

## Required delivery and release gates

These remain obligations at their consuming items, not unknown architecture choices:

- Shared foundations: actual generator/guarded environment commands, owner/root locks,
  compatible image/container/OS resolution and restricted-role query/constraint/actor/
  operator/current-access tests. Characterize supported legacy writers before migration;
  verify actual target equivalence and coordinated adoption before any live cutover.
- First KDG slice: real app sign-in/fixed Khula/initial version/assigned child/explicit
  offline Save/reopen/reconnect/sync/server record, followed by early installed Android/
  iPhone proof. User clarification (2026-10-23): KDG does not use Entra. Prove its selected
  Supabase Auth email-code sign-in for existing accounts (automatic creation disabled); LAN HTTPS/DNS/CA and any selected
  method-specific return path must pass actual acceptance. PtS/shared stability is tested after version
  selection and before affected activation.
- Every affected write/update/release: ATDD failure first, focused TDD, actual role/RLS/
  concurrency/rollback/lost-response/recovery and prior payload/schema compatibility.
  Prove KDG changed-body original-receipt replay, stored-resource current authority,
  frozen-snapshot acknowledgement and blocked pending predecessors; no HMAC/key-recovery gate.
  Ordinary business-data backup/restore remains. Migration failure blocks activation;
  no startup migration or automatic destructive downgrade.
- Before affected UI/pilot: Afrikaans content and neutral-theme/contrast review; named
  Khula child-data processing/device and business/audit/pending/locked retention/disposal
  policies, actual backup/archive/decryption identities and release/restore evidence.
  Seven-day access/30-day download are not retention. No real data or pilot is authorized.

Actual generated OpenAPI/Pydantic/TypeScript become model authority during Build.
Concrete changed-schema/payload pairs are supplied with their consuming releases,
not speculative universal adapters. No People/Content/worker/launcher/all-Leave planning
prerequisite is introduced. Leave first slice and own-person requirements remain intact.

## Ordered delivery and authorization boundary

ENV/minimum scaffold → Identity baseline/actor/membership → Access registry/current
KDG checks → trusted owner setup → KDG 1.1 fixed-org entry. WRITE precedes owned domain
persistence/sync, not the read-only context endpoint. Then initial version/child/assignment,
PWA explicit Save/read/sync/device proof; E2 own edits/conflicts → E3 online all-admin →
E4 editor/Publish → E5 children/assignments/update/pilot completion.

**Stop for review before code.** Separate implementation approval is still required.
The next authorized delivery workflow would be bmad-build for the first bounded shared
foundation, with ATDD/focused TDD; do not start a complete editor or implement Leave.
A planning PASS never authorizes migration, grant, secret, infrastructure or deployment.

## Verification evidence and limits

Independent architecture rubric/adversary/technology checks and final readiness review
are in reviews/ and summarized in [review-resolution.md](review-resolution.md).
All applied findings preserve product scope, current authority and owner boundaries.
Planning lint/Markdown/story/diff checks are recorded in the final validation/memlog.
No application/SQL/device test or dependency installation was performed. Earlier FAIL
checkpoints are historical; this report is the current readiness verdict.


Final checks: `python3 .agents/skills/bmad-architecture/scripts/lint_spine.py --workspace apps/kdg-capture/docs`
PASS/zero findings; `python3 /tmp/check-final-kdg-planning.py` 84 Markdown files with
zero findings and all 19 approved story IDs; scoped `git diff --check` PASS. Independent
final-readiness reviewer finds no critical/high design blocker; stale labels reconciled.
Installed readiness question rerun: PASS, with recorded later delivery/pilot gates intact.


## Builder Studio rollout reporting

Use one scoped rollout ID per KDG release operation, with `--app kdg-capture`.
When the agent requests concrete gateway or questionnaire authorization, record
the request with `gate … request` and record the actual grant with `gate … grant`
for the same rollout and gate ID. Keep the pending IDs in the handoff if the
request carries into another session. A new approval request uses its own gate ID.

Invoke the existing authorized gateway or questionnaire release entry point
through `report_progress.py run … --stage release --check <operation-id> --`.
Observe the existing public gateway check and authenticated workflow readback as
separate `production` checks using `public-gateway-readback` and
`authenticated-readback` as applicable. Use the live command and same rollout
ID for its readback, with trusted receipts remaining in owner custody. These
observations do not change admission, verification or recovery gates.
[Studio release commands](../../../platform/builder-studio/README.md#report-approval-and-hosted-delivery)
