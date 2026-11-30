## Public Khula pilot entry accepted — 2026-11-30

The hosted launch and two-role entry check are complete. The operator browsed
the capture app with the Capturer account and the online administrator portal
with the Questionnaire administrator account. The administrator could filter
the empty observation list. The Capturer had no eligible child to capture.
The first four-question questionnaire is already published. Pilot admission
created two memberships and their grants. It created no child or assignment.
[Hosted rollout and acceptance](implementation-readiness.md#public-khula-pilot-acceptance--2026-11-30)

**Next KDG work** is to prepare [Story 1.3](story-candidates/1-3-initial-child-assignment.md)
for its protected initial child and facilitator setup. Verify the intended
facilitator's current Khula account, membership and capture capability before
provisioning. The two pilot roles alone do not identify the assignment target.
The [questionnaire draft editor](story-candidates/4-1-questionnaire-editor.md)
and [version publication](story-candidates/4-2-publish-version-compatibility.md)
belong to Epic 4. For full Story 3.1 acceptance, run the
[installed-device checks](story31-device-operator.md) on a fresh synthetic
target, including offline save/reopen, reconnect, admin refresh and accessibility.

Keep shared CI, manual production releases and saved-artifact retries paused
until Platform Deployment qualifies the retaining release path. Production
email delivery for users outside the Supabase project team is tracked as
[independent platform work](../../../_bmad-output/implementation-artifacts/deferred-work.md#production-email-delivery).
Leave E1 is complete and Leave E2 proceeds independently.

## Launch held after replay safeguard readback — 2026-11-30

The live host still uses the legacy bootstrap field and has no
`kdg-gateway-v1` protocol, bound versioned compatibility evidence or
canonical KDG TLS binding. The CI SSH key has no enforced command
restriction, and the CI WireGuard peer is still registered. The archived
release code accepts a configuration path, so requiring the versioned
canonical file is a separate safeguard that still needs verification.

The host had no active release coordinator or pending operation. GitHub's
repository-wide run inventory was empty for queued, requested, active,
pending, waiting and action-required states. The production workflow's
disabled state could not be read. Manual and saved-artifact release holds
are also unverified. Keep KDG private until both safeguards and the exact
compatibility record are verified. The shared gateway and private KDG
services kept their previous identities and are healthy.
[Canonical host readback](../../../.local/kdg-replay-hold-20261130/host-safeguard.json) ·
[GitHub queue readback](../../../.local/kdg-replay-hold-20261130/github-queue-readback.json) ·
[Private service and CI peer readback](../../../.local/kdg-replay-hold-20261130/route-hold-readback.json).

## Integrated gateway rehearsal and shared release gap — 2026-11-30

The isolated version 3 runner completed activation and withdrawal, recovery
after a failed candidate probe, and recovery after a graceful stop followed
by an interrupted replacement. All three restorations recovered the exact
prior pointer and removed the firewall fence. The disposable fixture was
reconciled and removed.

Platform Deployment owns the shared release fix. Both the archived ordinary
`leave-pilot` runner and the workspace profile omit People from the current
eight-service production inventory. Ordinary deployment uses Compose orphan
removal.

For an earlier gateway-only KDG launch, bind the exact current predecessor
and gateway compatibility approval. Verify the `kdg-gateway-v1` host guard,
pause and drain shared CI and manual releases, and prove archived callers
cannot bypass the canonical host configuration with a saved config. The
November 30 production readback still showed the legacy bootstrap field.
Keep shared releases paused until Platform Deployment qualifies the full
retaining path.
[Integrated rehearsal](implementation-readiness.md#integrated-gateway-rehearsal-and-shared-release-gap--2026-11-30) ·
[Shared release follow-up](../../../platform/deployment/LEAVE_PILOT.md#shared-production-inventory-follow-up--2026-11-30).

## Guarded gateway drain runner qualified in isolation — 2026-11-30

The version 3 KDG runner records the exact ingress fence in the release
journal, checks for accepted traffic, and uses signal-only graceful
shutdown for gateway replacement and rollback. The isolated APISIX proof
preserved a 37-second response, refused fresh IPv4 and IPv6 connections,
and removed its own fence after a clean exit. Production's IPv4 and IPv6
bindings passed the read-only check. No production fence was installed.

DNS, TLS material and the split-aware shared renewal coordinator are ready.
Use the new verified runner archive and the current host preflight. Bind
the exact shared retaining release and compatibility evidence, then verify
the complete guarded activation and restoration sequence before hosted
cutover. Physical-device testing follows launch.
[Drain evidence and current release boundary](implementation-readiness.md#guarded-gateway-drain-runner-qualified-in-isolation--2026-11-30).

## Split-layout shared TLS coordinator installed — 2026-11-30

The production API and PtS renewal coordinator now reads the two protected
APISIX mounts from Compose. The source-bound update passed the split-layout
projection and recovery checks. Installation preserved the live gateway,
canonical config, release pointer and all private KDG containers. The
original executable is retained as a protected backup.

Use the refreshed KDG projection, which binds the new installed verifier.
DNS, the KDG lineage and protected certificate copies are ready. Before
public activation, bind compatibility evidence for the exact current
shared predecessor and qualify gateway drain and restoration against the
shared serving paths. Physical-device testing follows launch.
[Installed TLS evidence and remaining work](implementation-readiness.md#split-layout-shared-tls-coordinator-installed--2026-11-30).

## Public DNS and TLS material verified — 2026-11-30

The factory release command published the DNS-only KDG A record at
`138.199.217.158`. Both Cloudflare authorities and two public resolvers
agreed. A repeat apply verified the record with zero writes.

The production host obtained and verified the named Let's Encrypt lineage.
Its root-only managed copies are in `/etc/agriplatform/kdg-tls`. The shared
gateway, release pointer, private KDG API and web services, and installed
private HTTPS carrier kept their verified identities. KDG still awaits
public gateway activation.

Bind the exact KDG-retaining runner and versioned compatibility evidence
to the current production predecessor. Verify gateway drain, restoration
and certificate adoption on the split Compose and APISIX layout. Then run
the guarded activation, renewal and hosted acceptance sequence.
Physical-device testing follows launch.
[Readback and release boundary](implementation-readiness.md#public-dns-and-tls-material-verified--2026-11-30).

## Public gateway rebound to the current production layout — 2026-11-29

KDG is still staged privately. The API, web service and installed HTTPS
carrier are healthy with their original identities. Production advanced to
`bd4387ea1c0a8a7f6bb7108f530942a7304fca93` and now includes People and Leave.
The read-only KDG projection bound the current Compose file and the separate
APISIX mount directory. It retained seven shared services and seven routes.
Use this checkpoint in place of the November 27 public cutover request.

Production deployment is authorized. The November 30 capability check
verified DNS Read and Write on the existing Machon DNS credential and
found no exact KDG record. Use the shared factory deployment command
`python3 platform/deployment/release.py app-domain kdg-capture inspect`
and its `apply` mode for the authorized DNS-only record before issuance.
[Application subdomain workflow](../../../platform/deployment/README.md#application-subdomains).
Bind the retaining runner and compatibility evidence to the current shared
release, and qualify the gateway drain and restoration against the current
shared serving paths. Complete the versioned host config, named Certbot
lineage and public gateway verification before enabling KDG admission.
Physical-device testing follows launch.
[Current evidence and prerequisites](implementation-readiness.md#public-gateway-rebound-to-the-current-production-layout--2026-11-29).

## Guarded first KDG gateway operation qualified locally — 2026-11-27

The exact request, complete frontend manifest and runner archive passed an
offline check. The disposable Docker rehearsal ran the exact KDG and
APISIX images. It proved recovery after an injected post-start probe failure
and withdrawal after a verified activation. Both cycles kept the shared
services, private upstreams and HTTPS carrier running with their original
identities.

Production still has the original shared gateway and healthy private stage.
The live operation needs matching compatibility approval and the versioned
host config, Cloudflare DNS edit access, and the named Certbot lineage with
protected managed copies. Keep admission disabled during gateway checks.
Physical-device testing follows launch.
[Qualification and invocation](implementation-readiness.md#guarded-first-kdg-gateway-operation-qualified-locally--2026-11-27).

## First public KDG cutover packet prepared — 2026-11-27

The packet binds the exact protected gateway configuration, staged KDG
containers and frontend, and the DNS-only A record for `kdg.machon.io`.
A read-only production projection retained the five shared services and
six existing routes. It records digests for the projected Compose and
APISIX route structure. Both shared HTTPS routes passed on the target IPv4.

The isolated retaining overlay starts from `7d3781317d6bd18b4ff476cb5671c5b6333db343`.
The installed bootstrap approval differs from the exact archived gateway
source and from the overlay. Bind a new approval to the selected source
and actual shared predecessor. Qualify the guarded first gateway activation
and withdrawal before exposing KDG. The named Cloudflare profile verified
the empty DNS name and the preview. DNS edit access, live ACME and public
cutover remain pending. Physical-device testing follows launch.
[Cutover packet and evidence](implementation-readiness.md#first-public-kdg-cutover-packet-prepared--2026-11-27).

## KDG gateway renewal and replay protection qualified locally — 2026-11-27

The KDG adoption unit, timer and Certbot hook are ready for the coordinated
gateway rollout. They keep the installed shared TLS job in place and use the
same lock and journal. A replay of the historical shared runner against the
versioned host config stopped before Compose or deployment effects.

Production still has healthy private KDG upstreams and the original shared
gateway. The next live increment is to bind and authorize the cutover
including the canonical host config, exact gateway release, DNS and ACME.
Bind the retaining runner's approved migration compatibility evidence.
KDG admission stays disabled through gateway and certificate verification.
Physical-device testing follows launch.
[Qualification and live boundary](implementation-readiness.md#kdg-gateway-renewal-and-replay-protection-qualified-locally--2026-11-27).

## KDG upstreams staged privately in production — 2026-11-27

The reviewed KDG web and API images are healthy on the production host's
private ingress bridge. A fresh session verified the exact frontend, anonymous
API denial, and TLS from the API to both the owner endpoint and PostgreSQL.
The installed private HTTPS carrier kept its identity and start time. The
shared release pointer also matched the original.

KDG remains private. Next, qualify renewal scheduling and prevent older
shared release runners from dropping the KDG gateway binding before public
activation. Public DNS, hosted email-code acceptance and KDG admission remain
open. Physical-device testing follows launch.
[Production staging evidence](implementation-readiness.md#kdg-upstreams-staged-privately-in-production--2026-11-27).

## Guarded KDG private staging qualified locally — 2026-11-27

The private staging runner now journals its work under the existing host
release lock. A disposable Docker rehearsal ran the exact archived images
and verified the private routes. Recovery after an injected failure removed
the new upstreams and ingress bridge and preserved the carrier.

Production readback found the installed private HTTPS carrier healthy and
both candidate images absent. The next host operation is to verify and load
the two archives, then run the checksum-bound private stage and its hosted
TLS checks. KDG remains disabled. Public DNS, gateway activation and renewal
are separate operations. Physical-device testing follows launch.
[Staging evidence and next operation](implementation-readiness.md#guarded-kdg-private-staging-qualified-locally--2026-11-27).

## First KDG upstream Compose deployment prepared — 2026-11-27

The prepared `kdg-production` Compose file binds the archived web and API
images and Khula's published questionnaire. It references the existing
host-side API files. The isolated test qualified the two-network topology,
raw credential handling, restricted startup and protected API response.

A fresh read-only host check matched the installed private carrier and found
no KDG ingress bridge or upstream containers. First private staging still
needs the guarded host operation. Public gateway activation also needs
renewal scheduling and protection against older shared releases. KDG remains
disabled, and physical-device testing follows launch.
[Compose evidence and host sequence](implementation-readiness.md#first-kdg-upstream-compose-deployment-prepared--2026-11-27).

## Immutable KDG web and API packages verified locally — 2026-11-27

The web image contains the exact staged production frontend. It passed
restricted startup, direct static routing checks, and the APISIX attachment,
retention and withdrawal rehearsal alongside the previously archived API
image. Both local image archives are bound in the upstream package receipt.

Next, prepare the first KDG-owned host operation for the upstreams, gateway
and renewal schedule, including protection against older shared release
replays. DNS and the installed private HTTPS endpoint were preserved. KDG
remains disabled, and physical-device testing follows launch.
[Verification and image custody](implementation-readiness.md#immutable-kdg-web-and-api-packages-verified-locally--2026-11-27).

## KDG gateway retention qualified locally — 2026-11-26

The shared release runner now carries a complete active KDG routing and TLS
binding into later gateway replacements. The disposable APISIX rehearsal
exercised first attachment, retention and withdrawal on separate internal
bridges. The staged frontend and protected KDG API still passed after
replacement, and the upstream containers kept their identities.

The next increment is packaging the KDG-owned web and API upstreams and
preparing first activation. That rollout must include renewal scheduling and
a way to prevent replay of shared release runners predating KDG retention.
Production DNS and the private HTTPS endpoint were preserved. KDG remains
disabled, and physical-device testing follows launch.
[Verification and remaining rollout work](implementation-readiness.md#kdg-gateway-retention-qualified-locally--2026-11-26).

## KDG certificate adoption qualified locally — 2026-11-26

The existing TLS coordinator now supports the explicit KDG certificate once
the public gateway contains its SNI entry. It checks the anonymous KDG
context response and shared Directory over trusted TLS. Interrupted adoption
is recovered using the initiating certificate owner, including when the
shared API invocation sees the KDG journal.

The next local increment is to qualify gateway activation and retention
across later shared releases, including KDG renewal scheduling. The installed
private HTTPS endpoint and DNS were preserved. KDG remains disabled, and
physical-device testing follows launch.
[Verification and operational scope](implementation-readiness.md#kdg-certificate-adoption-qualified-locally--2026-11-26).

## Public gateway and DNS target verified — 2026-11-26

Read-only production checks matched the live shared gateway, release pointer
and healthy private KDG carrier. The gateway has no KDG route or certificate.
The proposed Cloudflare change is a DNS-only A record for `kdg.machon.io`
pointing at `138.199.217.158`, the verified gateway IPv4. The cf dry run passed.

The active certificate renewal hook adopts only the shared API certificate.
The next local increment is to qualify the KDG gateway release and certificate
adoption so later shared releases retain them. DNS publication also requires
Cloudflare DNS edit access. KDG remains disabled and physical-device testing
follows launch.
[Target, sequence and recovery](implementation-readiness.md#public-gateway-and-dns-target-verified--2026-11-26).

## Cloudflare read access verified — 2026-11-26

The dedicated `kdg-machon` Cloudflare CLI profile authenticated and verified the
active `machon.io` zone. The exact `kdg.machon.io` DNS lookup returned zero
records. The profile was created with zone and DNS read access.

Public DNS and TLS still need to be coordinated with production gateway and
application activation. KDG remains disabled, the installed private HTTPS
endpoint was preserved, and physical-device testing follows launch.
[Cloudflare verification](implementation-readiness.md#cloudflare-read-access-verified--2026-11-26).

## Updated KDG launch candidate verified locally — 2026-11-26

The candidate pairs the existing frontend with a rebuilt restricted API image
that includes the exact questionnaire-version route. Its production-profile
smoke and the isolated TLS gateway routing and withdrawal rehearsal passed.
The candidate binds those results to Khula's published version 1.

Both authoritative nameservers returned NXDOMAIN for `kdg.machon.io`. Cloudflare
zone access is required for DNS and public TLS. The hosted Auth settings accept
the staged frontend key and report email enabled and signup disabled. A live
email-code round trip and coordinated production activation are still pending.
The shared release tool has no KDG profile. KDG remains disabled, the installed
private HTTPS endpoint was preserved, and physical-device testing follows launch.
[Candidate and verification](implementation-readiness.md#updated-kdg-launch-candidate-verified-locally--2026-11-26).

## First Khula questionnaire published in production — 2026-11-26

Production is at `0004_kdg_questionnaire_setup`. The protected KDG operator
published version 1 of the staged four-question Afrikaans questionnaire to
Khula. A fresh read-only production connection verified the exact definition,
publication receipt, executing Identity actor and retired credentials. The
questionnaire setup binding is disabled.

KDG remains disabled at admission revision 1. The existing private HTTPS
endpoint and shared release matched their original identities. Public DNS and TLS,
hosted email-code sign-in and coordinated activation remain open. Physical-device
testing follows launch.
[Production verification](implementation-readiness.md#first-khula-questionnaire-published-in-production--2026-11-26).

## Production questionnaire rollout prepared — 2026-11-26

Identity registered the dedicated KDG questionnaire setup service actor. A
separate production read verified the registration event and the retirement of
the temporary Identity command authority. The final isolated rollout and
interruption recovery tests passed against the exact KDG worker.

Initial automated approval review rejected the combined hosted `0004` migration
and publication command before dispatch. At that checkpoint KDG was still at
`0003` with admission disabled. The user subsequently confirmed the exact
production scope and the prepared operation completed.
[Prepared operation and evidence](implementation-readiness.md#production-questionnaire-rollout-prepared--2026-11-26).

## Protected questionnaire setup qualified locally — 2026-11-26

Story 1.2 now has a restricted owner command for publishing the staged initial
questionnaire and a configured API route for reading the exact published version.
Isolated PostgreSQL qualification covered rollback, replay, role denials and current
Access checks. The updated frozen API package passed its local startup check.

The production migration remains at `0003_kdg_provision_eligibility`. The successor
revision, verified Identity executor binding and first publication need coordinated
production authorization. KDG remains disabled, and physical-device testing follows launch.
[Setup evidence and release boundary](implementation-readiness.md#protected-questionnaire-setup-qualified-locally--2026-11-26).

## Protected questionnaire readiness checked — 2026-11-26

The staged four-question definition matches the approved content. Production
readback confirmed that no KDG setup command is installed and the operator
has no questionnaire write path. Story 1.2 needs the protected owner command,
an operator-bound receipt, and an authorized version read before publication.
KDG remains disabled and physical-device testing follows launch.
[Setup and launch evidence](implementation-readiness.md#protected-questionnaire-readiness--2026-11-26).

## First production tables verified — 2026-11-26

The authorized KDG-only migration created the eight business tables and the
private Alembic ledger at `0003_kdg_provision_eligibility`. A fresh read-only
production connection verified the schema, forced row-level security on all eight
business tables, and retirement of the temporary migrator login.

KDG remains disabled at revision 1. The private HTTPS carrier, owner network,
shared release and shared migration heads matched the pre-migration state.
Protected questionnaire setup, public DNS and TLS, hosted email-code verification
and activation remain open. Physical-device testing follows launch.
[Migration evidence](implementation-readiness.md#first-production-tables-verified--2026-11-26).

## First-table worker verified offline — 2026-11-26

The separate KDG worker verifies the exact migration packet and Alembic
environment. Its CLI checks inputs offline and exposes no apply command. Fake
connection tests cover TLS, nonempty-schema refusal, ledger and table checks,
and rollback through the existing owner transaction. No migration ran.

The worker still needs the authorized host coordinator for the release lock,
live shared-head checks and short-lived migrator credential. The integrated
executor needs empty-to-head qualification. Creating production tables still
requires explicit authorization. KDG remains disabled and physical-device
testing follows launch.
[Worker evidence](implementation-readiness.md#first-table-worker-offline-verification--2026-11-26).

## First-table migration packet prepared — 2026-11-26

The first-table packet binds the three exact KDG revisions, the previous native
rehearsal and the staged release candidate. Fresh read-only PostgreSQL readback
confirmed that KDG is disabled and its schema is empty. The production migrator
login is disabled, and the current migration runner still refuses hosted targets.

The packet is ready for review. The KDG-only production executor still needs
qualification from an empty namespace to head. Creating the first eight tables
and migration ledger requires explicit authorization. Questionnaire setup and
public activation remain separate. Physical-device testing follows launch.
[First-table plan and evidence](implementation-readiness.md#first-table-migration-packet--2026-11-26).

## KDG release candidate staged locally — 2026-11-26

The release candidate now binds the styled frontend, verified restricted API
image archive, staged questionnaire, and the production private bindings. The
read-only host preflight matched the current owner policies, PostgreSQL target
and trust anchor, and the certificate bytes visible to the healthy private
carrier. The API image passed a no-network smoke with synthetic inputs.

KDG remains disabled. The controlled migration and first tables still require
explicit authorization. The production release path, public DNS and TLS,
protected setup, live email-code acceptance, and activation are pending.
Physical-device testing follows launch.
[Candidate and verification](implementation-readiness.md#staged-release-inputs-verified--2026-11-26).

## Mounted visual candidate rebuilt — 2026-11-26

The production-bound frontend candidate incorporates the neutral shadcn styling
for entry, capture and administrator review. Chromium iPhone 13 and Galaxy S24
checks passed for affordance contrast, the five-choice rating grid, keyboard
selection and 200% text reflow. The existing release and migration exclusions
still apply. KDG is disabled and physical-device testing follows launch.
[Current frontend and evidence](implementation-readiness.md#mounted-visual-release-candidate--2026-11-26).

## First-release checks advanced — 2026-11-26

The exact frontend and frozen API candidates passed the isolated APISIX route
and withdrawal rehearsal. The withdrawal recreated only the gateway, restored
its baseline configuration and left the shared test upstreams running. Chromium
iPhone 13 and Galaxy S24 emulation passed synthetic sign-in, the Afrikaans capture
form and administrator history. The four-question definition is staged locally.

A fresh read-only host check matched the installed private carrier and bridge
to their original IDs. The carrier was healthy with no published ports. Public
DNS for `kdg.machon.io` returned NXDOMAIN and the cf CLI has no auth profile.
KDG remains disabled. The first app tables still require explicit user authority.
Once authorized, complete the controlled migration, publish the initial setup
through the KDG owner and verify the public DNS, TLS and Auth bindings before
activation. Physical-device testing follows launch.
[Release checks and evidence](implementation-readiness.md#isolated-gateway-and-mobile-release-checks--2026-11-26).

## Private HTTPS owner endpoint installed — 2026-11-26

The production host serves both KDG owner routes at
`https://kdg-owner.internal:8443` on the `kdg-production-owners` bridge.
The KDG client settings and private CA are staged on that host. A separate
container verified DNS, TLS and the owner responses before and after restart.
The carrier has no published host ports. The shared production release pointer
and running inventory matched their pre-installation values.

The private leaf certificate expires on 2027-02-24. The remaining KDG release
work includes the initial app tables, questionnaire, and activation. The app
is disabled. Physical-device testing follows launch.
[Production evidence and recovery](implementation-readiness.md#permanent-private-owner-https--2026-11-26).

## Private Access and Identity bindings staged — 2026-11-26

This checkpoint predates installation of the permanent private endpoint.

The production host holds distinct KDG Access and Identity service keys fixed to
the verified Khula organization. The existing restricted Identity display role
received its first credential. A temporary HTTPS instance of the pinned
production Access image verified both routes and stopped. The checks exercised
the live restricted database connections and used an unknown synthetic actor ID.

Permanent private HTTPS routing and installation of the staged owner inputs
remain open. The app is disabled and the KDG schema has no tables. Physical-device
testing follows launch. [Readiness and evidence](implementation-readiness.md#private-access-and-identity-binding-qualification--2026-11-26).

## Production database connection staged — 2026-11-26

This checkpoint predates private owner binding qualification.

The empty `kdg_capture` namespace is present in production. Its schema owner
and operator roles have login disabled. The restricted runtime role connected
over verified TLS 1.3 using the staged host credential and CA mount. It has
schema usage and cannot create objects or read the checked shared-owner tables.

The namespace has zero tables and no migration ledger. Installing the initial
KDG tables requires the controlled KDG-only schema initialization, which the
user has excluded from the current work. Production private Access/Identity
bindings and application activation remain open. Physical-device testing
follows launch. [Readiness and evidence](implementation-readiness.md#production-database-namespace-and-runtime-connection--2026-11-26).

## Production Access registration verified — 2026-11-25

Production Access now has the disabled `kdg_capture` application, nine
organization capability definitions, and `kdg_capture.capture.read.own` as
its entry permission. All three temporary registration authorities were retired.
Fresh readback confirmed zero organization admissions, grants, and Khula
memberships. At that checkpoint KDG still needed its production database
namespace and private API bindings. Physical-device testing follows launch.
[Verification and receipts](implementation-readiness.md#production-access-registration--2026-11-25).

## Khula organization created in production — 2026-11-25

This checkpoint predates the Access registration above.

The Identity owner created and independently read back the active Khula
Development Group organization, slug `khula-development-group`. The KDG
frontend candidate now embeds its verified production UUID and the existing
Supabase publishable key. The local artifact passed source and asset checks.

The protected Access registration request is prepared. Production currently
has no enabled operator authority that covers KDG registration. The KDG runtime
database and private Access/Identity bindings remain pending. Physical-device
testing follows launch. [Current binding evidence](implementation-readiness.md#khula-production-organization-and-frontend-binding--2026-11-25).

## Production binding and KDG-only rehearsal — 2026-11-25

The production host and Supabase project were verified read-only. The existing
public Auth key was accepted and email Auth is enabled. The running Access
container has no KDG caller binding. PostgreSQL is at the expected hosted
Identity/Access revisions and has no KDG schema, KDG database roles, or KDG app
registration. The active organization lookup found zero exact Khula Development
Group name matches.

The isolated KDG migration rehearsal passed from foundation to
`0003_kdg_provision_eligibility`. A native DDL failure blocked activation and
rolled back. An explicit forward retry and a repeat succeeded. Modeled route
withdrawal preserved the shared routes and the independently verified database
state. The production gateway withdrawal still needs a hosted-profile rehearsal.

Next establish the verified Khula organization binding, prepare the separate KDG
schema and roles through the controlled owner path, and bind the two private
HTTPS caller policies. The production KDG migration executor and real gateway
withdrawal are release prerequisites. Physical-device testing remains after launch.
[Readiness and private evidence](implementation-readiness.md#production-binding-and-migration-rehearsal--2026-11-25).

## First-production direction — 2026-11-25

The owner selected `https://kdg.machon.io` for Khula Development Group and
accepted Chrome DevTools device emulation as the pre-release mobile review. The
installed Android and iPhone sessions move to after production. Public DNS checks
returned NXDOMAIN for A and AAAA at the selected name. The cf CLI lacked an active
authentication token for private inventory.

The pinned KDG workspace now produces the frontend artifact for the exact selected
app and Supabase Auth origins. The local synthetic build passed Chromium origin,
Auth and API-routing checks and a byte-for-byte asset inventory. The browser proof
used intercepted HTTP. The restricted API's frozen bundle and non-root container
have passed isolated launch and bearer checks using synthetic configuration. The
production release entry now requires verified TLS for PostgreSQL, Access and
Identity. Local proofs covered trusted certificates and rejected wrong CAs and
hostnames. The actual production endpoint and secret binding, controlled KDG
migration, first-time setup, public DNS and coordinated activation remain open. The
planned shadcn alignment remains a visual pass on the mounted app. [Production readiness](implementation-readiness.md#first-production-release--2026-11-25) ·
[Production package](../../../_bmad-output/implementation-artifacts/spec-kdg-first-production-package.md) ·
[Restricted API package](../../../_bmad-output/implementation-artifacts/spec-kdg-restricted-api-package.md) ·
[Verified API transport](../../../_bmad-output/implementation-artifacts/spec-kdg-release-verified-tls.md) ·
[Visual contract](DESIGN.md#story-31-visual-implementation-status).

In the updated source, the own capture actions, status and observation date read in
Afrikaans. The editable date and stored ISO value follow the existing save flow.
The prior device window used its original build. [Afrikaans delivery](../../../_bmad-output/implementation-artifacts/spec-kdg-own-capture-afrikaans.md).

## Story 3.1 private device window closed — 2026-11-25

The synthetic device window served `https://192.168.12.82:8443` through
2026-11-25 18:08:56 UTC (20:08:56 SAST). The exact artifact, service worker,
manifest, own and administrator routes, and email-code authentication passed
through the private HTTPS app origin. Windows fetched the built manifest through
its Wi-Fi address and the scoped relay with a verified TLS chain. The shell and
Windows relay closed normally. Independent custody verified and removed the five
stopped synthetic containers and the empty dedicated network. Installed-mode
checks are scheduled after production.
[Ready receipt](../../../.local/kdg-hosted-story31/kdg-hosted-516d3a053b3c46cea88f31b66980571f/device-ready.json) ·
[HTTPS checks](../../../.local/kdg-hosted-story31/kdg-hosted-516d3a053b3c46cea88f31b66980571f/device-https-checks.json) ·
[Terminal and cleanup evidence](../../../.local/kdg-hosted-story31/kdg-hosted-516d3a053b3c46cea88f31b66980571f/cleanup.json).

The [operator checklist](story31-device-operator.md) records the original temporary
trust workflow. A private successor window uses a fresh certificate and fixture identity.

## Story 3.1 hosted-owner proof passed — 2026-11-25

The fresh isolated run passed ten groups against the published Access image and
observed `identity_0031_e1_hosted` / `access_0020_hosted`. The KDG-controlled
database reached `0003_kdg_provision_eligibility`. The building and serving proof
bound 99 web source files and nine served assets to the run. Real synthetic GoTrue
and SMTP supplied fresh email codes for the ordinary KDG API and the mounted own
and administrator browser journeys.

The consuming checks covered fixed-organization admission, restricted setup and
capture, one original receipt on retry, own readback, administrator history and
audit, denial for an own-only or foreign-organization account, and the dedicated
actor-display key and organization. The capturer's existing session lost access
after protected membership retirement while the administrator could still see the
retained capturer label. Removing the exact administrator grant denied history and
audit on that administrator's existing session. [Proof receipt](../../../.local/kdg-hosted-story31/kdg-hosted-0a872afffc4d4141a4282e16b153f8f8/result.json) ·
[Browser receipt](../../../.local/kdg-hosted-story31/kdg-hosted-0a872afffc4d4141a4282e16b153f8f8/browser-result.json) ·
[Build and source custody](../../../.local/kdg-hosted-story31/kdg-hosted-0a872afffc4d4141a4282e16b153f8f8/web-custody.json).

Independent inspection verified terminal state, image and source identity. The five
stopped containers and the empty dedicated network for the passing run were removed.
None of the five containers mounted Docker volumes. Evidence and failed attempts
remain in custody. [Independent custody](../../../.local/kdg-hosted-story31/kdg-hosted-0a872afffc4d4141a4282e16b153f8f8/independent-custody.json) ·
[Cleanup receipt](../../../.local/kdg-hosted-story31/kdg-hosted-0a872afffc4d4141a4282e16b153f8f8/cleanup.json).

Next bind a separate reachable trusted-HTTPS synthetic target, including the exact
KDG build and Auth URL, and run the installed Android and iPhone journeys, true
browser zoom and assistive-technology checks in the existing device protocol. The
qualified browser used the local loopback target. Story 3.1 and release remain open.
[Device protocol](testing.md#physical-device-protocol--execute-only-after-planning-approval) ·
[Delivery record](../../../_bmad-output/implementation-artifacts/spec-kdg-story31-hosted-owner-proof.md).

## Story 3.1 resumed — 2026-11-25

Resume KDG against the existing shared owners. Leave's integrated local Epic 1
review was accepted. Its remaining hosted and device checks are tracked in the
[Leave sprint status](../../../_bmad-output/implementation-artifacts/leave-sprint-status.yaml).
KDG can proceed with its own email-code and fixed-organization acceptance now.

The November 4 shared adoption completed. The recorded `hosted-e1-v1` heads are
`identity_0031_e1_hosted` and `access_0020_hosted`. They carry selected canonical
Identity0030/Access0019 contracts through their own hosted histories. The shared
owner source is `59e2c8884cad24bb2f6e99fc519b2e6dc5bc9d84`. In that source the
KDG organization reader and its `access_runtime` execution grant match the
canonical reader, and the hosted Identity profile applies the unchanged 0028
actor-display SQL. The KDG Access and actor-display adapter modules also match
the corresponding current source files byte for byte. This source comparison
supports preparing a consumer run. The prior native KDG 0028 proof belongs to
its original fixture. [Shared adoption evidence](../../leave/docs/testing/e1-a1-evidence.md#shared-adoption-completed-leave-qualification--2026-11-05).

Before scheduling the device run, qualify the current Story 3.1 consumer on a
fresh isolated instance of the selected hosted owner profile. Start from operational
reference SHA-256 `7420343a374758599dacf4b8d93dc690197bb8bc0bec2fbee4441b145b617b85`
and the published Access image `ghcr.io/innodat/agriplatform/access@sha256:2969b1e16999cff6dbe1651cbd06be8e784965aa1ae87ab6696979b20c4ff44e`.
Bind the current KDG frontend/API and owned schema,
synthetic GoTrue and SMTP, fixed-organization membership/app admission, exact
own-read and administrator-read grants, and distinct Access and actor-display
caller keys. Use the restricted `access_runtime`, `identity_actor_display_runtime`
and `kdg_capture_runtime` roles. Carry forward the existing Story 3.1 checks for
allowed own/admin reads, wrong organization, membership or grant loss, retained
actor labels and foreign-organization nondisclosure. Reuse the existing acceptance
matrix and hosted owner fixture definitions. The existing KDG browser/API runners
bind their historical local fixture, and the hosted Leave runner binds its Leave
consumer. The new run needs an explicit KDG fixture binding.
[Story 3.1 evidence](STORY31_OWN_WORKSPACE_EVIDENCE.md) ·
[Hosted owner fixture](../../../platform/builder-cli/scripts/leave_hosted_profile_fixture.py).

Bind a reachable trusted-HTTPS synthetic KDG target to the qualified builds before
using the available Android/iPhone devices. The checked-in KDG target describes a
disposable local environment. Record installed email-code entry, offline Save and
cold reopen, reconnect/sync and admin refresh, pending-work and cache isolation,
true browser zoom and assistive-technology results against the existing device
protocol. Story 3.1 remains open for that evidence and release retains its own
controlled migration and recovery gates. [Local target](../../../platform/deployment/environments/kdg-local.json) ·
[Device protocol](testing.md#physical-device-protocol--execute-only-after-planning-approval).

Current-tree preflight passed template parity, 582 Auth cases and 71 proof checks,
232 shared Access tests, and 96 KDG API tests plus two subtests. The initial mixed
API invocation gave KDG's OpenAPI exporter the Access `main` module. Separate
owner processes passed. These checks used synthetic inputs and exercised the
current source tree. Run the last two commands as separate processes from the
repository root. [Auth proof receipt](../../../platform/deployment/.local/kdg-auth-entry-20261023/auth-c3665652-a7c3-4c5b-8a67-9651b12150aa/result.json).

```sh
KDG_NODE=platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node
"$KDG_NODE" platform/builder-cli/scripts/sync-kdg-auth.mjs --check
"$KDG_NODE" apps/kdg-capture/web/tests/auth-proof.mjs
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout 60s services/access/.venv/bin/python -I -B -m pytest services/access/tests/test_organization_check.py services/access/tests/test_capability_check.py services/access/tests/test_actor_display_runtime.py services/access/tests/test_current_session.py -q -p no:cacheprovider
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout 60s services/access/.venv/bin/python -I -B -m pytest apps/kdg-capture/tests/test_configured_context.py apps/kdg-capture/tests/test_configured_admin.py apps/kdg-capture/tests/test_configured_own.py apps/kdg-capture/write-tests/test_audit_display_http.py -q -p no:cacheprovider
```

## Leave / Scribeswell-PtS / KDG alignment — 2026-11-01

The user prefers finishing Leave work before resuming KDG completion and directed a
shared handoff check. Use [current ownership](shared-platform-handoff.md) and the
[cross-release version handoff](../../scribeswell/docs/OWNER_READINESS_HANDOFF.md#leave-e1--scribeswell-pts-release-alignment--2026-11-01).
Reuse shared Identity/Access/scaffold/WRITE work delivered through existing owners;
do not create duplicate KDG or Leave foundation/adoption deliveries. Scribeswell/PtS
owns the shared production transition, consuming completed E1-PTS-ADOPT code/evidence.

KDG's retained-actor support was qualified at Identity0028; frozen Studies used0026,
and current PtS/Leave requires0030. Preserve each source/image-bound proof. Qualify
KDG's consumer against the selected shared version before its activation; neither a
shared service's existence nor the old0026 candidate establishes that compatibility.
No KDG deployment is added to the Scribeswell release by this clarification.

Latest local Story3.1 workspace/sync/offline qualification remains complete as recorded
below; Story3.1 itself remains incomplete for actual installed Android/iPhone, true
browser zoom and assistive-technology evidence. The user now offers Samsung A16,
iPhone, iPad and Mac, resolving hardware availability only. Still bind an authorized
reachable trusted-HTTPS synthetic KDG target, exact builds/versions/operator and KDG's
own install/offline Save/reopen/sync/cache/update/authority evidence. Leave Microsoft
sign-in results do not close those checks; KDG uses emailed one-time codes.

Keep the user's Leave-first work priority while tracking only the actual shared
prerequisites: full Leave E1, People/drafts, launcher publication and hosted Reference
are not technical gates for KDG. Preserve pending data, privacy/fixed-org access,
controlled KDG migration/recovery and every earlier failed/positive fixture. No runtime,
fixture, real-account, provider, production, deployment or cleanup action occurred.
Documentation only; scaffold/shared UI/agent context/runtime/accepted ADRs unchanged.
The complete prior handoff follows unchanged.

## Own workspace, synchronization and local Story3.1 boundaries delivered — 2026-10-29

The delivery after ac5499b2bea045db59260150c554cb94ecceb0b0 is implemented, locally
qualified and independently reviewed. Ordinary `/` now mounts explicit capture/My
observations, guarded schema4 retention, bounded foreground synchronization and a
revisioned public-only offline shell. `/admin` retains separate current online all-read.
See [AC-1–AC-6 matrix and exact receipts](STORY31_OWN_WORKSPACE_EVIDENCE.md).

Final actual SDK/GoTrue/SMTP/Access/Identity/restricted SQL browser13 and mounted47 pass:
`own-browser-bd4d7c0e-366e-489a-80b4-e873e699c208` in the retained fresh frame and
`platform/deployment/.local/kdg-own-workspace/browser-5c94cf46-3ce1-4738-beea-37e1023109fb`.
They prove cold offline Save/reopen, actual commit/lost-response original-outcome
recovery with one POST, admin refresh/audit, public-only caches, current role loss,
verified account changes/sign-out and exact retained pending/conflicts. Guarded store39,
affected store1398, Auth575/71, admin9/host10, proxy15, shell helper8, producer46/
affected430+101subtests, native16/load3/coordination3, actual transport10/configuredHTTP11,
export/client freshness, scaffold parities and composition check-only pass. Final entry
aggregate: `last-frontend-checks-fd7ee7e93c784832b5f55f248d9a2e40` under the proof root.
All19 supported review findings are repaired; two final independent reviewers are clear,
none deferred. The spec retains the thread-limit denials and missing initial mounted-RED
chronology; failed evidence remains failed and retained. No Identity/applied0003 change.

Every independent ready local item is complete. **Story3.1 remains incomplete:** AC-4's
separately recorded actual installed Android/iPhone extension and AC-6 true browser zoom,
real assistive-technology usability and installed-device evidence remain unavailable.
AC-1/2/3/5 and the local AC-4/6 boundaries are qualified. Smallest external next step:
controlled synthetic reachable trusted-HTTPS target and an operator with installed
Android/iPhone plus full browser/screen reader; bind results to exact source/build and
record device/browser/OS and outcomes separately. Current loopback-only host is not a
phone target or release. No simulation can close these gates. No further inert wrapper.

Retained resource/proof root: `platform/deployment/.local/kdg-story31-20261028/`;
fresh frame `fresh-8f3e984596bb453a902adb8710b4860d`. Current configured API is held at
`own-serve-c9920b804b02451898acc78ec334d8d3`; actual owner/Auth gateway remains held at
`owners-28352cf8e19840f08fc5ab8f6d6617b5`. Read private ready/config artifacts; never use
historical ports/tokens or rerun preparers. Failed/old servers and resource volumes are
retained; superseded API stops and final browser-host stops have honest normal receipts.
Synthetic protected grants were restored after qualification; no reseed/delete/cleanup.

Preserve concurrent work and historical evidence. Never access/run/copy/hash the
prohibited migration fixture. Production deployment, push, real-account/credential
changes and destructive cleanup remain excluded. Prior committed handoff follows intact.

## Configured own APIs and native provisioning delivered — 2026-10-29

The actual restricted runtime now provisions setup and the configured KDG API mounts
existing own create/edit/context/recovery/history/detail owners. Linked candidate0003
passed controlled failure/rollback/forward upgrade/repeat and previous-running-consumer
compatibility. The actual1000-child timeout was corrected after characterization;
source-bound native16, load3, coordination3 and configured HTTP11 pass. Final affected
420 tests/81 subtests, exporter/client/types/parity and composition pass. Three independent
review lenses are clear; none deferred. See [current AC-1–AC-6 evidence matrix](STORY31_OWN_API_EVIDENCE.md).
Identity prerequisite unchanged; applied0003 matches its source binding.

Story3.1 remains incomplete. Next execute ordinary own capture/My observations UI and
foreground synchronization, then verified offline host/shell/cache/update and integrated
pending/conflict invalidation/accessibility qualification. These remain locally ready.
Actual installed Android/iPhone and assistive-technology evidence remain external and
must be recorded separately. No routine confirmation or delivery-boundary stop is needed.

The resumed environment interruption and abnormal255 exits remain recorded. Only needed
owned resources were restarted; old/failed resources, volumes and evidence are retained.
Use current private ready/config artifacts, not historical hardcoded ports or stale Auth
tokens. Preserve concurrent People/Leave/generated tooling. Never access/run/copy/hash
the prohibited migration fixture. No production, push, real accounts/credentials or
cleanup. Prior handoff bytes are preserved below.

## Ordinary administrator portal and actual local invalidation delivered -- 2026-10-28

After active HTTP commit00c087a, ordinary /admin mounts the real SDK/email-code form,
current all-read history/detail/audit and bounded generated local proxy. See the
[current AC-1–AC-6 matrix and receipts](STORY31_LOCAL_ADMIN_EVIDENCE.md). Story3.1
remains incomplete. Real browser12, server expiry4, membership/outage3, SMTP7 checks,
final startup9 groups,575 Auth tests/71 checks, portal20/21 and proxy/scaffold10 pass.
Three review lenses used two independent reviewers because the service refused a
fresh third thread; independent patch review is clear, with no deferral.

Actual provider work used only fresh synthetic GoTrue/SMTP/DB resources. Immediate
signout→signin failure and future-year fixture failure were reproduced and fixed.
Actual membership retirement and owner shutdown distinguish denial/unavailable; no
prior records persist. The deliberate held-supervisor stop retains overallfalse,
parent143 and three code0 child exits, zero DB runtime sessions. Resources/evidence
remain retained; DB/Auth/SMTP are available for the next local item.

Next execute `_bmad-output/implementation-artifacts/spec-kdg-story31-own-api-readiness.md`:
actual restricted provision RED, new narrow controlled eligibility issuance migration,
then configured own setup/create/edit/context/recovery/history/detail APIs. Existing
own frontend/PWA/synchronization are missing locally actionable integration, not an
external equipment blocker. Afterward implement actual own UI/queue/offline shell and
qualify the saved-device-work→sync→administrator-refresh/cache split. Keep Story3.1
incomplete pending all evidence, including actual Android/iPhone/assistive technology.

Fresh synthetic authorization remains in force. No production deployment/push, real
account/credential change or destructive cleanup. Never access/run/copy/hash the banned
migration fixture; preserve concurrent People/Leave/generated database tooling and
historical targets/evidence. Prior handoff is preserved verbatim below.

## Active owner HTTP integration delivered and reviewed -- 2026-10-28

The current local authorization supersedes historical unmounted/no-startup exclusions.
Active Access-hosted Identity display and configured KDG administrator history/detail/
audit-details now run with real local GoTrue, current restricted Access and PostgreSQL.
[Evidence and maintained AC-1–AC-6 matrix](STORY31_ACTIVE_HTTP_EVIDENCE.md) distinguish
actual native/HTTP proof from remaining browser, PWA, provider and device requirements.
Identity28 was consumed unchanged. Controlled migration failures, forward retries,
compatibility repair, resources and original evidence remain retained.

Three review lenses and independent patch review are clear after five corrections;
319 affected tests plus7 subtests, five final supervisor tests, nine final actual HTTP
checks, frozen package and generated freshness pass. Interrupted qualification remains
failed even after normal owned-child shutdown. No finding deferred. Story3.1 is incomplete.

Next execute `_bmad-output/implementation-artifacts/spec-kdg-story31-local-admin-entry.md`:
ordinary `/admin`, real SDK/email-code/current all-read, actual session/access locking,
cache separation and integrated accessibility. Then select remaining synchronization/
own-PWA items. Do not stop at this delivery boundary. Fresh synthetic resources only;
no production deployment, push, real account/key changes or destructive cleanup.
Never access/run/copy/hash the prohibited migration fixture; preserve concurrent work.
Actual installed Android/iPhone and assistive-technology evidence remain external.

Prior handoff is preserved verbatim below.

## Identity retained-actor native prerequisite qualified and reviewed -- 2026-10-28

The explicitly authorized synthetic native prerequisite now supplies Identity28's
retained-actor SQL projection, dedicated restricted login preparation and private
Psycopg reader injected into the existing isolated HTTP candidate. Actual ON-1--ON-5
RED/GREEN, seeded27 compatibility and controlled failure/rollback/forward retry are
recorded in [native evidence](../../../services/access/ACTOR_DISPLAY_NATIVE_EVIDENCE.md).
The earlier native-assessment exclusion is superseded only for this bounded proof.

All three review lenses completed; four findings were fixed and independent patch
review found no remaining supported findings. Final126 focused/198 affected tests,
native matrix, strict types/generated freshness, KDG aggregate and composition pass.
Prior custody/handoff bytes are preserved. Only owned containers stopped normally;
database volumes and failed evidence remain. No new deferral. Story3.1 remains
incomplete. Next active-owner mounting/export/package/config and running KDG
HTTP/release integration require their own bounded authorization/evidence; real
provider/session/access invalidation, credential lifecycle, deployed cache separation
and installed-device/zoom/assistive-technology checks remain separate gates.

Prior handoff is preserved verbatim below.

## Next owner/native prerequisite assessed -- 2026-10-28

Resumed at `f77c257321fd91ef631cb40a9918637c9412df1b`. The
[bounded assessment](admin-next-readiness.md#ownernative-prerequisite-assessment--2026-10-28)
selects Identity's retained-actor SQL projection/restricted runtime plus native reader
as the next dependency, before active owner mounting/packaging. Existing HTTP and
portal proofs remain synthetic; Story 3.1 is incomplete. No further inert wrapper.

The existing owner contract supplies the projection design; ON-1--ON-5 now specify
actual restricted-login retention/denial/deadline/upgrade/recovery and isolated HTTP
integration evidence. Concurrent Identity27/factory/deployment changes remain owned
by their current work: no migration number/head/reference is reserved or changed.

Assessment and documentation work are complete. Native implementation/execution is
not ready within retained exclusions; no migration/grant/role, database/Docker,
resource startup, real credential/account, deployment/production/pilot/push, physical
device, editor/Leave, dependency or cleanup action is authorized by this assessment.
A later explicitly bounded synthetic native scope must change those exclusions first.
Preserve concurrent work and historical evidence/resources; never access/run/copy/hash
the prohibited migration fixture. No runtime tests rerun or qualification claimed.
All prior handoff bytes follow intact.

---

## Synthetic administrator portal preview implemented -- 2026-10-28

The user's Next continued the recorded portal/all-read boundary into one separately
bounded explicit preview host. History/date filters, original-questionnaire details
and expandable audit now render through current all-read adapters and the unchanged
generic Auth lifecycle. Main/index/startup and own-entry routing remain unchanged.

[Evidence](ADMIN_PORTAL_PREVIEW_EVIDENCE.md): strict TypeScript7.0.2,20 controller
cases,21 named actual Chromium groups and333 affected adapter/projection/state cases
pass; parent also passed118 generated Auth cases and template/test parity. Exact
RED limits, source/log/result custody, contrast/layout screenshots and normal owned
fixture stop are retained in the ignored repository qualification directory. Three
review layers completed; five findings grouped into four patches. Signout intent now
survives reconnect/lifecycle replacement, unavailable records have a visible history exit,
and applied date/mounted actor assertions pass. Independent patch review has no remaining
supported findings. Earlier /tmp proof capsules were lost on resume; their records are
historical/unavailable, with fresh qualification and exact pre-review fault reproduction
recorded honestly. All631 protected prior KDG files remain unchanged; no new deferral.

The [updated Story3.1 criterion matrix](admin-next-readiness.md#synthetic-portal-integration-delivered--2026-10-28)
separates synthetic mounted client proof from remaining real-owner/native/device/
release acceptance. Full Story3.1 is not done. Next assess a separately bounded
real-owner/native or deployment-integration prerequisite; no more inert wrapper is
needed to claim the implemented client behavior.

No real startup/Auth/service/account/credential activation, native DB/Docker/migration/
grant, dependency, worker/queue, editor/Leave, deployment/production/pilot/push or
cleanup changed. Only disposable loopback qualification fixtures started/stopped;
artifacts retained. Preserve concurrent work, historical evidence/resources and never
access/run/copy/hash the prohibited migration fixture. All prior handoff bytes follow.

---

## Continuous Story 3.1 delivery reached the activation boundary -- 2026-10-28

The user's continue-until-done-if-plausible request produced two successive inert
consumers: immutable audit presentation and single-context audit review state.
Focused9/16 and affected109/73 cases plus strict TypeScript7.0.2 pass after actual
acceptance REDs. Both independent blind reviews have no supported findings; reviewers also passed
focused tests/strict types. See [consumer evidence](AUDIT_REVIEW_CONSUMER_EVIDENCE.md).

[Current checkpoint](admin-next-readiness.md#continuous-story-31-delivery-checkpoint--2026-10-28)
records the remaining Story 3.1 acceptance boundary. Full completion is not plausible
within retained exclusions: it needs mounted responsive portal/history/detail/audit,
actual current all-read admission and session/access invalidation, running browser
connectivity/cache separation, accessibility and installed-device evidence. Current
mounted own-read entry is not an admin admission contract. Do not mark Story 3.1 done
or add inert wrappers to claim visible/integrated acceptance.

Next meaningful scope is separately bounded portal/all-read integration, with owner
activation/native Identity projection and physical-device prerequisites resolved.
No such activation or real-authority/device/resource work is authorized here. Preserve
prior exclusions, concurrent work and historical evidence/resources; never access/run/
copy/hash the prohibited migration fixture. No editor/Leave, real services/accounts/
credentials, native DB/Docker/migrations/grants, dependencies, startup/browser/worker/
queue activation, deployment/production/pilot/push or cleanup changed. Historical
handoff bytes follow intact.

---

## Story 3.1 readiness reconciled; next inert presentation slice — 2026-10-28

Assessed from `f1fd78025ad7bdad0e06db7129f5435a8d7c8fe5` through BMAD
sprint-planning readiness-only. The completed audit-display adapter is reconciled
into readiness/composition/testing records; all 15 selected source hashes and the
retained passing proof digest match. No runtime tests were rerun in this assessment.

[Current assessment](admin-next-readiness.md#story-31-next-bounded-delivery-assessment--2026-10-28)
maps Story 3.1 AC-1–6 and selects one ready **pure audit presentation model** over
validated `auditDetails` loaded input. Next use BMAD Build with acceptance RED first:
map original capturer/creator/latest modifier/actual event executor and separate
nullable initiator, current retained names, distinct unmapped/outage presentation,
exact server timestamps/revisions/order/cursor and immutable bounded output. Synthetic
consuming proof reuses the existing adapter; no new wire contract or duplicate parser.

No code is implemented by this assessment. This is one technical subset, not another
batch, full Story 3.1/3.2 or portal activation. Rendering/access invalidation, actual
Auth/session/device, native Identity retention/projection permissions, real authority
and controlled release remain separate gates. Preserve all prior exclusions: no
UI/editor/Leave, startup/browser/worker/queue activation, real services/accounts/keys,
native DB/Docker/migrations/grants, dependencies, deployment/production/pilot/push or
resource lifecycle/cleanup. Preserve concurrent work, historical evidence and resources;
never access/run/copy/hash the prohibited migration fixture. Documentation checks only.
All previous handoff bytes follow intact.

---

## Completed inert audit display request adapter — 2026-10-28

The next bounded `auditDetails` adapter is implemented and reviewed, unmounted.
It validates the generated aggregate, original audit/cursor semantics, exact sorted
page/header actors, closed names/statuses and actual321/64/256KiB byte bounds.
Same-origin bearer requests and account/org/capture/page/session/access generation
fences discard stale success/errors under one deadline with best-effort cancellation.

Final qualification:109 adapter tests,73 existing audit tests,20 backend tests/two
subtests, strictTS7.0.2, owner/generated freshness and five scaffold parities pass.
Independent blind review found no supported code findings; no new deferral.
See [adapter evidence](AUDIT_DISPLAY_ADAPTER_EVIDENCE.md) and its machine record for
exact commands, retained RED/GREEN/source custody and limits. A preexisting generated
manifest schema hash was repaired by its owning generator; type files are unchanged.

Next assess a separately bounded ready synthetic consumer against current owner
contracts before code. This handoff does not establish another implementation item
or authorize portal/session/device/real-authority activation. Full Story3.1/3.2,
native Identity retention/projection permissions and controlled release remain gated.

No UI/editor/Leave, Auth/session/startup/browser/worker/queue activation, real services/
accounts/credentials, native DB/Docker/migrations/grants, dependencies, deployment/
production/pilot/push or resource lifecycle/cleanup changed. Concurrent work, retained
resources and old evidence are preserved; prohibited fixture not accessed. All previous
handoff bytes follow intact. Context headroom/model usage unknown.

---

## Completed bounded KDG audit display backend — 2026-10-28

The isolated `GET /api/v1/admin/captures/{capture_id}/audit-details` candidate is
implemented and reviewed. It wraps the unchanged audit page with strict permitted
Identity labels, releases storage before lookup, shares the original ten-second
Budget and verifies matching current read.all before success or label degradation.
Actual missing-route404 RED is retained. Final134 tests/42 subtests, new/old exports,
strictTS7.0.2 and generated freshness pass. Three review layers completed; one
header-only/empty-continuation verification gap was fixed with an independent HTTP
regression. No open finding or new deferral. All388 protected sources remain unchanged.
See [backend evidence](AUDIT_DISPLAY_BACKEND_EVIDENCE.md) for commands/custody/limits.

Next select one bounded inert browser request adapter against the generated
audit-display aggregate and [composition contract](audit-display-composition.md).
Prove strict byte/shape/actor-set/cursor validation, same-origin authentication,
account/org/capture/page/session generation fences and cancellation/deadline handling.
Do not mount the portal or imply Auth/session/device/native/real-authority readiness.

No active startup, browser/UI/editor/Leave, worker/queue, real credentials/accounts,
native DB/Docker/migrations/grants, dependencies, deployment/production/pilot/push
or resource lifecycle/cleanup changed. Preserve concurrent work, old evidence and
retained resources; prohibited fixture not accessed. Historical handoff follows intact.

---

## Identity cancellation-diagnostic prerequisite repaired — 2026-10-27

The owner repair is complete: four actual HTTP cases failed before the private
outcome wrapper and now pass;85 owner and127 affected tests, exporter/generator
freshness and strictTS7.0.2 pass. Independent BMAD oneshot review found no supported
findings and separately passed85 tests. The original diagnostic now records zero
events while cancellation stays intact. [Repair evidence](../../../services/access/ACTOR_DISPLAY_CANCELLATION_EVIDENCE.md)
contains exact commands, retained RED/GREEN/source custody and scope. Twelve protected
active/schema/generated/dependency files remain unchanged. No new deferral.

Next select one bounded backend-only synthetic KDG audit-display composition through
BMAD Build against the [defined composition contract](audit-display-composition.md).
Preserve the unchanged audit page,321 KiB aggregate bound, authorized server selection,
released business connection, original ten-second budget and final read.all check.
Require missing-route acceptance RED and characterize any Budget seam extraction.
The later inert browser request adapter, UI/session/device, native Identity projection
permissions/retention, real credentials and release remain separate gates.

No active app/client/schema, SQL/native/migration/grant/resource, dependency, UI/editor/
Leave, deployment/production/pilot/push or cleanup change ran. Existing historical and
concurrent work/resources are preserved; prohibited fixture not accessed. Historical
handoff bytes follow intact. The previous repair-needed headers describe the old state.

---

## KDG audit display composition defined; owner repair next — 2026-10-27

Read the [KDG composition contract](audit-display-composition.md) and updated
[BMAD spec](../../../_bmad-output/specs/spec-kdg-historical-actor-display/SPEC.md).
The design keeps the audit page unchanged, adds a closed label-status union, caps
the aggregate at321 KiB, selects only authorized page actors, releases business
connections before Identity, and rechecks current read.all after label lookup.
One original ten-second budget and later client publication fences remain binding.

Next repair the Identity owner cancellation-diagnostic path before consumer code.
An actual synthetic ASGI diagnostic on Python3.15.0 cancelled a lookup and failed
reader cleanup: one loop diagnostic received the synthetic private exception message.
Safe source/results: `/tmp/kdg-actor-composition-diagnostic-yeqc5h4s/`. No raw
diagnostic or real secret was printed. Earlier81 passing tests did not prove this
combined case; the earlier result is retained with an explicit owner correction.

Use BMAD Build: add the failing HTTP cancellation/cleanup-exception regression,
shield a private non-raising reader outcome, preserve awaited cancellation/deadline
ownership, then qualify/review before consuming implementation. No silent global
logging suppression, detached reader or credential/schema change. After repair,
select the backend-only synthetic KC matrix; inert web consumption follows separately.

This pass changed documents only and ran one targeted synthetic diagnostic. No
existing runtime suites were rerun, no runtime code/resources/dependencies changed.
Active startup, real accounts/services, native DB/grants/migrations, UI/editor/Leave,
deployment/production/pilot/push and cleanup remain excluded. The prohibited fixture
was not accessed. Prior handoff bytes follow intact.

---

## Completed isolated Identity actor display HTTP candidate — 2026-10-27

The [Identity owner candidate](../../../services/access/HISTORICAL-ACTOR-DISPLAY.md)
is implemented and reviewed: actual POST404 acceptance RED, 81 focused tests,
127 affected HTTP tests, isolated exporter/generator freshness and strictTS7.0.2 pass.
Three independent review layers completed; one verification gap was addressed with
a cleanup-deadline regression. No open finding or new deferral. Exact commands,
source/log custody and limits: [owner evidence](../../../services/access/HISTORICAL_ACTOR_DISPLAY_EVIDENCE.md).

The factory remains isolated and unmounted with explicit configuration and injected
read-only rows. No active Access app/client/schema, native DB/grants/migrations,
real credentials, KDG UI/session/startup or resource lifecycle changed. Nine protected
active/dependency files remain unchanged; concurrent work and prior evidence remain.

Next close the KDG composition contract: authorized record/page actor selection,
combined DTO and byte bound, shared deadline, response validation and late-publication
fences. Then select one bounded synthetic consumer. Native projection/retention,
real authority and release remain separately gated. Full Story3.1 is not complete.
All historical scope exclusions remain binding; historical handoff bytes follow intact.

---

## Historical actor display owner readiness closed — 2026-10-27

The user's “next” agrees the preceding contract defaults. The [Identity owner contract](../../../services/access/HISTORICAL-ACTOR-DISPLAY.md#exact-credential-policy)
now specifies dedicated active/previous keys, fixed-org policy, rotation design and
an injected read-only projection; future native function/role design is explicit.
The [BMAD spec](../../../_bmad-output/specs/spec-kdg-historical-actor-display/SPEC.md)
selects one isolated synthetic owner HTTP candidate with HTTP acceptance RED first.

Next implement that candidate through BMAD: HD-1–HD-5 and owner HD-7, candidate-only
OpenAPI/types, no active Access app/export changes and no SQL adapter or grants.
KDG composition/HD-6, native proof, real credentials and runtime activation remain
separate. No previous batch is reopened. All prior scope exclusions remain binding.
This pass changed documents only; no runtime tests, dependencies or resources changed.
Historical handoff bytes remain preserved below.

---

## Historical actor display contract drafted — 2026-10-27

The next prerequisite now has a concrete [Identity-owned candidate contract](../../../services/access/HISTORICAL-ACTOR-DISPLAY.md)
and a [BMAD planning spec](../../../_bmad-output/specs/spec-kdg-historical-actor-display/SPEC.md).
Current retained names, trusted KDG server selection, closed bounded lookup and safe
missing/outage behavior are proposed; HD-1–HD-7 define future acceptance proof.
No resolver, generated types or named consumer is implemented or qualified.

Next resolve the candidate's explicit readiness items: ratify label/fallback and
service trust/selection semantics, wire bounds, exact credential configuration and
restricted Identity projection. Then select one synthetic owner delivery with RED
first; KDG composition needs its own complete DTO contract. No fourth delivery or
full Story 3.1 readiness follows. All exclusions in the prior handoff remain binding.
Documentation checks only; concurrent changes and all historical text are preserved.

---

## Next prerequisite assessed — 2026-10-27

Read [the current readiness assessment](admin-next-readiness.md), based on Git
`29763767fc3bb2895fea2500283759975f826d81`. No fourth ready implementation was
established within the current scope. The concrete next proposal is Identity-owned
historical actor display contract planning with the KDG audit consumer, before code.
No runtime tests, service activation or resource operations ran in this assessment;
concurrent work and all prior evidence remain preserved. Existing exclusions below
remain binding. The completed batch handoff follows unchanged.

---

## Fresh-session handoff — administrator request batch complete, 2026-10-27

Three deliveries are committed: inert administrator edit-context, explicit conditional PUT and original edit recovery GET. The recovery delivery is `6d9ad0228310981ac26de58e9de17fdbb2d76ca8`; all delivery revisions, evidence and ownership are in the [concise checkpoint](admin-request-batch-checkpoint.md). Batch limit reached; no additional ready implementation is established here.

Verification:220 new focused tests, strict TS7.0.2 and nine independent review layers pass; no supported findings, verification gaps or new deferrals. Affected synthetic backend/HTTP/client checks pass, prior successful proof sources match current files, and five scaffold parities freshly pass. Read [context](ADMIN_EDIT_CONTEXT_ADAPTER_EVIDENCE.md), [PUT](ADMIN_EDIT_ADAPTER_EVIDENCE.md) and [recovery](ADMIN_RECOVERY_ADAPTER_EVIDENCE.md) evidence for exact commands, retained RED/GREEN capsules/logs and limits. Existing historical deferrals remain in their owner records.

Fresh-session start:

1. Read apps/kdg-capture/AGENTS.md, this header, checkpoint, current contracts and the three done specs linked by evidence. Recheck current full Git revision/status and actual sources; preserve concurrent work. No unfinished item remains from this batch.
2. Assess the next bounded synthetic consumer against current owner readiness before code. Historical actor labels still lack their separate Identity HTTP contract; current-account/assignment-target names are insufficient. Do not infer another ready consumer or full Story3.1/3.2 completion. Mounted portal/session/conflict/device, real authority and release remain gated.

All current exclusions remain: no UI/editor/Leave, Auth/session/startup/browser/queue/worker integration or activation, real services/accounts, native database/Docker, provisioning/migrations/privilege expansion, dependencies, deployment/production/pilot/push or cleanup. Retain TS7.0.2, concurrent/historical work and all preexisting resources; fingerprints/HMAC deferred. Never read/run/copy/hash migrations/tests/schema_fixture.py.

Fixture state: synthetic owner HTTP fixtures stopped normally; retained source capsules/logs/results are referenced by machine evidence. No Docker/native or resource lifecycle operation ran. Original implementation bytes and historical document text remain preserved. Context headroom/model usage are unknown; this handoff deliberately selects a fresh session. Historical handoffs follow unchanged.

---

## Completed delivery — inert administrator history request adapter, 2026-10-27

The next ready Story 3.1 consumer returns one complete immutable organization page across
owners without mounting it. Read [adapter evidence](ADMIN_HISTORY_ADAPTER_EVIDENCE.md),
[current contract](contracts.md#inert-administrator-history-request-adapter--2026-10-27)
and [delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-admin-history-request-adapter.md).

Parent qualification passes 121 adapter tests, strict TypeScript 7.0.2,259 existing client
tests,114 affected backend tests, 37 synthetic HTTP checks, owner freshness and five
scaffold parities. Three independent review layers complete with no supported findings
or verification gaps; no new deferrals. Cursors bind current caller/org/read.all/dates/
limit; exact microsecond creation-time/ID order and short byte-limited continuation are
preserved. Original owners, complete definitions/answers and actual executors remain.
No Auth/UI/storage/startup wiring or complete Story 3.1 claim.

Next assess inert administrator edit-context or explicit edit/recovery request consumers
against existing current owner contracts. Historical actor labels still require their
separate Identity HTTP contract; current-account/assignment-target names are insufficient.
Full Story 3.1/3.2, portal/session/device, real authority and release gates remain open.

Continue authorized synthetic local/CI work without routine approval stops. Preserve
concurrent/historical work, retained Docker resources and TypeScript 7.0.2. No UI/editor/
Leave, real services/accounts, startup/browser/worker/queue activation, provisioning/
migrations/privilege expansion, dependencies, deployment/production/pilot/push or cleanup.
Fingerprints/HMAC deferred. Never read/run/copy/hash migrations/tests/schema_fixture.py.
Historical handoffs follow unchanged.

---

## Completed delivery — inert administrator detail request adapter, 2026-10-27

The next ready Story3.1 consumer returns a complete immutable original-definition
snapshot for a current online administrator across owners, without mounting it. Read
[adapter evidence](ADMIN_DETAIL_ADAPTER_EVIDENCE.md), [current contract](contracts.md#inert-administrator-detail-request-adapter--2026-10-27) and
[delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-admin-detail-request-adapter.md).

Parent qualification passes78 adapter tests, strict TypeScript7.0.2,108 existing
read/history and73 audit-adapter tests,76 affected backend tests,37 synthetic HTTP
checks and five scaffold parities. Three review layers complete with no supported findings or verification gaps. Request caller/
scope is pinned; original ownership and actual update provenance are preserved. No
reader echo or historical actor labels is invented. No Auth/UI/storage/startup wiring.

Next assess inert administrator history pagination or edit/recovery request consumers
against existing current owner contracts. Historical actor labels still need their
separate Identity HTTP contract; current-account/assignment-target names are insufficient.
Full Story3.1/3.2, portal/session/device, real authority and release gates remain open.

Continue authorized synthetic local/CI work without routine approval stops. Preserve
concurrent/historical work, retained Docker resources and TypeScript7.0.2. No UI/editor/
Leave, real services/accounts, startup/browser/worker/queue activation, provisioning/
migrations/privilege expansion, dependencies, deployment/production/pilot/push or cleanup.
Fingerprints/HMAC deferred. Never read/run/copy/hash migrations/tests/schema_fixture.py.
Historical handoffs follow unchanged.

---

## Completed delivery — inert online audit request adapter, 2026-10-27

The next ready synthetic Story 3.1 subset consumes the existing closed audit contract
without mounting it. Qualification passes 73 adapter tests, strict TypeScript 7.0.2,
108 existing client tests, 115 affected backend tests, 43 synthetic loopback checks and
five scaffold parities. Three review layers complete: one edge finding corrected, no new deferrals. Read [adapter evidence](AUDIT_ADAPTER_EVIDENCE.md),
[current contract](contracts.md#inert-online-audit-request-adapter--2026-10-27) and
[delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-audit-request-adapter.md).

Caller/scope/cursor/provenance and 64 KiB response validation, immutable metadata and
bounded cancellation/publication are implemented. No Auth entry/UI/storage/startup wiring.
All 558 prior KDG/dependency bytes stay unchanged; live concurrent Access test changes
remain untouched. No Docker/native database/resource lifecycle operation ran.

Next assess inert administrator detail/history or edit/recovery request consumers against
current owner contracts. Historical actor labels require their separate Identity HTTP
contract; do not infer it from current-account/assignment-target names. Full Story 3.1/3.2,
portal/session/device, real authority and release gates remain open.

Continue authorized synthetic local/CI work without routine approval stops. No UI/editor/
Leave, real accounts/services, startup/browser/worker/queue activation, provisioning/
migrations/privilege expansion, dependencies, deployment/production/pilot/push or cleanup.
Preserve concurrent/historical work, retained Docker resources and TypeScript 7.0.2;
fingerprints/HMAC deferred. Never read/run/copy/hash migrations/tests/schema_fixture.py.
Historical handoffs follow unchanged.

---

## Completed delivery — native administrator history qualification, 2026-10-27

The approved native list/pagination proof is complete:31 PostgreSQL cases,173 affected
tests (17 new) and five scaffold code/test parities pass. Three review layers complete:
eight individual findings addressed in seven groups,three low refinements rejected,
no new deferrals. Read [native history evidence](NATIVE_ADMIN_HISTORY_EVIDENCE.md),
[current contracts](contracts.md#native-administrator-history-qualification--2026-10-27)
and [delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-native-admin-history.md).

Actual restricted read-only SQL proves two-owner lists, inclusive dates, genuine
server-stamped creation-time ties and exact descending creation/ID keyset traversal.
Current authority and caller/org/date/limit/own-all cursor bindings are verified.
Complete business rows remain unchanged after every read; all candidate connections
closed. Access/account/actor evidence remains synthetic. No application/schema/type
change was needed. Both journaled native attempts/datasets/source capsules are retained.
Final counts:parents17 each/captures50/history80/outcomes86. Prior rows, applied0002
provenance, restricted identities, sentinel, network/volume and four initially running
containers remain preserved; no lifecycle call ran.

Continue ready authorized synthetic local/CI work without routine approval stops.
Native administrator backend Save/recovery and list pagination evidence now exist;
full Story3.1/3.2 still need portal/session/device and real authority/release evidence.
No UI/editor/Leave, real accounts/services, startup/browser/worker/queue activation,
provisioning/migrations/privilege expansion/cleanup, dependencies or deployment/production/
pilot/push. Preserve concurrent/historical work/resources and TypeScript7.0.2;
fingerprints/HMAC deferred. Never read/run/copy/hash migrations/tests/schema_fixture.py.
Scribeswell should use its own isolated fixture on different ports;55491/55492 were
unoccupied when checked (recheck before binding). KDG retains55481/55482 unchanged.
Historical handoffs follow unchanged.

---

## Completed delivery — native administrator API qualification, 2026-10-27

The user approved retained synthetic PostgreSQL qualification. It is complete: 38 native
cases, 83 focused helper tests (27 new), five scaffold parity checks and three review
layers pass. Six review corrections addressed, one false claim and three low-value
additions rejected; no new deferrals. Read [native evidence](NATIVE_ADMIN_API_EVIDENCE.md),
[current contracts](contracts.md#native-administrator-savereadrecovery-qualification--2026-10-27)
and [delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-native-admin-api.md).

Actual restricted SQL verifies both owner/admin edit orderings, stale unchanged-value
conflict, private/no-op receipt recovery, real rollback and current detail/context/audit.
Access/account/actor evidence is synthetic; no application/schema change was required.
The initial nested-loop harness failure was independently reconciled and retained,
then corrected; both passing attempts and their source capsules/datasets remain.
Final counts: parents 11 each, captures 20, history 50, outcomes 56. Prior rows, sentinel,
applied 0002 provenance and three restricted identities remain unchanged. All four
containers were initially running and remain running; no lifecycle calls ran. Candidate
connections closed. Run/database/network/volume custody remains the recorded fixture.

Continue ready authorized synthetic local/CI implementation without routine approval
stops. Full administrator UI/session/device and history-list pagination native evidence,
real Identity/Access and release activation remain open; this does not qualify Story 3.1/
3.2 in full. No preparers, migrations/promotion, provisioning, privilege expansion,
cleanup/reset, real accounts, UI/editor/Leave, startup/browser/queue/worker activation,
production/deployment/pilot, installs/dependency changes or push. Preserve concurrent
work, historical evidence/resources and TypeScript 7.0.2. Fingerprints/HMAC deferred.
Never read/run/copy/hash migrations/tests/schema_fixture.py. Historical handoffs follow
unchanged; the earlier no-native exclusion was superseded only for this completed slice.

---

## Completed delivery — administrator conditional edit/recovery, 2026-10-27

Baseline is 3db852ec451982fcc7edd6895c8f867598c0bb6e. The administrator context
slice is complete. Current work adds inert all-edit PUT and current read.all-only
original-operation recovery, retaining actual executor/private receipts and original
owner/version facts. Read [write evidence](ONLINE_ADMIN_EDIT_EVIDENCE.md),
[current contracts](contracts.md#online-administrator-conditional-edit-and-recovery-candidate--2026-10-27)
and [delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-online-admin-edit.md).
Actual missing-route PUT405 RED is retained. Final qualification and review pass:
185 focused tests,60 actual loopback checks, contracts/types and five scaffold parities.
Twelve findings addressed, one false claim rejected, no new deferrals. This is the API portion of Story 3.2,
with no mounted portal/in-memory comparison/device or native SQL/RLS/driver claim.
Continue ready authorized synthetic local/CI work without routine approval stops.
Preserve concurrent changes, historical evidence/resources and TypeScript 7.0.2.
No UI/editor/Leave, active startup/cache/sender/queue/worker integration, real accounts/
services, native PostgreSQL/Docker, provisioning/migration execution, installs/dependency
changes, deployment/production/pilot/push or cleanup. Fingerprints/HMAC remain deferred.
Never read/run/copy/hash the prohibited preexisting untracked migration fixture.
Historical handoffs follow unchanged.

---

Ready E3 backend Save/recovery scope is implemented. Native SQL/RLS/driver qualification,
mounted portal/session/in-memory conflict UI/device evidence and historical actor display
remain open. Those require their own authorized scope/Identity HTTP contract; do not
silently activate startup, broaden permissions or treat synthetic storage as native proof.
No routine approval stop was added. Historical handoffs remain unchanged below.

## Completed delivery — online administrator edit-context read, 2026-10-26

Baseline is 5b2d5097d29ef806d12ecd1b4213c182920ab188. The bounded audit metadata slice
is complete. Current work implements only the read-only Story3.2 original-version
administrator context, requiring current read.all AND edit.all and matching verified
account/actor/membership before checkout. No new write, conflict, recovery or offline
authority. Read [context evidence](ONLINE_ADMIN_EDIT_CONTEXT_EVIDENCE.md) and the
[delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-online-admin-edit-context.md).
Actual missing-route loopback RED and normal shutdown are retained; final qualification and independent review pass: 92 focused tests, 52 loopback checks,
contracts/types and five scaffold parities. One pre-existing low custom test-transport
ownership issue is deferred. Full Story3.1/3.2, native permissions,
actor names and activation remain outstanding.
Continue ready authorized synthetic local/CI work without routine approval stops.
Preserve concurrent changes, historical evidence/resources and TypeScript 7.0.2. No
UI/editor/Leave, active startup/browser/sender/queue/worker integration, real accounts/
services, native PostgreSQL/Docker, provisioning/migration execution, installs/dependency
changes, deployment/production/pilot or cleanup. Fingerprints/HMAC remain deferred.
Never read/run/copy/hash the prohibited preexisting untracked migration fixture.
Historical handoffs follow unchanged.

---

Next investigate the current-authority all-edit PUT and original-operation recovery
contracts under the existing release/lifecycle safeguards; no write authority is granted
by this read context.

## Current delivery — completed bounded online audit metadata, 2026-10-26

Baseline is b3e79e9d9a8d2510c9703b28c311addbcaa940a0. Organization-wide history/detail
reads are complete. The inert record-owned event metadata API is implemented
under current read.all, with stable durable actor IDs, numeric revision navigation,
private/no-store errors and existing deadlines. No schema change or name-resolution
contract is implied; historical actor display and full Story 3.1 remain outstanding.
Read [audit evidence](ONLINE_AUDIT_READ_EVIDENCE.md) and the
[delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-online-audit-read.md).
Continue ready authorized synthetic local/CI work without routine approval stops.
Preserve concurrent changes, all historical evidence/resources and TypeScript 7.0.2.
No UI/editor/Leave, active startup/browser/sender/queue/worker integration, real accounts/
services, native PostgreSQL/Docker, provisioning/migration execution, deployment,
production/pilot or cleanup. Fingerprints/HMAC remain deferred. Never read/run/copy/hash
the prohibited preexisting untracked migration fixture. Historical handoffs follow unchanged.

Final ten-command qualification passes: 115 focused tests (29 new audit tests),
43 actual HTTP checks, export/client/type freshness and all five scaffold parities.
All 277 earlier implementation sources and 185 protected files remain unchanged;
21 prior HTTP/browser/store proofs are reused with full source-bound evidence.
Independent review addressed ten findings and rejected two suggestions; none newly
deferred. Next assess the approved online all-edit API/context/recovery contracts
or the Identity-owned historical actor-label contract against actual owner readiness.
Do not infer full Story 3.1 completion, named audit presentation or activation.

---

## Current delivery — completed online organization read API, 2026-10-26

Read [online read evidence](ONLINE_ADMIN_READ_EVIDENCE.md) and the
[delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-online-admin-read.md).
Baseline is 328049f1ac6e67df74c6a88a2ef139849c25df03. The inert Story 3.1 history/detail
API subset is implemented under exact current capture.read.all, separate from own-only
routes and offline observations. Final 33-command qualification passes: 377 synthetic
backend tests, 37 actual HTTP checks, 127 direct client tests, eight affected HTTP proofs,
eight export/eight generated-client checks, strict TypeScript 7.0.2 and five scaffold
parities. Twelve unchanged complete-source browser/store proofs are reused.
Independent review: seven fixes, three low refinements rejected, one native SQL
qualification deferred before activation. Detail CPU work follows commit; test-only
phase timing is characterized and corrected without changing application deadlines.
No schema change, actor names, audit endpoint, portal, full Story 3.1 or activation claim.
Continue ready authorized synthetic local/CI work without routine stops. Next assess
record-owned bounded online audit DTO/cursor/actor-display closure against approved
Story 3.1 before implementation; do not infer unresolved contracts or full-story readiness.
Preserve concurrent work, historical evidence/resources and TypeScript 7.0.2. No UI/editor/
Leave, active startup/browser/worker/sender/queue integration, real accounts/Auth/Access,
native PostgreSQL/Docker, provisioning/migrations, deployment/production/pilot or cleanup.
Fingerprints/HMAC remain deferred. Never read/run/copy/hash the prohibited preexisting
untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — completed retained-proposal persistence decisions, 2026-10-26

Read [retained-proposal evidence](RETAINED_PROPOSAL_RESOLUTION_EVIDENCE.md) and the
[delivery spec](../../../_bmad-output/implementation-artifacts/spec-kdg-retained-proposal-resolution.md).
Baseline is cd41aea6b72593c9352e3cd67845df7e2fdce70f. Implementation and qualification pass for confirmed v2 edit409, active unprepared stale branches and explicit paused
re-review. Final26-command qualification executes fresh and passes (687 focused/70 HTTP,3 creates/6 edits,
all24 prior commands and five scaffold parities). A characterized create-proof timing
correction preserves original outcomes;220 checks pass. Independent review completes:13 findings addressed, one low-impact refinement rejected,
none deferred. Earlier decisions/dispositions remain recoverable; no full Story2.3 or activation/release completion is claimed.
Remaining Story2.3 work includes mounted comparison/confirmation/accessibility;
Story2.4 requires integrated mounted and installed-phone proof. Those are not completed
by these persistence checks. Story3.1 additionally needs its stated online context,
actor-display and bounded audit DTO closure before implementation; do not infer those
from this slice. Continue ready authorized synthetic local/CI work without routine approval stops. Preserve
concurrent work, all historical evidence/resources and TS7.0.2. No UI/editor/Leave,
activation, real accounts/Auth/Access, native PostgreSQL/Docker, provisioning/migrations,
deployment/production/pilot or cleanup. Fingerprints/HMAC remain deferred; never
read/run/copy/hash the preexisting untracked migration fixture.
Historical handoffs follow unchanged.

---

## Current delivery — same-phone local conflict choices, 2026-10-26

Read [local conflict evidence](LOCAL_CONFLICT_RESOLUTION_EVIDENCE.md) and current
[contracts](contracts.md). Pure-store methods review actual chosen saved state and
adopt it or save a fresh ordered replacement, retaining original create/proposal bytes.
Known create rejection does not veto historical editing. Actual synchronized baseline
wins over retained original-create evidence; exact recovery permits legitimate receipt,
server-resolution and reference-label progress. No new endpoint/coordinator/startup.
Final24-command qualification passes after acceptance audit and independent review:883
focused checks,71 actual synthetic HTTP checks, all22 previous affected jobs and five
scaffold parities. All13 findings addressed; none deferred. Original review expiry,
selected-action recovery and valid action-count limits are proved. No complete
Story2.3 or release readiness claim.

Continue ready authorized work without routine next/approval stops. Next extend actual
server-conflict review to confirmed v2 pending-create actions and unprepared active heads
made stale by server progress, then explicit re-review of paused descendants. Reuse
current read/edit-context/PUT/receipts, preserve original bytes and actual predecessors.
Synthetic local/CI only: no UI/editor/Leave, active sender/claims/scheduling/queue/browser/
service-worker/startup activation, real accounts/Auth/Access, native PostgreSQL/Docker,
provisioning/migrations, deployment/production/pilot or cleanup. Preserve concurrent
work, historical evidence/resources and TS7.0.2. Fingerprints/HMAC remain deferred.
Never read/run/copy/hash the preexisting untracked migration fixture.
Historical handoffs follow unchanged.

---

## Current delivery — explicit confirmed-server conflict decisions, 2026-10-26

Read [conflict-resolution evidence](CONFLICT_RESOLUTION_EVIDENCE.md), its
[machine record](evidence/conflict-resolution-20261026.json) and current [contracts](contracts.md).
Unmounted review/decision consumers support use-current under own-read and a new
reviewed replacement through existing conditional edit delivery. Original proposals,
commands and descendants remain retained; dispositions and decisions commit together.
Final qualification passes22 source-bound commands (282 focused/77 actual HTTP
checks and all20 previous regression/parity commands). Two review rounds complete:
21 findings addressed, five rejected with evidence, none deferred.
Committed decisions recover under own-read before fresh write checks, including after
server progress/edit denial; actual revoked edit authority refuses new replacements.
Local schema4 remains isolated; coordinated browser update/recovery proof is required
before activation. No complete Story2.3 or release readiness is claimed.

Continue ready authorized work without routine next/approval stops. Next extend explicit
conflict decisions to same-phone unprepared and pending-create proposals, preserving
original create bytes and actual receipt predecessors. Synthetic local/CI only:
no UI/editor/Leave, active sender/queue/claims/scheduling/browser/service-worker/default-
startup, real accounts/Auth/Access, native PostgreSQL/Docker, provisioning/migrations,
deployment/production/pilot or cleanup. Preserve historical evidence, concurrent work/
resources and TS7.0.2. Fingerprints/HMAC remain deferred. Never read/run/copy/hash the
preexisting untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — pending-create local edits, 2026-10-26

Read [pending-create edit evidence](PENDING_CREATE_EDIT_EVIDENCE.md), its
[machine record](evidence/pending-create-edit-20261026.json) and current [contracts](contracts.md).
The unmounted store saves separate local edits before creation synchronizes and derives
expected revisions only from matching actual predecessor receipts. Original create
bytes and local content remain unchanged. No server baseline/revision/audit is invented.
Final20 source-bound commands pass:216 focused checks,47 actual synthetic HTTP
groups, all existing affected suites and five scaffold parities. All13 review findings
addressed, no deferrals. Do not claim complete Story2.2 or release readiness.
Next implement the isolated explicit own-conflict resolution persistence consumer under
approved Story2.3: use-current or a reviewed replacement, retained proposals and paused
descendants; reuse current read/edit-context/PUT/recovery, no new conflict service.

Continue ready authorized work without routine next/approval stops. Preserve historical
evidence, concurrent work/resources and TypeScript7.0.2. Synthetic local/CI only:
no UI/editor/Leave, active sender/queue/claims/scheduling/browser/service-worker/default-
startup, real accounts/Auth/Access, native PostgreSQL/Docker, provisioning/migrations,
deployment/production/pilot or cleanup. Fingerprints/HMAC remain deferred. Never
read/run/copy/hash the preexisting untracked migration fixture.
Historical handoffs follow unchanged.

---

## Current delivery — explicit saved-create delivery/recovery, 2026-10-26

Read [create delivery evidence](CREATE_DELIVERY_EVIDENCE.md), its
[machine record](evidence/create-delivery-20261026.json) and current [contracts](contracts.md).
The unmounted consumer performs original-operation recovery before at most one exact
POST, retains matching receipt and imports authorized current readback. Later server
revision and newer local edit coexist with original create receipt revision1. Prior
eligibility supports ordinary child inactivity. No sender/UI/startup is activated.
Final qualification passes18 affected jobs:219 focused delivery checks,40 integrated
HTTP/Auth/IDB groups,127 direct entry consumers, existing storage/Auth/setup regression
and five scaffold parities. All13 review findings addressed, no deferrals. This does
not claim complete Story1.6/2.2 or sender readiness.

Continue ready authorized work without routine next/approval stops. Next consume
pending-create own-edit Save under exact setup edit observations, using the actual
create receipt predecessor before edit materialization. Preserve original create
bytes, reviewed content and later local actions; never guess server revision.
Synthetic local/CI only: no UI/editor/Leave, active sender/queue/browser/service-worker/
default-startup, real accounts/Auth/Access, native PostgreSQL/Docker work, provisioning/
migration execution, deployment/production/pilot or cleanup. Preserve concurrent
changes, historical evidence/resources and TypeScript7.0.2. Fingerprints/HMAC remain
deferred. Never read/run/copy/hash the preexisting untracked migration fixture.
Historical handoffs follow unchanged.

---

## Current delivery — atomic local create Save, 2026-10-26

Read [local create Save evidence](LOCAL_CREATE_SAVE_EVIDENCE.md), its
[machine record](evidence/local-create-save-20261026.json) and current [contracts](contracts.md).
The isolated schema3 store now imports exact setup with before-request durable ordering,
pins original create context and atomically saves completed local capture/immutable
create action. Reopen and exact retry retain one original attempt. Local content has
no fabricated server baseline, revision/audit or Synced state. No UI/sender/startup
is activated. Qualification passes15 affected jobs, including141 real IDB checks,
18 actual synthetic HTTP/Auth/IDB integration groups, existing storage/Auth regressions
and five scaffold parities. Two review rounds complete;24 findings addressed, three rejected with evidence,
no new deferrals.

Continue ready authorized implementation without routine next/approval stops. Next
consume saved creates through explicit receipt recovery/delivery and exact authorized
readback, then add pending-create own-edit Save using that real predecessor contract.
Preserve immutable create bytes and never guess a server revision. Consult approved
Story1.6/2.2 first.
Synthetic local/CI only: no editor/Leave, active sender/queue/browser/service-worker/
default-startup, real accounts/Auth/Access, native PostgreSQL/Docker work, provisioning/
migrations, deployment/production/pilot or cleanup. Preserve concurrent changes,
historical evidence/resources and TypeScript7.0.2. Fingerprints/HMAC remain deferred.
Never read/run/copy/hash the preexisting untracked migration fixture. Earlier handoffs
follow unchanged.

---

## Current delivery — protected setup contract/consumer, 2026-10-26

Read [setup evidence](PROVISION_CONTRACT_EVIDENCE.md), its
[machine record](evidence/provision-contract-20261026.json) and current [contracts](contracts.md).
Unmounted GET `/api/v1/provision` independently verifies own-read/edit/create-all/
create-assigned and returns exact observations, configured latest questionnaire and
bounded eligible children with committed opaque references. The strict generated
contract and explicit Auth consumer preserve scope, deadlines and safe failure states.
No setup/local capture persistence, installed PWA, sender or startup is activated.

Final37 jobs pass:87 setup-client,29 setup-backend and18 integrated setup HTTP groups;
73 delivery/29 delivery HTTP,103 reconciliation,92 Save,61 history,575 existing clients,
127 direct tests, four guards and16 existing loopback groups. Eight strict TS7.0.2
configurations, fourteen schema/client freshness checks and five scaffold parities pass.
Prior313 backend proof reused with77 unchanged sources. Review: seven addressed,
four rejected, two native findings grouped into one pre-activation follow-up.
Three existing deadline fixtures now use controlled timing without changing production
budgets; all expected results remain. Historical failures and evidence are retained.

Continue authorized KDG work without routine next/approval stops. The next consumer
can add atomic completed pending-create persistence and definition/setup import, then
pending-create edits waiting on the original create receipt. Consume the actual setup
contract; never fabricate server revisions/audit or infer edit/create rights.
Native issuance privileges/rollback/latest-version SQL/load and controlled narrow
eligibility INSERT authorization remain release prerequisites, recorded in deferred work.
Broader Story1.4 installation/device/readiness gates remain; no full-story completion.

Synthetic local/CI only: no UI/editor/Leave, active sender/queue/browser/service-worker/
default-startup, real accounts/Auth/Access, actual PostgreSQL/native-driver/Docker work,
provisioning/migration execution, deployment/production/pilot or cleanup. Preserve
concurrent changes, historical evidence/resources and approved dependencies including
TypeScript7.0.2. Fingerprints/HMAC remain deferred. Never read/run/copy/hash the
preexisting untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — explicit saved-edit delivery/recovery, 2026-10-26

Read [delivery evidence](EDIT_DELIVERY_EVIDENCE.md), its
[machine record](evidence/edit-delivery-20261026.json) and current [contracts](contracts.md).
The unmounted Auth consumer recovers the original operation before at most one exact
PUT, durably consumes receipt/conflict and imports current own-detail under one lease
and total deadline. Retained recovery remains possible after edit-only denial/expiry.
Unknown outcomes keep original bytes/IDs; receipt acknowledgement does not claim newer
local input Synced. Confirmed PUT denial latches editing before a bounded read probe.

Final32 jobs pass:73 delivery and29 integrated HTTP checks;103 reconciliation,
92 Save,61 history,575 compiled clients,127 direct tests, four guards and16 existing
loopback groups. Seven strict TS7.0.2 configurations, twelve schema/client freshness
checks and five scaffold parities pass. Prior313 backend proof reused with77 unchanged
source hashes. Review: seven findings addressed, two rejected, no new deferrals.
Actual synthetic API cases include committed response loss without repeat PUT, server
edit/read denial and conflict. No sender/UI/startup/automatic retry is activated.

Continue authorized implementation without routine next/approval stops. Remaining
Story2.2 work includes pending-create persistence/setup edit observations, then durable
sender claims and other approved delivery prerequisites; recheck product contracts
before selecting the next coherent piece. This feature is an explicit consumer,
not full end-to-end editing or automatic synchronization.
Synthetic local/CI only: no UI/editor/Leave, active sender/queue/browser/service-worker/
default-startup activation, real accounts/Auth/Access, actual PostgreSQL/native-driver/
Docker qualification, provisioning/migrations, deployment/production/pilot or cleanup.
Preserve concurrent changes, historical evidence/resources and approved dependencies
including TypeScript7.0.2. Fingerprints/HMAC remain deferred. Never read/run/copy/hash
the preexisting untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — ordered local edit reconciliation, 2026-10-26

Read [reconciliation evidence](EDIT_RECONCILIATION_EVIDENCE.md), its
[machine record](evidence/edit-reconciliation-20261026.json) and current [contracts](contracts.md).
The isolated store freezes eligible server-backed edit commands before return,
consumes exact receipts/conflicts, and confirms only receipt-bound authorized
readback. Parent receipts determine successor revision. Late acknowledgements preserve
newer saved work; known unrelated progress/conflicts do not rebase or replay descendants.
No sender, claim or automatic retry is activated.

Final30 source-bound jobs pass: 103 reconciliation,92 Save,61 history checks,
575 compiled client and127 direct tests, four guards and16 loopback groups; six
strict TS7.0.2 adapter configurations, twelve schema/client freshness checks and
five scaffold parities pass. Prior313 backend proof reused with77 unchanged backend
source hashes. Review: nine addressed, one complexity proposal rejected, none deferred.
Three isolated custody canaries also qualify failed exit status on source drift.

Continue authorized KDG work without routine next/approval stops. Remaining Story2.2
consumers include actual bounded delivery/recovery coordination and pending-create
persistence/setup edit observations; do not claim end-to-end editing or sender leases.
Recheck approved contracts before selecting the next coherent consumer.
Synthetic local/CI only: no UI/editor/Leave, sender/queue/browser/service-worker/
default-startup activation, real accounts/Auth/Access, PostgreSQL/native-driver/Docker
qualification, provisioning/migrations, deployment/production/pilot or cleanup.
Preserve concurrent work, historical evidence/resources and dependencies including
TypeScript7.0.2. Fingerprints/HMAC stay deferred. Never read/run/copy the preexisting
untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — local explicit edit Save, 2026-10-26

Read [local edit Save evidence](LOCAL_EDIT_SAVE_EVIDENCE.md), its
[machine record](evidence/local-edit-save-20261026.json) and current [contracts](contracts.md).
The isolated schema-v2 store now imports exact edit-context, issues pinned reviewed
tokens and atomically saves completed own-edit overlays/actions. Stable action IDs,
predecessors, retained attention proposals and bounded action reads are implemented.
Independent edit denial preserves read access; fresh restoration repairs durable/
process generations without reviving old tokens. Completion-boundary failure can
retain work, so recovery uses the original action identity. No sender/UI is activated.

Final29 source-bound jobs pass: 92 local Save,61 history,575 compiled client,
127 direct tests, four guards and16 loopback groups; six strict TS7.0.2 adapter
configurations, twelve schema/client freshness checks and five scaffold parities pass.
The prior313 backend proof is reused with unchanged backend source hashes. Review:
23 findings addressed, two rejected with evidence, no new deferred work.

Continue authorized KDG implementation without routine next/approval stops. Remaining
Story2.2 work includes pending-create local persistence/setup edit observations and
ordered delivery/receipt reconciliation. Recheck the approved story and contracts
before selecting its next coherent consumer; do not claim end-to-end editing complete.
No UI/editor/Leave, service-worker/browser/queue/default-startup activation, real
accounts/Auth/Access, PostgreSQL/native-driver/Docker qualification, migrations/
provisioning, deployment/production/pilot or cleanup. Preserve concurrent work,
historical evidence/resources and dependencies including TypeScript7.0.2.
Fingerprints/HMAC remain deferred. Never read/run/copy the preexisting untracked
migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — protected own-edit context, 2026-10-26

Read [own-edit context evidence](OWN_EDIT_CONTEXT_EVIDENCE.md), its
[machine record](evidence/own-edit-context-20261026.json) and current [contracts](contracts.md).
Candidate GET /api/v1/captures/{capture_id}/edit-context checks current own-read and
own-edit independently before checkout, returning original-record detail and separate
exact seven-day observations. Generated schema/client, strict transport and Auth leases
are implemented. No write, local Save, observation persistence or activation occurs.

Final source-bound verification: 313 backend,127 direct, four guards,
16 loopback groups and 61 isolated Chromium IndexedDB checks pass,
alongside575 compiled Auth/client tests, six strict TS7.0.2 adapter configurations,
twelve schema/client freshness checks and five scaffold parities. Review: ten
addressed, two rejected with evidence, one actual PostgreSQL qualification group deferred.
The old edit timing-test scheduling correction and characterization limits are explicit.

Continue implementation without routine next/approval stops. Next approved Story2.2
consumer is isolated local explicit-Save persistence: pin reviewed base, atomically
retain completed saved overlay/action snapshots and predecessors, preserve conflicts
and exact own-edit evidence. Recheck contracts before choosing its scope; no UI,
unfinished-input autosave or queue activation is implied.

Synthetic local/CI only. No UI/editor/Leave, service worker/browser/queue/default-startup
activation, real accounts/Auth/Access, PostgreSQL/native-driver/Docker qualification,
migrations/provisioning, deployment/production/pilot or cleanup. Preserve concurrent
work, historical evidence/resources and dependencies including TypeScript7.0.2.
Fingerprints/HMAC remain deferred. Never read/run/copy the preexisting untracked
migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — atomic offline own-history consumption, 2026-10-26

Read [offline history evidence](OFFLINE_HISTORY_EVIDENCE.md), its
[machine record](evidence/offline-history-20261026.json) and current [contracts](contracts.md).
Successful history pages now carry exact Access-derived seven-day own-read evidence.
The isolated IndexedDB consumer atomically commits original definitions, server
baselines, page progress and observation while preserving pending-only captures,
local overlays, uncertain IDs and conflicts. Scoped durable generations, explicit
logout/denial locks and clock recovery protect reopening. Local reads are bounded.
The request/transaction primitives and generated tests are builder-owned and adopted
through sync-kdg-offline.mjs; domain cache policy stays in KDG.

Final checks: 277 backend, 475 compiled client, 127 direct, four fixture guards,
thirteen loopback groups and 61 isolated IndexedDB checks; all strict TS7.0.2,
schema/client freshness, five scaffold parities and ten owner/renderer tests pass.
Review: sixteen addressed, one low-complexity proposal rejected, no new deferred work.
The timing-test scheduling correction and all evidence limits are recorded explicitly.

Continue implementation across internal slices without routine next/approval stops.
Next missing API/persistence contract is own-edit context with separately verified
read/edit observations and original-record readback, followed by its local explicit-Save
consumer. Consult approved Story2.2 and current owner contracts; no UI is implied.
No UI/editor/Leave, service worker/browser/queue/default-startup activation, real
accounts/Access, PostgreSQL/native-driver/Docker qualification, migrations/provisioning,
deployment/production/pilot or cleanup. Preserve concurrent work, historical evidence,
resources and dependencies including TypeScript7.0.2. Fingerprints/HMAC stay deferred.
Never read/run/copy the preexisting untracked migration fixture. Earlier handoffs follow.

---

## Current delivery - protected own-history pages, 2026-10-26

Read [history-page evidence](OWN_HISTORY_PAGES_EVIDENCE.md), its
[machine record](evidence/own-history-pages-20261026.json) and current
[contracts](contracts.md). Candidate GET /api/v1/captures, generated history contract
and isolated one-page transport/Auth consumer return bounded own-history pages with
original definitions/current detail. Inclusive explicit dates, descending immutable
creation tuple, current per-page own-read and independent SQL scope/filter predicates
apply. Unsigned cursors navigate only; fingerprints/HMAC remain deferred. Row and 2 MiB
byte caps continue after the last included item without skipping the next row.

Source-bound coordinator checks pass 276 backend, 461 compiled Auth/client and 127 direct
cases, four fixture guards, thirteen loopback groups, five strict TS7.0.2 adapter configs,
ten schema/client freshness checks and four scaffold parities. Cancellation canaries
also fixed Python3.15 shield's raw-exception diagnostics through private redacted worker
outcomes while retaining exclusive ownership and safe errors. Review: ten addressed,
one rejected with evidence and one native qualification group deferred.

Continue authorized implementation without repeated next/approval stops. Next missing
consumer is separately scoped offline own-history page/definition merging and exact
own-read observation evidence; consult approved contracts before selecting the slice.
No UI/editor/Leave, browser/queue/default-startup activation, real accounts/Access,
actual DB/native/Docker qualification, migrations/provisioning, deployment/pilot/
production or cleanup. Preserve concurrent work, historical evidence/resources and
approved dependencies including TypeScript7.0.2. Never read/run/copy the preexisting
untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery - protected own-capture readback, 2026-10-26

Read [readback evidence](OWN_CAPTURE_READBACK_EVIDENCE.md), its
[machine record](evidence/own-capture-readback-20261026.json) and current
[contracts](contracts.md). Candidate GET /api/v1/captures/{capture_id}, generated
read contract and isolated transport/Auth consumer now return current original-owner
detail with the original questionnaire and stored provenance. Current own-read
precedes checkout; inactive/unassigned children remain readable with retained access.
Reading never acknowledges an uncertain write or renews write authority.

Synthetic loopback proves create/read/edit/read and original receipt recovery,
missing/foreign isolation, current denial and safe failures. Implementation focus:
41 focused backend, 52 transport and 20 Auth consumer cases pass. Final coordinator
verification passes 240 backend, 399 compiled Auth/client and 179 direct cases, all
contract/strict TypeScript 7.0.2 checks and four scaffold parity checks. Review: nine
addressed, one rejected with evidence, one native qualification prerequisite deferred.

Continue authorized implementation without repeated next/approval halts. Next missing
consumer: own-history list/pagination contract and synthetic API/client proof, then
its separately scoped offline cache integration. Recheck current contracts/evidence
before choosing that delivery; no activation is implied.

No editor/Leave, browser/queue/default-startup activation, real accounts/Access, native
qualification, Docker, provisioning/migrations, production/deployment/pilot or cleanup.
Preserve concurrent work, historical evidence/resources and approved dependencies.
Fingerprints/HMAC remain deferred. Never read/run/copy the preexisting untracked
migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — candidate persistence HTTP path, 2026-10-26

Read [path evidence](PERSISTENCE_HTTP_PATH_EVIDENCE.md), [machine record](evidence/persistence-http-path-20261026.json)
and current [contracts](contracts.md). Explicit candidate POST, generated create contract,
create transport and Auth consumer now join edit/recovery. Actual loopback HTTP exercises
all boundaries/business handlers with synthetic authority/storage. Seven requirement
groups pass, including original receipt recovery and a committed fresh release failure
recovered exactly once.21 HTTP/4 contract/90 create client,199 synthetic backend,
327 compiled Auth/client and124 direct regressions pass; strict TS7.0.2 and four scaffold
checks pass. Review completed: ten addressed, one rejected with evidence, none deferred. Three
process controls/two fixture guards pass. Current source-bound receipt is final.

Continuation policy: user authorizes implementing across internal slices without repeated
next/approval prompts. Keep BMAD, behavioral ATDD and focused TDD; stop only for a genuine
decision or permission gap. A prior small-slice label is not a new approval requirement.
Candidates remain unconnected until activation/release prerequisites are met; doubles do
not establish production readiness.

No editor/Leave, browser/queue/default-startup activation, real accounts/Access, native
qualification, Docker, provisioning/migrations, production/deployment/pilot or cleanup.
Preserve concurrent work, historical evidence/resources and dependencies including
TypeScript7.0.2. Fingerprints/HMAC remain deferred. Never read/run/copy the preexisting
untracked migration fixture. Historical handoffs follow unchanged.

---

## Current delivery — isolated own-edit Auth execution entry, 2026-10-26

Read [entry evidence](EDIT_ENTRY_EVIDENCE.md) and the [source-bound record](evidence/edit-entry-20261026.json).
`createEditEntry` now wraps the existing lifecycle and editCapture, hiding leases and
checking pinned account/org and freshness. The earlier 31 consumer/230 Auth results,
124 direct regressions, strict adapter types and parity checks are historical pre-review
observations. Post-review focused proof runs 38 cases with combined edit-entry-only and
acceptance-only flags, all passing with none skipped. Final root checks pass237 compiled
Auth cases,124 direct regressions, strict TypeScript7.0.2 and all four scaffold parity
checks. The legacy acceptance-only option also passes. Three review layers completed,
seven findings addressed and none deferred; see the [post-review record](evidence/edit-entry-post-review-20261026.json). Historical acceptance controls and exact source/log
capsules are retained under platform/deployment/.local/kdg-edit-entry-20261026.
No browser/editor/startup wiring or real Auth/Access/backend/native/release qualification
is included. Fixed-org and offline owner replacement remain host responsibilities;
results confer no future authority or rollback/absence claim. No neutral changes,
dependencies, generated edits, migrations, deployment or cleanup occurred. Fingerprints/
HMAC remain deferred.

Next bounded slice: synthetic loopback HTTP qualification of this isolated consumer and
the existing candidate edit API, with synthetic authority/storage and no browser/editor
or startup activation. Keep real Access, native contention/cancellation/TCP drain and
release safeguards separate. Use selected source capsules; never copy or read the forbidden
untracked migration fixture. Earlier handoff follows unchanged.

---

## Current delivery — unconnected own-edit request adapter, 2026-10-26

Read [adapter evidence](EDIT_ADAPTER_EVIDENCE.md), [source-bound record](evidence/edit-adapter-20261026.json)
and [contracts](contracts.md). `editCapture` now sends one pinned generated edit command
through the fixed own-API PUT. Only matching original operation/capture v1 receipts
acknowledge; safe typed409 conflicts expose current_revision without upstream content.
Serialized nested input/bearer/identity and caller-owned cancellation/generation fences
remain pinned. One monotonic deadline covers preflight through strict bounded response;
late/mismatched/cancelled/failing results preserve caller input and never assert rollback.

Post-review54 edit and41 recovery cases pass (95 across the two edited test files).
Companion recovery characterization and the small predicate-before-signal fix prevent
synchronous delegated callbacks from dispatching or publishing after cancellation.
Initial rejected edit leases skip payload traversal; direct undefined answer entries
refuse while omitted optional details remain valid. HTTP201/202 and concurrent operations
are covered. Synchronous JSON preflight cannot be preempted or heap-bounded; the byte
ceiling is checked after serialization and an elapsed deadline prevents transport.
Fresh reconstructed stub/deadline/status mutants retain exact sources and patches;
original logs/capsules remain historical. Root final verification passes124 affected
edit/recovery/entry tests, strict TypeScript7.0.2 edit/recovery configs and all three
scaffold parity checks. Three independent review layers completed; nine addressed, none deferred.
Backend/generated contracts, Auth/entry, shared UI/context/ADR and dependencies stay
unchanged. Evidence includes root verification and review triage; scoped local commit follows.

Future consuming work must bind this adapter to the existing Auth/entry execution lease,
without a second lifecycle. Browser/editor/queue and active API startup adoption remain
separate, as do real Identity/Access, native contention/cancellation/TCP drain and ADR-0020
release gates. No automatic retry/recovery, new identity, queue/store mutation or Synced
feedback is implemented. Cancellation after dispatch may still commit. No Docker/native,
Leave/editor, migration/provisioning, deployment/production/pilot or cleanup occurred.
Concurrent work, historical evidence/resources and approved dependencies are preserved;
fingerprints/HMAC remain deferred.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — reviewed native candidate own-edit HTTP, 2026-10-25

Read [native evidence](NATIVE_EDIT_HTTP_EVIDENCE.md), [source-bound record](evidence/native-edit-http-20261025.json)
and [contracts](contracts.md). The reviewed candidate PUT passes20 create/HTTP checks
against retained PostgreSQL with mocked Access,33 bound executed sources and complete
independent row verification. Exact permission sequences and committed-replay denial
for each capability pass before checkout. Original-account replay immediately after
foreign-account refusal reuses the same pool and preserves exact storage. Focused tests also prove safe execution
metadata retention when response JSON decoding fails. Native23514 verifies the uncommitted
outcome, fully rolls back, and original retry commits once; all3 application physical
connections are disposed. Totals16capture/36outcomes/32histories,parent8; all prior rows,
sentinel and ledger unchanged. SELECT-only pre/post pass. Exact run stopped normally;
no scoped containers running, original network/database volume retained.

18 focused tests within283 affected tests (13.302s), three scaffold parity checks pass.
Three review lenses: seven addressed, two rejected with evidence, none deferred. Original
32-source/17-case/13-focused/278-affected proof and first tests/record/review diff remain
retained as historical evidence. Body/API/schema/dependencies and scaffold/shared UI/
context/ADR unchanged; fingerprints/HMAC deferred. Concurrent work remains preserved.

Next bounded slice: build an unconnected own-edit request adapter consuming generated
edit types, typed safe conflict/current_revision metadata and original operation plus
capture-target receipt binding. Preserve input when receipts mismatch; return safe
results for a future caller. Keep browser/editor/queue/startup activation, real
Identity/Access, native contention/cancellation/TCP drain and ADR-0020 release gates
separate. No Leave/editor, real accounts/access, production/deployment/pilot,
migration/provisioning or cleanup. No active startup adoption.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — native candidate own-edit HTTP, 2026-10-25

Read [native evidence](NATIVE_EDIT_HTTP_EVIDENCE.md), [source-bound record](evidence/native-edit-http-20261025.json)
and [contracts](contracts.md). Actual candidate PUT, ordinary writer engine/pool and
stored-target replay pass retained PostgreSQL checks with mocked current Access.
Answers/date edits commit2/3; exact receipt-only no-op and original receipt replay at2
preserve current3. Safe stale/invalid/scope/admission refusals pass. Native23514 after
UPDATE/outcome rolls back fully; original retry commits4 once and duplicate replays it.
Every response releases its lease before a fresh restricted independent read; three
observed application physical connections are disposed. Exact totals15/31/28,parent7;
complete prior rows/sentinel/ledger preserved. SELECT-only pre/post pass unchanged.

13 focused tests within278 affected tests and three scaffold parity checks pass.
Executed sources/intent/report/log hashes are retained. Body/schema/API, dependencies,
scaffold/shared UI/context/ADR unchanged; fingerprints/HMAC deferred. Concurrent work,
historical evidence and retained resources preserved. Exact run stopped normally; no
scoped containers remain running, original network/database volume retained. Root owns
final review and commit.

Future consuming work must keep real Identity/Access, native contention/cancellation/
TCP drain, active API/browser/editor/queue/UI and ADR-0020 release gates explicit.
ASGI/mocked Access establish no native network or real authority claim. No Leave/editor,
real accounts/access, production/deployment/pilot, migration/provisioning or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — candidate own-edit HTTP and replay, 2026-10-25

Read [evidence](OWN_EDIT_HTTP_EVIDENCE.md), [record](evidence/own-edit-http-20261025.json)
and [current contracts](contracts.md). Explicit candidate PUT now requires both current
own-read/own-edit capabilities with matching account/actor/membership, before acquisition.
Fresh writes use the qualified body; duplicates authorize the stored target and return
the original receipt despite a different valid incoming path/body/revision. Fresh
conflicts expose only safe typed current_revision. One original deadline covers body,
Access, worker, SQL, commit and release; cancellation drains exclusive ownership.

46 focused tests within265 affected tests, three scaffold parity checks, candidate schema/
generated checks and TypeScript7.0.2 consuming tests pass. Offline export and generated
contracts remain separate from active API/client startup. Three review lenses completed:
ten findings addressed, one rejected with evidence, none deferred.
No Docker/native writes or dependency changes. Concurrent work, historical evidence and
resources preserved; fingerprints/HMAC deferred. Neutral helpers/scaffold unchanged;
KDG orchestration remains application-owned. Shared UI/context/ADR unchanged.

Next use bmad-help/bmad-build to qualify the actual candidate PUT orchestration and
stored-target replay against the retained synthetic PostgreSQL fixture. Earlier native
body qualification does not prove this boundary. Keep real Identity/Access, native
contention/cancellation/TCP drain, startup/editor/queue/UI and ADR-0020 release gates
separate. No Leave/editor, real accounts/access, production, provisioning, deployment,
pilot or cleanup. Skip routine approval halts within already authorized work.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — native own-edit body, 2026-10-25

Read [native evidence](NATIVE_OWN_EDIT_EVIDENCE.md), [source-bound record](evidence/native-own-edit-20261025.json)
and [contracts](contracts.md). The actual inert own-edit body now passes native restricted
PostgreSQL qualification: answers/date edits, exact receipt-only no-op, stale conflict,
original-version validation, foreign scope refusal, native23514 rollback, explicit
original-command retry and committed-duplicate private refusal. Body/schema unchanged.
Independent reads follow every closed writer. Exact new deltas: capture+1, outcomes+5,
revisions+4, five parents+1 each; two retained successful datasets total14/26/24 and six of each parent. Prior complete
rows, sentinel and ledger0002 remain unchanged. Pre/post SELECT-only checkpoints pass.

20 focused/219 affected tests and three scaffold parity checks pass. Initial meaningful
RED used a pending behavior stub. Native sources and safe reports/logs are retained;
reviewed-source proof verifies the uncommitted outcome before fault injection and
retains observed execution results across failed independent reads. First-source
capsules/receipts remain historical. Reviewed run stopped normally; no runtime containers
remain and original network/database volume are retained. Three review layers completed:
two findings addressed, eight rejected with evidence, none deferred.
Scaffold/shared UI/context/ADR unchanged; documentation updated. TypeScript7.0.2,
concurrent work and historical evidence preserved; fingerprints/HMAC deferred.

Next use bmad-help/bmad-build for bounded current-access edit HTTP/Auth orchestration
and stored-target-authorized replay. Do not infer real actor/account binding or current
HTTP admission from synthetic contexts. Keep editor/queue/UI/startup adoption, native
contention/cancellation/TCP drain and ADR-0020 compatibility/recovery/activation gated.
No production, deployment/pilot, provisioning, privilege expansion, migration or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — inert own-edit transaction body, 2026-10-25

Read [current contracts](contracts.md), [own-edit body evidence](OWN_EDIT_BODY_EVIDENCE.md)
and [receipt](evidence/own-edit-body-20261025.json). The fresh-only body now uses current
verified own-write context, original version validation, scoped operation and capture
locks, conditional revision, receipt-only no-op and atomic outcome/history composition.
Stale input conflicts even when values match; no assignment/create-eligibility/active-child
check blocks historical own editing. Existing outcomes stop privately for later replay.
No route, engine, Auth/HTTP orchestration or active API/editor/queue/UI wiring is added.

23 focused and199 affected tests pass; three scaffold parity checks pass. Five review
findings addressed, none deferred. Ordinary PostgreSQL foreign keys replace a redundant
consistency guard; new SQL stays KDG-owned and neutral scaffolds remain unchanged.
Connection doubles prove control flow/SQL generation, not native behavior. No native or
Docker execution; retained resources/data and historical evidence preserved.
TypeScript7.0.2 unchanged; fingerprints/HMAC deferred.

Next use bmad-help/bmad-build to qualify this actual own-edit body natively on fresh
synthetic fixture data: changed edit, receipt-only no-op, stale conflict and atomic
outcome/history/attribution. Earlier stored-edit recovery used fixture SQL and does not
qualify the new body. Keep current-access HTTP/replay orchestration, editor/queue/UI,
active startup and release adoption separate. Native cancellation/TCP drain, real Access
and ADR-0020 compatibility/recovery/activation remain gates. Synthetic local/CI only;
no Leave/editor, real accounts/access, production, provisioning, deployment/pilot or cleanup.

User instruction: skip routine approval halts within clearly authorized work; pause for
material intent gaps or required permission boundaries. Preserve concurrent changes.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — native stored-edit recovery, 2026-10-25

Read [current contracts](contracts.md), [native evidence](NATIVE_EDIT_RECOVERY_EVIDENCE.md)
and [source-bound receipt](evidence/native-edit-recovery-20261025.json). One fresh capture
created through the actual handler and two test-only restricted-runtime edits qualify
stored-edit recovery through the unchanged candidate HTTP boundary. Independent reads
prove original edit revision2 survives revision3 and create receipt remains revision1.
Native scope/denial, released leases, prior business rows, sentinel and ledger0002 pass.
Two new datasets remain retained; final counts are capture12/outcome16/history16
plus four of each parent. The known run stopped normally, resources/data intact.

18 focused and176 affected tests pass; three scaffold parity checks pass. Native
pre/new/post checkpoints pass. Nine review findings fixed, one rejected, none deferred. This proves stored-edit recovery; no edit writer or
edit API/domain authorization is implemented. Historical receipts and concurrent work
remain preserved, TypeScript7.0.2 unchanged, fingerprints/HMAC deferred.

Next use bmad-help/bmad-build for the bounded inert own-edit transaction body: original
version validation, conditional revision, no-op behavior and atomic outcome/history,
using existing verified owner context. Keep HTTP/Auth orchestration, editor/queue/UI and
startup adoption separate. Real Access, native cancellation/TCP drain and ADR-0020
compatibility/recovery/activation remain gates. Synthetic local/CI only; no Leave/editor,
production, real-account/access, provisioning, deployment/pilot or cleanup.

User instruction: skip routine BMAD approval halts within clearly authorized work;
pause for material intent gaps or required permission boundaries.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — candidate recovery Auth/entry consumer, 2026-10-25

Read [current contracts](contracts.md), [Auth integration evidence](RECOVERY_ENTRY_EVIDENCE.md)
and [receipt](evidence/recovery-entry-20261025.json). Recovery now consumes the existing
Auth lifecycle's admitted pinned session and epoch, with synchronous abort and stale
result suppression. The generic lease and generated behavioral tests are propagated
through owning scaffold templates and managed KDG regeneration. Candidate wrapper stays
unconnected to browser/editor, queue mutation and active API startup.

199 consuming/Auth/config/lifecycle tests pass; strict TypeScript7.0.2 and three new
negative type cases pass. Actual fresh scaffold runs118 generated lifecycle tests and
preserves owner customizations. Recovery/entry/scaffold regression74 passes; managed
Auth parity passes. Five blind-review findings fixed, none deferred, including two
reproduced reentrant cancellation failures. Historical receipts remain source-bound;
no backend/native/browser qualification claimed. Docker/resources/data and approved
dependencies preserved. Fingerprints/HMAC deferred.

Next use bmad-help to select bounded native edit-to-recovery HTTP qualification using
synthetic data and existing candidate contracts: prove original edit identity/target and
committed revision with current own-read authority. Keep editor/queue/UI mutation and API
startup adoption separate. Native cancellation/server drain and ADR-0020 compatibility/
recovery/release remain gates. Synthetic local/CI only; no Leave/editor, real accounts/
access, production, provisioning/deployment/pilot or cleanup. Preserve TypeScript7.0.2,
concurrent work and historical evidence.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — candidate recovery request adapter, 2026-10-25

Read [adapter evidence](RECOVERY_ADAPTER_EVIDENCE.md) and
[its receipt](evidence/recovery-adapter-20261025.json). The unconnected generated-type
consumer now makes one bounded same-origin original-operation GET, strictly validates
receipt/unresolved/error DTOs, binds edit target and returns frozen safe results. It
requires a caller-owned signal/isCurrent lease for the existing account/org/generation;
no new lifecycle, Auth/browser/editor integration or API activation is introduced.

39 recovery +29 existing entry tests pass together (68); TypeScript7.0.2 adapter,
entry and generated-contract fixtures pass, including5 new negative typing cases.
Scaffold3 code/test parity checks pass. All5 review findings fixed, none deferred;
controlled empty chunks first reproduced timer starvation, then monotonic per-read
checks fixed it. Input mutation, body-phase cancellation, exact unresolved and16384/
16385-byte multibyte streaming cases pass. No retry/refresh/write/new ID, local-store
change or automatic Synced feedback. Previous contract source capsule intact; no
backend/native rerun or new native claim. Docker remains stopped; resources/data,
historical proof, dependencies and concurrent work preserved. Fingerprints/HMAC deferred.

Next use bmad-help to select isolated consuming Auth/entry lease integration: bind the
adapter's signal/isCurrent to existing current session/organization observations and
abort on replacement/logout/disposal, with synthetic tests. Reuse existing lifecycle;
if a proven generic hook is needed, update its owning template and scaffold tests in
the same delivery. Keep editor/active API wiring and operation queue/state mutation
out of that slice. Native edit/cancellation/server-drain, real Access, API dependency/
startup adoption and ADR-0020 compatibility/recovery/release remain gates.
Synthetic local/CI only; no Leave/editor, real accounts/access, production,
provisioning/deployment/pilot or cleanup. Preserve TypeScript7.0.2 and historical evidence.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — candidate recovery OpenAPI/client contract, 2026-10-25

Read [contract evidence](RECOVERY_CONTRACT_EVIDENCE.md) and
[its receipt](evidence/recovery-contract-20261025.json). Candidate OpenAPI now precisely
describes required discriminator/canonical operation UUID/Bearer, committed/unresolved
outputs and status-specific safe errors. Separate recovery-generated client types come
from the existing platform generator; active context schema/client/startup untouched.
These are compile-time types, not a runtime SDK or browser wiring.

158 affected tests pass, including10 schema/export/wire cases. Actual create/edit at
signed-bigint max, unresolved and every declared error pair validate with an existing
local JSON Schema tool. Fresh-import sentinels prove export constructs no engine or
network client. Candidate schema/types freshness, active context export and TypeScript
7.0.2 candidate/context fixtures pass;12 negative typing cases and scaffold3 parity
checks pass. All6 review findings fixed, none deferred. Retained pinned generator used
after byte-match; no dependency install/update. Historical native receipts remain
immutable and source-bound to prior candidate versions; metadata/refactoring gets
separate synthetic evidence, with no new native claim. Future native source inventory
includes metadata owner. Known Docker run remains stopped; resources/data intact.

Next use bmad-help to select a small consuming recovery request adapter using generated
types, runtime response validation and synthetic transport tests, without active browser
or editor wiring. Preserve current own-read/session authority and original operation
identity; unresolved is not rollback proof or authority for a new operation ID.
Native committed-edit, real Access, native cancellation/server drain, controlled API
dependency/startup adoption and ADR-0020 compatibility/recovery/release remain gates.
Fingerprints/HMAC deferred. Preserve concurrent work/history/resources/dependencies/
TypeScript7.0.2. Synthetic local/CI only; no Leave/editor, real accounts/access,
production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — native recovery HTTP qualification, 2026-10-25

Read [native HTTP evidence](NATIVE_RECOVERY_HTTP_EVIDENCE.md) and
[its receipt](evidence/native-recovery-http-20261025.json). The unchanged explicit
candidate now has12 passing native groups through its actual read-only runtime pool:
original receipt, scoped absence/discriminator/account/org isolation, cleared reused
context, closed selectors, current denial before checkout, pool saturation/reuse,
SELECT-error rollback/reuse, overlapping exclusive leases and both lifespan disposals.
All6 physical connections closed;2 overlapped distinctly. ASGI and Access are synthetic;
no TCP-server drain, native cancellation/commit uncertainty or real Access claim.

148 affected tests pass, including7 qualification evidence tests; three scaffold parity
checks pass. Five review findings fixed, none deferred. Initial11-group receipt and
all historical proof remain intact. Ledger0002,10 captures/outcomes/history rows each
and sentinel unchanged. Prior candidate/recovery source capsules intact; no code fix to
runtime handlers was required. Known run99b7231c-0a5b-4bdb-98e8-3329564c526a stopped
normally; all Docker/data retained. Historical global-metadata discrepancy unresolved.

Next use bmad-help to select candidate recovery OpenAPI/export and generated-client
contract qualification, keeping active startup/routes unchanged. Do not silently add
SQL dependencies to active API or promote migrations. Native committed-edit evidence,
real Access, native cancellation/server drain, controlled owner dependency adoption,
ADR-0020 previous-version/recovery and release activation remain gates.
Fingerprints/HMAC deferred. Preserve concurrent work/history/resources/dependencies/
TypeScript7.0.2. Synthetic local/CI only; no Leave/editor, real accounts/access,
production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — candidate recovery HTTP embedding, 2026-10-25

Read [HTTP embedding evidence](RECOVERY_HTTP_EVIDENCE.md) and
[its receipt](evidence/recovery-http-20261025.json). Explicit create_candidate constructs
only an unmounted recovery GET API, with strict single discriminator/bearer, canonical
operation UUID and empty bounded body. It reuses current own-read authorization,
original receipts and safe errors; all responses are private/no-store. Active API,
startup, generated schema/client and dependency baseline remain unchanged.

141 affected tests pass, including24 HTTP cases. Ordinary QueuePool checkout/driver
bounds and read-only defaults are configured lazily; current Access precedes acquisition.
One original budget covers body through release; the retained worker owns checkout,
SQL and release through cancellation and expiry. Slow checkout cannot renew evidence.
Overlapping synthetic real-pool leases remain exclusive. Standard lifespan disposes
the owned engine after host drain. Five review findings fixed, none deferred; all three
scaffold code/test parity checks pass. Existing recovery native source capsule intact.
No Docker run resumed or native data/receipt changed.

Next select a SELECT-only native qualification of this explicit candidate against the
exact retained0002 runtime database/pool, with synthetic Access and no seeding, migration
or API activation. Use only current custody adapter; preserve all failed/historical
receipts and the unresolved global-metadata discrepancy. Native driver/pool/drain,
real Access, candidate schema/client adoption, active startup and ADR-0020 previous-code,
recovery/release gates remain. Known run99b7231c-0a5b-4bdb-98e8-3329564c526a remains
stopped with all resources/data intact. Fingerprints/HMAC deferred. Preserve concurrent
work/history/dependencies/TypeScript7.0.2. Synthetic local/CI only; no Leave/editor,
real accounts/access, production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — own-read operation recovery, 2026-10-25

Read [recovery contract/evidence](OPERATION_RECOVERY_EVIDENCE.md) and
[its receipt](evidence/operation-recovery-20261025.json). The unmounted recovery
callable uses current read.own account/durable-actor evidence, exact scoped outcome
lookup and actual stored-owner authorization. Create/assignment loss does not prevent
own-read recovery. Original create/edit receipts stay unchanged; successful absence
alone returns unresolved. No create/eligibility checks, advisory locks or writes occur.

117 affected tests pass, including 16 recovery cases and existing create protections;
all three scaffold code/test parity checks pass. Six SELECT-only native cases pass on
the exact retained0002 fixture through a read-only runtime connection. Ten linked
capture/outcome/history triplets, revision and sentinel remain unchanged. The initial
qualifier observation-order failure and all historical receipts remain intact. Native
committed-edit coverage is not claimed; no retained edit outcome exists. Five review
findings fixed, none deferred. Known run99b7231c-0a5b-4bdb-98e8-3329564c526a stopped
normally; Docker/data remain. Historical global-metadata discrepancy stays unresolved.

Next use bmad-help to select the protected HTTP embedding prerequisite: bounded
connection acquisition, strict query/header adaptation, safe no-store response/error
mapping and explicit unmounted route tests. Do not activate APIs or migrations. Real
Access qualification, native cancellation/uncertainty and ADR-0020 previous-version,
recovery and release gates remain. Fingerprints/HMAC stay deferred. Preserve concurrent
work/history/resources/dependencies/TypeScript7.0.2. Synthetic local/CI only; no
Leave/editor, real accounts/access, production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — restricted-runtime durable create qualification, 2026-10-25

Read [native commit evidence](NATIVE_CAPTURE_COMMIT_EVIDENCE.md) and
[its receipt](evidence/native-capture-commit-20261025.json). The approved exact retained
fixture now has ordinary restricted-migrator ledger 0002 and complete candidate storage,
while active Alembic discovery remains0001. Eight native groups pass through actual
runtime-login handlers with MockTransport Access: closed-writer durability, changed-body
original receipt, actual concurrent overlap, bounded busy/retry, native post-insert
rollback with a waiting valid writer, shared-capture safe loser, stored-child current
membership/assignment and restricted scope/privilege refusals. Two separately journaled datasets retain ten linked triplets and their parents. Independent reconnect confirms revision,
counts, source bindings and foreign sentinel; current metadata is unchanged. The old
global-hash discrepancy stays unresolved. 101 affected tests and 21 focused harness tests
pass; scaffold write parity passes. No handler/shared helper fix was required.

Use only the new app-owned custody/explicit-phase adapter against this transitioned
fixture. Old ledger-only inspectors/rollback qualifiers are historical and inapplicable;
do not invoke preparers, reset, downgrade or replace prior receipts. The qualification
journals attempt and command IDs before seeding, checks applied candidate provenance,
and proves full stored fields, absence and per-dataset totals before success. Migration and qualification remain separate,
with failure blocking and actual-state reconciliation before retry. Known run
99b7231c-0a5b-4bdb-98e8-3329564c526a was stopped normally; data/resources remain intact.

Next select a bounded remaining consuming boundary: GET own-read recovery or explicit
mounting prerequisites. Native cancellation/commit uncertainty, real Access, protected
HTTP adaptation and ADR-0020 compatibility/recovery/release activation remain gates.
No active migration promotion, bootstrap/dependency/TS 7.0.2 change, real account/access,
Leave/editor, production, provisioning/deployment/pilot or cleanup occurred.
Fingerprints/HMAC remain deferred. Historical handoffs below stay source-bound.

## Current delivery — protected outer create/retry handler, 2026-10-25

Read [handler contract and evidence](CREATE_HANDLER_EVIDENCE.md) and its source-bound
receipt. 80 affected tests pass, including 23 handler cases. write-candidate/capture_create_handler.py now checks current protected create
HTTP evidence before the bounded owner transaction, authorizes replay on the actual
stored capture/child, and returns the original receipt only after successful commit
and final deadline checks. Assigned replay checks the stored child's current same-member
assignment; all stays own-author. GET own-read recovery remains a separate next boundary.

This is an unmounted callable, qualified with synthetic HTTP/recorded SQL only. No native
durable commit, real Access, committed replay/concurrency or API activation claim follows.
The existing fresh body, active 0001 head, unapplied candidate and historical evidence
remain unchanged. Connection acquisition/header multiplicity/body streaming and safe HTTP
adaptation are explicit embedding prerequisites. Retain the original budget/observation;
no network under locks. Worker admission uses the remaining deadline; cancellation
awaits the retained SQL worker before connection release. All future child/assignment writers must use the existing child lock.

Next qualify restricted-role durable commit/lost-response/duplicate concurrency and the
outer handler against the candidate storage before mounting writes or promoting migrations.
A persistent synthetic fixture change needs a specifically scoped controlled delivery;
do not silently change the retained ledger-only fixture or erase historical baselines.
ADR-0020 previous-code/migration/recovery gates and unresolved historical metadata-hash
discrepancy remain. Fingerprints/HMAC deferred; bootstrap unchanged. Preserve concurrent
work/history/resources/dependencies/TS 7.0.2. Synthetic local/CI only; no Leave/editor,
real accounts/access, production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — concrete fresh capture write body, 2026-10-24

Read [create-body evidence](CAPTURE_CREATE_BODY_EVIDENCE.md) and its source-bound receipt.
write-candidate/capture_create.py now performs current membership/eligibility/assignment
checks, original-definition validation and linked capture/outcome/history inserts inside
the existing bounded transaction. 57 focused tests and 43 native rollback cases pass. Native rollback qualification consumes this real body.
Both create permissions remain own-author. Existing outcomes stop this fresh-only body
before incoming semantics; stored-target authorization/replay belongs to the next outer
handler. Returned data is provisional until the caller's durable commit.

Child coordination uses the documented org/child advisory lock after the operation lock.
Every future child/assignment mutation must acquire exactly this lock before state access;
arbitrary alternate SQL does not participate. No broader parent grants or custom privileged
locking functions. Native two-connection lock-wait proof is separate from committed-table
visibility. The unapplied schema, active 0001 head and historical evidence remain intact.

Next implement current-protected outer create/replay orchestration and qualify durable
commit/lost-response/duplicate concurrency using restricted connections before promoting
migrations or mounting writes. Preserve original stored-target authority, all current
checks, original budget and ADR-0020 release/recovery gates. Historical metadata-hash
discrepancy remains unresolved; never relabel the old inspector as passing.
Fingerprints/HMAC deferred; bootstrap unchanged. Synthetic local/CI only; preserve concurrent
work/resources/dependencies/TS 7.0.2. No Leave/editor, real accounts/access, production,
provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — rollback-only native storage qualification, 2026-10-24

The linked storage candidate now executes on actual PostgreSQL in the exact retained
synthetic fixture, with all candidate DDL/data rolled back. Read
[native rollback evidence](NATIVE_STORAGE_ROLLBACK_EVIDENCE.md).27 native cases prove
role-scoped RLS/privilege/constraint/trigger behavior, concrete capture→outcome→history
SQL, original receipt/no-op and rollback. Active head remains0001; candidate stays outside
versions. Production code, managed copies and dependencies are unchanged.

Candidate-table SQL uses runtime current role inside an administrator session; actual
restricted login checks are separate. This is not durable commit, cross-connection replay/
concurrency, real current Access or production API qualification. The historical global
metadata hash differs from its old baseline (unresolved); preserve that evidence and do
not relabel its inspector as passing. Fresh exact fixture/role/ledger/sentinel checks and
current before/after metadata match establish this rollback-only run's preservation.

Next deliver concrete protected owner writes and durable commit/lost-response/concurrency
qualification through restricted connections before migration promotion. Preserve current
stored-target authority, original definition and eligibility/member/assignment checks,
short locks and ADR-0020 migration/previous-code/recovery gates. Do not apply/activate a
candidate solely from rollback proof. Fingerprints/HMAC deferred, bootstrap contract
unchanged. Preserve concurrent work/history/resources and TS7.0.2; no Leave/editor, real
accounts/access, production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — linked storage schema candidate, 2026-10-23

KDG now has an unapplied Alembic candidate for supporting questionnaire/version/child/
assignment/eligibility tables and linked capture/outcome/revision storage. Read
[linked schema evidence](LINKED_STORAGE_SCHEMA_EVIDENCE.md). Source is in
migrations/candidates/0002_capture_storage.py; active versions/head remain unchanged.
No database/Docker/role/schema/data operation occurred. This is not native qualification,
a mounted write API or release activation. Existing input/outcome adapters stay unchanged.

Composite links preserve org/owner/executor/operation/version/revision identity; generated
outcome columns derive target/revision without changing the private adapter interface.
A deferred history FK and snapshot guard require complete changed-revision evidence.
Exact device time remains untrusted text; server attribution is separate. FORCE RLS and
narrow runtime grants remain subject to native restricted-role proof. Parent write/issuance
workflows have no new runtime/operator grants. No partial outcome-only migration.

Next qualify the candidate with concrete current-authorized atomic capture writes and
actual PostgreSQL constraint/RLS/concurrency/rollback tests before promoting it into active
versions. Resume only a verified retained synthetic fixture; preserve historical0001
reports/inspector and resources. Current Access, original target replay, eligibility and
member/assignment checks remain binding. ADR-0020 previous-code/migration coordination,
activation-blocking and recovery evidence precede any release. Fingerprints/HMAC deferred;
Story1.2 bootstrap contract unchanged. Preserve concurrent work/history/resources and
TS7.0.2. No Leave/editor, real accounts/access, production, provisioning/deployment/pilot
or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — strict capture input validation, 2026-10-23

KDG now has create/edit v1 command parsers and original-questionnaire answer validation.
Read [capture input evidence](CAPTURE_COMMAND_VALIDATION_EVIDENCE.md) for contracts/tests.
This is the concrete missing input boundary before capture/history persistence, not a
mounted write API or schema. Reuse api/capture_commands.py rather than another validator.

Parse structural shape before outcome lookup; validate fresh answers against the exact
original definition only after confirmed outcome absence. This preserves first-committed
changed-body replay. Required false/rating1 are valid; hidden false/disabled details,
missing/foreign answers, coercion and invalid bounds fail safely. Valid content stays
exact, omitted details stay absent. Eligibility reference is opaque, not authority.
Existing receipt adapter, questionnaire model and all shared managed copies stay intact.

Next deliver supporting version/child/eligibility records with linked capture/revision/
outcome schema and concrete current-authorized writes. Actual restricted-role/native
atomicity, concurrency and migration/recovery are consuming activation gates. No partial
outcome-only schema, duplicate orchestration framework or persistence claim. Story1.2's
operator bootstrap retains its distinct fingerprint gate; fingerprints/HMAC deferred.
Preserve concurrent work/history/resources and TypeScript7.0.2. Synthetic local/CI only;
no Leave/editor, real accounts/access, production, provisioning/deployment/pilot/cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — inert outcome storage candidate, 2026-10-23

KDG now has an app-owned private outcome lookup/append adapter and closed v1 capture
receipts, qualified synthetically. Read [outcome storage evidence](OUTCOME_STORAGE_CANDIDATE_EVIDENCE.md).
No connection, migration, HTTP recovery route or persisted-outcome claim follows.
Lookup binds org/executor account/handler command/operation and preserves the original
capture/revision. Invalid or unsupported rows fail closed; only a successful absent
read returns None. Append is a plain INSERT inside the caller's write transaction,
with server time/verified attribution and no commit or success acknowledgement.

The existing scaffold-managed helper/tests remain unchanged and parity passes. Capture
SQL/DTOs/policy stay app-owned. A delayed row fetch now fails the original deadline.
Current stored-resource authorization must precede disclosure; GET own-read recovery
and POST create retry retain their different current-authority requirements.

Next deliver capture/revision/outcome DDL and concrete authorized owner writes together,
then qualify native RLS, immutable history/linkage, concurrency/atomicity and release
recovery before activation. The current schema contains only the migration ledger.
Do not apply a partial outcome-only schema or treat synthetic adapter tests as native
proof. Preserve Story1.2 bootstrap's distinct fingerprint/replay gate and historical
native evidence. Fingerprints/HMAC remain deferred; synthetic local/CI only. Preserve
concurrent work, resources and TypeScript7.0.2. No Leave/editor, real accounts/access,
production, provisioning/deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — scoped WRITE operation locking, 2026-10-23

The scaffold/KDG managed transaction helper now includes OutcomeKey and bounded
transaction advisory locking for exact owner schema/org/account/handler command/
operation identity. Read [operation-lock evidence](OPERATION_LOCK_EVIDENCE.md).
Existing seven context primitives, historical examples and database/native/Auth
inventories remain unchanged. Update canonical helper/tests, then selected Node26.11.1
`platform/builder-cli/scripts/sync-kdg-write.mjs --write` / `--check`; no manual edits.

The lock-v1 historical signed value is preserved using standard JSON for the fixed
validated ASCII tuple. This is neither a general canonical-JSON serializer nor a
payload fingerprint; no new dependency, fingerprint or HMAC work. Invalid scope/context
refuses before SQL; only acquisition55P03 is operation_busy. Limit-setup/other SQL
errors remain safe internal_error, and expired/late requests do not claim timely success.
The owning transaction and original monotonic budget remain required.

Generated/rendered/installed and KDG-owned synthetic tests prove encoding/adapter flow,
not actual PostgreSQL lock timing/release, RLS, unique outcome or atomic business writes.
No native/Docker/provisioning operation occurred. Prior source-bound context and native
proof remain historical, not relabeled evidence of this extended copy.

Next select the remaining first-committed outcome/owner orchestration prerequisite or
first domain slice from current contracts. Locking alone is not an outcome store or
replay policy. Current stored-resource authority, supported original receipts, atomic
business/evidence/outcome and actual restricted-role concurrency remain consuming gates.
Story1.2 bootstrap keeps its distinct identical-replay/different-input contract and
fingerprint gate; do not replace it with capture retry semantics. Preserve concurrent
work/history/resources and TS7.0.2. No Leave/editor, real accounts/access, production,
provisioning/deployment/pilot/cleanup or fingerprints/HMAC.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — bounded WRITE transaction context promotion, 2026-10-23

KDG now consumes the scaffold-owned bounded transaction-context code and its generated
behavioral tests in a separate managed write-tools root. Read
[WRITE context evidence](WRITE_CONTEXT_EVIDENCE.md). Existing database/native/Auth
inventories and historical owner examples remain unchanged. Update canonical templates,
then use selected Node26.11.1 with `platform/builder-cli/scripts/sync-kdg-write.mjs`
`--write` / `--check`; never hand-edit the managed copies or manifest.

The copied primitives validate backend context shape and bound transaction-local
org/account/actor/mode, observation freshness and execution/SQL waits. They import no
fingerprint/receipt/lock-key or cross-owner runtime implementation. Authority and domain
rules remain KDG-owned; entry read authority never becomes write authority. No API
startup or dependency change. Use the retained migration Python for these optional tests.

Synthetic adapter and actual rendered/installed tests prove control flow/copy/parity,
not actual PostgreSQL deadlines, RLS, rollback, pool isolation or KDG business writes.
Earlier native WRITE evidence stays historical. No database or Docker operation occurred.

Next select the remaining first-committed owner-write/outcome prerequisite or first
KDG persistence slice from current contracts. Verify actual dependencies before copying
older first_committed_write.py, which still imports fingerprint-bearing atomic_write.py.
Story1.2 bootstrap retains its own identical-replay/different-input conflict contract;
its fingerprint gate stays deferred, not silently replaced by capture semantics.
No full WRITE, Story1.2 publication/read API or release readiness is implied. Preserve
concurrent work, history/resources and TS7.0.2; no Leave/editor, real accounts/access,
production, provisioning/deployment/pilot/cleanup or fingerprints/HMAC.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — typed questionnaire definition prerequisite, 2026-10-23

KDG now owns an inert Pydantic schema-version1 questionnaire definition and exact initial
Afrikaans content factory. Read [definition evidence](QUESTIONNAIRE_DEFINITION_EVIDENCE.md),
the receipt and [owner contract](contracts.md#implemented-definition-candidate--2026-10-23).
56 focused cases prove closed types/bounds, strict IDs/scalars, initial wording/order/
defaults, duplicate rejection and safe bounded JSON failures. Behavioral acceptance RED
and focused coercion/schema REDs were observed before fixes. No generic form engine.

No business table, read endpoint, operator command or stored publication was delivered.
The factory requires four explicit question IDs; it allocates nothing and performs no
I/O. HTTP OpenAPI/generated clients stay unchanged. Pydantic/model immutability does not
prove DB immutability, answer validation, rendered behavior or complete Story1.2.

Story1.2's existing WRITE/operator/release gates remain open, including its fingerprint-
based setup contract; fingerprints/HMAC are still deferred. Next use bmad-help/build to
select and prove a remaining shared WRITE prerequisite without taking over another owner
or silently changing setup retry semantics. Existing transaction-context/first-committed
examples may supply a proven starting point; verify actual code/evidence before promotion.
Reuse ordinary PostgreSQL/Alembic/Pydantic behavior and focused tests. The first domain
table/API must reuse this definition model when its prerequisites are ready.

The native initial-ledger proof below remains source-bound and preserved; no Docker,
SQL, role/database preparation or provider work occurred here. Preserve concurrent work,
all historical evidence/resources and approved dependency baseline including TS7.0.2.
No Leave/editor, production, real accounts/access, general provisioning, deployment/pilot,
cleanup or fingerprint/HMAC work. KDG has no Entra requirement.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — native initial-ledger acceptance, 2026-10-23

The focused platform migration approach now passes actual KDG PostgreSQL acceptance.
Read [native evidence](NATIVE_SCHEMA_FOUNDATION_EVIDENCE.md), its receipt and
[migration instructions](../migrations/README.md). The existing simplified runner/env/
revision needed no runtime change. Native helpers and their denial/rollback-oracle tests
are emitted by the scaffold and consumed in a separate managed native-database-tools
root; the existing database-tools inventory is preserved. KDG owns fixture preparation,
credentials and exact target/schema/role/history policy. No generic provisioning engine.

The authorized new isolated template0 database/three roles now exist and are retained;
do not rerun preparation, which refuses existing roles. Use only the receipt's fixture
if repeating qualification. Earlier failed schema_fixture.py and preliminary reports
remain historical. The stack stopped normally with all data/Docker resources retained.
Unknown54322 and historical business databases were not used for writes.

Final seven-stage native suite and independent SELECT-only inspection pass: actual
restricted logins, upgrade/repeat,16 SQLSTATE42501 denials, wrong-role wrapper refusal,
verified successful-DDL rollback/retry, unknown history refusal/restoration/retry and
bounded owner-lock refusal/retry. Build review's rollback-oracle false positive was
reproduced and fixed in canonical/emitted tests, then the full native proof was rerun.
Historical data rows were not rehashed; preexisting role/database metadata is unchanged.
11 neutral/3 oracle/9 owner tests,73 builder tests, strict TS7.0.2 and parity pass.

Next use bmad-help/build to select the first small KDG-owned persistence/API behavior
from current contracts/readiness, with synthetic data and no editor UI. Domain tables
need their own constraints, attribution, actual permission/organization tests and API
acceptance; this initial ledger is not tenant-RLS or business-write proof. Keep ordinary
Alembic/PostgreSQL behavior and focused tests; add guards only for concrete failures.
No release activation or full Story1.1/provider/device readiness is implied.

Preserve concurrent work, historical evidence, Docker resources and the approved baseline
including TypeScript7.0.2. No Leave/editor, production, real accounts/access, general
provisioning, deployment/pilot or cleanup. Fingerprints/HMAC stay deferred. KDG has no
Entra requirement. Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — focused platform migration verification, 2026-10-23

The user clarified that the platform-wide change is to the verification approach, not
the application architecture. Keep controlled migrations, least privilege, application
ownership and focused access tests. Prefer ordinary Alembic/PostgreSQL behavior over
checks of internal structures; promote proven reusable fixtures/tests and add guards
for concrete failures. See [platform guidance](../../../platform/docs/development/migration-verification.md)
and [KDG consuming evidence](FOCUSED_MIGRATION_VERIFICATION_EVIDENCE.md).

The shared/scaffold helper no longer requires an empty schema or exact physical ledger
inventory. Alembic owns revision interpretation; the helper retains selected migration
login/schema-owner checks, bounded owner serialization and safe transaction failures.
KDG's generated helper/tests/manifest are synchronized; URL/command policy remains local.
Actual least-privilege setup and focused real allow/deny tests remain required. Offline
wrapper tests do not establish native database security, timing or rollback.

Next resume the separate native KDG acceptance item using an ordinary isolated fixture.
The user already approved resuming the retained run99b7231c-0a5b-4bdb-98e8-3329564c526a
and preparing one isolated KDG test DB plus three roles; do not ask again for that same
exception. No fixture object was created: the prior draft failed on input format before
connecting, and the stack was stopped with resources retained. Preserve that failed
draft/evidence, correct or replace it explicitly before use, and do not rerun historical
preparers or the broad rejected Access verifier. Unknown54322 stays untouched.
Prove upgrade/repeat, actual restricted-login DDL/ledger/cross-owner denials, serialization,
failed-transaction retained state and explicit retry. Let Alembic reject unknown revisions.
The old native draft's exhaustive inventory matrix is historical intent superseded by
the user's clarified focused approach; do not restore the removed catalogue machinery.

No native acceptance, business table/API write, production registry or release readiness
is claimed. Existing app/service histories and historical candidate evidence stay intact.
Preserve concurrent changes, Docker resources and the approved baseline including TS7.0.2.
No Leave/editor, production, real accounts/access, general provisioning, deployment/pilot,
cleanup or fingerprints/HMAC. KDG still has no Entra requirement.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — KDG schema foundation candidate, 2026-10-23

The first KDG database candidate now has a separate owner Alembic history/policy and
reusable neutral migration guards/tests emitted by the platform scaffold. KDG consumes
managed database-tools in a separate fixed root; Auth/host inventories remain unchanged.
Read [candidate evidence](SCHEMA_FOUNDATION_CANDIDATE_EVIDENCE.md) and its receipt, plus
[migration target requirements](../migrations/README.md).

This delivery prepares code only: no schema, role, database, business table, API write,
production registry entry or release activation was created. An eventual controlled
upgrade initializes only the private ledger in a separately prepared dedicated schema.
The empty-schema candidate does not establish organization/RLS or business-write safety.
Platform mechanisms are reusable; each app owns and proves its policy/tables/history.
No other application is migrated. Native acceptance is explicitly false.

Offline checks pass:10 neutral emitted unit tests,8 KDG policy/history/env wiring tests,
5 real CLI refusal checks,72 builder tests, strict TS7 and full offline generation
proof-IWqNGL (bootstrap-only,generation_ready=false). Seven review findings addressed;
final follow-up finds no substantive issue. Test doubles are never native SQL evidence.
Optional migration tests use the approved retained migration environment; no API/root
manifest, lock or dependency change. Existing resources/proofs remain unchanged.

Next complete native PostgreSQL acceptance only after an explicitly authorized compatible
disposable target exists. Known native endpoint55482 is stopped; unknown54322 stays
untouched. Resuming the retained synthetic stack and preparing isolated KDG DB/roles
needs an explicit exception to the current no-provisioning boundary. Do not rerun old
fixture preparers, adopt DB-owning atomic migrator credentials or claim native readiness.
See migration README for exact target roles and required upgrade/denial/rollback matrix.

Preserve concurrent work, historical handoffs/evidence/Docker resources and approved
TypeScript7.0.2. No Leave/editor, production, real accounts/access, provisioning,
deployment/pilot or cleanup. Fingerprints/HMAC stay deferred. Actual Auth/SMTP/device
qualification remains separate; KDG has no Entra requirement.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — explicit local web host, 2026-10-23

An opt-in owner Vite config now serves the actual KDG frontend and bridges same-origin
GET /api/v1/context to its fixed loopback API. Configuration is an explicit bounded file
outside served roots; only validated public fields enter HTML. No checked-in target,
shared infrastructure startup, provider/account setup or root dependency/workspace change.
Read [local host evidence](LOCAL_WEB_HOST_EVIDENCE.md) and its durable receipt.

Neutral host code/tests are emitted by the scaffold and adopted in a separate managed
local-host-tools root. Existing Auth inventory/manifest stay unchanged. Use selected Node
with sync-kdg-local-host --write/--check; never hand-edit managed files. KDG owns schema,
API path and host file policy. Relay deadlines, response bounds, safe errors, header/
body restrictions, invalid config/CLI bindings and file/env isolation are proved.

Final runtime: 10 checks with actual Vite CLI / actual KDG FastAPI and synthetic Auth/
Access boundaries, source-copy hashes and unforced owned exits. Neutral5, builder70,
strict TS7, Auth170/71 and API79 pass; full offline generation remains bootstrap-only,
generation_ready=false. Seven review findings and two follow-ups resolved. This qualifies
the retained-capsule local command, not an installed root workspace or real provider.

Next use bmad-help/build against current owner contracts to select the next synthetic
local/CI prerequisite toward persistence. Real Auth/SMTP delivery, server expiry/reuse/
resend/device/LAN HTTPS and complete Story1.1 remain separate gates; do not turn more
mock coverage into those claims. Existing native Access/API evidence remains historical,
not a newly repeated SQL proof. KDG has no Entra requirement. Preserve concurrent changes,
history, Docker and approved dependencies including TypeScript 7.0.2. No Leave/editor,
production, real accounts/access, provisioning, deployment/pilot or cleanup. Fingerprints/
HMAC remain deferred.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — actual local frontend startup, 2026-10-23

KDG's actual index/main now reads explicit inert local/CI public configuration and
mounts the selected existing-account email-code entry. Checked-in null config stays
closed with zero Auth/API/storage work. Loopback page/Auth origins, exact versioned
fields and fixed org are required; no URL, browser-store or environment fallback.
Read [startup evidence](LOCAL_FRONTEND_STARTUP_EVIDENCE.md) and its durable receipt.

Scaffold owns the bounded inert JSON reader and emitted tests; KDG owns schema,
method, host/org policy, lifecycle and branding. Managed copies remain synchronized.
Pure validation and route/connectivity preflight precede SDK import. Pending import
cannot mount after disposal or route/offline refusal; late import side effects cannot
be undone. Pagehide clears the root; persisted pageshow rechecks current access.

Final proof: 108 emitted + 48 owner + 14 config tests (170), 71 compiler/SDK/React/browser
checks, builder 68, strict TS 7.0.2 and managed parity pass. Fresh offline generation
remains bootstrap-only, generation_ready=false. Review findings and follow-up timing
gap resolved. Real Back reload and simulated persisted restoration prove current denial;
actual BFCache is unqualified because retained headless shell disables it explicitly.

Next use bmad-help/build against current owner contracts to select the remaining
synthetic local/CI runtime prerequisite. This internal actual-build proof does not
qualify a normal installed dev-server command, host API routing, actual Auth/SMTP
rendering/delivery, server expiry/single-use/resend invalidation, device behavior or
full Story1.1 readiness. Prefer concrete local runtime evidence over more mock claims;
keep any real Auth/mail/account provisioning separately gated and outside this scope.
No Microsoft Entra for KDG. Fingerprints/HMAC remain deferred; preserve concurrent
changes/history/Docker/dependency baseline. No Leave/editor, production, real accounts/
access, provisioning, deployment/pilot or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — explicit local entry-route mount, 2026-10-23

KDG now has an explicitly invoked local/CI React-root mount connecting configured
fixed org/public Auth inputs to the selected email-code entry. Root-only route and
skip-link policy, real browser connectivity/history observation, safe refusal/scrubbing,
and synchronous owner disposal are proved with injected SDK transport/loopback API.
Read [local entry-route evidence](LOCAL_ENTRY_ROUTE_EVIDENCE.md) and its receipt.

Scaffold owns neutral browser observation and its emitted tests; KDG copies stay managed.
KDG owns route/config/branding and current API admission. Invalid org/URL/key/storage,
initial offline state and unsupported callbacks cannot bootstrap the SDK. Reconnect keeps
code/cooldown; paired history/hash events and later unsafe fragments cannot reopen a
refused page. Direct disposal/pending context and verification tests suppress stale
admission. Explicit clean Back/new start rechecks current access, including saved SDK
sessions. No cancelled SDK side effects are described as revoked.

Final proof: 98 emitted + 48 owner tests (146 total), 58 compiler/SDK/React/browser checks,
builder 68 and strict TypeScript 7.0.2 pass; fresh offline generation is bootstrap-only,
not generation-ready. All eight review findings resolved, none deferred. Legacy tests,
source-bound historical evidence and native/email-template fixtures remain preserved.

Next select the local frontend startup/configuration prerequisite with bmad-help/build
from current owner contracts. The mount is still invoked only by the synthetic harness;
there is no automatic app main/index or public startup. No real email/Auth delivery,
server expiry/single-use/device or full Story1.1 readiness follows. Keep everything
synthetic local/CI, preserve concurrent changes/Docker/baseline, and defer fingerprints/
HMAC. No Leave/editor, production, real accounts/access, provisioning, deployment/pilot
or cleanup.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — numeric-code template/configuration candidate, 2026-10-23

The shared opt-in email template and TOML fragment now have offline code-only/content
and pinned CLI 2.120.0 GoTrue/Kong mapping checks. Read
[email template contract evidence](EMAIL_TEMPLATE_CONTRACT_EVIDENCE.md) and its receipt.
The fragment is not copied, merged, mounted or activated; native preparation and all
historical closed profiles remain unchanged. It is configuration intent, not mail or
Auth runtime evidence. KDG remains existing-account email codes with no automatic signup.

Important distinction: candidate email.enable_signup=true enables the email provider;
global auth.enable_signup=false prevents signup, alongside client shouldCreateUser:false.
Anonymous/manual linking remain off. Six digits / 3600s expiry / 60s resend intent and the
matching magic_link template URL/mount are checked with existing pinned publisher code.
Scaffold guidance references these shared platform artifacts/tests instead of duplicating
per-app tests or choosing email codes by default.

Next use bmad-help/bmad-build to select the remaining local/CI entry-route composition
prerequisite from current owner contracts. KDG still has no public frontend bootstrap;
only the synthetic harness mounts the email entry. Do not count template acceptance as
actual SMTP rendering/delivery, server expiry/single-use, resend invalidation or device
qualification. Those need separately scoped runtime evidence, not more mock claims.
No real mail/accounts/access, provisioning, deployment/pilot, production, Leave/editor,
cleanup or fingerprints/HMAC. Preserve concurrent work, history, Docker and TS 7.0.2.

Earlier handoffs follow unchanged as historical checkpoints.

## Current delivery — existing-account email codes, 2026-10-23

KDG's approved sign-in method is a six-digit Supabase Auth email code for existing
accounts, with automatic account creation disabled. The local/CI candidate now connects
that labeled entry form to fixed-key SDK session persistence and fresh KDG API admission.
KDG has no Microsoft Entra ID requirement. Shared controller/hook/storage behavior and
emitted tests are updated in the scaffold in the same delivery item.

Read [email-code evidence](EMAIL_CODE_ENTRY_EVIDENCE.md) and its receipt for exact
source/test/command bindings. Reconnect preserves the pinned attempt and cooldown;
restart explains waiting; cancelled/replaced attempts cannot reopen old admission.
Storage failures close the current client without claiming a saved/removed session.
Unfinished email/code input stays in memory. No actual email or account/grant setup ran.

Next bounded candidate: inspect current contracts and qualify the numeric-code Auth
email template and delivery/recovery contract with synthetic local/CI fixtures, then
select any remaining entry-route integration through bmad-help/bmad-build. Actual
outbound mail, real accounts/access, deployment and pilot require separate authorization;
do not infer them from this handoff. No public bootstrap is activated by this slice.
Preserve concurrent work, historical evidence, Docker resources and TS7.0.2. Leave/editor,
production, provisioning, cleanup and fingerprints/HMAC remain outside scope.

Earlier handoffs follow unchanged as historical checkpoints. Their pending-method and
KDG Entra assumptions are superseded by the approved selection above.

## Current user clarification — KDG without Entra, 2026-10-23

KDG does not use Microsoft Entra ID. The next local Auth storage/entry-route slice
must use the user's selected non-Entra Supabase Auth method; selection is pending.
Do not infer email/password, an email link or email code from historical synthetic
fixtures. Current architecture/discovery/readiness and ENV contract are corrected.
Earlier OAuth/Azure proofs remain historical injected platform capability evidence;
no source/test/proof is deleted or rewritten and no KDG provider is activated.

Entra is needed later for Leave, for two separate clients with their own Microsoft
Entra accounts. Exact tenant trust/registration/storage and delivery belong to Leave's
approved planning/readiness; no Leave implementation or client setup is authorized here.
Keep the generic scaffold/session/current-access/return patterns reusable and synchronize
neutral code/tests with KDG when applicable. Preserve concurrent changes, historical
resources and TypeScript7.0.2. Synthetic local/CI only; no real account/access, production,
provisioning/deployment/pilot or cleanup. Fingerprints/HMAC remain deferred.

The complete prior handoff follows as historical checkpoints. Its KDG Entra/provider
assumptions are superseded by the clarification above.

---

## Current delivery — synthetic PKCE launch/callback controller, 2026-10-23

The injected scaffold controller and KDG SDK/current-context adapter now coordinate
explicit PKCE launches and one-use callbacks. Scaffold68 +43 KDG tests (111 total),
27 compiler/build/SDK/React/Chromium checks, builder68 and strict TypeScript7.0.2 pass;
final full offline generation proof is recorded in the owner receipt. All eight review
findings patched, none deferred. See [owner evidence](OAUTH_CONTROLLER_EVIDENCE.md).
Completed callbacks cannot replay cached authority; malformed/error URLs scrub and fail
closed. Pending transactions are exact-config-bound and at most10 minutes old; explicit
flow IDs prevent latest-verifier fallback. Fresh current KDG access follows SDK exchange.
Timeout/disposal cannot undo SDK side effects, including late saved sessions; old callbacks
remain unable to invoke admission. Current proof includes delayed SDK writes and owner/org
replacement. Neutral code/tests/guidance and managed KDG copies remain synchronized.

No public frontend/provider activation, storage default, real callback/device or complete
Story1.1 readiness is claimed. Next select the explicit local/CI Auth transaction/session
storage and entry-route wiring prerequisite from owner contracts. Current controller
requires injected PKCE/manual-URL Auth, isolated synchronous metadata store and navigation/
pause ports. Do not infer real Entra readiness from synthetic Azure/email fixtures.
Preserve concurrent work/history/Docker resources and TS7.0.2. Synthetic local/CI only;
no Leave/editor, production, real account/access, provisioning, deployment/pilot or cleanup.
Fingerprints/HMAC remain deferred.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — identity-safe return selection, 2026-10-23

The bounded in-memory return selector and KDG current-context adapter are complete:
scaffold36 generated +35 KDG owner tests (71 total),21 SDK/React/Chromium checks,
builder68, strict TypeScript7.0.2 and the final offline generated-application proof pass.
All six configured review findings patched; no deferral. See
[owner evidence](AUTH_RETURN_EVIDENCE.md) and its durable receipt.
Only implemented KDG `/` may be captured. Restoration consumes once and requires fresh
matching account/fixed-org authority; invalid targets, denial, timeout or supersession
select the safe entry page. Shared code/tests remain synchronized through the existing
preserving installer. No provider launch, PKCE storage, callback exchange, navigation
or complete Story1.1 readiness is claimed. Callback/lifecycle wiring remains explicit
future consumer work. Next select the bounded Auth launch/callback policy/integration
prerequisite from current owner contracts before domain persistence. Preserve concurrent
changes/history/Docker resources and TS7.0.2. Synthetic local/CI only; no Leave/editor,
production, real account/access, provisioning, deployment/pilot or cleanup.
Fingerprints/HMAC remain deferred.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — scaffold/KDG Auth code and test parity, 2026-10-23

Neutral Auth lifecycle, React hook and behavioral tests now have one scaffold owner;
KDG consumes managed copies with owner admission/UI adapters. Generated23 and KDG28
tests pass (51 total), along with15 SDK/React checks; all9 review findings patched.
Builder68 and final focused6 checks pass, plus final full offline application proof. See
[scaffold evidence](../../../platform/builder-cli/AUTH_PATTERN_EVIDENCE.md).
Future proven neutral fixes update templates and generated tests in the same delivery;
builder tests and sync-kdg-auth --check detect stale KDG code/hooks/tests. Existing
preservation installer handles updates and refuses manual generated edits. Legacy copied
AuthContext is explicitly retired; existing copied apps are not migrated. No public
generator/provider readiness or dependency-baseline change. Next continue the bounded
Auth launch/callback prerequisite after this parity item closes. Preserve history,
concurrent work, Docker resources and TS7.0.2; synthetic only, no real account/access,
Leave/editor, provisioning/deployment/pilot, cleanup or fingerprints/HMAC.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — Auth session integration, 2026-10-23

The bounded SDK session bridge and React binding are complete after review:28 focused
tests,15 SDK/React/Chromium proof checks,29 client and15 screen regressions pass. See [owner evidence](AUTH_ENTRY_EVIDENCE.md).
They consume current sessions, refresh/logout/account events and the existing entry
client/screen. Interactive sign-in launch remains injected; no provider configuration,
redirect/callback/PKCE persistence/return navigation or public frontend activation is
claimed. Select the next bounded Auth-owner launch/callback prerequisite before domain
persistence. Preserve concurrent changes/history/Docker resources and TypeScript7.0.2.
Synthetic local/CI only; no real accounts/access, provisioning/deployment/pilot,
Leave/editor or cleanup. Fingerprints/HMAC remain deferred.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — accessible React entry presentation, 2026-10-22

The bounded React entry screen is complete after review:15 focused presentation
tests,29 client regressions, strict TypeScript7.0.2 and13 synthetic React/Chromium
proof checks pass. See [owner evidence](ENTRY_SCREEN_EVIDENCE.md). It displays
sign-in, checking, denied, unavailable/Retry, account-setup, offline guidance and honest
Setup not completed states, using the existing session boundary and injected actions.
No configured product frontend/provider, callback/renewal/return flow or complete
Story1.1 readiness is claimed. Next select the bounded Auth-owner integration/entrypoint
prerequisite before domain persistence. Preserve concurrent work/history/Docker resources
and TypeScript7.0.2. Synthetic local/CI only; no real sign-in/accounts/access,
provisioning/deployment/pilot, Leave/editor or cleanup. Fingerprints/HMAC stay deferred.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — browser current-entry session boundary, 2026-10-22

The typed browser client and current-session generation boundary are complete for this
bounded slice:29 focused tests, strict TypeScript7.0.2 and seven synthetic Chromium
checks pass after review. See
[owner evidence](BROWSER_ENTRY_BOUNDARY_EVIDENCE.md). Browser entry means sign-in,
current access checking and a landing screen; this increment supplies only the access/
session boundary. The visible React sign-in page/provider callback remain next work.
No complete Story1.1, provider, UI, persistence or device readiness is claimed.
Preserve concurrent work/history/Docker resources and TypeScript7.0.2. Synthetic local/CI
only; no real sign-in/accounts/access, provisioning, deployment/pilot, Leave/editor or
cleanup. Fingerprints/HMAC remain deferred.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — configured KDG context and native owner proof, 2026-10-22

The bounded explicit startup adapter and actual KDG→TLS Access→restricted PostgreSQL
proof is complete for this bounded prerequisite:79 KDG/139 affected tests, native
HTTP/SQL, Uvicorn factory smoke and interruption safeguards pass. See
[owner evidence](CONFIGURED_CONTEXT_EVIDENCE.md). Uses unchanged retained synthetic
reviewed3 state with no setup/grants/migrations; no browser or persistence readiness.
The test server has bounded shutdown with an observed idle-TLS warning; earlier
forced-termination proof remains retained. The local stack stopped normally with data
retained. Next select the remaining Story1.1 browser-entry prerequisite. Capture writes and native
provider/device/release readiness remain separate. Fingerprints/HMAC stay deferred.
Preserve concurrent work, history/resources and TypeScript7.0.2; synthetic local/CI
only, no Leave/editor, real access/accounts, provisioning/deployment/pilot or cleanup.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — KDG current-context API prerequisite, 2026-10-22

The bounded read-only `GET /api/v1/context` consumer is complete for this bounded API prerequisite;
see [owner evidence](CONTEXT_API_EVIDENCE.md). It consumes current Access over HTTP,
validates exact fixed-org own-account entry evidence and exposes typed OpenAPI/TS.
No domain persistence or complete Story1.1/browser entry readiness is claimed.
Final review corrections pass70 KDG and130 affected tests, OpenAPI/generated-client
checks and TypeScript7.0.2 checks. Next select the remaining browser/current-owner
integration prerequisite before initial questionnaire persistence. Capture first-commit-wins
consumer/queue proof remains later; fingerprints/HMAC remain deferred. Preserve concurrent
work, historical proof, Docker resources and TypeScript7.0.2. Synthetic local/CI only;
no Leave/editor, production, real access/accounts, provisioning/deployment/pilot or cleanup.

The complete prior handoff follows as historical checkpoints.

---

## Current delivery — first committed WRITE outcome candidate, 2026-10-22

The existing builder now has an additive first-committed outcome candidate and explicit
neutral create/edit consumer proof under ADR-0061. Changed-body/target duplicates return
the original currently authorized receipt without fingerprint fields, HMAC or keys.
Existing bounded transaction/context/lock tooling and actual installer copying are reused;
historical candidate code/tests/evidence remain unchanged. See [owner evidence](../../../platform/builder-cli/WRITE_FIRST_COMMITTED_EVIDENCE.md)
for acceptance, review, source custody and exact limitations.
Final reviewed candidate49, historical100 and builder62 tests pass; independent retained
inspection and preservation checks pass. Native stack stopped normally with data retained.

Next: select the first consuming KDG business persistence/API slice from current owner
contracts, with actual DTO/current Access/domain authority and consuming acceptance.
Do not infer KDG activation, complete WRITE, browser queue/device or backup/release readiness
from this neutral proof. Frozen submitted snapshots, receipt-target reconciliation,
pending predecessors and original-operation uncertainty remain consumer obligations.
Fingerprints/HMAC/key-recovery work stays deferred until a concrete need. Preserve
concurrent work, historical proof, Docker resources and TypeScript7.0.2. No Leave/editor,
production, real-account/access, provisioning/deployment/pilot or cleanup.

The complete prior handoff follows; its next-neutral-proof instruction is now historical.

---

## Current decision and next work — KDG first committed request wins, 2026-10-22

Accepted [ADR-0061](../../../platform/docs/architecture/decisions/0061-kdg-first-committed-operation-wins.md) supersedes the earlier KDG capture.create/edit
fingerprint/HMAC selection and fingerprint secret-file/key-backup/restore prerequisite.
A committed duplicate returns its original authorized target/revision receipt even for
changed incoming content, with current authority checked on the privately resolved stored
resource. No payload comparison/fingerprint metadata or automatic algorithm fallback.

Next: bounded first-commit-wins owner-local outcome/consumer proof using existing atomic
tooling, current owner contracts and bounded consuming acceptance. Existing WRITE candidates need explicit future-consumer adaptation
and proof of this selected model; their historical tests do not implement it. Preserve
atomic effects/evidence/outcome, strict input/supported receipt validation, current access,
revision/lifecycle, frozen submitted client snapshots, pending-predecessor blocking and
bounded busy/unresolved recovery; unknown outcomes never allocate a fresh operation.
New intended actions/input use new IDs; no automatic outcome expiry/deletion.

Do not schedule fingerprint-secret archive or key-restore work merely for current KDG.
Ordinary business-data backup/recovery, child privacy and remaining Access/consumer/device/
pilot gates stay binding. Leave/PtS/Identity/Access behavior and all historical code,
SQL/migrations/tests/evidence/synthetic resources remain unchanged. This item changes
only documentation/decisions; no runtime conversion, provisioning, deployment or cleanup.

The complete original handoff follows as historical checkpoints. Earlier “Current”/“Next”
labels and fingerprint/secret prerequisites below are superseded by this current decision.

---

## Current delivery — WRITE fingerprint secret-file candidate, 2026-10-22

The existing builder now has a read-only KDG fingerprint secret-file candidate using
strict protected files, namespace binding and recorded-key loading. Focused65 plus
fingerprint63 and builder62 checks pass. Three review lenses completed; corrections,
read-only retained inspection and final source/leak custody pass, no new deferral.
See [owner evidence](../../../platform/builder-cli/WRITE_SECRET_FILES_EVIDENCE.md).
Local proof uses actual kernel UID/GID10001 mapped from host1002, without Docker or
account/ownership changes. This does not prove deployed host ownership/read-only mounts,
independently encrypted archive or matching data restore; those and consuming KDG APIs
remain gated. Preserve concurrent work, historical proof, Docker resources and the
approved dependency baseline including TypeScript7.0.2. No Leave/editor, production,
real-account/access, provisioning/deployment/pilot or cleanup.

## Current delivery — bounded WRITE atomic outcome candidate, 2026-10-22

The existing builder now has copyable transaction/context/lock/outcome primitives,
with an explicit neutral owner sample and actual restricted PostgreSQL proof. Candidate
acceptance37 plus fingerprint63 and builder62 checks pass. Three review lenses are
complete; corrections, read-only retained inspection and final custody pass. Native
stack stopped normally with all data/resources retained; no new review deferral.
See [owner evidence](../../../platform/builder-cli/WRITE_ATOMIC_EVIDENCE.md).
Access15 and fingerprint foundation remain complete. This does not activate KDG or
complete WRITE: secret-file lifecycle/data+secret recovery and consuming business API
contracts/evidence remain gates. Preserve all concurrent work, historical evidence,
Docker resources and the approved baseline including TypeScript7.0.2. No Leave/editor,
production, real-account/access, provisioning/deployment/pilot or cleanup.

## Current delivery — WRITE fingerprint prerequisite, 2026-10-22

The existing builder now has a copyable JCS/HMAC command-fingerprint candidate, with
KDG-shaped normalized input, recorded-key retry verification and actual scaffold-copy
preservation tests. Focused63 and existing builder62 checks pass; three review lenses
are complete with direct test/doc corrections and no new deferrals. See [owner evidence](../../../platform/builder-cli/WRITE_FINGERPRINT_EVIDENCE.md)
for current verification/review status. This does not complete WRITE or activate KDG.
Next select the remaining owner-local write/context/outcome and secret-file prerequisite
from the existing contract before the first KDG business API. Additional Access variants
still wait for their consumers. Preserve concurrent work and all historical resources;
no Leave/editor, production, real-account/access, deployment, pilot or cleanup.

## Current delivery — KDG organization permission check,2026-10-22

Access15 and POST /v2/check implement the KDG organization check through the existing
owner: nine exact service-policy capabilities, configured organization, current account/
member, app enablement, nonrevoked exact-member grant and durable actor setup. Native
SQL→HTTP lifecycle/isolation verification, independent review and final custody pass; see
[owner evidence](../../../services/access/ORGANIZATION_CHECK_EVIDENCE.md). No real grants or consumer activation were performed.
Legacy v1 checks fail closed pending coordinated PtS account adoption. Other account/
person/discovery/assignment-target variants are implemented when their consuming story
needs them. Leave still requires its own capability and denial acceptance evidence.
Next review remaining WRITE prerequisites for the first KDG business API operation;
do not expand Access variants speculatively. Production/deployment/pilot, Leave/editor,
reset/prune/cleanup and concurrent-document changes remain outside this delivery.

# Resume shared ENV delivery after KDG planning PASS

## Current ACCESS-A increment — strict registry command inputs,2026-10-21

The pure Access input parser now prepares the three version1 platform registry commands
as distinct frozen, representation-redacted records, using the unchanged Identity strict
decoder/envelope helpers. Exact app IDs, literal ASCII permission values, expected absence,
closed reasons and opaque optional evidence are validated without authority/association
checks or I/O. Identity parser/adapter/worker/CLI refuse registry bodies before target,
connection or dispatch. Missing-module acceptance RED preceded implementation; Identity
characterization passed127 tests and focused combined checks passed277 tests.

See [spec](../../../_bmad-output/implementation-artifacts/spec-access-a-registry-command-input.md)
and [owner evidence](../../../services/access/ACCESS_OPERATOR_INPUT_EVIDENCE.md).
Three independent reviews are complete; three test-strengthening groups are verified,
none deferred. Root affected regression1152 PASS47.06s; both composers exit0. All41
historical pins and13 concurrent tracked changes remain unchanged. See owner evidence
for exact commands, log/source hashes and five impact decisions. This input-only Build
is complete; the native stack remains stopped and its historical receipts are preserved.
No SQL, migration, target/resource operation, grant or effective access was added. The
ACCESS-A/B activation gates stay closed. Next work remains protected Access command
execution and exact organization/account/member authorization with coordinated PtS/KDG
adoption/release recovery. Preserve all historical source/evidence, data and concurrent
work. Scaffold fixtures are reusable here; no shared UI, agent-context or ADR change.

## Current ACCESS-A increment — private global registry storage,2026-10-21

Access revision3 stages empty global applications, permissions and matching-application
entry mappings through the existing controlled owner route. Required external actor UUIDs
are non-nil; times finite; app IDs use the exact ASCII grammar and permissions literal
ASCII1–200 bytes including controls/DEL. Both permission unique keys and RESTRICT FKs
remain enforced. New objects are private to access_migrator; no roles/runtime privileges,
Identity FKs, seeds, grants replacement/backfill or capability activation are added.
Private statement guards refuse registry UPDATE/DELETE/TRUNCATE, including noop/empty
and real changes; parent-only TRUNCATE also has ordinary PostgreSQL FK refusal. Commands,
mutable registry behavior and readers require later explicit delivery.

See [spec](../../../_bmad-output/implementation-artifacts/spec-access-a-registry-storage.md)
and [owner evidence](../../../services/access/ACCESS_REGISTRY_STORAGE_EVIDENCE.md).
Final reviewed frame: access-registry-reviewed-20261021. Root verification passed82
aggregate checks, retained inspection and1075 affected tests; both composers passed.
Preparation/aggregate bind132 unchanged sources; all40 historical pins match. Three
review lenses completed and technical findings were patched. Native run normally stopped
with all data/volumes/receipts retained. Restart the retained run before --verify-retained;
private preparation and --all are single-use. Prior frames remain historical. Owner evidence
records an ATDD ordering miss: actual baseline RED followed draft source edits. Existing
portable CI bootstrap and historical subprocess timing follow-ups remain separate.

The ACCESS-A/B activation gate stays closed. v1 remains incompatible/stopped for real
consumers; staged storage creates no effective access. Next bounded work remains protected
registry commands and exact organization/account/member consumer checks, with coordinated
PtS adoption and release/recovery. Preserve all prior data/resources and concurrent work.
No production/provider/real-account/access/deploy/pilot, reset/prune, Leave/editor or push.

## Previous ACCESS-A increment — staged grant membership storage,2026-10-21

Access revision2 adds nullable positive bigint grants.membership_id through the existing
controlled owner route. It preserves opaque IDs, original text attribution/keys/permission
CHECK, forced RLS and runtime read-only access; there is no backfill, Identity FK or grant
activation. Fixed clean/1/2 catalog/history/ACL guards reject unknown state without repair.
Actual synthetic matrix proves boundaries, preserved populated repeat, bounded rollback/
contention/recovery, actual restricted runtime and unchanged genuine Identity18.

See [spec](../../../_bmad-output/implementation-artifacts/spec-access-a-staged-membership-binding.md)
and [owner evidence](../../../services/access/ACCESS_MEMBERSHIP_BINDING_EVIDENCE.md).
Final proof: access-membership-final-optimized-20261021. Fresh preparation and the
59-stage aggregate both bind130 unchanged executed sources; independent retained
inspection also passed; final affected regression1050 passed and both composers exited0.
Three review lenses completed; accepted findings and the final
optimized-Python guard were patched and verified. All39 protected historical source/
reference files remain unchanged. The native run is normally stopped with data and
receipts retained; --verify-retained requires restarting that retained run through dev.py.
--all and private preparation are single-use. Shared-UI and ADR impacts are unchanged;
owner fixture/scaffold tooling, documentation and this handoff are updated. Existing
portable CI bootstrap and intermittent legacy subprocess timing remain follow-ups in
the owner evidence/deferred-work log.

The ACCESS-A/B activation gate stays closed. Current v1 ignores membership identity and
remains incompatible/stopped for real consumers; NULL cannot match. Next bounded work
remains the existing owner registry/command and exact active organization/account/member
consumer contracts, with coordinated compatibility/recovery. Storage alone does not
authorize Access/WRITE/server KDG, PtS adoption, production/provider/real-account/access,
deploy/pilot, reset/prune, Leave/editor or push. Preserve concurrent work and all historical
source/reference/receipt bytes.

## Previous ID-B increment — protected account actor ensure,2026-10-21

Revision18 implements explicit live-account actor setup through the existing restricted
Identity operator/CLI. Separate true-admin role and Auth-owner preparation precede the
controlled migration. The command verifies live Auth and an ordinary profile, preserves
eligible legacy UUIDs, and commits mapping/outcome/event together. Recovery is scoped to
current account-targeted authority. Actor setup creates no person, employment, membership
or grant and never turns login into setup.

See [spec](../../../_bmad-output/implementation-artifacts/spec-id-b-account-actor-ensure.md)
and [owner evidence](../../../services/access/ACCOUNT_ACTOR_ENSURE_EVIDENCE.md).
Reviewed aggregate proof: account-ensure-j9ial0p1 (`--all`,26 PASS labels); previous
handoff frame account-ensure-00zi4tlq and earlier candidate frame
account-ensure-a1f6bk90 and all prior receipts/resources remain. Independent three-lens review,1012 regression tests, both composers, retained catalog/CLI
recovery and preservation checks PASS. Native project normally stopped with all data/receipts
retained. Existing owner-fixture bootstrap portability is deferred; no portable CI setup is claimed. The existing ACCESS-A/B
membership-bound grant activation gate remains mandatory before real consumers; no broader
Access/WRITE/server KDG readiness is implied. Preserve concurrent work and historical
sources; no production/provider/real account/access/deploy/pilot, reset/prune, Leave/editor
or push.


## Previous ID-B increment — protected join/rejoin and seed cutover, 2026-10-21

Revision17 delivers protected first join and explicit rejoin with fresh membership IDs,
empty roles/grants, immutable outcome/event and currently authorized scoped recovery.
Ordinary membership inserts/owner changes refuse; full uniqueness is removed while
active uniqueness/history guards stay. Demo seed execution refuses before side effects;
owned composition requires --no-seeds and an output free of stale generated seed SQL.
See [Build/evidence](../../../_bmad-output/implementation-artifacts/spec-id-b-membership-join-command.md).
Actual restricted/native CLI/races/revocation/response-loss/migration checks and984 tests
pass. Three independent reviews complete: ten patch groups resolved, one proposal
rejected, and the existing ACCESS-A/B binding gap recorded as a blocked activation gate. Final proof: member-join-t1zthz6c-attempt4.
Prior
failed frames and byte-preserved generated-seed archive stay. Next bounded Identity
work is live account verification/account_actor.ensure; do not infer live Auth eligibility
from a retained mapping. Legacy Access can still match org/account grants after rejoin:
Do not activate this cutover for real consumers before separate membership-bound
Access delivery.
Access/WRITE and KDG remain gated. Native project normally stopped; preserve all data/resources
and
concurrent Leave/PtS documents. No production/provider/real account/access/deploy/pilot,
reset/prune, Leave/editor or push.


## Previous ID-B increment — protected membership retirement, 2026-10-21

Revision16 implements exact organization/account/member/revision retirement with server
actor/time and atomic immutable audit/outcome. Replay and scoped CLI outcome lookup
require current authority. Ordinary retirement writes refuse; supported active seeds
and noops remain. Full uniqueness and staged active index stay; joining is not enabled.
See [Build and evidence](../../../_bmad-output/implementation-artifacts/spec-id-b-membership-retire-command.md).
Actual restricted-login/concurrency/revocation/response-loss/upgrade/rollback checks pass;
961 affected tests and both composers pass. All three independent reviews complete;
nine surviving finding groups patched, one contract-inconsistent proposal rejected,
no deferrals. Native Supabase normally stopped with all data/resources retained.
Next is the bounded join/rejoin and coordinated seed/full-uniqueness transition, after
checking its exact owner dependencies; live account verification remains separate.
Fresh synthetic proof is member-retire-ggl0dn_m; preserve its committed fixtures and all
old frames. Mutating qualification stages are single-use; --verify-retained is repeatable.
No real-target/production/provider/access/deploy/pilot, reset/prune, Leave/editor or push.


## Previous ID-B increment — staged membership actor attribution, 2026-10-21

Revision15 adds nullable durable actor references, local RESTRICT FKs and guarded
owner-only changes; populated creation actor is immutable. Legacy attribution/times,
full uniqueness, active index and seeds stay. No automatic real adoption or membership
command activation. See [Build and evidence](../../../_bmad-output/implementation-artifacts/spec-id-b-membership-actor-attribution.md).
Reviewed actual matrix PASS47.815s;936 affected tests and both composers PASS. All three
external review layers complete; all13 findings resolved, no deferrals. The matrix
retains one additional synthetic attributed member/actor for repeat-upgrade proof;
all original rows and old frames stay. Use fresh cases for future full qualification.
Next is scoped
retirement command evidence/outcomes, authorization and protected writer transition;
account_actor.ensure has a separate live Auth/profile verification requirement.
Preserve all failed frames/receipts/data/resources and concurrent work; no real-target,
production/provider/access/deploy/pilot, reset/prune, Leave/editor or push.

## Previous ID-B increment — typed command retry identity, 2026-10-21

The existing owner helper now canonicalizes all four already-parsed command variants
and prepares scope/executor/command/operation-bound outcome lock keys. Actor registration
bytes and its delivered lock tuple remain compatible. See
[Build and requirement-to-test evidence](../../../_bmad-output/implementation-artifacts/spec-id-b-command-retry-identity.md).
Final focused196 and affected863 tests PASS; one-shot blind review complete, no deferrals.
This is pure Python preparation: account-actor/membership execution still refuses before
SQL or target connection. Canonical database14, full uniqueness, seed behavior and all
previous runtime evidence remain unchanged. Authorized owner commands, live-account
verification, protected writers and coordinated seed/full-constraint transition remain
gates before Access/WRITE/server KDG. Preserve all prior receipts/data/resources and
concurrent work; standing real-target/production/Leave/editor/deploy/push exclusions stay.

## Previous ID-B increment — staged active-membership index,2026-10-20

Revision14 stages a partial active-membership unique index while retaining the full
unique constraint and all old writers. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-active-membership-index.md)
and [evidence](../../../services/access/ACTIVE_MEMBERSHIP_INDEX_EVIDENCE.md).
Final actual matrix PASS46.265s;846 affected tests and both composers PASS. Three review
layers complete, no deferrals; native project normally stopped with all data retained.
Canonical14 still forbids historical
duplicates; full-constraint removal requires coordinated owner commands/seeds and
compatibility/recovery. No rejoin/Access/WRITE/server KDG activation is claimed. Preserve
all prior source/history/receipts/data/resources and concurrent work; no real accounts,
provider/access, production/provision/deploy/pilot, reset/prune, Leave/editor or push.


## Previous ID-B increment — one-way membership retirement,2026-10-20

Revision13 prevents retired membership from reactivation or retiming through ordinary
updates/seeds/retries. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-membership-retirement.md)
and [evidence](../../../services/access/MEMBERSHIP_RETIREMENT_EVIDENCE.md).
Final actual matrix PASS35.569s;766 affected tests and both composers PASS. Three review
layers complete, no deferrals. Native project normally stopped with all data retained.
Active seed/noop/read behavior remains supported;
retired seed reactivation deliberately refuses. Unique active/rejoin/seed transition,
authorized retirement/join commands, protected writers/live-account verification,
Access/WRITE/server KDG remain gates. Preserve all prior source/receipts/state/data/
resources and concurrent work; no real-target activation, Leave/editor, deploy or push.


## Previous ID-B increment — membership history retention, 2026-10-20

Identity revision12 replaces three membership/role CASCADE references with RESTRICT,
blocks membership DELETE and protects TRUNCATE through the existing guard. Source-bound
actual reviewed matrix PASS42.081s;715 affected tests and both composers PASS. Three
review layers complete, no deferrals. Native project normally stopped retaining all data. See
[Build](../../../_bmad-output/implementation-artifacts/spec-id-b-membership-retention.md) and
[evidence](../../../services/access/MEMBERSHIP_RETENTION_EVIDENCE.md). Service role already
lacks TRUNCATE; actual Auth-role truncation is verified in a separate prepared lane with
no new grants. Original profile→Auth NO ACTION FK and supported mutable/seed/read behavior
stay. Owner DDL is trusted administration; full role-audit/lifecycle safety is not claimed.

One-way retirement, uniqueness/rejoin, owner commands/account verification, Access/WRITE
and server KDG remain gates. Preserve all historical sources/references, failed frames,
receipts/state/data/resources and concurrent work. No real accounts/provider/access,
production/provision/deploy/pilot, reset/prune, Leave/editor or push.


## Previous ID-B increment — immutable membership binding, 2026-10-20

Identity revision11 makes existing membership id/org_id/user_id immutable through the
existing revision guard. Actual unchanged10 reassignment is characterized; new restricted-
role write/migration/reader/seed final matrix PASS29.541s, source unchanged. See
[Build](../../../_bmad-output/implementation-artifacts/spec-id-b-membership-binding.md) and
[evidence](../../../services/access/MEMBERSHIP_BINDING_EVIDENCE.md). All649 affected tests
and both composers PASS; three review layers complete with no deferrals. Native project
is normally stopped with all data retained. Owner/ACL/trigger/revision and mutable seed
behavior stay.

Retirement/unretirement, uniqueness/rejoin/CASCADE retention, owner commands/live-account
verification and Access/WRITE/server KDG remain gates. Preserve all historical revisions/
references, failed frames, receipts/state/data/resources and concurrent work. No real
accounts/provider/access, production/provision/deploy/pilot, Leave/editor or push.


## Previous ID-B increment — active-organization token claims, 2026-10-20

Identity revision10 filters the existing Auth hook's membership/role/owner claims,
fallback and org_ids to active membership in a nonretired organization. Existing
explicit selected-org behavior and metadata sourcing remain; invalid selection never
silently chooses another membership. Owner/signature/ACL and all other functions stay.
See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-token-hook.md) and
[evidence](../../../services/access/TOKEN_HOOK_EVIDENCE.md) for actual unchanged9 gap,
restricted-role/migration proof and limits. Final actual matrix PASS30.111s;577 affected
tests and both composers PASS. Three review layers complete with no deferrals; the native
project is normally stopped with all data and earlier failures retained.

Membership lifecycle/seed compatibility, other owner commands and the live-account
verification adapter remain Identity gates. Access/WRITE and server KDG are still
pending. Preserve all nine historical sources/references, receipts/state/data/resources,
failed frames and concurrent work. No real accounts/provider/access, production,
provision/deploy/pilot, Leave/editor or push. Use bmad-help for the next bounded item.


## Previous ID-B increment — current-membership legacy role lookup, 2026-10-20

Identity revision9 fixes public.get_user_roles() and binds its existing role rows to the
token's exact active profile/organization/membership. Stale role arrays and app GUCs
supply no substitute authority. Existing function owner/ACLs and Expense wire shape stay;
only that function's canonical definition changes. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-legacy-role-lookup.md)
and [evidence](../../../services/access/LEGACY_ROLE_LOOKUP_EVIDENCE.md) for actual old8
characterization, restricted-role/migration proof, review and preservation receipts.
Final native-parity matrix PASS59.688s;523 affected tests and both composers PASS.
Three independent review layers complete, no deferrals. Native project normally stopped
with all data, failed frames and concurrent work retained.

Token-hook selected-organization behavior remains unchanged. Membership lifecycle and
other owner commands, the live-account verification adapter, Access/WRITE and server KDG
remain gates. Full shared readiness is not claimed. Preserve all historical sources,
references, failed frames/data/resources and concurrent Leave/PtS/Expense/Scribeswell/
brainstorming work. No real account/provider/access, production/provision/deploy/pilot,
Leave/editor or push. Use bmad-help to select the next bounded existing prerequisite.

## Previous ID-B increment — protected profile columns, 2026-10-20

Identity revision8 limits authenticated profile INSERT to id/username and UPDATE to
username/deleted_at. Protected security/actor/attribution fields refuse even in mixed
writes or legacy admin claims. Existing RLS, hooks, seeds and trusted service writers
remain compatible. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-profile-fields.md)
and [evidence](../../../services/access/PROFILE_FIELDS_EVIDENCE.md) for characterization,
actual role/migration proof, review and preservation receipts.
Reviewed-source full22-stage matrix PASS43.923s;474 affected tests and both composers
PASS. Three review layers complete, no deferrals. Native project normally stopped
with all data and failed frames retained.

Account ensure still needs its supported live-account/classification verification adapter;
membership lifecycle and other owner commands, Access/WRITE and server KDG remain gates.
Full ID-B readiness is not claimed. Preserve original sources/references, concurrent work,
all failed frames and retained data/resources. No production or real-account/provider/
access use, Leave/editor, deployment or push. Use bmad-help for the next bounded item.

## Previous ID-B increment — selected-organization target reads, 2026-10-20

Identity revision7 implements the two restricted internal candidate/exact-member reads
selected by the existing substrate contract. Complete UUID-keyset candidates are scoped
to the current organization; point lookup binds the exact account/member/revision.
Dedicated NOLOGIN owner/recipient roles and restrictive policies preserve ordinary
runtime/browser isolation. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-organization-target-projections.md)
and [evidence](../../../services/access/ORGANIZATION_TARGETS_EVIDENCE.md) for actual
migration/read/privilege/currentness/rollback proof, review and preservation receipts.
Reviewed-source full matrix PASS48.563s;432 affected tests and both composers PASS.
Three review layers complete with no deferrals. Native project is normally stopped
with all data, failed frames and resources retained.

These are Identity primitives. Access owns permission filtering before public pagination,
user/setup protected wrappers and effective application access; none is delivered here.
Account ensure still needs its supported live-account/classification verification adapter;
membership lifecycle/hardening, other owner commands, Access/WRITE and server KDG remain
gates. No real account/access/provider changes, production migration/provision/deploy/
pilot, Leave/editor or push. Preserve all concurrent work, original references and all
prior data/resources/receipts/failures. Use bmad-help for the next bounded prerequisite.

## Previous ID-B increment — prepared operator target, 2026-10-20

A thin Identity-local CLI now binds the existing actor.register_system execute/outcome
to an explicitly prepared private native disposable target. It reuses ENV checks and
the existing bounded process helper; no new schema, role, credential, dependency or
runtime service. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-operator-target.md)
and [evidence](../../../services/access/OPERATOR_TARGET_EVIDENCE.md) for source-bound
verification, review, preservation and exact invocation/recovery limits.
Reviewed actual response-loss/replay/recovery/refusal matrix PASS;387 affected tests
and both composers PASS. Three-layer review complete, no deferrals. Native project
is normally stopped with all data retained.

The wrapper requires controlled preparation of the existing synthetic database and
private secret; it performs no provisioning/migration/reset. Timeout/interruption can
follow commit: retain the original operation ID and recover through current-authorized
outcome. No physical network or hosted-CI qualification is claimed. Account mapping,
membership lifecycle/hardening, Access/WRITE and server KDG remain gates; full ID-B is
not complete. Preserve concurrent work, original references and all prior diagnostics,
receipts/state/data/resources. No production, real-account/provider/access, Leave/editor,
deployment or push. Use bmad-help to select the next bounded existing prerequisite.

## Previous ID-B increment — protected system actor command, 2026-10-20

Identity revision6 adds one protected actor.register_system command and original-receipt
lookup through the existing owner. Actor/outcome/event commit atomically; retries,
no-op/conflict, current authority/revocation and immutable evidence are qualified using
actual restricted operator LOGIN. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-actor-command.md)
and [evidence](../../../services/access/ACTOR_COMMAND_EVIDENCE.md). Fresh full matrix:
27 named stages PASS;330 affected tests and both composers PASS. Three-layer review
and all patches are verified, with no deferrals. The native project is normally stopped
with data retained.

No operator CLI or target/credential factory is installed. Callers must supply a trusted
prepared idle connection with bounded transport; SQL/lock/monotonic budgets alone do not
bound stalled commit/network replies. Prepared-target integration, account mapping,
membership lifecycle/hardening, Access/WRITE and server KDG remain gates. Preserve all
original sources/references, concurrent work, failed frames and retained data/resources.
No production or real-account/provider/access use, Leave/editor, deployment or push.

## Previous ID-B increment — protected operator authority, 2026-10-20

The bounded authority foundation adds Identity-owned principal/authority records and
an internal read deriving executor solely from the authenticated original database
login. Exact command/platform/organization/target authority remains distinct; ordinary
join never grants join_owner. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-operator-authority.md)
and [evidence](../../../services/access/OPERATOR_AUTHORITY_EVIDENCE.md) for executed checks
and review disposition. Actual restricted-login/structural/upgrade/refusal/rollback checks
pass across24 named stages;286 affected tests and both composers pass. Independent review
is complete with no deferrals. The native project is normally stopped with data retained.

This foundation performs no setup command effects or outcome retrieval. Next connect
protected execution and durable outcomes/events, with current authority rechecked inside
the short transaction and explicit prepared target binding. Membership lifecycle/hardening,
Access/WRITE and server KDG remain gates. Preserve all concurrent work, original sources,
trusted references and retained receipts/state/resources. No production or real-account use.

## Previous ID-B increment — operator input boundary, 2026-10-20

The four selected Identity setup-command inputs now have an owner-local strict JSON
parser. Validation returns immutable typed requests; it performs no authorization,
account verification, expected-state lookup or writes. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-operator-input.md)
and [evidence](../../../services/access/OPERATOR_INPUT_EVIDENCE.md) for executed checks
and review disposition. No database or Docker resources are needed for this increment.

Next connect the selected protected operator execution boundary: verified executor/
initiator, current per-command authority, target binding and durable outcomes before
provisioning. Membership lifecycle/hardening, Access/WRITE and server KDG remain gates.
Preserve all original sources, concurrent documents, historical receipts/state and Docker
resources. No real account/access/provider changes, Leave/editor or deployment.

## Previous ID-B increment — selected-organization membership read, 2026-10-20

Identity revision4 adds the internal current-account organization projection and
server-maintained membership revision, reusing the existing reader and owner chain.
Actual selected-scope, nullable actor, revision/overflow, legacy upsert/Auth hooks,
clean/adopt/previous-code upgrade, drift refusal and rollback pass. 119 affected tests
and both composer checks pass. All three BMAD reviews are complete with no deferrals;
the native project is normally stopped with data retained. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-current-account-organization.md)
and [evidence](../../../services/access/CURRENT_ACCOUNT_ORGANIZATION_EVIDENCE.md).

This read grants no app admission. Existing uniqueness/CASCADEs/unretire behavior
remain compatible; protected provisioning/outcomes, new-ID membership rejoin/history,
FORCE-RLS/attribution hardening, Access/WRITE and server KDG remain later gates.
No real account/access/provider changes, Leave/editor or deployment. Preserve original
sources/references, concurrent documents, all receipts/state and retained resources.

## Previous ID-B increment — restricted current-account actor read, 2026-10-20

Identity revision3 adds the internal current-account actor projection through the existing
migration owner. Actual restricted-login mapped/unmapped/invalid/deleted reads, cross-account
and legacy-policy isolation, pooled reuse, search-path spoofing, privilege denials,
clean/adopt/previous-code upgrade and rollback all pass. The bounded increment has
90 focused tests and both composer checks passing. BMAD review is complete with no
deferrals; the native target is normally stopped with data retained. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-current-account-actor.md)
and [evidence](../../../services/access/CURRENT_ACCOUNT_ACTOR_EVIDENCE.md).

This read requires verified backend account context and never provisions an actor or
admits an application. Protected provisioning/outcomes, legacy adoption, membership,
Access/WRITE and server-backed KDG remain later gates. No real account/access/provider
changes, Leave/editor or deployment. Preserve concurrent files, original sources/references,
all diagnostics/receipts/state and Docker resources.

## Previous ID-B increment — durable actor persistence, 2026-10-20

The first bounded ID-B increment adds actor/account mapping structures in the existing
Identity chain, with revision-specific trusted verification preserving ID-A's fixture.
Actual clean/adopt/previous-code upgrade, rollback, structural/retention and runtime
privilege tests pass; 40 focused tests and both composer checks pass. Three-layer
review corrections and a complete fresh qualification pass; no implementation deferred.
The synthetic environment is normally stopped with data/resources retained. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-b-actor-foundation.md)
and [evidence](../../../services/access/ACTOR_FOUNDATION_EVIDENCE.md).

This is persistence only. Protected provisioning/operator outcomes, legacy adoption,
membership/current projections, Access/WRITE and server KDG remain later gates.
No implicit actor seeds, real account/provider/access changes, Leave/editor or deployment.
Preserve concurrent documents, original sources/references, receipts/state and resources.

## Previous ID-A increment — verified Identity baseline, 2026-10-20

The first bounded Identity delivery establishes a separate owner migration history,
verified equivalent adoption and explicit composition/release handover. Clean/adopt,
mismatch preservation, actual scoped reads, Auth profile/hook and failure blocking
pass on synthetic PostgreSQL17. See [Build](../../../_bmad-output/implementation-artifacts/spec-id-a-baseline.md)
and [evidence](../../../services/access/IDENTITY_BASELINE_EVIDENCE.md).

BMAD review and corrections are complete: 23 focused tests, both composition checks,
actual rollback/history/role/seed/populated-hook regressions pass. Synthetic environment
is normally stopped with data retained. Legacy grants are characterized, not silently hardened.
Exact legacy owner/ACL differences need explicit disposition; no production adoption
or password/provider sign-in is qualified. Actors/membership hardening, Access v2,
WRITE, public scaffold generation and server-backed KDG remain pending. Preserve all
concurrent source/documents, receipts/state and resources. No Leave/editor, live-account/
provider/access changes, infrastructure/deployment or real-data action.

## Previous P1/SERVICE increment — app-owned OpenAPI client, 2026-10-20

Completed the bounded browser/API client boundary through the existing builder
and platform/api-client owner: owner OpenAPI export, generated app-owned contracts,
typed health client, real browser success/unavailability and regeneration after
owner DTO edits. See
[Build](../../../_bmad-output/implementation-artifacts/spec-scaffold-api-client.md)
and [evidence](../../../platform/api-client/EVIDENCE.md).

Implementation and acceptance verification pass:62 builder tests,7 CLI tests,2 health-client tests,
TS7/schema checks and fresh service/application/browser proofs. DTO drift fails then
regeneration succeeds; custom code survives and a real outage displays unavailable.
The tool owns pinned compiler6.0.3; app/compiler commands stay7.0.2. All three
BMAD review layers completed: seven patch groups, three low rejections, one false
and no deferrals.2508 unrelated prior files remain unchanged.
Public generation, current Auth/Access and full P1/SERVICE remain pending. Preserve
all concurrent documents and historical receipts/state/resources. No Identity/Access/
WRITE/KDG/Leave/editor, owner migration, account/provider, Docker/provision/deploy
or real-data action follows from this item.

## Previous P1/SERVICE increment — explicit module import, 2026-10-20

Completed bounded initial extension import through the existing installer and
application proof. Imported text modules become application-owned; reruns
preserve edits/additions/deletions without relying on original sources. See
[Build](../../../_bmad-output/implementation-artifacts/spec-scaffold-extensions.md)
and [evidence](../../../platform/builder-cli/EXTENSION_EVIDENCE.md).

Completed:60 builder tests, type/schema checks and fresh reviewed application proof
pass. Imported owner behavior is checked in real Chromium with the original source
unavailable; wrong-text negative fails with teardown confirmed. Service regression
remains source-current. Review: six patches, five low rejections, one false, no
deferrals.2523 protected prior files unchanged.
Public generation, dependency inference, later
import changes, current Auth/Access and full P1/SERVICE remain pending. Preserve
source, historical state/proofs/resources and concurrent work. No Leave/editor,
owner migrations, account/provider changes, Docker cleanup, provisioning/deployment
or real-data action.

## Previous P1/SERVICE increment — safe scaffold reruns, 2026-10-20

The user approved the bounded preservation plan. Implementation uses the existing
builder's seed/generated ownership map and disposable application proof. It preserves
edited owner seeds/custom files, refuses generated conflicts before writes, and
restores journal-backed interrupted installation before reuse. Uncertain recovery
metadata refuses safely; see the documented limits. See
[Build](../../../_bmad-output/implementation-artifacts/spec-scaffold-preservation.md)
and [evidence](../../../platform/builder-cli/PRESERVATION_EVIDENCE.md).

Completed:46 builder tests, type/schema checks and fresh application proof pass,
including real Chromium with preserved custom shell text. Service regression remains
source-current. Review addresses11 of12 findings, rejects one low with documented
limits, and defers nothing.2521 protected prior files remain unchanged.
Public generation,
extension import, current Auth/Access and full P1/SERVICE remain pending. Preserve
concurrent work and historical proofs/state/resources. No Leave/editor, migrations,
account/provider changes, Docker cleanup, infrastructure, deployment or real-data use.

## Previous P1/SERVICE increment — application shell proof, 2026-10-20

The existing builder renders a presentational React/Vite shell plus owning HTTP
health shell through `test:generation:application`. A fresh copied root workspace
uses an npm-extended root lock and selective offline installation; strict TS7/Vite,
independent API tests and actual desktop/mobile Chromium checks pass. See
[Build](../../../_bmad-output/implementation-artifacts/spec-scaffold-application-bootstrap.md),
[runbook](../../../platform/builder-cli/README.md#disposable-application-bootstrap) and
[evidence](../../../platform/builder-cli/APPLICATION_BOOTSTRAP_EVIDENCE.md).

Next is bounded safe generation/custom-code preservation through this builder.
Normal owner installation/regeneration, current Auth/Access and full P1/SERVICE
remain unproven; candidates stay generation_ready:false. No KDG editor, Leave,
duplicate generator or vendor interception work. Keep existing owner boundaries,
approved pins, concurrent documents and all previous receipts/state/resources.
Production, real-data use, account/provider changes and deployment remain excluded.

## Previous P1/SERVICE increment — disposable service output, 2026-10-20

The existing builder now renders a service-only health/safe-error shell through its
internal `test:generation` harness. The output resolves its own pinned Python lock
and runs real loopback HTTP tests in two fresh offline installations. See
[Build](../../../_bmad-output/implementation-artifacts/spec-scaffold-service-bootstrap.md),
[runbook](../../../platform/builder-cli/README.md) and
[evidence](../../../platform/builder-cli/SERVICE_BOOTSTRAP_EVIDENCE.md).

This proves bounded standalone output, not service authentication/current Access or
complete P1/SERVICE. Candidates remain unpromoted, generation_ready:false. The subsequent
application-shell proof is recorded above; normal generation,
regeneration/custom preservation and current Access integration remain explicit work.
Preserve historical output/receipts/resources and concurrent documents. No second
generator, vendor interception prerequisites, Leave/editor or production/pilot work.

## Previous P1/SERVICE increment — recipe preflight, 2026-10-20

The existing builder now has a read-only `validate:recipe` command, version1 input
schema and candidate catalogue. It checks explicit application/service choices and
safe repository references. Valid input reports `generation_ready:false`; this does
not deliver or promote generated output. See [Build](../../../_bmad-output/implementation-artifacts/spec-scaffold-recipe-preflight.md),
[runbook](../../../platform/builder-cli/README.md#supported-recipe-preflight) and
[evidence](../../../platform/builder-cli/RECIPE_PREFLIGHT_EVIDENCE.md).

The subsequent disposable service output proof is recorded above. Keep initial
generation, regeneration/custom preservation and current narrow Access proof explicit;
do not start a second generator, vendor interception qualifier, Leave implementation
or KDG editor. Owner migrations and Identity/Access/WRITE remain their own work, with
no premature full scaffold/application readiness claim. The approved dependency
baseline including TS7.0.2 and the normal Supabase path below remain active. Preserve
concurrent documents and historical receipts/state/resources. No production/pilot.

## Current direction — lean Supabase CLI, approved 2026-10-20

The user explicitly approved trusting normal Supabase local lifecycle and keeping
repository code proportional to present development needs. Stop adding per-service
Docker interception prerequisites. Use the thin CLI route in existing dev.py with
explicit --supabase executable, target and run UUID. Supabase owns service startup/
shutdown/local reset; repository guards select the disposable target/config, local
Docker socket and localhost bridge. Existing owner migrations/fixtures and current
application authorization remain separate. No new generator or generic service.

[Course correction](../../../_bmad-output/planning-artifacts/sprint-change-proposal-2026-10-20-lean-env.md)
and [Build](../../../_bmad-output/implementation-artifacts/spec-env-native-cli.md) record
the approved scope. [Active runbook](../../../platform/deployment/DEVELOPMENT.md) gives
normal commands; [evidence](../../../platform/deployment/ENV_NATIVE_CLI_EVIDENCE.md)
records52 passing affected tests and actual native start/repeat-start, persistence
across stop/restart, local reset of only new synthetic sentinel data, post-reset
DB/Auth reachability, localhost exposure and final normal stop. Review is complete:
8 findings patched,1 low rejected, none deferred. An integration metadata assertion
mistook unrelated renamed containers for lost IDs; read-only reconciliation confirms
all prior IDs remain. Original failure/delta is retained; cause of renames/additions
was not observed.609 protected files/index pass audit.

Preserve all historical qualifier source/receipts/state/resources and concurrent
Leave/PtS/Expense/brainstorming work. Their old “next boundary” instructions below
are historical, not the active plan. Cleanup/retirement is a separate reviewable
inventory. TS7.0.2 and approved baseline/ports stay. No production/account/provider,
infrastructure/deployment or real-data pilot changes. Supabase reachability alone
is not Identity/Access/WRITE/KDG/scaffold/device readiness.

Use the normal stack for later existing owner migrations/fixtures and application-
facing work; continue the bounded scaffold increment above before dependent work.
Full app/sign-in/provider/device acceptance
remains separate. The synthetic run is stopped, its native state/data retained;
follow the active runbook to resume it. Historical source/resource retirement needs
a separate inventory/proposal, not broad deletion.

## Historical checkpoints

Current continuation — 2026-10-20: the next bounded ENV item adds an internal GoTrue
owner pre-start/refusal boundary after healthy owned Kong. Current image defaults,
owner/PG/Kong custody and all three closed service intents are checked without
GoTrue dispatch. ATDD/focused verification and review complete:88 selected methods
pass across three calls on identical58-file bindings. Four review improvements are
patched; six concurrent prototype findings are outside this item and preserved.
All572 protected files/index pass audit; no new review deferrals.
See [boundary evidence](../../../platform/deployment/ENV_GOTRUE_BOUNDARY_EVIDENCE.md)
and [Build](../../../_bmad-output/implementation-artifacts/spec-env-gotrue-owner-boundary.md).
This private prerequisite adds no public qualification/startup path or readiness fact.
Next is public boundary control wiring, then safe disposable/effective-container and
owned lifecycle/functional Auth proof. Preserve original receipts/resources/concurrent
work; changed-source actual work needs fresh prerequisites. All ENV/scaffold/dependent
and production/pilot gates remain. Earlier completed profile checkpoint follows.

Current continuation — 2026-10-20: the separate long-running GoTrue create profile
now contains the pinned builder's58-entry public environment, network-only9999,
auth alias and source health settings. The migration job is unchanged. Acceptance
RED, focused tests and independent pure publisher env/container/argv conformance
pass. Final81 affected and2 process methods pass on the same58-file frame; all ten
review findings are patched. The earlier combined-run timeout remains unexplained
and preserved; later passes do not establish its cause. See
[GoTrue profile evidence](../../../platform/deployment/ENV_GOTRUE_PROFILE_EVIDENCE.md) and
[Build](../../../_bmad-output/implementation-artifacts/spec-env-gotrue-service-profile.md).
No creation/admission/lifecycle is enabled; the ordinary classifier still refuses it.

Next: retained-owner GoTrue pre-start boundary, current selected/effective image and
PG/Kong custody, then a separately safe disposable service lifecycle/functional Auth
proof. This profile does not prove complete native CLI resolution or actual image/
container settings. No host Docker access, migrations/account changes or functional
Auth claim in this item. Fresh prerequisites precede any changed-source actual
startup; runtime/fresh setup, remaining ENV/scaffold and dependent Identity/Access/
WRITE/server KDG stay gated. Preserve all concurrent work/receipts/resources, existing
owners, TS7.0.2/mail15484 and production/real-data/Leave/editor approval boundaries.

Current continuation — 2026-10-20: bmad-help selects the remaining native-key fixture
prerequisite after the actual Kong lifecycle checkpoint. The existing fixture now
uses fixed public publisher opaque defaults and exact HS256 anon/service_role tokens.
Acceptance RED, independent HMAC and exact pinned-source execution under verified
Node26.11.1 establish the bytes; 80 distinct selected methods pass across recorded frames, with final9 methods on48
unchanged bindings. Independent review addresses all six findings, none newly deferred. See
[native-key evidence](../../../platform/deployment/ENV_KONG_NATIVE_KEYS_EVIDENCE.md) and
[Build](../../../_bmad-output/implementation-artifacts/spec-env-kong-native-keys.md).
No new runtime signer, credential input, generator or service is introduced.

This increment does not access host Docker or qualify functional Auth/full native CLI
resolution. The actual lifecycle checkpoint below is historical on the placeholder-
key frame; changed-source startup requires fresh prerequisites. Next bounded owner
work is the selected GoTrue service profile/setup/custody and functional routing,
then remaining ENV services and consuming scaffold proof. All runtime/fresh-setup/
Identity/Access/WRITE/server KDG gates remain. Preserve receipts/resources/concurrent
work, TS7.0.2/mail15484, existing owners and all original authorization boundaries.

Current checkpoint — 2026-10-20: the nullable OomKillDisable correction now passes
actual disposable Kong create/transfer/health/shutdown/disposal with normal cleanup.
True and wrong types still refuse; create/transport/custody/deadlines are unchanged.
ATDD/focused TDD covers156 distinct selected methods across retained source frames;
the failed fixture-loader and selector invocations are preserved explicitly. See
[OOM evidence](../../../platform/deployment/ENV_KONG_OOM_DEFAULT_EVIDENCE.md) and
[Build](../../../_bmad-output/implementation-artifacts/spec-env-kong-null-oom-default.md).
The first new image qualification failed at the registry and retains its incomplete
lock; a separate fresh run qualifies with two-second request spacing inside unchanged
limits. That does not explain the original registry response. No runtime execution
retry or recovery cleanup was needed. The original Docker identities are preserved.
Ordinary API-default compatibility also passes with normal cleanup; independent
review is complete with six findings addressed and no new review deferrals. Final
three targeted methods pass on48 bindings; broader tests remain tied to recorded frames.
Next: select the next bounded existing ENV service/native-key/functional Auth prerequisite and
consuming scaffold proof. Full runtime/fresh setup remain false. Identity/Access/WRITE,
server KDG, Leave/editor and production/pilot remain gated. Preserve all concurrent
work, receipts/resources, TS7.0.2/mail15484 and original approval boundaries.

Earlier checkpoints below are historical; the current checkpoint supersedes their
null-OOM blocker and next-action wording.

Latest correction: omitted null Config.OnBuild and reordered identical proc protections
are accepted by the existing validator, with hostile shapes still refused. ATDD/focused
TDD and154 distinct selected methods pass across retained source-bound calls. Fresh actual run b32e04df-ffb0-4a36-ab23-c66e5b1f29ba
reaches running Kong but refuses post-start HostConfig.OomKillDisable=null; the OOM-field
allowlist still expects false. No ordinary control or actual execution retry followed.
See [correction evidence](../../../platform/deployment/ENV_KONG_PROJECTION_EVIDENCE.md)
and [Build](../../../_bmad-output/implementation-artifacts/spec-env-kong-projection-correction.md).
Next: characterize and correct only the newly observed null OOM default, retaining
true/wrong-type rejection and unchanged create/transport/custody/deadlines, then use
fresh receipts for actual qualification. Exact failed-run cleanup was separately
approved and completed after rechecks, with both exits0/no force/four404 checks.
A sanitized partial observation fixture reproduces the next OOM blocker offline.
Runtime/ENV/scaffold/dependent gates stay open.

Previous actual qualification: fresh preparation/toolchain/image prerequisites pass on
491d7c685fd4c6e4294bf04f5a3373d59b895d33, but the actual Kong control refuses
startup/unsafe_create. Read-only diagnosis identifies omitted null Config.OnBuild and
identical masked-path members returned in a different order. Kong was created,
PG was running; all four retained resources were subsequently removed under separate
exact cleanup approval after rechecks, with PG exit0 and no force. No execution retry
or ordinary compatibility control was run. See [actual evidence](../../../platform/deployment/ENV_KONG_ACTUAL_EVIDENCE.md)
and [verification Build](../../../_bmad-output/implementation-artifacts/spec-env-kong-actual-qualification.md).
Next: characterize and correct these two effective-projection differences through the
existing validator with ATDD/focused TDD, retaining hostile-field/path rejection; then
qualify a new source-bound disposable run. The actual ENV gate remains failed/open.

Current completed bounded increment: the existing owner now supports the explicit
synthetic disposable Kong create/transfer/start/health/stop/disposal lifecycle after
all existing setup/boundary proofs. Final reviewed verification passes190 selected
methods;427 distinct methods pass across the retained source-bound calls, not all
rerun on the final bytes. Three review layers complete:10 findings patched,1 rejected,
no review deferrals. See [Build record](../../../_bmad-output/implementation-artifacts/spec-env-kong-owned-lifecycle.md)
and [evidence](../../../platform/deployment/ENV_KONG_EXECUTION_EVIDENCE.md).
Existing snapshot owners reuse parent traversal only within each fresh observation,
retaining file reads/checks and final parent identity checks. Earlier pre-Kong timing
failures remain unexplained; one medium-unverified investigation remains deferred.
The synthetic checkpoint previously selected fresh actual Kong qualification,
then remaining ENV services/native-token/functional Auth routing and consuming scaffold
proof before Identity/Access/WRITE/server-backed KDG. Runtime/fresh-setup readiness
remain false. Preserve concurrent documents, receipts/resources, TS7.0.2/mail15484
and existing approval boundaries. This increment used synthetic peers only.


Previous completed bounded ENV increment: the Kong boundary now checks the current
selected image's exact API 1.48 Config and validates a separate disposable create
profile with no restart/logging, resource bounds, no mounts and loopback-only publish.
Both source and disposable creates stay refused; no Kong runtime action is admitted.
166 final selected methods pass across retained calls (160 affected + 6 process),
no skips. Three reviews complete: seven findings patched, no new deferrals. See
[Build record](../../../_bmad-output/implementation-artifacts/spec-env-kong-disposable-profile.md)
and [evidence](../../../platform/deployment/ENV_KONG_DISPOSABLE_PROFILE_EVIDENCE.md).
The evidence explicitly records the corrected post-draft baseline comparison and
missed initial acceptance-first ordering. Runtime/fresh setup stay false and the
original CLI stays terminated. Next: owner Kong create/transfer/effective-container
custody/health/disposal, then remaining ENV services and consuming scaffold proof.
Native-key/functional Auth routing remains unproved; dependent Identity/Access/WRITE
and server-backed KDG remain gated.

Previous bounded ENV continuation: binary archive transport now supports the existing
persistent canonical PUT archive route with 65536-byte body and 1024-byte header bounds.
Other requests retain 16384 aggregate bytes. Private source-derived Kong transfer,
PG compatibility, limits and failure/no-replay checks pass with 67 affected tests.
Three reviews complete: five improvements patched, no new deferrals.
See [Build record](../../../_bmad-output/implementation-artifacts/spec-env-bounded-archive-transport.md)
and [evidence](../../../platform/deployment/ENV_ARCHIVE_TRANSPORT_EVIDENCE.md).
This grants no Kong execution: creation stays refused, original CLI stays terminated,
and runtime/fresh setup remain false. Next: safe Kong profile/image defaults/native
keys/custody/health/disposal, remaining ENV and consuming scaffold proof. Dependent
Identity/Access/WRITE and server-backed KDG remain gated.

Previous completed ENV increment: source-derived Kong pre-start profile/refusal boundary follows
the verified owner setup tail. Exact request and three-file in-memory transfer are
validated; Kong create stays refused. A separate fact appears only after normal
owned cleanup; the CLI stays terminated and runtime/fresh-setup readiness stay false.
See [Build record](../../../_bmad-output/implementation-artifacts/spec-env-kong-prestart-boundary.md)
and [evidence](../../../platform/deployment/ENV_KONG_BOUNDARY_EVIDENCE.md).331 distinct
selected tests pass across retained calls; reviewed profile/archive48 and process5
checks pass on the final snapshot. Three-layer review is complete:8 findings patched,
3 rejected with evidence, no new deferrals. No actual Docker/native publisher-conformance/full-suite claim.17 concurrent
files/index and52 prior prerequisite files remain unchanged; Docker is untouched.
Next: Kong owner execution lifecycle (image defaults, bounded three-file transport,
custody, health and disposal), remaining ENV and consuming scaffold proof. Dependent
Identity/Access/WRITE and server-backed KDG stay gated.

Previous completed ENV item: actual disposable-Docker qualification of the owner
post-Auth setup tail on source1bc9837. Fresh preparation/toolchain/image qualification
and both tail/ordinary API-default controls pass with normal cleanup. See
[Build record](../../../_bmad-output/implementation-artifacts/spec-env-post-auth-tail-actual.md)
and [actual evidence](../../../platform/deployment/ENV_POST_AUTH_TAIL_ACTUAL_EVIDENCE.md).
Both controls retain runtime_ready=false/fresh_setup_completed=false and terminated
CLI semantics.17 concurrent files/index,39 historical prerequisite files,74 source/test
bindings and all preexisting Docker identities are preserved. No new runtime behavior
or full-suite claim. Next: bounded ENV service lifecycle (check Kong/GoTrue selected
ordering first) and consuming scaffold proof; dependent Identity/Access/WRITE and
server-backed KDG remain gated.

Previous completed ENV increment: owner-completed post-Auth setup tail and private
current-branch custody, after verified API default privileges. See
[Build record](../../../_bmad-output/implementation-artifacts/spec-env-post-auth-setup-tail.md)
and [evidence](../../../platform/deployment/ENV_POST_AUTH_SETUP_TAIL_EVIDENCE.md).
Final282 selected tests pass, including public qualifier routing and process
expiry/interruption. Three review layers and identity/path corrections complete;
two unverified operational investigations are deferred with original evidence.
No additional SQL or resumed CLI execution is admitted. Both runtime_ready and
fresh_setup_completed remain false; no actual Docker/full-suite proof is claimed.
All17 concurrent files/index,39 historical prerequisite files and uncertain Docker
resources remain preserved. Next: remaining ENV setup/lifecycle and consuming
scaffold proof, with fresh source-bound prerequisites before actual qualification.
Identity/Access/WRITE and server-backed KDG remain gated.

Previous completed ENV increment: safe owner-check timeout observations through the
existing error/resource owners. See
[Build record](../../../_bmad-output/implementation-artifacts/spec-env-owner-timeout-diagnostics.md)
and [evidence](../../../platform/deployment/ENV_OWNER_TIMEOUT_DIAGNOSTICS_EVIDENCE.md).
ATDD/focused TDD and three-layer review complete. Final337 distinct selected cases
pass across recorded calls, including all four selected process controls together.
The combined network group retains its timing failure; unchanged isolated repeat
passes, without explaining it. Three follow-ups are recorded: remaining direct
idle/budget diagnostic coverage and unverified network/CLI-liveness investigations.
Original actual timeout causes remain unconfirmed; checks, deadlines, custody and
retained resources are preserved. No actual Docker/full-suite/runtime-readiness
claim follows. Next: remaining ENV setup/CLI continuation and consuming scaffold
proof, with fresh source-bound prerequisites before any actual qualification.
Identity/Access/WRITE and server-backed KDG remain gated.

Previous completed ENV increment: guarded post-Auth default-privilege owner execution.
The existing retained owner applies the exact source SQL and independently checks
its result before normal owned cleanup. Final 674 tests pass across 48 partitions;
actual owner, eleven-case SQL matrix and ordinary backend/catalog controls pass on
reviewed source. Three independent reviews complete; four operational investigations
remain deferred with original failures retained. See
[owner evidence](../../../platform/deployment/ENV_API_DEFAULT_PRIVILEGES_OWNER_EVIDENCE.md)
and [Build record](../../../_bmad-output/implementation-artifacts/spec-env-api-default-privileges-owner.md).
The approved exact four-resource cleanup is complete; a later failed backend run's
unused volume/empty bridge remain preserved. No recovery adoption/replay occurs.
Next: investigate retained failures and remaining post-Auth setup/CLI continuation,
full ENV/scaffold proof. Runtime/fresh-setup and dependent readiness remain false.

Previous completed continuation: rollback-only API default-privilege semantics
through the existing ENV test owner:146 owner tests and final actual apply/omitted/
extra controls pass, including five oracle-sensitivity corruptions. See
[semantic evidence](../../../platform/deployment/ENV_API_DEFAULT_PRIVILEGES_SEMANTICS_EVIDENCE.md)
and [Build record](../../../_bmad-output/implementation-artifacts/spec-env-api-default-privileges-semantics.md)
for exact tests/results. All five review findings patched, none newly deferred.
The13 retained files are unchanged; final run resources are absent and prior uncertain
resources preserved. This fixture does not admit runtime-owner dispatch or resume
CLI setup. That checkpoint preceded the owner integration above. Remaining setup/runtime/
scaffold proof and dependent gates remain open.

Latest bounded continuation (2026-10-19): the existing ENV post-Auth owner now
constructs/validates the next source-derived API default-privilege request and
proves transport refusal without dispatch. See
[evidence](../../../platform/deployment/ENV_API_DEFAULT_PRIVILEGES_REQUEST_EVIDENCE.md)
and [Build record](../../../_bmad-output/implementation-artifacts/spec-env-api-default-privileges-request.md).
The CLI remains terminated; no additional SQL executes. This is construction/refusal
proof only at that checkpoint. Subsequent setup/CLI continuation and
runtime/scaffold acceptance remain open before dependent work. Prior actual/full
receipts remain prior-source evidence; preserve them and uncertain resources.

2026-10-14. Five epics/19 stories and shared owner boundaries are approved. The sole
owner acknowledged all efforts; TypeScript 7.0.2/newest stable baseline is selected.
Planning readiness is PASS; runtime prerequisites/pilot/release readiness are unproven.
The user separately approved beginning bounded shared-platform implementation through
bmad-help/bmad-build with ATDD/focused TDD and isolated synthetic local/CI verification.
Production migrations, access/account changes, infrastructure provisioning, deployment
and real-data pilot use remain outside that approval. Do not repeat acknowledgement
or requirements gathering, implement Leave, or begin with the questionnaire editor.

First selected existing owner item: ENV, before P1/SERVICE and Identity/Access/WRITE.
Its guarded target-preparation increment is implemented; see
[delivery evidence](../../../platform/deployment/ENV_PREPARATION_EVIDENCE.md),
[actual command/runbook](../../../platform/deployment/DEVELOPMENT.md) and
[Build record](../../../_bmad-output/implementation-artifacts/spec-env-kdg-target-preparation.md).
Preparation validates the target and records protected run/source identities only.
`runtime_ready` remains false. No lifecycle command starts an undelivered adapter;
`up` now performs the prerequisite checks described below before that refusal.
The next bounded increment also qualifies the six selected executable tools, including
TypeScript 7.0.2, with an immutable run-bound receipt; see
[toolchain evidence](../../../platform/deployment/ENV_TOOLCHAIN_EVIDENCE.md).
This is Linux x86_64 GNU tooling proof only. Docker 27.0.3 fails the documented >=28
loopback-isolation prerequisite; no shared-daemon upgrade or runtime startup occurred.
The next ENV increment enforces that prerequisite in `dev.py up`, after read-only
validation of an existing preparation; see
[Docker gate evidence](../../../platform/deployment/ENV_DOCKER_GATE_EVIDENCE.md).
Even supported Docker still refuses the undelivered runtime adapter. Source-bound
preparations/tool receipts need a fresh UUID after the dev.py change.
Preparation now also materializes protected run-local Supabase config with immutable
byte binding, disabled repository SQL inputs and unused services; see
[configuration evidence](../../../platform/deployment/ENV_CONFIGURATION_EVIDENCE.md).
The CLI project ID encodes the full UUID in39 characters to avoid actual CLI truncation;
run directory/argument UUIDs remain canonical. This is config/parser proof only.
The [ENV Python baseline fixture](../../../platform/deployment/ENV_PYTHON_BASELINE_EVIDENCE.md)
also resolves the approved Python subset into a generated hash lock and executes it
in isolated wheel-only environments. This is dependency compatibility proof; each
application/service still owns its own locks, and no Identity/Access/WRITE is implemented.
The [frontend baseline fixture](../../../platform/deployment/ENV_WEB_BASELINE_EVIDENCE.md)
has passed compatibility checks through the canonical root lock with preserved owner
manifests and disposable installs. Shared/client/Scribeswell builds, synthetic component/
native tool checks,98 old/new browser fixtures and built Vite8 browser smoke pass.
Independent review is complete, with32 proof guards passing and none deferred.
UI-business retains identical preexisting standalone diagnostics. The selected Supabase
WebAuthn declarations conflict with TS7 DOM types: the fixture explicitly reproduces
that diagnostic and excludes third-party declaration checking only. This is not full
declaration coherence or KDG/Auth/runtime readiness. See the completed
[Build record](../../../_bmad-output/implementation-artifacts/spec-env-web-baseline-qualification.md)
for evidence before selecting the remaining ENV/scaffold work.
The next ENV increment qualifies four planned base-image manifest identities through
the existing pinned CLI and primary ECR metadata; see
[base-image evidence](../../../platform/deployment/ENV_BASE_IMAGE_EVIDENCE.md).
Public collection and immutable repeat pass after13 review fixes, none deferred. This
retains index/Linux-amd64 digests only: no layers, startup, helper-set completeness,
runtime image binding or live deployment PostgreSQL compatibility is qualified.
The preceding completed ENV increment is the
[guarded startup invocation](../../../_bmad-output/implementation-artifacts/spec-env-startup-invocation.md):
final positive/negative controls and245 deployment tests pass; independent review
fixed11 findings, rejected one with evidence and deferred none. It constructs the
selected CLI invocation and proves
its first PostgreSQL create through private Docker process fixtures, refusing that
create. Actual startup/network/digest enforcement stays unqualified; see
[scope and evidence](../../../platform/deployment/ENV_STARTUP_INVOCATION_EVIDENCE.md).
Its necessary image-owner repeat-only fix changes that source binding; use the fresh
qualified run recorded in startup evidence rather than earlier image receipts.
The preceding completed ENV Build is [run-network acquisition](../../../_bmad-output/implementation-artifacts/spec-env-run-network.md).
Final 26 network tests, 271 deployment tests and 15 private-daemon public controls pass;
all nine reviewer instances and one evidence correction are fixed, none deferred. The adapter acquires/verifies the reserved bridge and
constructs startup arguments with its verified ID; real up remains blocked. See
[network evidence](../../../platform/deployment/ENV_RUN_NETWORK_EVIDENCE.md).
The shared transport/source binding changed: use a fresh preparation; earlier
image/tool/startup run receipts are retained but stale, not repaired.
The preceding completed ENV Build is [immutable first-create selection](../../../_bmad-output/implementation-artifacts/spec-env-immutable-first-create.md).
Final actual pinned CLI proof maps PostgreSQL to its qualified Linux/amd64 child digest
and refuses create; all 278 deployment tests and four negative public controls pass.
Independent review fixed seven findings, none deferred. This is construction/selection proof only: real digest
execution enforcement and full startup remain open. See
[immutable-create evidence](../../../platform/deployment/ENV_IMMUTABLE_CREATE_EVIDENCE.md).
The startup/image source changes require fresh owner qualification; retain earlier
receipts unchanged rather than repairing them.
The preceding completed ENV Build is [run-owned database-volume acquisition](../../../_bmad-output/implementation-artifacts/spec-env-run-volume.md).
It aligns the reserved volume name with the pinned CLI and verifies the exact ENV/CLI
ownership labels and local-driver profile through the existing Docker transport.
Final 299 deployment tests and 20 public controls pass; eight review instances fixed,
none deferred. Two cleanup-test polling races were also corrected. No real volume was
created and real up remains gated. See [volume evidence](../../../platform/deployment/ENV_RUN_VOLUME_EVIDENCE.md).
Volume metadata does not prove immutable identity, emptiness or absence of attachments.
Use the fresh final run in that evidence; preserve the interrupted run and older
receipts unchanged. Continue bounded ENV execution-time enforcement/full startup and
scaffold prerequisites before dependent Identity/Access/WRITE or KDG server delivery.
The preceding completed ENV Build is [daemon-local image identity verification](../../../_bmad-output/implementation-artifacts/spec-env-daemon-image-identities.md).
It binds qualified child manifests to daemon-reported config identities and transfers
those observations into guarded startup fixtures. Final 315 deployment tests and 17
public controls pass; seven review instances fixed, two disproved, none deferred.
Fresh run 26946863-91af-4e92-b9bd-ceca8201bcf2 preserves all 13 evidence files and source
bindings. Real up still refuses docker_28_required; no container was executed. These
are daemon-reported observations, not independent byte verification or execution-time
continuity. See [image observation evidence](../../../platform/deployment/ENV_DAEMON_IMAGE_EVIDENCE.md).
The preceding completed ENV Build is [complete first-create invocation validation](../../../_bmad-output/implementation-artifacts/spec-env-first-create-profile.md).
It validates the full pinned PostgreSQL command and container-input environment before
immutable substitution and refused dispatch. Final 325 deployment tests and eight public
controls pass; all ten review instances fixed, none deferred. Fresh run
`dd2afb69-8065-4304-ba71-e244a1539bc9` preserves thirteen evidence files and source bindings.
Real up still refuses `docker_28_required`; no container or bootstrap SQL was executed.
This proves source/profile conformity and custody through refused dispatch, not execution
continuity, bootstrap semantic safety or full runtime readiness. See [profile evidence](../../../platform/deployment/ENV_FIRST_CREATE_PROFILE_EVIDENCE.md).
The preceding completed ENV Build is [PostgreSQL create-to-start proof](../../../_bmad-output/implementation-artifacts/spec-env-create-to-start.md).
It extends only the private synthetic fixture through validated file transfer to a
refused first start, preserving existing refused-create proof. All 338 deployment tests
and twelve public controls pass; all ten review instances fixed, none deferred. Fresh
run `26c17c4a-9896-4940-b712-be9d1c80be0f` preserves thirteen evidence files and source
bindings. Real up still refuses `docker_28_required`; no container or bootstrap SQL ran.
See [lifecycle evidence](../../../platform/deployment/ENV_CREATE_TO_START_EVIDENCE.md).
The preceding completed ENV Build is [per-operation daemon connection continuity](../../../_bmad-output/implementation-artifacts/spec-env-daemon-session.md).
It keeps version and resource requests on one bounded connection in each existing
network/volume/image adapter, without reconnect or replay. All 358 deployment tests and 42
public controls pass; eleven review findings fixed, one disproved, none deferred. Fresh
run `2037418f-ce7d-49b0-9c2b-65f5e65fc454` preserves thirteen evidence files and source
bindings. Real up still refuses `docker_28_required`. This is per-operation continuity,
not combined startup continuity, resource exclusivity or runtime readiness. See [session evidence](../../../platform/deployment/ENV_DAEMON_SESSION_EVIDENCE.md).
The preceding completed ENV Build is [combined run-resource acquisition](../../../_bmad-output/implementation-artifacts/spec-env-combined-resources.md).
It composes existing image/network/volume owner checks under one run lock and connection,
with final joint observations and a constructor-only handoff. All 374 deployment tests
and 16 public checks pass; seven review findings fixed, one disproved, none deferred.
Fresh run `32ea0b48-b882-464a-b5ce-e5544af648b3` preserves thirteen evidence files and
source bindings. Real up still refuses `docker_28_required`; no container/SQL ran.
Joint acquisition is not resource reservation, volume freshness or execution readiness.
See [combined evidence](../../../platform/deployment/ENV_COMBINED_RESOURCES_EVIDENCE.md).
The preceding completed ENV Build is [run-volume use admission](../../../_bmad-output/implementation-artifacts/spec-env-volume-use-admission.md).
Standalone and combined acquisition now refuse any current container reference,
including stopped/same-owner references, using a closed all-container volume query on
their existing guarded connection. Final joint observation repeats it; standalone
handoff also checks observable EOF/budget immediately around construction. ATDD RED
and a review EOF regression were observed before fixes. All 386 deployment tests and 54
public checks pass; seven review findings fixed, none deferred. Fresh qualified run
`70727ea5-e47d-4753-8b41-33086f7ce76a` preserves thirteen retained evidence files/source
snapshots. Earlier registry-refused run `c3173b72-8c5a-4e8b-ac3d-8132702ac262` is preserved
unchanged. Real up remains `docker_28_required`/runtime_ready=false. No container/SQL ran.
See [volume-use evidence](../../../platform/deployment/ENV_VOLUME_USE_EVIDENCE.md) and
[consolidated ENV status](../../../platform/deployment/DEVELOPMENT.md#current-env-delivery-status).
Empty references do not prove volume freshness, initialized-state/reuse policy,
reservation/exclusivity or execution readiness. Continue existing ENV bootstrap/secret,
volume reuse, runtime lifecycle and scaffold gates before dependent consumers.
The preceding completed ENV Build is [PostgreSQL create-request construction](../../../_bmad-output/implementation-artifacts/spec-env-postgres-create-request.md).
The existing refused-create boundary constructs and strictly validates one detached
in-memory API1.48 request using the selected child, exact run resources and four public
synthetic env inputs. Explicit Linux/amd64 and loopback binding tighten the ENV profile;
no dispatch/body persistence is enabled. Only a post-validation proof fact is retained.
Acceptance and review regressions were observed RED before fixes. Final 397 deployment
tests and six focused public CLI checks pass; six review finding instances fixed,
one disproved, none deferred. Fresh `43033cc0-d1af-4231-94db-25bd4b35e09c` preserves thirteen
evidence files/source snapshots. Real up remains `docker_28_required`/runtime_ready=false;
no container or SQL ran. See [request evidence](../../../platform/deployment/ENV_POSTGRES_CREATE_REQUEST_EVIDENCE.md).
Bootstrap/secret safety remains open. The pinned CLI sees a pre-acquired volume as
existing and may skip fresh setup; that integration must be resolved before startup,
alongside volume initialization/reuse, execution/lifecycle and scaffold acceptance.
The enclosing ENV runtime/bootstrap acceptance and P1/SERVICE generator remain open.
Continue those existing owner items before dependent foundations or the server-backed
KDG slice; do not confuse the completed preparation increment with a runnable stack.

Read current working-tree AGENTS.md and apps/kdg-capture/docs/README.md,
implementation-readiness.md, shared-platform-handoff.md, shared-prerequisites.md,
contracts.md, ARCHITECTURE-SPINE.md, .memlog.md and final review reports. Shared owner
contracts are kdg-shared-readiness.md, scaffold-environment-and-generation.md,
scaffold-dependency-baseline-2026-10-14.md, identity-access-execution-substrate.md,
owned-write-and-secret-execution.md and linked accepted ADRs. Preserve concurrent
Leave/PtS changes and use uncommitted documents; no fresh-worktree assumptions.

Continue bmad-build on bounded ENV/P1/SERVICE foundation increments, then
Identity/Access/WRITE prerequisites before their KDG consumers. Do not wait for all
Leave planning, claim runtime support from documents, apply live migrations/grants
or implement Leave. Observe acceptance failure first,
then focused TDD and affected owner/consumer suites. Existing owners retain common
schema/client/generator/test/runbook work; KDG integrates first-consuming offline proof.

Settled scope: fixed Khula, React/Vite/shadcn, existing Identity/Access, five numbered
1–5 ratings (1 Goed/5 Nie goed nie), Nee defaults and explicit observation Save.
Own-only PWA capture/history/edit works offline; all-org admin/audit stays online.
No observation autosave, administrator conflict draft, People/employment prerequisite,
parallel generator or generic offline service. Update first, then sync.

Thin first slice remains sign-in → fixed authorized Khula → initial published version/
assigned child → offline Save → reopen/read → reconnect/sync → server record, followed
by early installed Android/iPhone proof. Do not start with a complete questionnaire editor.
Actual generator/target/operator/role/old-new/backup-key/device/PtS regression and
pre-pilot policies remain their recorded delivery/release gates.


## Preceding continuation — fresh-start admission, 2026-10-16

The latest completed ENV Build is [fresh-start volume admission and CLI branch proof](../../../_bmad-output/implementation-artifacts/spec-env-fresh-start-admission.md).
The existing guarded invocation observes missing volume state before bridge mutation
and again before construction, leaving volume creation to the CLI. Existing, foreign,
ambiguous and late/racing volume states refuse. The private pinned CLI fresh proof
now covers exact missing/create/copy/refused-start ordering, with planned volume
metadata distinct from observation. Existing metadata acquisition remains supported.

Final 416 deployment tests and fourteen public CLI checks pass; eight review finding
instances fixed, two disproved, none deferred. Fresh run
`d824e14c-5e70-408b-844d-490146e313c2` preserves thirteen retained evidence files and source
snapshots. Real up still refuses `docker_28_required`/`runtime_ready=false`; no container
or setup SQL ran. See [fresh-start evidence](../../../platform/deployment/ENV_FRESH_START_EVIDENCE.md)
and [current ENV status](../../../platform/deployment/DEVELOPMENT.md#current-env-delivery-status).

ENV remains partial. The CLI's two-label synthetic acknowledgement does not establish
the planned six-label ENV ownership or fresh/initialized contents. Continue guarded
live creation/ownership, execution-time continuity, bootstrap/secret and SQL semantics,
initialized reuse, health/stop/reset/recovery and existing P1/SERVICE scaffold acceptance
before dependent Identity/Access/WRITE or KDG server work. Retain the approved exact
baseline including TypeScript7.0.2, current owners, synthetic-only verification and
concurrent Leave/PtS documents. No questionnaire editor or Leave implementation.

## Latest continuation — guarded CLI volume-owner integration, 2026-10-17

The latest completed ENV Build is [guarded CLI volume creation integration](../../../_bmad-output/implementation-artifacts/spec-env-guarded-cli-volume-creation.md).
The pinned CLI's truthful absent probe and two-label ensure-volume command now reach
the existing ENV six-label volume owner on one retained guarded session. Owner
creation/reinspection/use and joint resource checks precede acknowledgement; final
joint/evidence checks precede proof return. Uncertain mutation has no replay/adoption/
cleanup. Executable, private fixture, listener and evidence custody remain current.
This closes the disconnected synthetic owner boundary, not real runtime startup.

All429 deployment tests and15 public pinned-CLI expected results pass after review
patches; eleven finding instances resolved, none deferred. Final qualification is in
[integration evidence](../../../platform/deployment/ENV_GUARDED_CLI_VOLUME_EVIDENCE.md).
Fresh run `05e169bc-8a00-4c7c-aca2-1ada8bd97454` passes preparation/toolchain/images;
earlier registry-refused runs remain unchanged. Runtime readiness remains false.
Earlier deadline-refused public attempts are recorded separately; no expectation or
deadline was relaxed. All13 retained files and source bindings remain unchanged.

`up` is the repository's intended local-stack launcher. Following the approved
2026-10-17 maintenance interruption, the operator upgraded the shared host to
Engine/CLI29.9.1 (API1.56, minimum1.40) with the exact selected six-package versions.
Actual postchecks preserve overlay2, `/var/lib/docker`, and all ten original running
container IDs/image IDs/status/health/restart policies; eight health checks are healthy
and both databases accept connections. The additional `teacher-supply-db-1`, previously
stopped, is now running; the agent preserved that operator/concurrent state. Backup/
recovery execution was not independently observed; no restore-test or unchanged
business-data claim is made. See [maintenance evidence](../../../platform/deployment/DOCKER_HOST_UPGRADE.md)
and the [maintenance Build](../../../_bmad-output/implementation-artifacts/spec-env-docker-host-upgrade.md).

The exact unchanged prepared run `05e169bc-8a00-4c7c-aca2-1ada8bd97454` now passes the
Docker>=28 gate and exits2 with `runtime_adapter_unqualified`, `runtime_ready=false`.
The runtime adapter remains unfinished. No KDG stack was started; new provisioning
remains outside scope. Historical Docker27 refusals above remain evidence of earlier
increments. Independent operational review is complete: six documentation findings
corrected, none deferred; controlled shell-failure/readiness and evidence-integrity
checks pass. Host maintenance is closed within the explicitly recorded verification limits.

Continue bounded ENV bootstrap/secret/SQL semantics, initialized-volume reuse,
execution continuity and health/stop/reset/recovery, plus existing P1/SERVICE scaffold
acceptance, before dependent Identity/Access/WRITE or server-backed KDG delivery.
Keep exact TypeScript7.0.2 baseline and current owners. No real daemon mutation,
container/SQL execution, host upgrade, deployment or pilot was performed in this item.

## Latest continuation — selected-image bootstrap qualification, 2026-10-17

The bounded [PostgreSQL bootstrap Build](../../../_bmad-output/implementation-artifacts/spec-env-postgres-bootstrap.md)
now has an explicit `postgres-bootstrap` control in the existing startup qualifier.
Actual selected immutable PG17 image execution in a fresh network-none tmpfs container
proves installed seven-role password verifiers, JWT settings, expected SQL migration
markers, `_supabase` schemas and exact public root-key installation. It verifies its
own container removal and keeps `runtime_ready=false`. No live Supabase/DB volume,
repository owner migration/seed, app account/grant or real data was used.

The initial real run exposed an incorrect authentication test assumption: the pinned
image trusts loopback. Immutable HBA inspection explains it; the qualifier now records
`loopback_password_required=false` separately from installed password verifiers.
That correction kept its exact image/bootstrap/environment unchanged. This is an image semantic
proof, not authentication enforcement or full runtime admission. All earlier attempts
and receipts remain retained; see [requirement/test evidence](../../../platform/deployment/ENV_POSTGRES_BOOTSTRAP_EVIDENCE.md).

Final reviewed run `46880d40-9483-4485-96c6-ca5b211d21f7` passes preparation/toolchain/
images, actual bounded bootstrap proof and the existing pinned-CLI `guarded-fresh`
control; all13 retained files remain unchanged. During fresh qualification the publisher
moved the same approved PostgreSQL tag: the final run uses its newly qualified child
digest, inspected separately, with identical entrypoint/migration/HBA files. It never
substitutes the earlier cached image. The final running inventory is unchanged.

During preceding run `c86b126e-45a9-4254-a339-82e94f52f145`, two unrelated Deals
containers ceased running between snapshots; no qualification command targets them,
their cause was not independently observed, and their current state is preserved.
All other before entries retained name/ID/image/running state. No whole-host health
or business-data comparison is claimed. Final verification:26 focused and455 deployment
tests pass; actual bootstrap and pinned-CLI guarded proof pass. Three review layers and
root verification produced eleven patched finding instances, one low suggestion rejected
with reason, none deferred. A lost regression process result was not counted; the final
pass has durable log/JSON evidence. This bounded Build is closed. Actual final `up`
exits2 `runtime_adapter_unqualified` / `runtime_ready=false`.

ENV remains partial and `up` remains gated. Continue real create-to-start execution
continuity through current owners, durable fresh/initialized volume handling,
health/stop/reset/recovery and existing P1/SERVICE scaffold acceptance before dependent
Identity/Access/WRITE or server-backed KDG work. No questionnaire editor or Leave
implementation. Preserve concurrent Leave/PtS documents and exact TypeScript7.0.2
baseline. Scaffold/shared-UI/context/documentation/ADR impacts are in the evidence.

## Latest continuation — bounded verified PostgreSQL shutdown, 2026-10-17

The [shutdown Build](../../../_bmad-output/implementation-artifacts/spec-env-postgres-graceful-shutdown.md)
extends the existing actual `postgres-bootstrap` control. Successful qualification
now requests bounded normal stop, verifies the same started PostgreSQL instance has
exited cleanly, rechecks stopped state and removes the owned container without force.
Stop command success alone cannot qualify: OOM, exit137/nonzero, still running,
invalid/stale timestamps, restart or changed ownership refuse. Earlier failures retain
bounded owned cleanup without clean-shutdown or recovery claims.

Final patched-source run `885056ba-e9dc-41a2-9e3e-f207d75bdeb2` passes prepare/toolchain/images
and real bootstrap/shutdown/cleanup (35.832s), with shutdown_verified=true, forced_shutdown=false,
runtime_ready=false. All13 retained files stay unchanged. No pre-existing running
entry disappeared; three unrelated Deals containers appeared running between snapshots,
without being targeted by qualification. Their cause is unobserved and state preserved. See [requirement-to-test evidence](../../../platform/deployment/ENV_POSTGRES_SHUTDOWN_EVIDENCE.md)
for exact commands, source-bound image identity, budgets, result hashes and final
regression/review status.

This qualifies a shutdown primitive; public `dev.py stop`, real CLI create-to-start
dispatch, durable volume initialization/reuse, complete lifecycle/recovery and existing
P1/SERVICE scaffold acceptance remain open. `up` stays gated; no Identity/Access/WRITE,
server KDG, Leave or editor work begins. Preserve the exact baseline including
TypeScript7.0.2, current owners and concurrent Leave/PtS documents. No live-data,
account/grant, owner migration, infrastructure provisioning, deployment or pilot action.

Shutdown closeout:40 focused tests and final469-test deployment regression pass;
three BMAD review layers completed, with two production guards and interruption
coverage fixed. Two existing intermittent guard failures from earlier full attempts
remain separately deferred, with failed evidence retained; passing reruns do not
explain them. Final actual `up` exits2 runtime_adapter_unqualified. This bounded
shutdown Build is closed; enclosing ENV/P1/SERVICE readiness remains partial.

## Latest continuation — guarded actual pinned-CLI PostgreSQL, 2026-10-17

The [pinned-CLI execution Build](../../../_bmad-output/implementation-artifacts/spec-env-pinned-cli-postgres-execution.md)
extends the existing retained ENV owners through the CLI's first actual PostgreSQL
create/copy/start on its fresh run-owned named volume. The bounded profile uses the
approved immutable image, loopback port and resource caps. It verifies health and the
same instance's clean shutdown, then removes its container/volume and only a bridge
proven newly created. Existing matching bridges are preserved. Ambiguous ownership
or responses refuse; cleanup consumes one attempt without replay or budget reset.

Pre-final source run `6254efd8-e0db-42c0-92e8-b506fb24eea4` passes preparation/toolchain/images
and the real control (83.893s): container_executed, named_volume_verified,
healthy_verified, shutdown_verified, cleanup_verified and first_start_only true;
forced_shutdown=false, runtime_ready=false. The CLI group deliberately ends at its
first executed start. Existing actual bootstrap (28.459s) and guarded-fresh (67.063s)
controls also pass; all13 retained files and running inventory remain unchanged for
each proof. Public `up` still exits2 runtime_adapter_unqualified. See
[requirement-to-test evidence](../../../platform/deployment/ENV_PINNED_CLI_EXECUTION_EVIDENCE.md)
for exact commands, retained earlier refusals, final regression and review disposition.

Next ENV gates remain initialized-volume reuse/reset/recovery, whole-stack execution,
owner migrations/fixtures/current authorization, public stop/verify and provider/device
topology, plus existing P1/SERVICE scaffold acceptance. This proof establishes fresh
disposable execution continuity; it does not establish durable reuse or full admission.
Keep Identity/Access/WRITE and server-backed KDG gated. Preserve the exact approved
baseline including TypeScript7.0.2, current schema/client/generator/test/runbook owners,
and concurrent Leave/PtS documents. No Leave/editor, production migration, app account/
grant, infrastructure provisioning, deployment or real-data pilot work was performed.

Final transport correction preserves the older one-shot helper rejection: new
execution routes require the retained owner session. Corrected source run
`ce618f1e-95f2-4920-af03-afd9a2b973a4` passes fresh preparation/toolchain/images,
actual pinned-CLI execution72.656s, existing bootstrap35.085s and guarded-fresh88.209s.
Each preserves13 retained files and running inventory. Root25 focused tests and
494-test full deployment regression pass; prior explained493-test transport failure
is retained. The two older intermittent guard investigations remain deferred.
Three independent BMAD review layers are next; full runtime remains gated.

Independent three-layer review completed. Required endpoint-alias checks and automatic
supervisor failure verification were patched; per-finding dispositions are in the Build
spec. Root27 focused tests and3 integrated process tests pass, including detection of a
removed cleanup invocation and closed-peer no-replay/preservation cases. Initial
integration fixture UUID mismatch was corrected without production behavior changes.
No new deferred item. Final reviewed-source run
`2a794d89-260c-4b4c-a8dc-34c7650fc2dc` passes fresh preparation/toolchain/images,
actual pinned-CLI execution63.366s, bootstrap31.555s and guarded-fresh68.506s;
each preserves13 retained files and running inventory. All25 proof-bound source files
and concurrent Leave/PtS document/index entries match their retained hashes. Public
up remains exit2 runtime_adapter_unqualified; final regression closeout follows.

Reviewed-source closeout: **499 deployment tests PASS342.433s**, with durable result
and log hashes in the evidence. All three review layers and root patch verification
are complete; no new deferred item. The two earlier intermittent guard investigations
remain open. This bounded pinned-CLI execution Build is closed. Continue the remaining
durable-volume/whole-stack/environment and P1/SERVICE scaffold gates listed above;
no dependent application or service delivery starts from this result alone.

## Latest continuation — retained-volume replacement proof, 2026-10-17

The [PostgreSQL persistence Build](../../../_bmad-output/implementation-artifacts/spec-env-postgres-volume-persistence.md)
extends the existing ENV owner within one fresh guarded operation. After actual CLI
first create/copy/start, fixed SQL commits the public run UUID and cluster identifier.
ENV verifies clean shutdown/removal of that container, retains its unchanged unused
volume/bridge, then creates a distinct replacement with the same immutable profile
and reinstalls the public root-key archive. Persisted marker/cluster and initialization
predicates must pass before the second clean shutdown and final owned disposal.
CLI first-start proof and owner recreation have separate result fields. This does
not adopt volumes from earlier executions or qualify the CLI initialized-volume branch.

Corrected-source run `629d85cd-8b2f-4d89-be97-357f577df9b0` passes fresh qualification
and actual persistence113.812s; both clean exits and final cleanup verified, all13
retained files and running inventory unchanged, runtime_ready=false. First actual
attempt exposed Docker null pre-start exec ExitCode semantics; primary-source
characterization fixed it while retaining strict completed integer-zero checks.
Root42 focused tests and5 process tests pass; earlier attempts remain retained.
A separately qualified wrong-marker run `1f53baff-a153-488e-b755-9be00060f07d`
returns expected execution_sql_failed56.569s after write/schemas/verify, with verified
owned cleanup and no persistence claim. Registry-refused/interrupted preparations
are preserved rather than repaired. See [requirement/test evidence](../../../platform/deployment/ENV_POSTGRES_PERSISTENCE_EVIDENCE.md).
Existing pinned-CLI execution, bootstrap and guarded-fresh controls pass; public up
still refuses runtime_adapter_unqualified. Full516 deployment tests PASS348.807s.
Three-layer review completed; focused patches pass47 tests. Fresh707b9ed0 actual
PostgreSQL check proves seven corrupt-state predicate rejections and rejects a
persisted wrong cluster with correct UUID (execution_sql_failed51.934s), with owned
cleanup and unchanged receipts/inventory. Historical checkpoint: final post-patch
regression was pending then; retain the subsequent recorded results.

Keep cross-execution volume admission/reconciliation, full CLI/stack runtime, owner
migrations/fixtures/current authorization, public lifecycle/recovery, provider/device
and existing P1/SERVICE scaffold acceptance open. Identity/Access/WRITE/server KDG
remain gated. Preserve TypeScript7.0.2, current owners and concurrent Leave/PtS work.
No Leave/editor, product migration/account/grant, infrastructure provisioning,
deployment, backup/recovery or real-data pilot claim follows from this bounded proof.

Reviewed-source closeout: **521 deployment tests PASS320.764s**, including affected
process fixtures and all six matrix rows. All three review layers and root patch
verification are complete; no new deferred item. Production/profile source bindings
and concurrent Leave/PtS document/index hashes remain unchanged. The two earlier
intermittent guard investigations stay open. This bounded persistence Build is closed;
continue the remaining environment and existing-owner P1/SERVICE gates above.

## Latest continuation — actual initialized-volume CLI starts, 2026-10-17

The [initialized CLI Build](../../../_bmad-output/implementation-artifacts/spec-env-initialized-cli-restart.md)
uses a second actual pinned CLI process for initialized-volume create/copy/start,
within the same fresh guarded persistence operation. Both independent private fixture
workdirs/listeners remain under custody through final verification/disposal. Existing
volume inspect/ensure acknowledges only the unchanged unused execution-owned volume,
without a second volume POST; legacy controls retain their behavior. Both CLI groups
terminate at executed start, before post-health database setup or other services.

Fresh source-qualified run `18d3de94-7ff0-4464-bc99-3e7b5a813395` passes actual ordinary
initialized proof113.594s: two CLI start boundaries, distinct replacement, original
marker/cluster/init predicates, both clean exits and final owned disposal. All13
receipts and running inventory remain unchanged, runtime_ready=false. Root56 focused
tests and3 expanded process tests pass, including four second transport-failure cases.
Earlier unintended private-helper fault injection and registry refusal are retained
separately and not counted as positive proof. See [requirement/test evidence](../../../platform/deployment/ENV_INITIALIZED_CLI_EVIDENCE.md).
Existing persistence/first-start/bootstrap/guarded controls pass; public up still
refuses runtime_adapter_unqualified. All533 deployment tests PASS410.905s. At that
checkpoint three-layer review was pending; final closeout follows below. A
persistence-check inventory snapshot includes three unrelated
Deals containers newly running, none disappeared; cause unobserved/state preserved.

Keep cross-execution admission/reconciliation, post-start CLI setup and whole-stack
Auth/runtime, owner migrations/fixtures/current authorization, public lifecycle/recovery,
provider/device and existing P1/SERVICE scaffold acceptance open. Identity/Access/WRITE
and server-backed KDG remain gated. Preserve exact TypeScript7.0.2, current owners and
concurrent Leave/PtS work. No Leave/editor or production/pilot action follows.

Historical review checkpoint: all three layers completed and findings individually
triaged. A repeated signal to a reaped numeric CLI group is fixed; verification now
covers physical secondary custody changes, nested expiry/interruption, private envelopes/
acknowledgements, unknown replacement responses and pre-launch failure. Root reproduced
original signal attempts RED4-for2 (physical repeats suppressed);59 focused tests pass.
The source change invalidated preceding run qualification for current code. Fresh
post-review qualification/process/full-regression closeout was required. No new
deferred item; prior two intermittent guard investigations stay open.

Reviewed-source closeout,2026-10-18: fresh run
`0003c705-2298-46b1-9ad3-cae3650bae46` passes actual initialized CLI proof80.575s,
including both start boundaries, preserved marker/cluster/init, both clean exits and
owned disposal. All13 receipts and running inventory remain unchanged. Existing
persistence/first-start/bootstrap/guarded controls pass; public up still refuses.
Root59 focused tests,8 affected process tests and **541 full deployment tests
PASS439.549s** complete all six requirement rows. Three-layer review patches are
verified, including secondary custody, uncertainty, deadline/interruption and single
group termination. Evidence records failed fixture attempts and corrections. No new
deferred item; prior two intermittent investigations stay open. This bounded Build
is closed; the remaining ENV/P1/SERVICE and runtime gates above remain open.

## Current continuation — CLI post-start boundary, 2026-10-18

[Bounded Build](../../../_bmad-output/implementation-artifacts/spec-env-cli-poststart-auth-boundary.md)
is in progress under standing implementation approval. It retains the actual fresh
CLI through current owned PostgreSQL health observations and validates/refuses the
first Auth migration-job request before dispatch. The pinned source and exact
command/environment profile are traced; the host-facing connection precedes that
request but is not independent session identity/authentication proof. Driver probes
may issue SQL; no zero-SQL claim. Root owns serial actual process/Docker verification
and [requirement evidence](../../../platform/deployment/ENV_CLI_POSTSTART_EVIDENCE.md).
All earlier controls and concurrent document/index state remain protected. Actual
Auth migration/whole-stack and remaining ENV/P1/SERVICE gates stay open; no dependent
Identity/Access/WRITE/server KDG, Leave/editor or production/pilot work begins.

Pre-review verification:608704a3 actual new control passes70.840s with real CLI health,
validated refused Auth job, no dispatch/setup completion, clean shutdown/disposal and
13 receipts/running inventory unchanged. Existing initialized/persistence/bootstrap/
guarded controls pass; first-start passes a targeted safe diagnostic after an unexplained
nested prerequisite refusal, both retained. Public up still refuses. Root68 focused,
3 affected process and **553 full deployment tests PASS498.253s** cover all five matrix
rows, including33 profile rejection mutations. Three-layer review is next. Keep the
earlier prerequisite refusal and two older intermittent investigations open.


Reviewed-source closeout: fresh run `1a572768-945a-4ba4-9ae8-2a2d71b046a4`
passes actual post-start/Auth-request boundary68.083s, with real health, exact refused
job, no dispatch/setup completion and same-instance clean shutdown/disposal. All13
receipts and running inventory remain unchanged. Existing initialized89.418s,
persistence83.794s, ordinary first-start71.340s, bootstrap31.379s and guarded-fresh89.361s
pass; public up remains runtime_adapter_unqualified. Root73 focused,4 affected process
and **559 full deployment tests PASS591.285s** complete all five requirement rows.
Three independent review layers and patches are verified, including malformed health,
first-observation continuity, current terminal health, replay/framing and repeated
not-ready polling. Source/profile bindings and concurrent documents/index are preserved.
One pre-existing nested prerequisite-diagnostic investigation is newly deferred; two
older intermittent guard investigations remain open. Registry-refused prerequisites
and an incomplete regression log with an unidentified failure marker remain separate
retained evidence; final passes do not explain them. See current evidence for exact
commands/results/hashes. This bounded Build is closed. Actual Auth job owner execution,
independent session proof, later fresh/initialized setup and remaining ENV/P1/SERVICE/
full-runtime gates remain open; dependent work stays gated under existing approval.

## Current continuation — bounded Auth migration job, 2026-10-18

The [Auth-job Build](../../../_bmad-output/implementation-artifacts/spec-env-auth-migration-job-execution.md)
is in progress under standing synthetic implementation approval. It consumes the exact
actual pinned CLI job request, terminates the proven CLI group without acknowledging
success, rechecks current custody and executes the immutable first job through retained
ENV owners. Job exit/disposal and same-PG normal shutdown/disposal are separate required
facts; later CLI setup, full Auth/schema/runtime and independent host-session proof stay
open. Existing fixture5s/execution120s/shutdown15s/cleanup10s budgets remain unchanged.
Root owns serial actual verification and [requirement evidence](../../../platform/deployment/ENV_AUTH_JOB_EVIDENCE.md).
ATDD/focused TDD implementation is dispatched. Concurrent Leave/PtS/Expense documents
and index are protected; earlier approved storage cleanup and retained evidence remain.
No dependent Identity/Access/WRITE/server KDG, Leave/editor or production/pilot action.


Pre-review qualification: ead2be18 actual Auth migration job PASS105.475s, CLI killed
before dispatch, exact job exit/disposal and same-PG normal shutdown/cleanup verified;
13 receipts/running inventory unchanged, setup/runtime false. Poststart81.078s,
initialized97.251s, persistence82.360s, ordinary first-start67.864s and guarded82.476s
pass. Bootstrap passes42.137s on separate fresh5a192bdc after a retained original
create-response timeout; original unstarted network-none/no-mount bootstrap container
621adc552f9b181be107986dd6ad3199bb81db06062243c8585ca8bd9cf9bf82 remains diagnostic
evidence, without adoption/removal or a recovery claim. Public up stays gated.
Root93 focused,3 process and582 full deployment tests PASS681.384s, no skips.
Two earlier Auth-job refusals are diagnosed via primary Moby image API/merge behavior;
strict image/default/effective configuration corrections observe RED/GREEN. User-approved
exact four-resource recovery for01bebf25 is separately verified, receipts unchanged.
All five requirement rows/impacts and source/profile/concurrent preservation are recorded.
Three independent review layers are next; dependent work remains gated.


Final Auth-job closeout supersedes the pre-review checkpoint above. Reviewed-source
`c12d7e47-27f5-457d-8459-57b5d23eca57` actual migration job PASS65.447s; CLI termination,
job exit/disposal and same-PG normal shutdown/cleanup verified. All six legacy controls
pass on the same run,13 receipts/running inventory unchanged. Root104 focused,
3 process,8 config and593 full deployment tests PASS519.852s, no skips. All25 source
bindings/current receipts match; three review layers and ten patch groups verified.
User approved the coordinated four-line local mail55484→15484 correction; Auth inputs,
other ports, production and refusal limits unchanged. Three investigations newly
deferred (unverified descendant survival, existing bootstrap timeout and unknown drip
case timing); prior three remain open. Failed runs and original unstarted bootstrap
diagnostic remain preserved. Passing checks do not explain those failures.
Build done with five requirement rows and scaffold/UI/context/documentation/ADR impacts
in the evidence. Concurrent Leave/PtS/Expense documents/index preserved. Next selection
must use bmad-help and existing ENV owners for the remaining bounded foundation gates;
full setup/Auth service, independent CLI DB-session identity, public runtime lifecycle,
P1/SERVICE scaffold acceptance and owner prerequisites are still open. Identity/Access/
WRITE/server KDG, Leave/editor and production/pilot remain gated.

## Current continuation — independent Auth catalog verification, 2026-10-18

bmad-help selects the next bounded ENV Build:
[Auth catalog verification](../../../_bmad-output/implementation-artifacts/spec-env-auth-migration-catalog-verification.md).
The prior job's successful exit is supplemented by source-defined fresh precondition,
exact75-version Auth migration ledger and selected table/latest-column postconditions
on the same healthy owned PostgreSQL instance. CLI stays terminated without success
ACK; existing job/PG disposal and bounds remain. No full schema equivalence, Auth service,
CLI host-session identity or later setup claim. Root serially verifies process and actual
SQL controls; child runs no-socket ATDD/TDD only. See
[evidence](../../../platform/deployment/ENV_AUTH_CATALOG_EVIDENCE.md) for current results.
All existing investigations/resources/concurrent documents remain protected. Public
runtime, remaining ENV/P1/SERVICE, Identity/Access/WRITE/server KDG and production/pilot
stay gated; no Leave/editor implementation.

Auth catalog decision checkpoint: root114 focused tests and3 process tests pass.
First actual run's pre/job passes, post refuses: pinned PostgreSQL seeds seven
historical Auth versions absent current Auth's75-file inventory. Exact release source
confirms them; separate source-defined exact7-before/exact82-after diagnostic passes
64.305s, all13 receipts/running inventory unchanged and normal owned cleanup verified.
The initial exact75 spec was too narrow. Concrete unapplied patch:
`/tmp/kdg-auth-catalog-publisher-baseline.patch`; explicit frozen-spec correction
approval is pending. Original frozen intent/code unchanged; failed receipts and all
concurrent documents/resources preserved. Do not claim this item complete: expanded
SQL negatives, fresh corrected-source qualification, legacy/full regression and
three-layer review still required. Resume from this decision, not requirements.


User approves the publisher-baseline correction after explanation. Reviewed patch
is applied, preserving all historical markers; original snapshots/failures remain.
Fresh53a254d6 actual catalog PASS69.336s, exact7→82 source-defined transition and
selected schema/job/normal cleanup verified;109 rollback-isolated corruptions
PASS85.800s under restricted predicate authority. Root114 focused/3 process tests
pass. All13 receipts/running inventory unchanged and25 source bindings match.
Initial negative fixtures needed missing-table and setup-role corrections, both
identified without weakening production predicates; see evidence. Legacy/full
regression and independent review remain in progress. The pending-decision paragraph
above is historical. Runtime/dependent gates remain.


## Latest completed ENV checkpoint — Auth catalog, 2026-10-18

Auth catalog Build is done. Reviewed-source `2fc0da48-8839-410c-a06b-464e7722707b`
actual catalog PASS67.145s and109 rollback-only corruption cases PASS67.636s:
exact7 publisher markers before the Auth job, exact82 union and selected structures
afterward, same-PG normal shutdown/cleanup. Historical markers are preserved.
All seven prior controls pass;13 receipts/config files and running Docker inventory
unchanged. Root118 focused,3 process and610 full deployment tests PASS508.504s,
no skips. Three review layers complete; all six patch groups verified, two concurrent
Leave findings rejected/preserved, none newly deferred. All25 source/target bindings,
approved frozen intent and concurrent Leave/PtS/Expense files/index pass final audit.

The pending-decision/in-progress paragraphs above are historical and superseded by
this checkpoint. See [final evidence](../../../platform/deployment/ENV_AUTH_CATALOG_EVIDENCE.md#final-acceptance).
Six prior investigations and original diagnostics/resources remain open/preserved.
Use bmad-help to select the next bounded existing ENV owner prerequisite; full Auth
service/setup, CLI DB-session identity, public runtime lifecycle, owner prerequisites
and P1/SERVICE consuming scaffold acceptance remain open. Public up still refuses
runtime_adapter_unqualified; setup/runtime false. Identity/Access/WRITE/server KDG,
Leave/editor and production/pilot remain gated. No push/deployment is authorized.

## Latest completed ENV checkpoint — CLI database backend lifetime, 2026-10-19

The [backend lifetime Build](../../../_bmad-output/implementation-artifacts/spec-env-cli-db-backend-lifetime.md)
is done. It independently observes the expected external PostgreSQL backend before
the proven CLI's single termination and departure afterward, then unchanged Auth
catalog/job and normal cleanup. No exact process attribution, password-method or
continuing CLI-session proof, success ACK or later setup SQL is claimed.

Final133 focused tests,4 process cases,13 qualification controls and27 SQL cases PASS.
All four documented SQL commands run exactly as tracked. Source-identical14cf6356
and237696d7 have matching25 source hashes;13 receipts/config files unchanged. One
unrelated Deals inventory addition is retained without interference. Final unchanged
full629 PASS801.123s, no skips. Three independent reviews complete; four patch groups
verified, two concurrent Leave findings rejected/preserved. See
[final evidence](../../../platform/deployment/ENV_CLI_DB_BACKEND_EVIDENCE.md#final-acceptance).

Four medium-unverified investigations remain: pre-handle alarm, backward-clock bound,
uncaptured Docker timeout and missing no-eof request witness. The failed full629 and
unchanged focused PASS remain; a passing rerun does not explain original timing or
change attribution. All older investigations/entries remain intact. Preserve original
failed/incomplete records and uncertain volume/bridges, including14cf's empty bridge;
labels do not authorize cleanup. Publisher HTTP429 records remain;237696d7 qualifies
with2s request spacing inside unchanged180s collection, no validator/pin/response bypass.

Existing scaffold/test/runbook owners retain work; shared UI/context and accepted
ADRs unchanged. Concurrent Leave/PtS/Expense files/index, TypeScript7.0.2/mail15484 and
all original limits remain. Planning PASS does not deliver full runtime prerequisites.
Use bmad-help to select the next bounded existing ENV prerequisite. Full CLI setup/
Auth service, public runtime lifecycle and remaining ENV/P1/SERVICE consuming-scaffold
proof stay open before Identity/Access/WRITE/server KDG. No Leave/editor or production/
pilot work; no push/deployment authorized.

## Current continuation — safe Docker failure diagnostics complete, 2026-10-19

bmad-help selected [ENV diagnostic capture](../../../_bmad-output/implementation-artifacts/spec-env-docker-failure-diagnostics.md)
through existing DockerSession/error/qualification owners. ATDD/focused TDD, three
review layers and reviewed-source full638 regression PASS638.108s, no skips. Root26
session/15 gate tests and fresh aa31b4ab actual backend96.723s PASS; public up retains
runtime_adapter_unqualified. See [evidence](../../../platform/deployment/ENV_DOCKER_FAILURE_DIAGNOSTICS_EVIDENCE.md)
for exact commands/results, original failures, source bindings, triage and five impacts.

Two minimal review patches protect the initial observation-clock failure and document
direct tracked qualification commands. Two investigations are appended without changing
prior entries: existing close-error masking and unverified divergent exception ancestry.
The first reviewed full638 fails the existing no-eof witness assertion; the unchanged
nine-case test passes10.422s, then unchanged full638 passes. Preserve both full logs and
focused result; the cause/change attribution remain unverified. Earlier pre-review900s
outer timeout and637-test partition verification also remain.

Pre-review28a98246 persistence timeout44.997s remains unexplained, with its database
volume/empty bridge preserved. Selected read-only inspection creates no cleanup or
adoption authority. Pre-review A/B compatibility controls pass with13 receipts unchanged;
reviewed aa31b4ab has fresh source-bound prerequisites/backend evidence. Concurrent
Deals inventory deltas are recorded and left untouched. All original resources and
receipts remain protected.

Approval review earlier reports capacity/deadline failures before execution. Later
standalone requests gain approval within2–5s; request size as the cause is unproven.
Keep explicit small requests and distinguish review wait from test runtime. No new
implementation permission is needed for the existing bounded scope.

Use bmad-help to select the next bounded existing ENV prerequisite. Full CLI setup,
Auth service, public lifecycle/runtime, ENV/P1/SERVICE consuming scaffold and dependent
Identity/Access/WRITE/server KDG remain gated. Preserve concurrent Leave/PtS/Expense/
brainstorming files and index, TypeScript7.0.2/mail15484 and custody/deadline rules.
No Leave/editor, production/pilot work, deployment or push.

## Current continuation — socket-close error preservation complete, 2026-10-19

bmad-help selects the existing ENV transport close-error investigation from the last
review. The [small Build](../../../_bmad-output/implementation-artifacts/spec-env-docker-close-failure.md)
uses the oneshot route under standing approval. Acceptance RED reproduces lost
transport classification when socket close also fails; correction preserves active
errors/cancellation and safe metadata, while explicit/normal-exit close errors still
surface. Stream invalidation/detachment precedes one attempt; no reconnect/replay or
kernel/resource-cleanup claim. Root33 session/92 affected owner/one four-case process
test PASS (126 tests). One independent review addresses all five findings through
test/evidence additions, none newly deferred; see
[evidence](../../../platform/deployment/ENV_DOCKER_CLOSE_EVIDENCE.md).

No actual Docker startup or full-suite result is claimed for this source. Previous
638-test and runtime-control evidence stays tied to the prior source; receipts are
preserved and future actual qualification needs fresh preparation. All existing
ENV/P1/SERVICE/runtime/dependent gates, approved pins/ports, custody and concurrent
work protections remain. No Leave/editor, production/pilot work or push.

This bounded close-OSError investigation is resolved; earlier deferred-work entries are
preserved as history. Remaining divergent-ancestry/older investigations stay open.
Use bmad-help to select the next existing bounded ENV prerequisite; keep broader
runtime/scaffold/dependent gates closed until their actual delivery evidence passes.

### Application registration delivery — 2026-10-21

Protected Access `application.register` has an owner-local implementation and native
qualification route. It only registers disabled application identity and compact durable
recovery evidence; it does not make KDG accessible. Continue with the remaining ACCESS-A
commands and ACCESS-B/consumer gates using the existing specifications. Refer to
[registration evidence](../../../services/access/APPLICATION_REGISTER_EVIDENCE.md) for
fresh/retained proof and preserved prior attempts; do not replay historical preparation
or reuse its synthetic CLI database as a fresh run.

Final delivery verification passed: 1210 affected tests, 18 fresh native groups, separate
retained inspection and real CLI lookup, both composition checks and three review lenses
with confirmed findings patched and none deferred. The actual disposable run was stopped
normally; all prior evidence, data and resources remain retained. Broader runtime readiness
and ACCESS-A/B activation are not claimed.

### Permission registration delivery — 2026-10-21

Protected Access `permission.register` now has an Access0005 implementation and fresh
synthetic native qualification route, preserving literal ASCII values and immutable
app/scope associations. Compact receipts require current exact authority and explicit
app/permission recovery targets. Application receipts remain isolated when operation UUIDs
are reused across commands. Refer to [permission evidence](../../../services/access/PERMISSION_REGISTER_EVIDENCE.md)
for current source custody, populated4 preservation, Identity18 repeat and retained proof.
Continue remaining entry/enablement/grant/ACCESS-B and consumer gates through existing specs;
permission registration creates no effective KDG access. Historical proof frames remain
source-bound and must not be relabeled as fresh proof.

Final permission delivery verification passed: 1225 affected tests, 25 fresh native groups,
separate retained inspection and real CLI recovery, actual previous application adapter
compatibility, both composition checks and three review lenses. Confirmed findings were
patched; one preexisting fresh-checkout fixture-bootstrap prerequisite remains deferred.
The actual disposable run stopped normally; historical data/resources/receipts and all
concurrent work remain preserved. Continue with bounded entry-permission registration;
application access and broader runtime/scaffold/consumer activation remain gated.


Protected Access entry registration (2026-10-21): Access0006 implements immutable
`entry_permission.register` with exact app/permission authority, atomic creation evidence
and command-isolated recovery. It requires an existing matching permission and grants no
access. See [runbook](../../../services/access/ENTRY-PERMISSION-REGISTER.md) and
[evidence](../../../services/access/ENTRY_PERMISSION_REGISTER_EVIDENCE.md). ACCESS-B,
consumer activation, enablement and grants remain separately gated.

Entry registration final verification: three independent review layers completed and
bounded verification gaps were patched. Fresh32-group native proof, separate retained
inspection, independent CLI receipt recovery,1236 affected tests and both composition
checks passed. The disposable run stopped normally with data/resources preserved;
bootstrap portability remains deferred. See the linked entry evidence for source custody
and exact commands. Select the next remaining Access enablement/grant or ACCESS-B gate
through existing owner contracts; entry configuration itself grants no effective access.

### Application enablement input — 2026-10-21

The next bounded ACCESS-A prerequisite is complete: strict typed
`application.set_enabled` input in the existing parser, with actual boolean enabled and
positive canonical bigint revision. Execution remains closed before target/connection
access. Three review lenses completed; test corrections,1259 affected tests and both
composition dry runs pass. No native startup, account/configuration or Docker changes.
See [evidence](../../../services/access/APPLICATION_ENABLE_INPUT_EVIDENCE.md).
Next deliver mutable application revision/attribution/evidence guards through the existing
controlled owner migration and operator route before enabling protected command execution.
Enablement/grants, effective authorization and consumer activation remain separately gated.

### Protected application enablement — 2026-10-21

Access0007 now executes `application.set_enabled` with exact command/app authority,
expected revision, server attribution and atomic before/after event plus recoverable
outcome. Unchanged preserves the row; disable/re-enable preserves grants and mappings.
Three review lenses completed, confirmed test/runbook findings were patched, and fresh
39-stage native proof, separate retained inspection, independent CLI recovery,1264
affected tests and both composition checks passed. The disposable run stopped normally;
all historical data/resources and concurrent work remain preserved. See the
[runbook](../../../services/access/APPLICATION-SET-ENABLED.md) and
[evidence](../../../services/access/APPLICATION_SET_ENABLED_EVIDENCE.md).

Continue the existing owner sequence with organization enablement/grant prerequisites
and ACCESS-B/consumer gates. No real application was enabled; effective admission and
KDG/PtS activation remain gated. Bootstrap portability remains deferred.

### Organization application configuration input — 2026-10-21

The bounded ACCESS-A input prerequisite is implemented in the existing Access parser:
explicit organization scope, exact booleans and exclusive expected-absence/revision
variants, with immutable redacted records and unchanged strict Identity decoding.
1312 affected regression tests and both composition dry runs pass. Access execute and lookup,
Identity consumers and workers refuse the new command before target/connection effects.
See [evidence](../../../services/access/ORGANIZATION_APPLICATION_INPUT_EVIDENCE.md) for
RED, characterization, final source custody and the completed three-lens review.
Review fixes are verified; no new deferred issue. Next deliver organization storage, external verification and
protected execution through existing owner contracts. Grants, ACCESS-B, effective
admission and PtS/KDG activation remain separately gated. No native startup was used;
bootstrap portability remains deferred and historical runtime proof stays source-bound.


### Private organization application storage — 2026-10-21

Access0008 stages empty organization/application storage with composite identity,
RESTRICT app reference, finite attribution, positive revision and owner-only forced
organization RLS. Owner fixture helpers set transaction-local context; runtime/operator
access and all updates/deletes/truncates remain closed. External identifiers are not
verified by storage. No effective admission or grant is created.

Three review lenses completed; confirmed findings were patched. Fresh15-stage native
proof, separate retained inspection,1320 affected tests and both composition checks pass.
All82 source bindings match. The native run stopped normally with data retained; both
failed frames and all historical proof remain. See
[evidence](../../../services/access/ORGANIZATION_APPLICATION_STORAGE_EVIDENCE.md) for
exact commands, requirement traceability, custody and five impacts. Existing bootstrap
portability remains deferred; concurrent work and historical migration/reference bytes
are preserved. Next deliver external organization verification and protected configure
execution. ACCESS-A/B, grants, effective authorization and coordinated PtS/KDG activation
remain gated; no Leave/editor, production/pilot or deployment work is included.


### Private Identity organization verification — 2026-10-21

Identity0019 adds a private account-free exact active-organization point check for
staged Access setup. It reuses existing target ownership, RLS and table privileges;
only access_command_owner gains EXECUTE. Invalid/mixed context returns no row. Context
settings remain trusted backend assertions; no command authority or access is inferred.
Access remains at8 and organization_application.configure execution stays closed.

Three review lenses completed; confirmed verification/fixture findings were patched.
Fresh15-stage native proof, independent retained inspection,1338 affected tests and
both composition checks pass. All108 source bindings match; protected historical bytes
and concurrent work remain preserved. The native run stopped normally with all data
retained. See [evidence](../../../services/access/ORGANIZATION_TARGET_VERIFICATION_EVIDENCE.md)
for commands, failed-frame disposition, requirements and five delivery impacts.

Next implement protected organization configuration through existing Access owner tools,
with exact current command/org/app authority, pre-lock Identity observation, revision,
attribution and atomic evidence/retry safeguards. Grants, ACCESS-B, effective admission
and coordinated PtS/KDG activation remain separate gates. No Leave/editor or real-target,
production/deployment/pilot change is included. Existing bootstrap portability stays deferred.


### Protected organization application configuration — 2026-10-21

Access0009 implements `organization_application.configure` through the existing
restricted owner adapter/CLI. Exact current command/org/app authority, Identity19
active-organization verification, expected absence/revision, server attribution and
atomic row/outcome/event evidence protect writes. Scoped retry and historical receipt
recovery are implemented; configuration alone grants no effective application access.

Three independent review lenses completed and all confirmed findings were patched.
Fresh16-group native proof, independent retained inspection,1348 affected regression
tests and both composition modes pass; all160 source bindings match. Previous8 clients
and all four existing commands work across9, with populated receipts preserved. Seven
late-wait cases prove bounded expiry and full rollback. See
[evidence](../../../services/access/ORGANIZATION_APPLICATION_CONFIGURE_EVIDENCE.md) and
[runbook](../../../services/access/ORGANIZATION-APPLICATION-CONFIGURE.md).

Next select the remaining bounded Access grant/admission prerequisite from the current
owner contract. ACCESS-B, effective admission, membership-binding/consumer gates and
coordinated PtS/KDG activation remain separate; do not infer readiness from configuration.
No real account/access, production, deployment, pilot, Leave or editor change is included.
Historical resources/data and concurrent work remain preserved. Existing private-bootstrap
portability remains deferred; no new review deferral was introduced.

The synthetic native run stopped normally with data retained; no reset/prune occurred.


### Strict organization grant assignment input — 2026-10-21

The existing Access parser now prepares `grant.assign` with exact organization/account/
member binding, literal permission and exclusive expected absence/revision variants.
Inputs are immutable and redacted; all execution/lookup/worker boundaries remain closed
before target/connection/dispatch. Parsing grants no authority or access. See
[evidence](../../../services/access/GRANT_ASSIGN_INPUT_EVIDENCE.md).

Next stage the required grant revision/attribution/scope integrity and exact Identity
pre-grant verification through existing owners before protected assignment execution.
ACCESS-B, membership-bound effective checks and coordinated PtS/KDG activation remain
gated. No native startup or real-target changes are included. Existing bootstrap
portability stays deferred; preserve historical source/evidence and concurrent work.

Final oneshot review complete: six documentation/verification findings patched, none
deferred.234 focused and1434 affected regression tests plus both composition checks
pass.109 current source bindings match;50 protected sources and all concurrent bytes
remain preserved. No native startup or additional runtime readiness claim.


### Staged organization grant lifecycle storage — 2026-10-22

Access0010 adds organization scope, revision and nullable revocation/actor/update fields
without backfill, preserving original grant IDs/values/creation attribution, membership,
legacy permission CHECK, owner writers, forced RLS and ACLs. Null attribution remains
unverified history. It does not verify targets, execute assignments or activate access.
See [owner evidence](../../../services/access/GRANT_LIFECYCLE_STORAGE_EVIDENCE.md) and
[runbook](../../../services/access/GRANT-LIFECYCLE-STORAGE.md).

Three review lenses complete: eight confirmed findings patched, one disproved, no new
deferral. Fresh23-group native proof, separate retained inspection, independent runtime
reads,1446 affected tests and both composers pass.164 source bindings/32 generated-log
digests match;79 baseline source files independently match Git. All historical resources,
data/receipts,51 protected sources and concurrent work remain preserved. Private-bootstrap
portability stays an existing follow-up, not portable CI readiness.

Next deliver exact Identity pre-grant account/member verification and protected Access
assignment through existing owner contracts. Registry adoption/permission FK/final
active-row guards, membership-bound readers, ACCESS-B and coordinated PtS/KDG activation
remain gates. Existing v1 does not become safe for real rejoin/grant activation merely
because these fields exist. No real-target, production/deployment/pilot, Leave/editor,
reset/prune or push follows from this synthetic item.

The native run stopped normally with data/volumes/receipts retained; no reset/prune.


### Existing Identity pre-grant target dependency — 2026-10-22

The existing `identity.organization_account_target(uuid,bigint)` already supplies exact
account/member/revision/actor/display-name evidence to the Access command owner.
Current-head consuming qualification adds no production function, migration or privilege.
It exercises supported synthetic Identity ensure/join/retire/rejoin and actual restricted
Access logins. Context remains a trusted backend assertion; the read grants no authority,
checks no live Auth, and supplies no lasting membership guarantee.
See [evidence](../../../services/access/IDENTITY_PREGRANT_TARGET_EVIDENCE.md) and
[runbook](../../../services/access/IDENTITY-PREGRANT-TARGET.md).

Next select the bounded protected assignment prerequisite from the owner contract.
Registry adoption/permission FK/final active-row integrity, protected grant execution,
membership-bound effective readers, ACCESS-B and coordinated PtS/KDG activation remain
gates. Existing v1 is not safe for real rejoin/grant activation from this proof alone.
No real account/access, production/deployment/pilot, Leave/editor, reset/prune or push.
Private-bootstrap portability remains deferred; preserve historical frames/data and
concurrent documents. The approved dependency baseline including TypeScript7.0.2 stays.


Final reviewed proof passes all8 native groups and independent read-only retained
inspection,13 focused safeguards,1459 affected regression tests and both composition
modes. All123 source bindings and3 generated-log digests match. Three independent review
lenses completed; seven findings patched, two low-value expansions rejected, no new
deferral. All75 production sources and52 protected historical files remain unchanged.
The native run stopped normally with data retained; concurrent work and earlier frames
remain preserved. This completes consuming proof of the existing dependency only.


### Compatible organization grant registry integrity — 2026-10-22

Access0011 replaces the legacy permission CHECK with a small derived registry bridge:
exactly three legacy PtS permissions retain their original rows/writes without invented
registry adoption; every other grant permission must be registered with organization
scope. Active nonlegacy rows require membership and actor/update provenance. Original
columns/values, RLS and ACLs remain; no grant-write privilege or execution is enabled.
See [evidence](../../../services/access/GRANT_REGISTRY_BRIDGE_EVIDENCE.md) and
[runbook](../../../services/access/GRANT-REGISTRY-BRIDGE.md).

Next implement protected `grant.assign` through existing Access owner tools: exact current
command/org/app/target authority, bounded pre-lock Identity observation, expected state,
server revision/attribution, atomic receipt/event and retry safeguards. Exclude the three
legacy PtS literals while v1 ignores membership/revocation. The temporary discriminator
is removed only with coordinated legacy adoption and final direct-FK/global integrity.
ACCESS-B, membership-safe effective readers and coordinated PtS/KDG activation remain
gated. No real access, production/deployment/pilot, Leave/editor, reset/prune or push.


Final reviewed acceptance: all8 native stages, independent read-only retained inspection,
13 focused safeguards,1472 affected regression tests and both composition modes pass.
All116 source bindings/21 generated diagnostic digests and retained-state digest match.
Three review lenses complete;11 findings addressed, no new deferral. Original migration/
reference and client bytes remain preserved; only intended mutable verifiers and new11
DDL change production source. The native run stopped normally with data retained.
Historical frames/resources and concurrent work remain preserved. Private bootstrap
portability remains an existing follow-up; no effective access or live activation claim.


### Strict organization integrity verified —2026-10-22

User clarification: unused PtS should upgrade to the new infrastructure; legacy PtS
writes need no compatibility preservation. ADR-0052 already establishes account-scoped
PtS and excludes preservation of old org-grant semantics. Access0012 now installs a direct permission/scope FK and global active-row requirements, removing0011's
temporary discriminator. Unexpected incompatible rows refuse preserving11 and all data;
no silent adoption, permission registration or deletion. Historical proofs stay historical.
See [spec](../../../_bmad-output/implementation-artifacts/spec-access-a-strict-grant-integrity.md).

This does not deliver account grants/checks, protected assignment, membership-safe readers,
ACCESS-B or coordinated PtS/Content/corpus/KDG activation. Preserve corpus/assets and use
existing owner contracts; do not build a permanent compatibility layer. No real account/
access, production/deployment/pilot, Leave/editor, reset/prune or push. Concurrent work,
older frames and the approved dependency baseline including TypeScript7.0.2 stay intact.


Final reviewed synthetic matrix passes15 native stages and separate read-only retained
inspection;120 sources/33 generated diagnostics and retained-state digest bind proof.
Three independent review lenses completed;8 direct proof/doc corrections addressed,
no new deferral. See [owner evidence](../../../services/access/STRICT_GRANT_INTEGRITY_EVIDENCE.md)
and [runbook](../../../services/access/STRICT-GRANT-INTEGRITY.md). Full logical schema
dump/recreate is not qualified/accepted by the current exact physical catalog check;
tested recovery is transactional rollback and explicit controlled forward retry.

Next: protected organization grant.assign execution through existing Access owner tools.
Do not preserve old PtS writes to constrain it. Account-grant/check implementation,
membership-safe effective readers, ACCESS-B and coordinated PtS/Content/KDG activation
remain separate. Final regression/normal stop and scoped commit are recorded in evidence.

Final regression1484 PASS48.67s; both composition checks exit0. Native run stopped
normally with data/volumes/receipts retained; concurrent work preserved. No reset/prune.


### Protected organization grant assignment —2026-10-22

Access0013 implements `grant.assign` through the existing protected owner adapter/CLI.
An authorized operator binds one registered organization capability to the exact verified
account/membership, with expected state, server attribution, atomic receipt/event and
bounded fresh Identity observation. Disabled admission permits preparation without
activating access. Retirement/rejoin does not transfer the old binding automatically.
See [runbook](../../../services/access/GRANT-ASSIGN.md) and
[evidence](../../../services/access/GRANT_ASSIGN_EVIDENCE.md) for acceptance status.

Next: protected organization grant revocation, then membership-safe effective readers
and ACCESS-B/coordinated consumers. Account-scoped PtS storage/checks and Content/corpus
adoption remain separate; legacy PtS writes impose no compatibility requirement.
No real account/access, deployment, pilot, Leave/editor or resource cleanup is authorized.
Existing owners, dependency baseline and concurrent planning work remain preserved.


Final reviewed assignment evidence:1519 affected tests PASS,13 native stages and separate
read-only retained inspection PASS; both composition checks exit0. Three review lenses
completed with direct verification/doc corrections and no deferral. Root source/log/state
custody audit passed; normal local stop retained data/volumes/receipts and older frames.
Concurrent work and immutable history remain preserved. See owner evidence above.


### Strict organization grant revocation input —2026-10-22

The next missing dependency after grant.assign is prepared: pure grant.revoke input
with exact opaque grant ID, account, membership, permission and expected revision.
Parsing is strict and representation-redacted; valid bodies remain unsupported before
Access execution/CLI/worker target/connection/dispatch I/O, outcome invalid, Identity closed. No schema, runtime,
resource, dependency or real-target change. See
[evidence](../../../services/access/GRANT_REVOKE_INPUT_EVIDENCE.md).
Next implement protected revocation against the exact original binding/revision,
with current authority, server attribution and atomic receipt/event/retry safeguards;
never select a replacement member. Readers, ACCESS-B and coordinated consumers remain
gated. Existing approval limits, owner assignments and concurrent work are preserved.


Revocation-input verification:130 focused and1649 affected tests PASS; both composition
checks exit0. Configured oneshot review completed with direct test/evidence corrections,
no deferral. All202 protected Access files and concurrent work remain preserved; durable
receipts are in owner evidence. No native startup or runtime revocation is claimed.


### Protected organization grant revocation —2026-10-22

Access0014 implements grant.revoke through the existing owner adapter/CLI. It checks
current independent revoke authority and exact original grant/account/member/permission/
revision, preserves binding/creation fields, and commits server-attributed revocation
with atomic receipt/event. Already-revoked matching state is unchanged without an event.
Retired/rejoined/soft-deleted targets remain removable; no replacement lookup or Identity
active-target requirement is added. Assignment's observation safeguards stay intact.
See [runbook](../../../services/access/GRANT-REVOKE.md) and
[evidence](../../../services/access/GRANT_REVOKE_EVIDENCE.md) for acceptance/review status.
Next: membership-aware effective Access readers under the existing ACCESS-B contract.
Account-scoped PtS/Content/corpus adoption and consumer activation remain separate gates.
No production/real access, deployment/pilot, Leave/editor or reset/prune/cleanup follows.


### Check-reader bridge prerequisite discovered —2026-10-22

After Access14 revoke, native rehearsal of the next private reader bridge refused
legacy PUBLIC executable Identity routines. Granting schema USAGE would expose the
SECURITY DEFINER token hook's caller-selected account membership reads. No bridge
grants or trusted20 reference were committed. Identity19 and Access14 remain current;
all active production sources were restored byte-for-byte. Candidate work is preserved
under /tmp/check-reader-bridge-blocked-candidate. See
[owner evidence](../../../services/access/CHECK_READER_BRIDGE_EVIDENCE.md) and the
[bounded draft](../../../_bmad-output/implementation-artifacts/spec-access-b-check-reader-bridge.md).
Next resolve the narrow six-routine execution-ACL prerequisite, preserve existing
supported callers and prove compatibility, then retry the reader bridge. No effective
reader/consumer readiness follows. Synthetic stack stopped normally; data, empty
private role, receipts/resources and concurrent work preserved, no reset/prune.


### Approved check-reader bridge delivery —2026-10-22

The six-routine execution-ACL prerequisite and private Identity0020 bridge now pass
synthetic controlled upgrade, compatibility, denial, rollback/retry and retained-state
verification. This supersedes the blocked rehearsal status above. Schemas, function
bodies/owners, historical migrations and Access14 remain preserved; PostgreSQL PUBLIC
execution is restricted to the approved callers. The private role receives only Identity
schema usage and current-account organization projection execution. See
[owner evidence](../../../services/access/CHECK_READER_BRIDGE_EVIDENCE.md) for exact commands, source custody and review closure.
Next: the membership-aware selected-organization effective Access SQL reader through
existing owner tooling, then its HTTP/consumer gates. No account-reader, application
grant, PtS/KDG activation, real access, deployment or cleanup follows from this bridge.


### Isolated historical actor display owner candidate — 2026-10-27

Identity now has an isolated, unmounted synthetic candidate for
`POST /v2/identity/actor-displays`: explicit dedicated-key/fixed-organization policy,
read-only injected projection, strict bounded DTOs and separate generated wire types.
Owner verification records an actual missing-route POST404 RED, 80 focused passes,
127 affected HTTP passes and exporter/generator/TS7 checks. Formal review is pending.
See the [owner contract](../../../services/access/HISTORICAL-ACTOR-DISPLAY.md) and
[delivery evidence](../../../services/access/HISTORICAL_ACTOR_DISPLAY_EVIDENCE.md).

This does not mount a running endpoint or resolve KDG audit names. HD-6 and consuming
HD-7 remain separate: KDG must select IDs only from the freshly authorized record/page,
release its business transaction before HTTP, bind results to account/org/page/session,
preserve the shared deadline and invalidate late results after authority/scope changes.
Define the combined DTO and byte bound before composition. Native Identity retention,
projection privileges, real credentials, deployment and installed-device proof remain
gated. No SQL, migrations, active OpenAPI/client or resource lifecycle changed here.
