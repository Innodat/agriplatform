# E1-WRITE evidence — 2026-10-28

Status: implemented, independently reviewed and verified; all findings fixed, none deferred. Authority is the approved
[delivery spec](../../../../_bmad-output/implementation-artifacts/spec-1-11-e1-write-safe-owned-backends.md)
and [owner contract](../../../../platform/docs/architecture/contracts/generated-owned-write-reference.md).

The initial dispatch reported observed RED `recipe_invalid` before implementation.
That is retained agent-reported history, not a reconstructed red run. Resume checks
use existing Node26.11.1, Python3.15.0, uv0.13.1 and the declared independent owner pins.

Retained failed attempts include `platform/deployment/.local/e1-write/proof-Mhk7gZ`
(empty selected cache), `proof-jW4NJ0` (sandbox socket denial), `proof-FQsvqM`
(protected setup connection privilege), `proof-O1L3u0` (duplicate cloned Access authority)
and `proof-MyM3Ar` (new migration-policy test expected the wrong failure identifier).
Failures are preserved; no retained fixture was reset. The test expectation was corrected
only after inspecting that schema-owner mismatch is deliberately classified as
`owned_migration_schema_invalid`; its valid migrator identity was unchanged.

Actual resume checks so far:

| Requirement | Command/result | Evidence |
| --- | --- | --- |
| Preserved two-target generation | Selected Node `--test platform/builder-cli/tests/owned-write-generation.test.mjs`: 2 passed | Tool output; generated targets retained under `platform/deployment/.local/owned-write-generation/` |
| Strict TypeScript generator | Selected Node `node_modules/typescript/bin/tsc -p platform/builder-cli/tsconfig.json --noEmit`: exit0 | `platform/deployment/.local/e1-write-checks/type-check-1793207034987092865.json` |
| Exported recipe schema parity | Selected Node `platform/builder-cli/src/export-schema.ts --check`: `schema_current`, exit0 | `platform/deployment/.local/e1-write-checks/schema-check-1793207035112929725.json` |
| Canonical fingerprint regression | `FINGERPRINT_TEST_NODE=<selected Node> <selected Python> -m pytest platform/builder-cli/tests/test_command_fingerprint.py -q`:120 passed in0.84s | Tool output; historical candidate and promoted helper both exercised |
| Controlled migration-policy regression | Selected Python `-I -B platform/builder-cli/templates/application/database-tools/test_owned_migration.py`:12 tests, OK | Tool output |
| Affected builder subset | 8/9 test files passed; recipe subprocess creation returned sandbox `EPERM` | `platform/deployment/.local/e1-write-checks/focused-builder-1793207039732542102.json`; escalated recipe rerun required |
| Whitespace | `git diff --check -- platform/builder-cli apps/kdg-capture/database-tools`:exit0 | Tool output |
| Current generated owner/helper behavior | Generated output plus selected Python `-m pytest tests/test_owned_write.py tests/test_command_fingerprint.py tests/test_async_transaction_context.py tests/test_owned_migration.py -q`:72 passed/4 subtests in4.48s | `platform/deployment/.local/e1-write-checks/templates-q9x2rrx_/checks.json` |
| Neutral migration managed parity | Selected Node `scripts/sync-kdg-database.mjs --write` then database-pattern and owned-write generation tests:2 files passed | Installer output and retained generated fixtures; original KDG context helper check also passes |
| Interim app-layout production proof | Parent ran `/tmp/e1-write-package-proof.py` on retained `proof-ZEXI5k/second/apps/reference`:12 checks passed | `platform/deployment/.local/e1-write/proof-ZEXI5k/packaging-1793208008181625204/checks.json` |
| Complete interim generated/native proof | Approved scoped `.local/e1-write-run-proof.py`: both generated targets136 tests/50 subtests each;44 native checks; exit0 | `platform/deployment/.local/e1-write/proof-I4lR6T/` numbered outputs and `owned-write-native-proof.json` |
| Final generated/native proof | Same approved scoped wrapper: each target137 tests/50 subtests (12.86s and19.34s);44 native checks; exit0 | `platform/deployment/.local/e1-write/proof-h89DGA/09-check.json`, `12-check.json`, `13-check.json`, `owned-write-native-proof.json` |
| Final API contract/type/parity subset | Generated owner54 tests, offline OpenAPI export/check, TypeScript and schema/database/generation3 files:all passed | `platform/deployment/.local/e1-write-checks/openapi-sqnrkmht/checks.json` |
| Escalated recipe command | Parent's scoped wrapper:5 tests passed, exit0; resolves earlier sandbox spawn failure | `platform/deployment/.local/e1-write-checks/parent-recipe-1793208955107397093/checks.json` |
| Final production packaging and containers | Durable packaging helper copied to the approved temporary entrypoint;13 checks passed on the final second target, including preserved custom VALUE43 | `platform/deployment/.local/e1-write/proof-h89DGA/packaging-1793209125095272205/checks.json` |

