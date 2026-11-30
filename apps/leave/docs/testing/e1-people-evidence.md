# E1-PEOPLE delivery evidence

Implementation and all three independent reviews are complete. Two findings were fixed,
none deferred. Final post-review results: People113tests, Access143tests, native41checks,
real HTTP/CLI16checks, refreshed frozen bundle and hardened images passed. The original
ATDD/diagnostic deviations and the broad-builder/unrelated-Studies limitations below
remain explicit. Final source-bound results supersede the pre-review snapshots.

Approved scope: [_bmad-output People spec](../../../../_bmad-output/implementation-artifacts/spec-1-10-e1-people-own-employment.md).
Baseline HEAD: `183b57d1789de9886f1c1e126d45fbc15b045fb4`. The starting workspace was dirty;
existing changes and fixtures are preserved. This is shared-owner foundation evidence,
not Leave implementation, deployed adoption or production readiness.

Implementation model: gpt-6.1-sol, high effort (coordinator-selected). Token usage is
unavailable. Tool/approval waits are included in elapsed work; two child escalation waits
were interrupted after449.3s and346.9s. Coordinator owns subsequent new host approvals.
No commit, production migration/activation, real-user import or retained-fixture reset
was authorized or performed.

## Observed acceptance failures and repairs

- People read acceptance ran before behavior implementation:
  `services/access/.venv/bin/python -m pytest services/people/tests/test_employment.py -q`:
  exit2, missing `employment` module,1error in1.21s.
- People command acceptance ran before parser/operator implementation:
  `services/access/.venv/bin/python -m pytest services/people/tests/test_operator_input.py -q`:
  exit2, missing `people_operator` module,1error in0.09s.
- **ATDD deviation:** Access prerequisite code was written while its first dependency/test
  process waited. Later predecessor-snapshot execution failed3tests in1.29s because
  `people_setup_db` was unsupported; this is retrospective evidence, not failing-first
  chronology. The deviation is retained explicitly.
- Generated failed-stream safety regression exposed the owner's BaseHTTP no-store
  middleware repacking an incomplete stream. It was replaced by pure ASGI header
  adaptation; generated safety code/tests were preserved. The affected26tests then passed.
- Native migration first refused final function grants after ownership transfer to a
  noninheriting private role. Grants now execute under that explicit role and reset to
  the migrator. The same failed target forward retry passed.
- Native first command exposed an ambiguous SQL variable/table name. The variable was
  renamed; failed attempts are retained. A later test-harness DELETE syntax error was
  corrected without changing product expectations.
- Direct-SQL numeric schema_version1.0 needed an exact representation guard in addition
  to jsonb numeric equality. It is now rejected before effects; independent JCS digest
  comparison and actor-spoof rejection are in the native matrix.

## Recorded verification

All Python commands below used pinned CPython3.15.0; owner lock/install used uv0.13.1.
The selected Node executable is
`platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node`
(version26.11.1).

| Command / evidence | Actual result |
| --- | --- |
| Selected Node `platform/builder-cli/src/generate.ts --config services/people.scaffold.json --output services/people` | exit0, generated |
| Same command with `--check` after owner edits | exit0, checked; managed copies preserved |
| Access setup/context focused pytest |65passed,1warning in1.62s; `access-setup-focused.xml` |
| Independent People environment `services/people/.venv/bin/python -m pytest services/people/tests --junitxml=.local/e1-people-20261027/people-owner-final.xml -q` |108passed,1warning in14.53s, exit0 |
| Selected Node `services/people/tests/contracts.test.ts` |5tests passed, exit0 |
| Independent People suite after boundary hardening (`people-owner-after-boundary-hardening.xml`) |111passed,1warning in11.86s, exit0 |
| Affected Access suite (`access-affected.xml`) |143passed,1warning in1.85s, exit0 |
| People suite after scoped SQL repair (`people-owner-post-scope.xml`) |111passed,1warning in25.29s, exit0 |
| Pinned Node affected builder schema/public-service/renderer tests |3test files passed in7.24s, exit0 |
| Builder strict types/schema drift; People OpenAPI drift | all exit0 |
| `python3 tools/py/run_compose_supabase.py --check-only` | exit0;15migrations/2seeds/5functions planned, no writes |
| Final neutral private-JSON fixture tests (`private-helper-final.xml`) |7passed in0.57s, exit0 |
| Selected Node `node_modules/typescript/bin/tsc -p services/people/tsconfig.contracts.json` | exit0 |
| `services/people/.venv/bin/python -m pytest platform/builder-cli/tests/test_private_fixture_json.py -q` |7passed in0.66s |
| `services/access/.venv/bin/python .local/e1-people-20261027/prepare_access_reference.py` | exact Identity26 rollback/catalog verification, new Identity27 reference published, exit0 |
| `services/access/.venv/bin/python .local/e1-people-20261027/prove_access_setup.py` | controlled Identity27 upgrades/repeats, accountless owner command, restricted roles, transaction context clearing and5real HTTP cases passed, exit0 |
| `services/access/.venv/bin/python .local/e1-people-20261027/prove_people.py` (local preliminary matrix) |30native labels passed, exit0; rejection-source provenance limits apply |
| `services/access/.venv/bin/python .local/e1-people-20261027/prepare_positive_people.py` | new clone of retained review-v1-positive; controlled Identity27 upgrade and bounded catalogue verified, exit0 |
| `services/people/.venv/bin/python services/people/tests/qualify_native.py --fixture .local/e1-people-20261027/positive-people-private/fixture.json --cohort .local/leave-discovery-20261027/qualified-v3/review-v1-positive/native-cohort-private.json --output .local/e1-people-20261027/maintained-native-final` |39checks passed, exit0;24source hashes captured before/after, final state `[8,7,8,8]` |

