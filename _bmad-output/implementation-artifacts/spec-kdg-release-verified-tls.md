---
title: 'Verified TLS for the restricted KDG API'
type: 'feature'
created: '2026-11-25'
status: 'done'
route: 'dispatch'
baseline_commit: '857d7acd3106cf00b341f3794d4a8406dd9ca663'
review_loop_iteration: 0
context:
  - AGENTS.md
  - apps/kdg-capture/AGENTS.md
  - _bmad-output/implementation-artifacts/spec-kdg-restricted-api-package.md
  - platform/docs/architecture/decisions/0022-short-transactions-and-external-service-calls.md
---

<frozen-after-approval reason="owner authorized the next KDG production step">

## Intent

The packaged API must connect to a restricted PostgreSQL endpoint and to private
Access and Identity over explicitly verified TLS. Qualify the normal production
entry on synthetic TLS services. This increment supplies the connection policy.
The actual production endpoints, secrets, migration, data setup and rollout remain
with the controlled release. Preserve the existing application HTTP contracts.

## I/O & Edge-Case Matrix

| Scenario | Input | Expected result |
| --- | --- | --- |
| Default packaged start | Complete restricted PostgreSQL URLs with verified hostname and mounted CA, plus explicit Access and Identity CAs | Liveness and anonymous behavior preserved. Construction makes no downstream connection. |
| Invalid production input | Plain numeric URL, wrong role, missing CA, duplicate or unapproved option, empty or unknown profile | Fail closed before serving with a safe configuration error. Production is the default when the profile variable is absent. |
| Valid TLS connection | Each selected server presents a certificate for its bound hostname and CA | PostgreSQL uses a single numeric network address, hostname verification, existing bounds and read-only read pools. Access and Identity use separate trust and caller authority through repeated requests. |
| Untrusted or wrong hostname | Declared CA fails to verify or certificate names another server | Reject the connection without fallback to ambient trust, proxy, plaintext or GSS. |
| Existing fixture path | Explicit `KDG_RUNTIME_PROFILE=synthetic` for the packaged proof, numeric loopback DB and test-only transport injection | Existing disposable behavior. The ordinary source factory and local candidate paths preserve their existing behavior. |

Never read, copy, hash or execute `apps/kdg-capture/migrations/tests/schema_fixture.py`.
No production provider access, migrations, change to application roles or public routes.

</frozen-after-approval>

## Code Map

- Add KDG-owned `api/runtime_database.py` and consume it from the single write
  pool factory in `write-candidate/edit_http.py` and the single read pool factory
  in `write-candidate/recovery_http.py`. The helper keeps legacy numeric/no-query
  URLs for existing source callers. TLS URLs admit one DNS hostname, explicit
  port, nonempty database and `kdg_capture_runtime` password, and exactly
  `hostaddr`, `sslmode=verify-full` and absolute readable CA `sslrootcert`.
  The numeric address governs the socket and the DNS name verifies the certificate.
  Keep the effective psycopg connect args explicit, force `gssencmode=disable`,
  preserve current passfile, timeouts, pool, and read-only settings.
- At `api/release_entry.py`, default to `production`, require verified PostgreSQL
  configuration for both own and admin against the same database endpoint, and
  reject injected transports in the production profile. Preserve the restricted
  role and separate keys from `runtime.py`. Only the explicit synthetic profile
  admits queryless loopback PostgreSQL and injected fixture transports.
- A small `api/release_transport.py` may load `KDG_ACCESS_TLS_CA_FILE` and
  `KDG_IDENTITY_TLS_CA_FILE` independently with `SSLContext(PROTOCOL_TLS_CLIENT)`
  and an explicit bundle. No `create_default_context` ambient key logging, proxy
  or CA fallback. Reuse the fixture's separate pooled transports and borrow them
  through a nonclosing adapter. Own shutdown at the enclosing app lifespan,
  including partial startup failure. Existing request budgets and key headers stay.
- Include new runtime modules in `deployment/verify_runtime.py:SOURCES` and
  update the API runbook. Keep the dependency lock, Docker recipe entry and
  unrelated profiles. Existing fixtures for `runtime.create_app` remain usable.

## Tasks & Acceptance

- [x] Observe a failing production startup check before implementing. Cover
  default/invalid profiles, complete validation, TLS engine arguments and the
  synthetic control with focused tests.
- [x] Prove explicit Access and Identity trust through real local HTTPS with
  trusted and rejected connections, distinct keys, and pooled lifespan custody.
- [x] Qualify verified libpq connections against a disposable TLS PostgreSQL
  instance and repack the locked API. Run related KDG regressions and default
  release checks. The coordinator owns the native database fixture and packaging.

