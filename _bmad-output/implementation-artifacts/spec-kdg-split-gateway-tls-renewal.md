---
title: 'Preserve shared TLS renewal on the split production gateway layout'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - apps/kdg-capture/docs/next-session.md
  - platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md
---

<frozen-after-approval reason="continue the authorized KDG cutover and qualify its current predecessor">

## Intent

Renew from the APISIX files explicitly bound by the running release's
Compose file, including the current protected split directory. Preserve
existing shared certificate selection, unrelated bindings, routes, release
identity and exact predecessor rollback. Reject ambiguous or unprotected
managed mounts before gateway effects. Qualify this in the repo coordinator
and as a minimal successor to the checksum-matched installed coordinator.

</frozen-after-approval>

## Implementation Notes

- Scope is `platform/deployment/tls/renew.py`, the focused TLS regression
  suite, and a source-bound candidate for the exact installed coordinator.
  No scaffold, shared UI, agent-context, schema or ADR changes. Update the
  deployment and KDG continuation docs. The operational successor must
  preserve installed API and PtS selection, journal and recovery behavior.

## Verification

- `PYTHONPATH=platform/deployment/tests python3 -B -m unittest test_tls_renewal.AdoptionTests.test_split_mounts_adopt_from_the_bound_apisisx_files_and_restore_exact_predecessor` failed before the fix. The old implementation reported `tls_operation_failed` before the injected serving failure could exercise rollback. The test name was corrected after the red run.
- `python3 -I -B -m unittest discover -s platform/deployment/tests -p 'test_tls_renewal.py'` passed 35 tests, including real TLS on loopback.
- `python3 -I -B apps/kdg-capture/deployment/tests/test_activate_gateway.py` passed 16 tests. `python3 -I -B platform/deployment/release.py check` passed.
- The [minimal installed successor](../../.local/kdg-split-renewal-20261130/source-binding.json) passed local API and PtS adoption, rollback and no-op checks. The [native split-layout projection](../../.local/kdg-split-renewal-20261130/host-projection.json) passed for both owners against the exact live mounts and matched their protected copies and existing Certbot lineages.
- The [production install](../../.local/kdg-split-renewal-20261130/install-receipt.json) reverified actual shared API and PtS TLS serving, retained the preimage and installed only the exact successor under the release lock. The [current KDG projection](../../.local/kdg-split-renewal-20261130/rebound-kdg-projection.json) pins the installed verifier.

## Review Triage Log

- Verified and fixed the operator recovery lookup. It reads the APISIX file bound to the prior Compose layout.
- Verified and fixed custody. A readable key file in a traversable mount directory fails before mutation. The relative-layout tests keep the protected legitimate case.
- Verified and fixed unrelated gateway binds. Relative short and long forms retain their original source trees, and Compose's home-relative binds retain their original interpretation. The final native projection uses the same Compose filename path resolution as activation.
