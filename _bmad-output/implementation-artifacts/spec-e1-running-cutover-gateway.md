---
title: 'Leave E1 running cutover gateway'
type: 'chore'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 1
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Qualify the actual served TLS boundary for the local Leave candidate
and retained cutover configurations. Start the exact cached APISIX
image with the fingerprint-matched static configuration for each
route projection. Use disposable certificate and key pairs for the
two existing server names, a dedicated local bridge, independently
identified synthetic HTTP upstreams, and the production read-only
mount paths and route file permissions. Verify trusted HTTPS, candidate
Leave and Directory behavior, retained PtS file route isolation and
private cache policy, and recovery to the retained route set. Apply the
bounded local packet approval and custody with a fresh nonce.

</frozen-after-approval>

## Implementation Notes

The new private files live under `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/running-cutover-gateway-20261127/`.
`gateway_packet.py` binds and runs the fixture, `gateway_upstream.py`
is a bounded synthetic HTTP responder, and `test_gateway_packet.py`
exercises projection and trust controls without Docker. Use
`cutover_configuration.py` from the preceding cutover proof for the
source and image bindings. Use the exact matching static configuration
held in the coordinated-release worktree. Follow the isolated runtime
patterns in `apps/kdg-capture/deployment/tests/gateway_rehearsal.py`
and the private route oracle in
`platform/deployment/tests/gateway_smoke.py`.

This packet uses synthetic route upstreams. The integrated owner
startup, real PtS private bytes, Leave data and release remain separate
open evidence. The four route responders fit within the existing
eight-container bound.

The corrected packet used one isolated dual-stack bridge, no published
ports, and the exact static APISIX configuration bytes. Both APISIX
processes ran as `636:636` with the image default command and read-only
file mounts. The route files were group 636 and mode 0640. A disposable
certificate for each SNI was generated inside the packet and independently
verified against the served leaf. Stand-in application responses identified
themselves so a gateway 404 could be distinguished from an upstream response.

## Verification

Five offline controls passed using the qualified Python 3.15 interpreter
with `-I -S -B` and `test_gateway_packet.py`. They exercised the TLS
projection, the candidate route delta, response-contract declarations
and terminal evidence on Docker initialization failure.

The first native packet served both route models, then failed custody
because its four synthetic PID 1 processes lacked a SIGTERM handler and
exited 137. The corrected packet passed in 9.241 seconds. Across the two
gateway instances it passed 44 HTTPS cases and four plaintext exclusions.
Both server names served TLS 1.3. The candidate forwarded the Leave route
and allowed its credentialed preflight and Directory origin. Retained
APISIX returned 404 for the Leave route and withheld the new Directory
CORS origin. PtS's dedicated host, file session paths, HEAD wire behavior
and private cache headers held in both phases.

Verified and executed one-use packet `b5e323f9879922e459be10c47ff1cf1c`.
[Exact manifest and limits](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/running-cutover-gateway-20261127/packets/b5e323f9879922e459be10c47ff1cf1c/manifest.json).
Independent readback confirmed seven clean terminal containers, removal
of both fixture sets, and disposal of the generated route files and
certificates. Initial evidence, exact source preimages and the corrected
proof remain. The clean sparse checkout was disposed of.
[Independent reconciliation](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/running-cutover-gateway-20261127/running-cutover-gateway-verified.json) ·
[Scratch disposal](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/running-cutover-gateway-20261127/scratch-disposal.json).

Confirmed in the local cache that the exact retained PtS and Content
images and the pinned Supabase Storage image are available for the full
rehearsal. The next packet can use one isolated Storage database and
private bucket, a synthetic PDF uploaded and finalized through Content,
an attached PtS source record, native file-session and context requests,
and authenticated byte/HEAD/range checks on each route set.
[Storage fixture](../../apps/pts/tests/integration_fixture.py) ·
[Upload and association](../../apps/pts/tools/upload_sources.py) ·
[File TLS oracle](../../apps/pts/tests/resource_acceptance.py).

This increment updates release evidence and handoff. The shared
scaffold, UI, agent context and architecture decisions remain covered
by existing contracts.

## Review Triage Log

- Medium, browser and file session coverage. Added the two credentialed
  API preflights, PtS file preflights, and session prepare and clear.
- Medium, upstream 404 could be mistaken for gateway denial. A forwarded
  request now exposes the synthetic-hop marker or an unexpected 418.
- Medium, consumed invocation could lack terminal evidence after a Docker
  initialization error. Install the cleanup boundary before the claim and
  verify the failure path offline.
- Medium, standard HEAD parsing suppresses wire bodies. Observe the
  underlying byte stream after headers with a closing connection and
  require the expected PtS hop.
- Medium, responder bytes could diverge between admission and the copy.
  Validate the actual bytes when copied, mounted and read back.
- Medium, bridge overlap check omitted host IPv6 routes. Check host
  routes and Docker pools for both address families.