The local native30 run predates final positive-fixture qualification. It derives from a
fresh clone of the retained rejection-fixture history, so it is limited evidence for
SQL/permission behavior. Final maintained qualification passed on the separately
retained `review-v1-positive` source with its bounded application catalogue; positive
HTTP uses that qualified fixture and the same positive authentication source.

The native30labels cover clean/repeated upgrades; wrong role/missing extension with
rollback and same-target forward retry; enduring relationship uniqueness; stable period
IDs; exact/changed/concurrent operation retries; scoped current operator authority;
inclusive/finite dates; relationship revision; history/outcome failure rolling back all
local effects; direct alternate-write FK/date/exclusion checks; a concurrent alternate
insert blocked by the GiST constraint independently of expected revision; runtime
organization/person RLS; pooled-style transaction reuse; private evidence denial; and
revoked executor command/outcome denial. The independently computed SHA256/JCS digest
matches the stored digest. Every failed fixture is retained separately.

Private delivery frame: `.local/e1-people-20261027/`. Safe receipts include
`access-reference-proof.json`, `access-native-proof.json`, `people-native-proof.json` and
`people-native-source-hashes.json`. The final source manifest was captured immediately
following a run during which source was held unchanged; this is explicitly labelled as
post-run capture. The maintained qualifier also captures hashes before/after execution.
Credential/fixture documents and raw diagnostic output containing private fixture data
are not public evidence. A private diagnostic handling deviation is recorded in the
implementation log; it is not reproduced here.

A scoped direct-SQL regression was observed before repair: `prove_people.py scope-red`
returned SQLstateP0002 for an absent target under person-bound authority where42501
was required. The command now checks current authority before exposing existence.
The maintained final qualifier passed absent and unauthorized-person cases. A subsequent
coordinator concern about JSON-null input was tested on the original source: all nine
required-null cases were already rejected. No speculative product change was made.
The maintained39-check rerun asserts no relationship/period/history/outcome effects for
each case, and captures its final runner/source hashes before and after execution. Its
generated scaffold checks also passed actual separate role logins, runtime/operator
ledger/DDL/SET ROLE/cross-owner denials, migrator cross-owner denials, transactional DDL
rollback and forward retry, unknown ledger refusal/restoration/retry, and migration-lock
refusal in3.016s followed by a successful retry. These are actual PostgreSQL checks.
The scaffold helper intentionally reports business_table_rls:false and release_ready:false:
those fields delimit generic fixture scope; separate People checks prove business RLS
and the delivery still requires its remaining verification/reviews.

The first real People HTTP attempt stopped at API configuration refusal because its
fixture URL omitted the explicit psycopg driver. The harness was corrected; this
failed attempt supplies no HTTP success evidence. A sandbox offline packaging attempt
refused before bundle creation and retains its work directory. A broad builder suite
reached its180second sandbox bound; only the separately completed affected suite is
claimed passing. Exact local commands/results are in `*-final.log` and
`local-final-verification.json` in the private delivery frame.

## Impact and remaining evidence

