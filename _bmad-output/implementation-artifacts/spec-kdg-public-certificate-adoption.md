---
title: 'KDG public certificate adoption'
type: 'feature'
created: '2026-11-26'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/implementation-readiness.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue the local KDG release increment from the session handoff">

## Intent

Qualify a targeted certificate adoption invocation for the future public
`kdg.machon.io` gateway. Reuse the existing gateway-only replacement, release
lock, certificate validation and durable recovery. A KDG operation selects its
explicit SNI entry, verifies the anonymous KDG API contract and the shared
Directory route, and retains the shared certificate and all other routes. A
pending adoption is recovered using its original certificate owner regardless of
which invocation sees it. The existing shared API command and predecessor journals
remain supported. This increment uses disposable local inputs. Production DNS,
gateway activation, renewal scheduling, application admission and migrations
are outside its scope.

</frozen-after-approval>

## Implementation Notes

- `platform/deployment/tls/renew.py` owns the coordinator and the CLI. Extend the
  selected certificate and verification target inside the same transaction.
  KDG uses an explicit certificate ID and an independent certificate/key pair
  under the production configuration. Keep the original journal filename and
  preserve backwards compatibility for default/legacy journals.
- Start with failing cases in `platform/deployment/tests/test_tls_renewal.py` for
  targeted replacement, KDG and shared route verification, other-target retry,
  closed rejection of missing or conflicting bindings, and trusted live-loopback
  HTTP for the KDG probe.
- Scaffold, shared UI and agent context have no impact. Existing release safety
  ADR-0020 applies. Record the orchestration contract and the unqualified
  production integration in existing deployment and KDG handoff docs.

The implementation extends the TLS coordinator in
`platform/deployment/tls/renew.py`, exercises it in
`platform/deployment/tests/test_tls_renewal.py`, and documents the invocation and
operator recovery in `platform/deployment/README.md`. KDG status and evidence
belong in the existing implementation-readiness and next-session docs.
The KDG invocation requires a previously activated, explicitly named TLS entry.
Its pending journal binds the KDG destinations and the shared origin and leaf.
Legacy API journals retain their existing shape and recovery behavior.

The two initial tests reproduced the missing certificate option and the rejected
KDG context response. The final TLS suite passed 28 tests. The shared gateway
projection passed four tests, release manifest behavior passed nine tests, and
KDG gateway projection passed one test. The default release manifest check and
the operator example's Python compilation passed.

- `python3 -B -m unittest discover -s platform/deployment/tests -p test_tls_renewal.py`
  passed 28 tests, including the trusted loopback fixtures.
- `python3 -B -m unittest discover -s platform/deployment/tests -p test_gateway.py`
  and the same command with `test_release.py` passed four and nine tests.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_gateway_routes.py` passed
  one test. `python3 -I -B platform/deployment/release.py check` passed.
- `python3 -B platform/deployment/tests/gateway_smoke.py` passed with cached images
  and disposable dual-stack IPAM. Actual APISIX verified shared TLS chain
  rotation, unchanged backend identities, failed-candidate withdrawal, and
  shared file routes. The fixture removed all its containers and its bridge.
- Independent blind review returned five findings across its messages and final
  report. The final tests exercise all five repairs. Model and effort attribution
  for the coordinator were unavailable. Production execution was outside the
  qualified fixture, and local changes remain in the working tree.

## Review Triage Log

| Finding | Verdict and evidence |
| --- | --- |
| A declared body could be truncated or oversized while leaving parseable JSON | Medium, patched. The route probe measures the payload against its bound and the announced length. The trusted KDG fixture rejects both conditions. |
| The journal stored a destination alias that could resolve elsewhere on retry | High, patched. The journal binds canonical destinations. The cross-invocation recovery fixture redirects a stable alias, observes refusal before gateway replacement, and restores the original pair after reconciliation. |
| A progressing response could exceed the release lock budget | Medium, patched. The HTTP parser reapplies the remaining budget on each socket read. The regression exercises expiration between raw reads. |
| Duplicate JSON members could satisfy the shared Directory contract | Medium, patched. Both payload probes reject duplicate members. The shared route fixture rejects a populated apps field followed by an empty duplicate. |
| A partial 401 could satisfy the KDG contract | Medium, patched. The KDG probe requires the Bearer challenge, private cache policy, and a complete machine-readable authentication error. Trusted loopback cases reject missing fields and headers. |
