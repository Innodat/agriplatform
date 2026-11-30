---
title: 'Permanent private HTTPS for KDG owner routes'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'dispatch'
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
review_loop_iteration: 0
context:
  - AGENTS.md
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="owner continued from staged private credentials and approved proceeding with scoped actions">

## Intent

Install the qualified KDG Access and Identity bindings at one private HTTPS origin.
The production KDG API can use the two existing owner routes with distinct keys.
The existing production Access service continues serving its existing consumers.

## Boundaries & Constraints

Use the existing pinned Access image and existing hosted owner databases. Install
an independently managed KDG-only bridge and carrier with no published ports,
read-only mounts and bounded resources. Preserve the user's working tree. Keep
KDG disabled and exclude database migrations, application publication and
physical-device checks. Keep credentials and private key material out of receipts.

## I/O & Edge-Case Matrix

| Boundary | Expected behavior |
| --- | --- |
| Same-network consumer | Trusted private origin, with separate key enforcement on each owner route |
| Allowed request | Original route and status handling, including bearer checks and no-store headers |
| Other routes or methods | Refuse before dispatch to the owner application |
| Wrong hostname or CA | Reject TLS |
| Failure or withdrawal | Target only the new owned carrier and its dedicated network, retain evidence |

</frozen-after-approval>

## Code Map

- `apps/kdg-capture/deployment/owner_ingress.py` wraps the existing Access ASGI app.
  Allow only health GET and the two exact owner POST routes. Preserve lifespan and
  refuse WebSocket upgrades. The Access image owns all authorization and database I/O.
- `apps/kdg-capture/deployment/tests/test_owner_ingress.py` verifies the scoped
  ASGI boundary with a recording owner.
- Stage the host inventory and recovery using the existing release lock, pinned
  Access carrier, root-only staged owner fragments and provider database CA. Use
  an independent Docker bridge with IPv6 egress for verified direct PostgreSQL.
  Bind a dedicated private CA and leaf certificate for `kdg-owner.internal`.
- Verify from a second restricted process on the actual KDG bridge. Capture TLS,
  scope, route, upstream role, app-disabled and shared inventory evidence. Stage
  the consumer's HTTPS URLs and CA mount settings alongside its current keys.

## Tasks & Acceptance

- [x] Observe a failing ingress scope acceptance check and implement the allowlist.
- [x] Verify trusted HTTPS, owner responses, route isolation and restart on a dedicated
  production bridge. Publish no host port. Preserve the shared release pointer and
  running Access container identity.
- [x] Record private configuration custody, certificate validity and scoped withdrawal.

## Implementation Notes

The user explicitly authorized work on the existing dirty branch and requested
continued scoped operation. The private carrier is additive and can be withdrawn
independently. Existing prerequisites and exact runtime contract remain authoritative.

The route check first failed because the owner boundary module was absent.
`python3 -I -B apps/kdg-capture/deployment/tests/test_owner_ingress.py`
passed four tests against the completed boundary. The first production attempt
reached both restricted database roles and withdrew its carrier and network after
the negative hostname test could not establish TLS refusal. The successful
successor used direct certificate-verification failures for both negative tests.

The permanent carrier and independent peer verified the KDG API transport on the
dedicated bridge before and after container restart. The custody and catalog
readbacks validated the selected source, root-only secret files, TLS setup,
network attachments, absence of published ports, disabled KDG registration,
empty namespace and current shared heads. Rotation date and scoped withdrawal
are recorded in the readiness document. Scaffold, UI, agent context and ADR
decisions require no changes.

## Review Triage Log

| Finding | Evidence and disposition |
| --- | --- |
| Wrong-name TLS proof could confuse DNS failure with certificate refusal | Fixed. The corrected peer opens TCP against the known private alias and verifies alternate TLS SNI with the private CA. |
| Registry and local image identities were conflated | Fixed. The installer resolves and verifies the pinned image's local daemon ID. |
| Claims about KDG state needed direct evidence | Fixed. Fresh catalog readback verified the disabled app and empty namespace. |
| Early custody and cleanup failure could lose context | The first failed install proved scoped withdrawal. The retained installer now writes intent before staging and records independent cleanup results on failure. |

## Verification

[First withdrawal](../../.local/kdg-production-rehearsal/kdg-durable-owner-install-first.json) ·
[Passing installed route](../../.local/kdg-production-rehearsal/kdg-durable-owner-install.json) ·
[Custody](../../.local/kdg-production-rehearsal/kdg-durable-owner-custody.json) ·
[Catalog evidence](../../.local/kdg-production-rehearsal/kdg-durable-owner-catalog.json).
