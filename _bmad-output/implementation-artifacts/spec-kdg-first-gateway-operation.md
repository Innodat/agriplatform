---
title: 'Guard the first KDG gateway activation and recovery'
type: 'feature'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="locally qualify the first gateway-only operation described by the bound cutover packet">

## Intent

Implement and rehearse a first-activation command scoped to the existing
gateway service. Bind the reviewed deployment projection, exact private
stage, shared services and carrier, deployed TLS verifier, and the
independently approved production compatibility and certificate inputs.
Verify both shared HTTPS routes and the complete KDG frontend and
protection checks before publishing the gateway pointer. Use the existing
release lock and journal before Docker effects.

Recover an interrupted activation or explicitly withdraw a completed
first activation by restoring only the exact prior gateway. Prove shared
TLS and private topology after restoration. Keep uncertain intent until
Docker has settled and refuse stale recovery after a later release.
Qualify on local fixtures. Production DNS, certificates, host config,
admission, migrations and gateway effects are outside this increment.
Physical-device testing follows launch.

</frozen-after-approval>

## Implementation Notes

- Reuse the KDG projector, existing TLS and frontend checks, stage
  custody helpers, shared release lock and activation journal.
- The first operation leaves the deployed shared release SHA and images
  in the pointer. It changes only gateway mounts, the private gateway
  attachment and the KDG routing fields. Other changes are separate.
- Record tests and risk boundaries in the deployment handoff. Scaffold,
  shared UI and agent context have no impact. ADR-0020 applies unchanged.
- The exact request includes both reviewed network IDs and the complete
  frontend manifest hash. The executable source archive is distinct from
  the retaining release overlay. The approval, canonical config and
  issued full-chain hashes are supplied only at authorized activation.
- Preserve the legacy private stage record limit for existing callers.
  The KDG gateway command uses a larger common journal limit for its full
  frontend inventory. The private staging source preimage is retained
  in the qualification evidence.

## Verification

- `python3 -I -B apps/kdg-capture/deployment/tests/test_activate_gateway.py`
  passed 15 focused tests, including unchanged state on stale inputs,
  journal bounds, settled recovery, skipped replacement of an already
  restored gateway, and the exact gateway-only Compose arguments.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_stage_upstreams.py`,
  `python3 -I -B apps/kdg-capture/deployment/tests/test_host_preflight.py`
  and `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_cutover.py`
  passed 9, 6 and 3 tests. The gateway and shared release suites passed
  6 and 33 tests with `python3 -I -B -m unittest discover -s platform/deployment/tests -p <suite>`.
  The platform manifest check and scoped `git diff --check` passed.
- `python3 -I -B .local/kdg-first-gateway-20261127/bind-request.py`
  verified reviewed inputs, built the exact source archive, then checked
  the request and loaded the bound verifier from an extracted copy.
- `timeout 260s python3 -I -B .local/kdg-first-gateway-20261127/rehearse.py`
  passed using real cached Docker images, isolated internal bridges,
  synthetic shared services and certificate trust, and synthetic production
  approval and certificate loading. The live route probes checked both
  shared routes, all KDG assets and anonymous context denial. An injected
  post-probe failure recovered. Verified activation also withdrew cleanly.
  Both restorations removed the KDG SNI and preserved other container
  identities and start times. The fixture recorded terminal state and
  removed its resources. Earlier fixture failures from subnet capacity and
  config file mode were diagnosed and cleaned with separate terminal
  evidence.
- Read-only production reverified the original pointer and three healthy
  KDG containers. The qualification index is
  `.local/kdg-first-gateway-20261127/qualification.json`.

## Review Triage Log

- High, fixed. The runbook dispatches marked first-gateway journals to
  the KDG command before the generic release recovery instructions.
- High, fixed. Gateway journal reading and writing use the same size
  bound. A large valid frontend inventory completes withdrawal.
- High, fixed. The request compares the full checksum-bound frontend
  manifest and the staged web image label. The prior stage receipt's
  exact pointer, operation, ingress and containers are checked.
- High, fixed. A stopped or missing exact candidate can withdraw. The
  interrupted recovery path checks for foreign gateway networks before
  Compose is allowed to recreate it.
- Medium, fixed. The exact KDG probe source is bound and loaded before
  replacement. A minimal verified source archive is separate from the
  retaining release. The offline check loads its dependencies.
- Medium, fixed in the operational handoff. Initial certificate issuance
  is followed by root-owned managed copies and readback before gateway
  activation. Renewal starts after verified activation.