- Scaffold: public PostgreSQL generation/migration/packaging is consumed without editing
  managed copies. Optional build/test private-JSON custody is promoted with tests; owner
  SQL, employment DTOs and authority policy remain owner-local. Existing safe HTTP and
  migration fixtures are retained. The maintained native qualifier uses explicit private
  fixture/cohort/output paths and requires the approved disposable topology.
- Shared UI: none. Existing downstream setup/unavailable/read-only presentation applies;
  no Leave UI or feature behavior is implemented here.
- Agent context: existing ownership/authorization/release instructions suffice; no change.
- Documentation: owning technical wire, Access migration note, People runbook, scaffold
  fixture documentation and this evidence record are updated.
- ADR: no accepted ADR modified; the existing ownership/release/attribution/transaction
  decisions remain authoritative. No E2/E5 gate is bypassed by controlled fixture setup.

Pre-review implementation verification was complete; review results and repairs follow below.
The unrelated release suite has one failure: its Studies test supplies artifact
version1/Identity21/Access16 while concurrently changed Studies readiness requires
version2/Identity26/Access19. Eight tests and six subtests passed. Those unrelated files
were preserved. The People manifest and explicit migration group independently validate,
and every compatibility input, including frozen provenance and0002, exists and is hashed.
The broad builder sandbox timeout is not claimed passing; its smaller affected suite,
types/schema and public People generation checks passed.

## Pre-review native, HTTP, package and custody results

This section records the pre-review tree. Its then-current hashes and image identities
are retained as historical evidence; the final post-review record below supersedes them.

- Final maintained native command uses the positive fixture/cohort paths listed above
  and fresh output `maintained-native-final`:39checks passed, source hashes matched
  before/after, and the current source still matches all24recorded hashes.
- `services/access/.venv/bin/python .local/e1-people-20261027/prove_people_http.py`:
  exit0,16real-provider/Access/People/CLI labels passed. The successful receipt is
  `positive-http-7fef5d0a/people-http-proof.json`; both APIs stopped. Its19source
  hashes still match. The fixture now creates its additional accountless person via
  Identity's controlled owner command; failures caused by missing fixture person and
  incorrect optional evidence input are retained, with no product expectation changed.
- `services/access/.venv/bin/python .local/e1-people-20261027/prove_people.py previous`:
  exit0; new positive-template fixture upgraded0001→0002 and repeated while the prior
  generated health carrier continued serving; the carrier then stopped.
- Frozen offline production packaging passed on the host with explicit selected
  Python3.15.0/uv0.13.1/cache and owner imports contracts/employment/access_client/repository.
  `verify_bundle.py --root services/people --bundle services/people/runtime-bundle`
  passed independently. Operator code, tests, private fixtures and credentials are excluded.
- Both `docker build --network=none` commands passed with their own immutable carrier
  and provenance verification. Runtime image is
  `sha256:f991695aedcd713786aba7bceb976b586e0c11659d31712718b6ea3a5ef6b56c`;
  migration image is
  `sha256:b001b4c5c80d500d55120c90b753b18586f024d54e0cc596acafb145c16d14ca`.
  Runtime container health/content checks passed as UID65532, read-only, cap-dropALL,
  no-new-privileges, bounded tmpfs and networknone; pytest/operator/private fixtures
  were absent, and the container stopped. This container check proves packaging/health;
  the separate16-label real HTTP proof establishes the business contract.
- Actual hardened migration image repeat passed against the fresh positive fixture.
  Restricted `people_migrator` observed unchanged head0002 and row counts1/7/8/8 for
  relationship/period/change/outcome before and after. No activation occurred.
- Guarded `dev.py stop` with the exact approved target/run and pinned Supabase CLI
  returned completed/exit0. No project containers remain running; the existing database
  volume and all histories/failed fixtures remain. No reset, data recreation or retained
  source mutation occurred.

Machine-readable safe evidence, current source hashes, native/HTTP labels, image
identities, manifest inputs, command results and process deviations are in
[e1-people-20261027.json](evidence/e1-people-20261027.json). The original baseline remains
183b57d1789de9886f1c1e126d45fbc15b045fb4 despite concurrent unrelated commits; this delivery
made no commits. The private delivery inventory lists82owned files; the dirty builder
README's exact pre-edit snapshot is retained to distinguish its appended delivery hunk.
At final evidence capture,163.2minutes had elapsed since the baseline snapshot's filesystem
mtime; this is a wall-clock observation including approvals/tests/concurrent work, not
model compute usage.

## Requirement-to-test traceability

