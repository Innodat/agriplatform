# E1-SERVICE scaffold evidence — 2026-10-26

The normal generator creates an independently owned health-only PostgreSQL17 service.
This closes the service foundation dependency after internal review; Epic1 remains open.
[Machine evidence](evidence/e1-service-scaffold-20261026.json) records source/tool/output
identities, exact qualification commands, image digests and retained result references.
Private credential contents are excluded. No current Access/Auth or business behavior is qualified.

| Requirement | Actual verification |
| --- | --- |
| Public service generation | Initial RED refused valid recipe; supported explicit service profile now passes focused acceptance |
| Ownership/regeneration | Two deterministic targets; custom behavior, edited dependency declarations, imported code and package-maintained context seeds survive regeneration |
| Independent dependencies | Own initial/edited uv locks; frozen offline test and noneditable production installations; Python3.15; production pytest absent |
| Caller/context/error hooks | Missing verifier, spoofing, typed scope mismatch, exceptions, stalled verifier and cancellation; real loopback HTTP, bounded1MiB identity-only response, off-loop parsing, HTTPS outside exact loopback |
| Owner persistence | Separate actual logins, controlled upgrade/repeat, runtime/operator ledger/DDL/cross-owner/role denials; migrator cross-owner denial |
| Failure/retry | Actual transactional DDL rollback, unknown-history refusal/restoration/retry, owner lock timeout (3.876 seconds) retaining history |
| Ordinary owner extension | Authored empty0002_helper revision imports selected helper42; applied through controlled native upgrade, no business DDL |
| Production packaging | Actual existing-bundle, lock-mismatch, missing-offline-dependency, managed/framework collision refusals; failure artifacts retained; explicit archive/repackage |
| Provenance | Selected raw owner source, complete supported migration membership, packaged bytes/modes; actual image builds reject stale lock, changed owner code and added unrecorded migration |
| Hardened images | Non-root read-only/network-none API health; separate migration image with selected helper, no API entry; discarded build verification stage; actual migration repeat |
| Existing release adapter | Isolated registry/manifests/groups; complete provenance in compatibility inputs; failed migration blocks activation; production registry untouched |
| Application regression | Actual locked install/API/dev/built desktop/mobile Chromium health/outage proof passes |

Final source-bound service proof: `platform/deployment/.local/service-public-proof/proof-Wmdj3Y`; native=true,
source_drift_verified=true. Container proof: `platform/deployment/.local/service-public-proof/proof-Wmdj3Y/container-182bbe7a32b8/container-proof.json`.
Application proof: `platform/deployment/.local/scaffold-public/proof-RiqHN5`; sources rechecked unchanged.
Native head is 0002_helper. Every migration oracle is captured in the machine record.

Combined affected builder:69 passed (`.local/leave-service-20261026/builder-review3-combined.log`),
including all four originally failed broad files together. Generated service:54 passed
before and54 after customization/revision authoring; native-fixture hostile guards:12 passed.
Affected deployment:80 passed (`deployment-review3-corrected.log`). Type/schema/KDG Auth parity
passed. `python3 tools/py/run_compose_supabase.py --check-only` passed without mutations.
Selected tool paths and actual qualification commands are in the machine record;
retained wrappers: `.local/leave-service-20261026/run-proof.sh`,
`.local/leave-service-20261026/container-proof.py` and `.local/leave-p1-20261026/run-proof.sh`.

Failing-first review evidence: `review-red-5aqkkq3h/red.log` proves unsafe remote HTTP and
runtime query authority; `loop2-red/result.log` plus retained verifier/test proves added
migration, raw-owner edit and executable-mode drift against the earlier implementation.
Both paths are under `.local/leave-service-20261026/`. Final review RED: review-followup-red/packaging.log (14 failures) and extensions.log (3 failures); focused permitted GREEN29 tests. review3-deployment-red.log proves IPv6 false refusal and missing safe failure evidence. The obsolete IPv6-reservation expectation was replaced with an IPv4 wildcard conflict because actual native publication is127.0.0.1. No unexplained business expectation was relaxed.

Retained historical phases: proof-JCdUP9 and proof28YKki predate review changes.
proof-yPROBc refused incompatible typing-extensions4.15; proof-Lykp13 lacked existing
SQLAlchemy lock-refresh metadata offline. Fresh independent offline resolution with4.16
succeeded; the original lock is retained separately with both hashes. No network fallback.
proof-VqvsX3 native checks passed but image build correctly refused post-package bytecode
changes; probes now disable writes and reverify. proof-Lx5qmw and its passing containers
predate the second review refinements. Sandbox EPERM failures remain retained; equivalent
permitted execution passed. Earlier helper attempts used the wrong host interpreter and
host port in Docker; corrected helpers retain those failures without repairing generated state.

One focused run was interrupted by an overbroad agent SIGTERM predicate while stopping a
redundant whole-builder run (10 passed/0 failed/5 cancelled). Its retained log is
builder-loop2-final.log; the retry above passed. The broad run remains unqualified
(14 passed/4 file failures/1 cancelled; tool session46562/chunk675b88). All four reported
failed files passed the final combined69-test run afterward; the original undiagnosed broad failures are not claimed resolved as a full suite.
The previously unqualified full Scribeswell browser suite also remains a gap.

Port preflight initially refused55582 due to an unrelated nonloopback outbound connection.
Observed RED plus test_loopback_ports.py now prove loopback-specific probing permits that
case, permits unrelated IPv6-only listeners, and still refuses IPv4/wildcard listeners. Failed smoke runs retain only selected bounded state before cleanup; actual safe Docker inspection is qualified without env/log/payload dumps. Existing container smoke gained explicit isolated
root/selection, bounded commands and /app plus /srv env-artifact scans; selection refuses
before Docker. No new deployment runner exists.

Native scope: only disposable Leave run88a737dd-ad7b-429a-a83c-5d103716d659 with synthetic
service_probe_1026a identities/history. Shared KDG was not migrated/reseeded. Normal stop
retains volumes and evidence; successful stop receipt is recorded in the machine evidence. Business-table RLS,
provider/live grants, production registration/activation and whole-Epic1 are unqualified.

Impact decisions: scaffold/schema/templates/tests/packaging promoted with this consumer;
no shared UI for backend-only output; generated agent guidance gives actual owner commands
and repository authority; runbook/example/changelog/contracts and Leave tracking/evidence
updated; accepted ADRs unchanged. All filed review findings are triaged in the delivery spec.

Verification ran locally with the selected tools. No remote CI execution is claimed;
there is no repository-wide CI entry, and no commit/push was authorized. Generated
commands and existing-adapter inputs are qualified locally for later consumer CI adoption.