The interim production proof executed actual production packaging, core owner imports,
pytest exclusion, existing-bundle/source-change refusal, both application-layout image
builds, hardened nonroot runtime health and explicit missing-credential migration refusal.
It predates the final source-bound generated target and custom extension packaging;
the final13-check run above supersedes it for current-source packaging. Generated raw-input tests now cover duplicate keys,
oversized input, invalid JSON constants/root shape and the actual three-second receive
deadline before authorization. A stalled diagnostic exporter cancels at its bound after
business success. The native fixture also gained direct structural SQL assertions and
real HTTP no-mutation negatives. These passed in the complete interim native run.
Its full builder snapshot binds105 source files before generation and after native
proof; the native adapter separately binds22 directly selected sources. These are
different evidence scopes. All3 selected executable hashes remained stable. The
generated source inventory has139 files across both targets and excludes virtualenvs.

Both complete native runs verified current disable/revoke/re-enable behavior through
protected owner commands, the exact legacy unknown-service denial adaptation,
ordinary database structural constraints, connection reuse after commit/rollback,
actual withheld COMMIT acknowledgement and recovery, retained-key rotation and
unavailable-key refusal. The final run also binds the concrete API AGENTS/OpenAPI
refinements and narrow catalogue qualification. Its105-file full builder before/after
snapshots are equal, separately from the native adapter's22-file subset. Current
checks preserve closed request bodies, exact 201/200/202 result declarations, Bearer
security and the safe error envelope with empty details in exported OpenAPI.

Requirement-to-test traceability:

| Matrix scenario | Exercised proof |
| --- | --- |
| Authorized create/read; current capabilities; attribution | Generated `test_current_authority_and_projection`; native `real-provider-access-reference-http`, `exact-capability-no-employment`, `compact-receipt-actor-utc-attribution` |
| Identical/concurrent retry and discarded response | Native `identical-replay-recovery`, `concurrent-identical-one-effect`, `discarded-response-durable-recovery` |
| Changed accepted input under committed ID | Native `changed-label-mismatch`, `concurrent-changed-one-winner`; neutral independent JCS/HMAC vectors |
| Absent/unsupported outcome and unavailable key | Native `absent-outcome-unresolved`, `unsupported-history-and-malformed-result-fail-closed-retained`, `missing-key-refuses-without-overwrite` |
| Denial/outage/foreign organization/account | Native authorization-negative checks, disable/revoke/re-enable checks, foreign-resource/key isolation and restricted receipt-account SQL checks |
| Atomic precommit failure and late acknowledgement | Native `precommit-receipt-failure-atomic-rollback`, actual COMMIT proxy deadline/reconnect checks; generated stalled-cleanup test |
| Structural integrity and least privilege | Native alternate-SQL label/nonnil/foreign/read-mode, operation uniqueness, same-org FK, server attribution, DDL/ledger/cross-owner/escalation denials and reused-connection context checks |
| Controlled migration and recovery | Native `release-coordinator-checks.json`, clean/repeat/failed upgrade, no partial DDL, same-target forward repair, previous generated consumer after compatible migration |
| Generation and preservation | Both target generation/regeneration loops preserve owner route seed and imported extension; generation acceptance refuses modified managed files and profile expansion |
| Safe diagnostics and API contracts | Native real HTTP trace link and exporter failure; generated raw-input/receive/exporter bounds, closed OpenAPI and sanitized error tests |

