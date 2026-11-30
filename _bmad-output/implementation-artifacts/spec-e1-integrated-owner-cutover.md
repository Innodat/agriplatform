---
title: 'Leave E1 integrated owner cutover rehearsal'
type: 'chore'
created: '2026-11-27'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Prepare the executable guarded local rehearsal for the real eight-service
candidate and six-service recovery. Keep one synthetic PostgreSQL,
GoTrue and Storage fixture through the transition. Prove an acknowledged
Leave save and its durable receipt, a real private PtS file, and the
acknowledged Studies note and receipt with Studies still enabled under
the retained Access image.

## Boundaries & Constraints

The new private launcher and all receipt paths live under
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-20261127/`.
Use cached exact images and packaged default processes, including the
replacement local People image. Route application probes through the
two existing TLS hosts of actual APISIX with synthetic certificates.
Keep the real service aliases and no published application ports.
Database/provider bootstrap may reuse the guarded loopback bindings.
Use one non-routable fixture bridge, closed owner endpoints, scoped
roles, capped processes, bounded log and disk admission, clean exact
custody and a one-use approval bound to the packet. Fixture-only owner
migrations must finish before startup. Preserve the ledgers and stores
during recovery. The integrated native run requires its own authorized
digest and fresh nonce. This development stage may verify the packet
offline and inspect local cached metadata.

</frozen-after-approval>

## Code Map

- The prior `people-access-cutover-origin-20261127/integrated-owner-workload.json`
  in the same evidence parent binds the exact running images and the
  Content and PtS per-owner migration commands. `cached-image-map.json`
  in this frame will pin actual cached config IDs and immutable references.
- `platform/builder-cli/scripts/leave_packaged_migration_fixture.py`
  provides the allocator, owner constructor, restricted role setup,
  bounds, claim and disposal functions. `leave_packaged_http_fixture.py`
  provides Leave/People migration, provider sign-in, operator seed,
  People setup and the Leave save oracle. Reuse the constructor once.
- The adjacent `retained-studies-recovery-20261127` scripts and
  `leave_packaged_studies_fixture.py` provide separate source-bound
  readiness, TLS logins, public seed, exact study Save and denial.
  Initialize shared operator principals and SQL credentials once.
  The original Studies guard's absent People schema assertion and Access
  container namespace do not hold in the integrated topology.
- The adjacent `running-cutover-gateway-20261127/gateway_packet.py`
  supplies the exact static configuration, candidate and retained routes,
  dual-stack bridge, synthetic certificates and group 636/0640 mount
  handling. Use real app responses and verify served routes.
- `apps/pts/tests/integration_fixture.py` has the Storage bootstrap and
  private bucket details. Use the synthetic PDF in `native_acceptance.py`,
  the normal `apps/pts/tools/{bind_corpus,import_library,upload_sources}.py`
  path and file TLS/metadata oracle in `resource_acceptance.py`. Preserve
  signed Storage authority across uploader and Content. Content policy is
  readonly UID 65532/mode 0600 at the existing mount. PtS documents
  permission and current-session key are separate from normal read.

## Tasks & Acceptance

- [x] `integrated_cutover.py` in the private frame — assemble the
  digest-bound packet, qualified prerequisites, exact running and
  recovery sequence, and terminal evidence. Use small modules there if
  the owner seed, serving and file concerns need independent boundaries.
- [x] `test_integrated_cutover.py` in the frame — test approval/nonce
  refusal, source and image binding, closed scope, owner selection,
  response comparison and the ordered recovery transition offline.
- Given ready synthetic owner ledgers, when the candidate starts, then
  all eight cached image identities and health are witnessed and APISIX
  shows the Leave save and matching operation result, the exact Studies
  note/receipt and the private PtS PDF's hash, HEAD and range behavior.
- Given those observations, when the six retained services are restored,
  then the same provider session can reuse its PtS context and retrieve
  identical bytes, the retained Studies note/receipt match, the private
  denials hold, and Leave's original persisted rows and all owner ledgers
  match. The recovery gateway omits the Leave route.
- Given preflight, startup or proof failure, when execution terminates,
  then the packet cannot record a pass and identifies exactly the owned
  resources for bounded stop and reconciliation.

## Implementation Notes

This work prepares the exact local native packet. Verification status for
the integrated workload stays open until the authorized invocation has
run and been independently reconciled.

The internal Docker bridge carries no published ports. The PostgreSQL
and GoTrue bootstrap uses one bounded host process with two inspected
loopback listeners. Each listener forwards only to its fixed fixture
peer and port. Application traffic uses the inspected bridge. The
runtime is bounded to 900 seconds, with up to 28 created containers and
13 running at once. The 16 MiB Storage tmpfs persists through both
phases in the same container. Independent native verification must
exercise it with the actual Storage image.

## Review Triage Log

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| People provisioning order | high | patch | Canonical JSON sorts the digest mapping. The inherited isolated loader executes its entries in order, and `access_client.py` imports modules that need to load first. |
| Directory discovery checked by status alone | high | patch | The established outage contract returns HTTP 200 with `protected_access_status` set to `unavailable`. Compare the expected published app results. |
| Raw HEAD reader bypassed by the test | medium | patch | The former test injected a response after the HTTP reader. `HTTPResponse.read()` would discard the illicit HEAD body without a failing test. |
| Transition comparator tested outside the transition | medium | patch | Equal observations could leave the launcher test green if the comparison call were removed. Use unequal observations through the transition. |
| Loopback endpoint absent from the child witness | medium | patch | The relay originally reported only port numbers. A wildcard bind could otherwise produce a successful loopback receipt. |
| Failed synchronization after nonce creation | high | patch | Exclusive creation consumes the nonce before file or directory sync returns. Record failed terminal custody after a claim belongs to this process. |
| Leave verified snapshot replaced before comparison | high | patch | Both phases could match a later SQL snapshot. Compare to the full rows from the Save oracle. |
| Studies verified responses replaced before comparison | high | patch | Both phases could agree on a later note or receipt. Retain the original verified pair. |
| Authenticated foreign read of original file context | medium | patch | The original test covered anonymous file read and foreign session setup separately. The file route needs its own signed-in denial. |
| Retained preparer opened again for execution | high | patch | The original subprocess reopened its source after packet verification. Run the verified source through its bound descriptor. |

All ten findings were addressed within the private rehearsal. The full
19-test offline suite passed using the bound Python 3.15.0 interpreter
with `-I -S -B`, and seven source files parsed. Direct read-only Docker
inspection matched all 16 cached image configurations. The raw HEAD
negative control failed under the in-memory `HTTPResponse.read()` mutation
as expected. The final nonce and digest passed `verify`. A `run` request
without approval refused before recording any invocation or contacting
Docker. The candidate and recovery runtime assertions remain open.
[Offline verification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-20261127/offline-verification.log) ·
[Packet and exact approval binding](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-20261127/ready-for-native-approval.json).

After one-use approval, verify the manifest again before recording the
explicit authority. Promote evidence after reconciling both phase
receipts with their original Save results, ledger heads and private
file checks. Independently verify the exact stopped or removed owned
containers and bridge, the relay terminal state and credential custody.

## Native attempt and relay correction

Packet `c90ba6de60e7a84dbbb9a85195ba79af` ran once after explicit approval.
It stopped after 17.515 seconds with a database `OperationalError` and
zero completed constructor steps. The retained PostgreSQL logs show a
successful administrator login followed by a reset on that connection.
Two exact containers stopped with exit code zero and zero OOM. Both
container IDs, the empty internal bridge and the relay exit were verified
independently. Application serving and recovery were never reached.
[Independent custody](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-20261127/packets/c90ba6de60e7a84dbbb9a85195ba79af/independent-failed-custody.json).

The 16 MiB relay cap could explain the reset during the frozen
constructor's repeated catalogue reads. The first run recorded no
transport byte counts. The corrected packet binds a 128 MiB PostgreSQL
stream cap and a 16 MiB GoTrue stream cap. It records forwarded bytes
and closure outcomes and includes the sanitized constructor frame and
SQLSTATE when available. A disjoint pair of isolated bridge ranges
allows the first failed fixture to remain available for investigation.
Read-only Docker and host route observations confirmed the new ranges
were free. The synthetic data, images, overall time limit and container
limits are carried forward.

| Relay review finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| Ready socket can outlive its deadline, raised by two layers | medium | patch | Remaining time now bounds connect, receive and each send. The test advances a synthetic clock after readiness. |
| Partial write was absent from byte counts, raised by two layers | medium | patch | Each successful partial send contributes its byte count before a later failure. |
| Startup read could consume both child records | medium | patch | The parent reads one bounded newline-delimited readiness record. |
| Nonzero exit discarded completed counters, raised by two layers | medium | patch | Reap first, then validate emitted counts even for a nonzero deadline exit. |
| Diagnostic frames used the guard filename with shifted lines, raised by two layers | medium | patch | Preserve the original first-line offsets of each separately compiled function. |
| Stream test bypassed listener selection | high | patch | The test now drives both listener dispatches through the relay with synthetic data. |
| Terminal check lacked a positive-exit exhaustion control | medium | patch | The offline control demonstrates that exit zero and a byte-limit event fail the terminal bounds check. |
| Sealed ranges were not compared with the retained bridge | high | patch | The offline test binds both the actual loaded gateway ranges and the packet envelope to a disjoint range from the original fixture. |

All 25 offline tests passed and eight Python files parsed with the same
bound interpreter. The fresh successor seal reverified and its `run`
command refused absent approval before consuming the nonce. This packet
awaits explicit one-use native approval.
[Offline checks](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-relay-correction-20261127/offline-verification.log) ·
[Corrected sealed packet](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-relay-correction-20261127/ready-for-native-approval.json).

## Candidate Directory fixture correction

Packet `3f14fa80d976f8a26817bb0299542b43` consumed its one-use approval.
It ran 166.237 seconds, completed the constructor and reached all seven
ledger heads. The PostgreSQL relay peak was 45,177,215 bytes per stream,
with zero budget or deadline stops. The candidate started all eight
services, acknowledged and reloaded the Leave Save, checked the Studies
note, receipt and denials, and finalized the PtS PDF. Directory reported
complete discovery and failed the expected application inventory check.
The retained phase and PDF streaming assertions remain open. Independent
inspection verified all 21 allocated containers stopped with exit code
zero and no OOM, the relay exited and the retained private bridge was
empty.
[Native evidence and custody](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-relay-correction-20261127/packets/3f14fa80d976f8a26817bb0299542b43/independent-failed-custody.json).

The Access discovery query joins configured entry permissions with
current grants. The old seed registered and assigned PtS read without
designating it as an entry permission. The new seed uses the existing
`entry_permission.register` command with a PtS-specific operator
authority and checks the selected account's PtS entry and the foreign
account's empty projection in actual `access_runtime` read-only
transactions. Directory must still return both exact published links
through APISIX. Each phase now writes separate Directory, Studies and
private-file observation receipts. Two prior failed bridge reservations
are disjoint from the corrected ranges. Read-only inspection verified
the new ranges against Docker and both host route families.

| Review finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| Studies receipt omitted one verified denial | medium | patch | Record the anonymous and foreign note denials and both signed-in enrollment denials by case. |
| Directory diagnostic did not distinguish wrong CORS or published URLs | medium | patch | Record bounded match flags and allowlisted application IDs before strict validation. |
| No offline check for receipts surviving a later rejection | medium | patch | Run the actual phase method against mocked fixture responses and check the Studies and Directory files after a forced inventory failure. |
| Test did not observe the effective read-only state | medium | patch | Check both database roles and effective transaction mode before each discovery query. The offline control refuses a read-write connection. |

The 29 offline rehearsal tests and the 19 Directory launcher regressions
passed. The successor verified under its exact nonce and digest and
refused invocation before claiming the nonce without approval.
[Offline checks](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-discovery-correction-20261127/offline-verification.log) ·
[Corrected sealed packet](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-discovery-correction-20261127/ready-for-native-approval.json).

## Local restart and sealed retry

Packet `998d214dbd93c64065d8a1827fa71cc5` consumed its one-use approval on
2026-11-29. All seven migration heads matched. The selected and foreign
PtS discovery projections passed in the two restricted read-only
transactions. All eight candidate processes started. The local Linux
environment rebooted during candidate startup and the launcher left no
terminal result. Independently matched Docker records showed 20 stopped
containers. Eight setup jobs exited cleanly and the 12 active containers
were recorded with exit code 255 at the restart. There were zero OOM and
zero restarts among the fixture containers. The relay PID was absent and
the empty private bridge was retained. Candidate health, gateway proof
and the retained transition remain open.
[Independent interruption evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-discovery-correction-20261127/packets/998d214dbd93c64065d8a1827fa71cc5/independent-interruption.json).

The same-workload retry binds that receipt and allocates fresh private
bridge ranges disjoint from all three retained fixtures. Read-only
inspection verified the ranges against current Docker and the host's
IPv4 and IPv6 routes. The compared manifests matched the images, data
checksums, required ledgers and execution limits. All 29 offline tests
passed. The fresh seal verified and its invocation refused before
claiming the nonce without explicit approval.
[Offline checks](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-restart-retry-20261129/offline-verification.log) ·
[Sealed retry](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-restart-retry-20261129/ready-for-native-approval.json).

## Second WSL restart and gateway-first packet

Packet `0c68aedbf3a07adbb08bbe7d0752d0e9` consumed its one-use approval.
The exact seven ledger heads and restricted discovery receipts passed.
The Linux journal ended just before Docker recorded the candidate
gateway allocation. Its post-restart state was `created`. The other 19
allocated containers were stopped. Eight had exited zero and 11 were
recorded with exit code 255. All 20 had zero OOM and zero restarts.
The relay had exited and the private bridge was empty. Windows uptime
spanned both WSL restarts. The available journals did not establish their
cause. The native proof and its terminal result remain open.
[Independent interruption](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-restart-retry-20261129/packets/0c68aedbf3a07adbb08bbe7d0752d0e9/independent-interruption.json).

The next packet starts and inspects the exact gateway before the other
applications in both phases. It saves the gateway's running identity
and route-set digest immediately. Health and TLS qualification still
occur after all owners start. The offline startup-order control failed
under the previous order and passed in the candidate and retained
phases with the new order. All 30 scoped offline cases passed. Fresh
isolated bridge ranges passed Docker and host route checks. The seal
verifies and refuses execution before claiming an unauthorized nonce.
[Offline checks](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-gateway-first-20261129/offline-verification.log) ·
[Gateway-first sealed packet](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-gateway-first-20261129/ready-for-native-approval.json).

## Integrated local recovery passed

The gateway-first invocation `b1b470973d41660cab830654477e5ccb`
completed in 190.239 seconds. The independent readback compared the
candidate and retained observations with the original Leave Save, the
file upload, the dedicated Studies and PtS receipts, and all seven
expected ledgers. Both gateway phases served TLS 1.3. Candidate Leave
returned 401 without a session and the retained routes returned 404.
The retained application set preserved the same database, provider
session, private PDF bytes and original Save results. Docker readback
confirmed 28 exact containers and their bridge absent, and filesystem
and process checks confirmed credential and relay disposal. Prior
interrupted fixtures remain retained for the WSL investigation.
[Independent native reconciliation](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/integrated-owner-cutover-gateway-first-20261129/packets/b1b470973d41660cab830654477e5ccb/independent-reconciliation.json).

The publication proposal binds the candidate People config
`sha256:3e6c483de9c6c812ea46bb39d6d782a66812d48c5f5b8520ec24319641b9ad54`
and its matching local build tag to the new GHCR tag
`ghcr.io/innodat/agriplatform/people:leave-e1-d5-3e6c483de9c6`. The scoped
entry uses the prior publication implementation. It verifies the local
evidence and refuses a wrong digest or missing approval before accessing
registry credentials. After separate approval, publish and resolve the
exact immutable manifest independently before binding production dispatch.
[Sealed single-image publication](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/people-runtime-publication-20261129/ready-for-publication-approval.json).

## Registry verification and controlled release preflight

The approved single-image publication succeeded. An independent GET
verified the tag, the SHA-256 manifest, and the corresponding exact
local config. The immutable People runtime reference is
`ghcr.io/innodat/agriplatform/people@sha256:33c17688d83b6326dc83d92337765d006a6f9fab3bc236cc9555df5d1d5eb717`.
Substituting that reference alone in the archived candidate model
passed actual Docker Compose configuration parsing with synthetic
inputs. The archived retained six-service model also parsed. Its
retained images match the integrated rehearsal exactly.
[Independent registry verification](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/people-runtime-publication-20261129/registry-verification.json) ·
[Compose binding](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-readiness-20261129/compose-image-binding.json).

Both bounded production topology reads timed out at SSH. The migration
preimage check returned no target response. Windows selected default
Wi-Fi for the private production address. Supabase backup metadata
identified a completed physical backup at 02:36 UTC on November 29
with PITR disabled. Recovery for the controlled window still needs
validation. Resume from the original read-only checks once the private
production network connection is available.
[Release readiness receipt](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-readiness-20261129/readiness.json).
