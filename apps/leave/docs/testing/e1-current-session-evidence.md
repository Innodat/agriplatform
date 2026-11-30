# E1-ID-B current-session repair — 2026-10-29

Identity now proves the forwarded bearer’s exact current Auth session for the accepted
private-file adapter. The optional `POST /v2/identity/current-session` requires a distinct
PtS service credential and bearer, accepts no body/query, and returns only closed
account/session/expiry/UTC evidence. It never grants application access. Provider and
native checks run for every request under one original two-second deadline, including
owned cleanup; all results are private/no-store.

The final fresh fixture ran the whole HTTP matrix through the actual packaged Access
image `sha256:ac39819cfc4aef0aee35be1424a2f6813014ec6f13352332d5272136925df8c3`.
It passed 16 native/image checks against genuine GoTrue2.197.0 initialization on the same
new clone Identity read. Both provider and packaged service stopped without force,
exit0, before their successful-fixture containers were removed. No retained source was
reset or mutated. Failed clones/configuration/evidence remain retained; their owned
providers are stopped, with explicit outcomes rather than success claims.

The exact commands, 32 owned paths, 58 current source bindings, image IDs and result
records are in [the verification manifest](evidence/e1-current-session-20261029.json).
The private native artifact is
`platform/deployment/.local/e1-current-session/attempt-14-image/current-session-native-proof.json`;
its command receipts/logs, credential status matrix, migration failure/release states
and source/reference execution records are adjacent. They contain synthetic fixture
custody; credentials are kept separately and never copied into this document.

| Frozen requirement | Actual evidence |
| --- | --- |
| Current account/exact session, no positive cache | Current native pair200; each request rechecks; independent Identity profile retirement denies, restoration recovers |
| Caller policy, duplicate/ambiguous headers, disabled route and rotation | Owner acceptance tests prove403 before provider/SQL; optional partial configuration fails startup/release |
| Malformed/tampered/expired/future/wrong issuer/audience/missing or foreign session | Closed owner CPU checks and eight real-provider credential cases all deny401 |
| No request body/query/identity selectors | Closed422 owner acceptance and generated TypeScript negative assertions |
| Revoked/unknown/foreign/expired session, current account eligibility | Native exact-pair, unknown/foreign, not_after, profile retirement and provider eligibility checks |
| Real local logout | Normal password A/B, refresh B, local logout A while JWT remains unexpired: A401; original/refreshed B200 |
| Failure, budget and cleanup | Bounded/malformed/oversized/stalled provider and cleanup CPU tests; real native table-lock wait returns503, fresh server activity observations confirm release, retry succeeds |
| Restricted native authority | Actual runtime/application raw Auth denial, runtime write/DDL denial, rollback-only excess Auth-column/owner-write/runtime-read guard refusals |
| Controlled migration/recovery | Exact unchanged28 then29 rollback-only reference execution; real injected postcondition failure retains27/no28-or29 routine and blocks activation; ordinary upgrade/repeat29 recovers |
| Package/contracts | Frozen offline bundle and verified Docker build; complete native matrix through packaged HTTP; owner OpenAPI export/check, installer-generated client/check and TypeScript positive/negative compilation |

The real provider returned200 for wrong issuer, wrong audience, missing session and a
foreign account/session pairing; strict claim binding and native checks still returned401.
Expired/future-nbf/tampered and unknown-session credentials returned provider403 and
owner401. Typed `/user`400 `bad_jwt`/`validation_failed` handling is pinned-source/CPU
coverage; it is not mislabeled as the observed wrong-audience provider response.
The service owns a two-second budget; native HTTP observations allow 200 ms only for
qualification transport/scheduler overhead, never a new dependency or cleanup budget.

Acceptance started RED with the missing owner module. Current owner tests passed 53;
conditional release behavior also started RED 4 failures / 1 pass, then passed 14 tests
and12 subtests with existing release checks. PtS release tests passed 5. The initial
expanded Access run reached2459 passes and exposed a preexisting stale test expecting
revision 26 as the current head; it failed identically against the untouched revision 28
preimplementation baseline. The explained correction now proves historical 26/27/28
rejection and current 29 acceptance; its focused check passed. The final broad rerun passed all 2460 tests in 92.45 seconds, with one existing
Starlette/httpx TestClient deprecation warning.

Tool/environment failures remain recorded: duplicate cross-package `test_release`
module names; isolated PtS import path; unqualified hoisted client compiler; sandbox
`spawnSync`EPERM and existing AnyIO TestClient portal hangs. Qualified tools/separate
package commands and approved process escalation resolved them. Two exact owned
sandbox-stalled pytest processes required termination after interrupt failed to unwind;
no service/database process was terminated. A proposed early-return verifier weakening
was rejected by automatic approval review before shell execution. The implemented
alternative keeps full guards and prepares genuine provider/Auth prerequisites first.

The qualified policy is GoTrue2.197.0 with no timebox, inactivity or low-AAL override and
single-per-user disabled. Different provider versions/policies require qualification;
configuration declares policy explicitly. There is no hosted Supabase/Entra, live
migration/grant/deployment, PtS browser cookie/context/race or file-ingress claim.
E1-PTS-ADOPT consumes this prerequisite and still owns those integration checks.

Scaffold: no generic session engine/generator is introduced; the narrow HTTP contract
and proven fixture remain owner-local until a consuming pattern is ready. Shared UI:
none. Agent context: existing ownership/privacy/migration instructions suffice.
Documentation: owner runbook, accepted-contract implementation note, readiness and
handoff updated. ADR: accepted adapter implemented, no accepted decision changed.

## Independent review and final qualification

All three review layers completed. Five separate findings were repaired, none deferred:
real host credential custody, exact timestamp assertions, unrelated definer execution,
predecessor source pins and cleanup of both failed owned containers. Attempt15's actual
restricted login could execute the injected routine under direct and PUBLIC grants;
the old guard accepted both and the corrected guard refused both, with rollback.
Its deliberately failed packaged run cleaned up both containers unforced, exit0.
Two false-timestamp mutations and nine copied-source mutations are now detected.

Parent final verification passed116focused tests,14release tests/12subtests, OpenAPI/
generated-client/TypeScript/composition checks, frozen package verification and image
build. Full Access regression:2495passed, one existing deprecation,136.64s. Unlike the
initial worker broad run, this final run has a primary retained stdout log and command
receipt under `platform/deployment/.local/e1-session-coordinator/final-verification/`.
Final image `sha256:2d9d59415810146dc38ba04f8451dec96212dbe8d60c136e04f246114b8e11c2`
passed all16checks in `attempt-16-reviewed-image`, database
`ids_88a737ddad7b_7d065e7c`. The final proof's58source hashes were checked against current files at closure.
Earlier attempt14 bindings and initial32-path counts above describe that historical
handoff; the machine manifest now selects the reviewed proof and35owned source/doc paths.
Spec done, ID-B tracker review; E1 remains unfinished. No commit or live activation.