The proof script retains numbered exact command/output records. Final packaging
verified production-only imports, the preserved extension, bundle/source tamper
refusal, both generated application-layout images, hardened nonroot runtime health
and explicit missing-credential migration refusal. All three independent review/repair
gates are closed; the post-review proof below supersedes earlier final/interim counts. The broad builder suite's historical sandbox timeout is still a limitation;
the affected suites above passed. There is no repository-root test/lint/type-check/CI
command, and root npm dev/build is not credited as verification.

Impacts: scaffold recipes/schema/templates/tests change together; no shared UI. Generated
AGENTS/SCAFFOLD guidance links existing owner boundaries, release safety, attribution and
saving safeguards. Documentation remains in this delivery. Existing ADRs are implemented;
no accepted ADR is edited and no new architectural decision is introduced. E1-REF retains
the browser journey; no Leave domain or submission implementation is added.


## Post-review final proof and operational state

All six findings from three independent reviewers were fixed in five repair groups;
the same reviewers rechecked source and actual evidence and confirmed closure.
See [round1 review](../../../../_bmad-output/implementation-artifacts/e1-write-review-round-1.md)
and the spec's individual triage rows. Nothing was deferred.

| Check | Actual result and retained evidence |
| --- | --- |
| Full reviewed generator/native proof | `python3 .local/e1-write-run-proof.py`: exit0; `platform/deployment/.local/e1-write/proof-Kcbud1/` |
| First/second independent generated environments | `09-check.json` and `12-check.json`:139 tests/50 subtests each,16.85s/16.96s |
| Actual provider/Access HTTP and restricted PostgreSQL | `13-check.json`, `owned-write-native-proof.json`:50 checks passed |
| Source/tool custody | Full105-source before/after snapshots equal; all3 selected executable hashes stable |
| Reviewed production bundle/images | Durable helper through approved `/tmp/e1-write-package-proof.py`, final second target:13 checks; `proof-Kcbud1/packaging-1793210107461034259/checks.json` |
| Post-repair generator/type/schema/context parity | Selected Node `node_modules/typescript/bin/tsc -p platform/builder-cli/tsconfig.json --noEmit` and `src/export-schema.ts --check`:exit0; selected Node `--test` schema/database-pattern/owned-write-generation/write-context files:9tests passed |
| Existing public profile regression | Selected Node `--test platform/builder-cli/tests/application-public-generation.test.mjs platform/builder-cli/tests/service-public-generation.test.mjs`:15tests passed |
| Focused review regressions | `platform/deployment/.local/e1-write-checks/review1-0y6op3eb/checks.json`: UTC regression,8 async tests, invalid-target no-write test/3cases, syntax and diff checks passed |

The final proof additionally sets Africa/Johannesburg only for the runtime role in
its fresh database and proves UTC create/read/recovery, holds the actual scoped
operation lock to prove bounded409 busy/no effects/retry, asserts exact business-row
and outcome cardinality after replay and races, and authenticates two existing
synthetic accounts through the provider. Explicit protected membership/grant setup
in that fresh database enables same-organization/same-operation independent writes
and isolated recovery. No authority is inferred from shared person identity.

The packaging target guard now validates before any output mutation. Its durable
regression is `platform/builder-cli/scripts/test_owned_write_packaging.py`.

The parent normally stopped the approved Leave run through `python3
platform/deployment/dev.py stop --target platform/deployment/environments/leave-local.json
--run-id 88a737dd-ad7b-429a-a83c-5d103716d659 --supabase
/home/ck/repos/innodat/agriplatform/platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/supabase/supabase`.
Exit0/completed; subsequent `docker ps -a --filter
name=agri-leave-iKc33a17QpqoPF0QNxbWWQ` returned no containers. Retained volumes,
all failed scratch attempts and private key recovery material remain preserved.
No KDG reset/stop, staging, commits, pushes or production operations by this workflow.
Spec done; Leave tracker review retains the established epic acceptance gate.