## Implementation Notes

Selected GPT-6.2 Sol High for implementation. TLS uses the existing app-owned
checkout and transport seams. The database hostname verifies the certificate
while the numeric address selects the connection. GSS is disabled on the
verified path to require the TLS handshake. [libpq connection options](https://www.postgresql.org/docs/current/libpq-connect.html).

The UI consumes its existing API contract. The owner package inventory includes
the new modules. Current scaffold and agent conventions cover this KDG-specific
runtime. The API runbook documents the explicit profile and CA mounts. Existing
authorization, transaction, logging and release ADRs govern the change.

## Review Triage Log

| Finding | Verdict and evidence | Disposition |
| --- | --- | --- |
| Blind, readable non-PEM accepted as database CA | Medium. Reviewer reproduced a healthy constructed API with invalid trust data. The first checkout would fail. | Parse the configured CA at construction and test malformed contents |
| Blind, empty Access query delimiter reached the wrong request path | Medium. The old origin check accepted a bare `?` and HTTPX produced the wrong target. | Reject ambiguous syntax at the production boundary |
| Edge, nonempty CA without a certificate accepted | Medium. Existing file checks establish readability, while TLS verification requires parseable trust. | Same CA validation patch |
| Edge, empty URL delimiters and whitespace accepted | Medium. `urlsplit` can discard these before validation while the original URL is reused in the outbound path. | Same production-origin patch |
| Verification, no distinct admin DB CA at checkout | Medium. The authenticated fixture replaced the pool and both URLs supplied the same CA. A miswired admin connection would survive the earlier tests. | Verify selected admin trust through packaged composition |
| Verification, raw question mark in existing legacy password rejected | Medium. SQLAlchemy preserved the queryless password while a literal substring check selected the production path. | Select using parsed query and retain legacy behavior |

## Verification

- Run `test_release_entry.py`, new focused TLS coverage, configured API and both
  affected pool suites with the retained selected Python. Record the RED and all
  affected outcomes. Check installed bundle verification and default registry.
- Document local actual TLS proof with matching and mismatching hostname/CA,
  named restricted database login, and distinct read versus write defaults.

### Results

The first default-profile acceptance reproduced the prior permissive startup.
The review controls then reproduced eight failures covering malformed database
trust, legacy password parsing and malformed service origins. The two final
release suites passed 103 cases, including real loopback HTTPS for both private
services, distinct trusted roots and caller keys, wrong CA and wrong certificate
name rejection, pooled shutdown, startup-failure cleanup and distinct admin
database trust at checkout.

The frozen API package rebuilt offline and independently verified against the
checkout. The native probe used the cached PostgreSQL 17.11 image and ran the
packaged owner factories at UID 65532 in a read-only carrier sharing only its
network-disabled namespace. Both pools used TLS 1.3 as `kdg_capture_runtime` with
the existing statement and lock timeouts. Both rejected the wrong hostname and
the other CA even with conflicting libpq environment defaults. The read pool
remained read-only. In the same installed package, default release startup gave
200 for liveness and 401 for anonymous context, setup and administrator history.
The PostgreSQL process stopped normally and the synthetic containers and private
certificate material were removed.

The first native fixture had SQL_ASCII encoding from `initdb --no-locale`, which
made SQLAlchemy receive bytes from its server-version query. The corrected
disposable UTF-8 cluster passed. The initial failure receipt and cleanup record
remain with the work.

Final affected verification used Python 3.15.0 with
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` and `-I -B -m pytest -q -p no:cacheprovider`.
The selected app release, package, context, own and admin suites passed 276 tests.
The selected write-candidate HTTP suites passed 236 tests and two subtests.
The single-process combined run hit the existing admin deadline sentinel after
an event-loop task took 192 ms. The sentinel passed alone and in the separate
write suite. No test assertions or timeouts changed. Both configured OpenAPI
exports, the default release registry and Supabase composition checks passed.

[Final PostgreSQL and packaged startup proof](../../.local/kdg-api-tls/proof.final.UNLMyp/postgres/result.json) ·
[Final frozen bundle](../../.local/kdg-api-tls/proof.final.UNLMyp/context/runtime-bundle/provenance.json) ·
[API regressions](../../.local/kdg-api-tls/proof.final.UNLMyp/regressions-api.log) ·
[Write regressions](../../.local/kdg-api-tls/proof.final.UNLMyp/regressions-write.log) ·
[Disposable artifact cleanup](../../.local/kdg-api-tls/proof.final.UNLMyp/cleanup.json) ·
[Resolved fixture failure](../../.local/kdg-api-tls/proof.L6ZYdF/postgres/result.json).
