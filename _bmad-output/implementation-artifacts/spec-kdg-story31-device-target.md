---
title: 'Story 3.1 isolated HTTPS device target'
type: 'chore'
created: '2026-11-25'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - apps/kdg-capture/AGENTS.md
  - apps/kdg-capture/docs/next-session.md
  - apps/kdg-capture/docs/testing.md
---

<frozen-after-approval reason="user approved preparing the next synthetic KDG device target">

## Intent

Serve the current KDG built app to physical test devices over trusted HTTPS on a
private network. Reuse the pinned hosted-owner synthetic fixture, KDG API proxy,
email-code Auth and public offline shell. Bind the selected private origin in the
build and serve Auth and KDG API at that same origin. Keep PostgreSQL, Access,
Mailpit, and GoTrue administrative traffic on their isolated backends. Exercise
trusted TLS and installed-app prerequisites on the assembled target before the
operator uses Android and iPhone. Record exact artifact, certificate and endpoint
identities, and a bounded stop procedure.

</frozen-after-approval>

## Implementation Notes

- Windows Wi-Fi and WSL have different interfaces and addresses. Use an explicit
  private test endpoint with a temporary certificate, and verify the forwarding
  path separately from the KDG build and API.
- Add a dedicated device mode to KDG's existing build and shell host. Preserve the
  local/CI input contracts and generated proxy. The device route exposes a closed
  subset of GoTrue paths and keeps its public key and origin explicit.
- Scaffold, shared UI and agent context use the existing contracts. Record the
  device-specific documentation and verification with this delivery. Follow the
  existing accepted ADRs for admission, synthetic data and release authority.

## Verification

The existing Auth proof observed 582 passing tests and the one new device-origin
failure before implementation. The repaired scope passed 583 Auth tests and 71
proof checks. Its receipt is `platform/deployment/.local/kdg-auth-entry-20261023/auth-bfb89fdc-9e8f-46df-9b2e-5ab95dc6f4c3/result.json`.

The native candidate passed its same-origin HTTPS groups before the first Windows
probe refused an unavailable certificate revocation status. The corrected probe
uses Windows curl's best-effort revocation check and still verifies the disposable
trust chain and address. The failed attempt and terminal state remain in custody.

The corrected window reached eight preflight groups, including pinned hosted owner
heads, actual published Access, controlled KDG 0003, exact served shell bytes, nine
edge denial controls, real own and administrator email codes over the selected
HTTPS origin, and Windows verified forwarding. The readiness receipt is
`.local/kdg-hosted-story31/kdg-hosted-516d3a053b3c46cea88f31b66980571f/device-ready.json`.
The ready address and expiry are in the KDG handoff. Windows network traffic uses
the existing program firewall policy and the temporary relay accepted only the
selected Wi-Fi subnet. The eight-group terminal receipt passed. The API stopped
on SIGTERM without a forced kill. The HTTPS shell, Windows relay and five containers
exited 0 without OOM or forced termination. Independent custody removed the five
stopped containers and empty dedicated network. The owner accepted Chrome device
emulation for release and moved physical checks to after production.

## Review Triage Log

- The device relay reconstructs OTP and verification bodies from validated synthetic
  fields, accepts only local logout, and keeps its upstream on loopback.
- The Windows duration includes a bounded 90-second shutdown margin. The preflight
  uses direct Windows curl. Source and artifact bindings are checked before handoff
  and source bindings are checked again at terminal completion. A Windows self-probe
  establishes forwarding and trust. Phone ingress is a separate observation.