| Approved matrix row | Actual evidence |
| --- | --- |
| Own discovery without date | `test_employment.py`, `test_people_api.py`, typed adapter5tests; HTTP `discovery-effective-no-today`, exact found/no-date and matching identity |
| Effective interpretation and dates | Employment unit current/future/ended/gap/setup-required/null cases; native finite min/max, inclusive overlap/adjacency/exclusion; real CLI open-ended period/retry and later-period refusal |
| Caller/auth/scope/mapping/input/dependency errors | API/client/CLI tests; setup-reference5HTTP cases; HTTP user-only/unknown-service/bad-token/selector, changed-link/revoked-membership/setup-outage labels; native required-JSON-null no-effects and current authority before target existence |
| Other org/person and connection reuse | API/client matching-context tests; native wrong-org authority, unauthorized-person/absent targets, runtime own-person/org RLS, child-period parent scope, connection-context-cleared and private-evidence denial; HTTP changed-link/revoked-membership next request |
| Controlled create/period/retry/history | Operator parser/boundary/CLI tests; native enduring uniqueness, exact/changed/concurrent retries, direct and concurrent exclusion independent of revision, atomic change/outcome failure rollback, scoped FK, revoked executor command/outcome; real accountless CLI create and period commands |
| Release/scaffold/recovery | Public generator check; affected builder/neutral helper suites; actual seven generated native migration stages, previous generated carrier, frozen package, hardened runtime/migration images, explicit group/manifest hashes, guarded final stop |

## Final post-review verification

All three independent layers completed. Blind review returned no supported defects.
The edge review found driver cancellation/rollback could outlive the read deadline;
focused deadline/caller-cancellation regressions failed before repair and now pass.
The dedicated connection is closed locally at its existing expiry, with the timer active
through transaction and connection cleanup. The original edge reviewer confirmed resolution.
The verification review found missing stored-actor assertions; native history checks now
assert protected executor/event/revision and unchanged create/period retries. That reviewer
confirmed closure after the41-check native result. Both findings fixed; none deferred.
See [review triage](../../../../_bmad-output/implementation-artifacts/e1-people-review-round-1.md).

- Independent owner suite:113passed,1warning in11.12s;
  `.local/e1-people-20261027/people-owner-review-fixed.xml`.
- Maintained qualifier:41checks passed on fresh positive-source fixture, matching24source
  hashes; output `maintained-native-review-verified`. The approved fixture paths and
  command are recorded in the safe JSON.
- Actual provider/Access/People/CLI:16checks passed using that newly qualified frame.
  The harness now accepts an explicit native-frame argument and publishes unique receipt
  references; earlier consumed revocation fixtures and publication failures are retained.
  Both temporary APIs stopped. Current source hashes match the final receipt.
- Prior bundle was archived without deletion. Generated offline package and independent
  bundle/OpenAPI checks passed. New runtime image
  `sha256:4df6e59a2ee374d1411930402c4b727b075d9dda5f64a8bab6c1d2e156755c55`
  passed actual health/package checks at UID65532 with128MiB limit, read-only filesystem,
  cap-dropALL, no-new-privileges, bounded tmpfs and networknone, then stopped.
- New migration image
  `sha256:544ed2d94e85eeff58157ea41b0539c8bb1e2f6c4df278969c44d2f8ea198069`
  repeated the controlled upgrade successfully. Restricted role, head0002 and row counts
  1/7/8/8 were unchanged. No activation. Compatibility provenance was refreshed.
- Exact guarded final stop completed; no approved-project containers run, and the
  retained database volume exists. No commits/pushes/production operations occurred.

The spec is done; the Leave tracker is review for the existing epic gate. The original
ATDD and diagnostic handling deviations remain recorded. The broad builder sandbox
timeout and unrelated concurrent Studies release-fixture failure remain verification
limitations; no failing expectation was weakened. No downstream story was started.

## Studies release-fixture follow-up — 2026-10-28

The formerly unrelated Studies release test was rerun after Studies completion and
still failed because its synthetic positive artifact hardcoded version1/Identity21/
Access16. The fixture now uses the current owner's declared artifact version/heads;
version1 is explicitly checked as a negative case. Runtime validation is unchanged.
The complete `platform/deployment/tests/test_release.py` suite now passes9tests and
12subtests in0.52s, exit0; JUnit `deployment-release-studies-fixed.xml` is retained.
The historical failure above remains evidence of the earlier workspace state; it is
resolved by this test-only maintenance. The broad builder timeout remains as recorded.
