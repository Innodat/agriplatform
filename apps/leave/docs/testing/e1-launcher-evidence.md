# E1-LAUNCHER evidence — 2026-10-28

Implementation, final scoped verification and all three independent reviews are
complete. Six findings were repaired; none were deferred. Authority:
[approved spec](../../../../_bmad-output/implementation-artifacts/spec-1-12-e1-launcher-current-app-navigation.md)
and [readiness](../../../../_bmad-output/implementation-artifacts/e1-launcher-readiness.md).
The spec is done; the tracker is review for the existing epic acceptance gate.

Directory now intersects its published presentation catalogue with current Access HTTP
discovery. Compatible v1 responses share that authority; the full catalogue route is
removed. The shared validated client, session-bound hook and styled launcher distinguish
loading, anonymous, expired authentication, account denial, empty success and unavailable
discovery. PtS, Scribeswell and optional generated public shells use those states.
Scribeswell public reading remains independent. No live grants, migrations, Leave domain,
PtS resource/API cutover, provider/DNS changes, deployment or commits are included.

## Final review repair verification

This section supersedes the pre-review counts and source records below. All six
findings and their individual triage are in [round1](../../../../_bmad-output/implementation-artifacts/e1-launcher-review-round-1.md).
The same worker repaired them; each reviewer inspected its repairs and reported closure.
The coordinator reran the affected checks against the final files. No deferred finding,
intent change or spec loopback remains.

Final bundle B is `platform/deployment/.local/e1-launcher-package/revision7/runtime-bundle`.
It was produced with `D services/app-directory/deployment/package_runtime.py --python "$P" --uv "$PWD/platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/uv/uv" --cache "$PWD/platform/deployment/.local/e1-launcher-coordinator/uv-cache" --output "$PWD/platform/deployment/.local/e1-launcher-package/revision7/runtime-bundle"`.
The cache was qualified by a frozen runtime-only install; packaging installs offline.

| Check | Final actual result / coordinator log |
| --- | --- |
| `D -m pytest services/app-directory/tests -q` | 64passed/1upstream warning; `review-directory-final.log` |
| `N --import tsx platform/app-directory-client/tests/current-apps.test.ts` | 6passed; `review-client-final.log` |
| `N --test platform/ui-business/tests/launcher.test.mjs` | 7passed; `review-ui-full.log` |
| `npm run test:browser --workspace pts-web -- launcher.spec.cjs --workers=2` | 8passed; `review-pts-browser.log` |
| `npm run test:browser --workspace scribeswell-web -- launcher.spec.cjs --config "$PWD/platform/deployment/.local/e1-launcher-coordinator/review-scribeswell-isolated.config.cjs" --workers=2` | 14passed/21.8s; `review-scribeswell-full.log`. Isolated port39343 preserves an existing5182server. |
| `npm run test:browser --workspace scribeswell-web -- --config playwright.session.config.cjs` | 12passed/34.5s; `review-session-full.log` |
| Same five affected deployment suites listed below | 70passed/108subtests; `review-deployment-full-local.log`. Initial sandbox run had69pass/1socket-permission failure; local-permitted rerun passed unchanged. |
| `npm run type-check --workspace @platform/ui-business` | exit0; `review-ui-types.log` |
| `npm run build --workspace pts-web`, `npm run build --workspace scribeswell-web` | both exit0; `review-pts-web-build.log`, `review-scribeswell-web-build.log`; existing chunk warnings |
| `P services/app-directory/tests/qualify_launcher.py --output platform/deployment/.local/e1-launcher/native-review-2 --bundle "$B"` | 33checks; `review-native-final.log`; fresh `lnc_88a737ddad7b_60a532b6` database |
| `D services/app-directory/deployment/prove_image.py --bundle "$B"` | 8checks; `review-image-final.log`; `proof-musbolgu` |
| Same explicit-tools `prove-launcher.mjs` command listed below | 2targets/six viewport journeys; `review-generated-final.log`; `proof-4y7toR` |

Observed RED covers the two same-key session-restoration cases, invalid ports, startup
input redaction and the parser's credential-bearing NFKC exception. Logs are
`review-session-restoration-red.log`, `review-access-origin-red.log`,
`review-origin-credential-red.log`, `review-nfkc-origin-red.log`; focused green results
and exact commands are retained in `review-fix-focused-results.json` and
`review-nfkc-origin-green.log`. The final safe validator replaces parser exception text
as well as hiding input. No real credentials were used in these regressions.

Source reconciliation now uses `review-final-source-snapshot.json` and
`review-final-source-reconciliation.json`: all38native/15image/146generated/95checkpoint
inputs and three tools match current bytes. The safe summary below points to these
final records. Revision6/native-review-1/image-sadrux0z passed before the last parser
repair and remain superseded history; no source bytes were edited inside a bundle.
Native proof cleanup records normal shutdown. The underlying approved topology remains
running for subsequent E1 work. Historical broader-reader, generator/regression, gateway
and Access-package evidence below is retained within its stated limits.

## Commands and actual results — pre-review history

Commands run from repository root. The following exact selected paths are abbreviated:

```bash
N="$PWD/platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node"
D="$PWD/services/app-directory/.venv/bin/python"
P="$PWD/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python"
M="$PWD/platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/npm/bin/npm-cli.js"
B="$PWD/platform/deployment/.local/e1-launcher-package/revision5/runtime-bundle"
export PATH="$(dirname "$N"):$PATH"
```

N is26.11.1; D/P are3.15.0. D is Directory's independently frozen owner environment;
P supplies the existing Access/PostgreSQL fixture dependencies. `uv.lock` selects the
runtime pins independently. No root npm build or repository-wide test claim is made.
Logs below are retained under `platform/deployment/.local/e1-launcher-coordinator/`.

| Requirement/check | Exact command | Actual result / durable log |
| --- | --- | --- |
| Directory route, adapter, DTO and legacy behavior | `D -m pytest services/app-directory/tests -q` | 50 passed, one upstream Starlette/httpx deprecation warning,3.59s; `directory-tests.log` |
| Shared client acceptance | `npm test --workspace @platform/app-directory-client` | one test-file wrapper passed; `client-tests.log` |
| Client named cases | `N --import tsx platform/app-directory-client/tests/current-apps.test.ts` | 6 passed,127ms; `client-named-tests.log` |
| Shared launcher browser fixtures after repair | `npm test --workspace @platform/ui-business` | 5 passed,5.50s; `ui-tests-final.log` |
| Consumer PtS keyboard/cards/account races | `npm run test:browser --workspace pts-web -- launcher.spec.cjs --workers=2` | 8 passed across desktop/mobile,7.9s; `pts-browser-final.log` |
| Consumer Scribeswell/reader/account | `npm run test:browser --workspace scribeswell-web -- launcher.spec.cjs reader.spec.cjs account-entry.spec.cjs --workers=2` | 133 passed/1 initial reader comparison timeout in3.3m; unchanged focused rerun1passed in6.1s (`scribeswell-reader-focused.log`). Both retained; no single134-pass run claimed |
| Unchanged reader timeout case, isolated | `npm run test:browser --workspace scribeswell-web -- reader.spec.cjs --project=desktop --grep='comparison bounds shared chapter' --workers=1` | 1 passed,6.1s; `scribeswell-reader-focused.log` |
| Final Scribeswell launcher scope after focus repair | `npm run test:browser --workspace scribeswell-web -- launcher.spec.cjs --workers=2` | 14 passed,21.5s; `scribeswell-launcher-final.log` |
| Cross-app host sessions | `npm run test:browser --workspace scribeswell-web -- --config playwright.session.config.cjs` | 12 passed,34.0s; `session-browser.log` |
| Public shell/WRITE/schema regressions | `N --test platform/builder-cli/tests/launcher-generation.test.mjs platform/builder-cli/tests/application-public-generation.test.mjs platform/builder-cli/tests/owned-write-generation.test.mjs platform/builder-cli/tests/schema.test.mjs` | 4 test-file wrappers passed,33.84s; `generator-tests.log` |
| Exported schema parity after final repairs | `N platform/builder-cli/src/export-schema.ts --check` | `schema_current`,exit0; `schema-final.log` |
| Typed packages/generator | `npm run type-check --workspace @platform/app-directory-client`, `@platform/ui-business`, `@platform/builder-cli` | All exit0; `client-types.log`, `ui-types-final.log`, `builder-types.log` (final UI recheck exit0) |
| Existing consumer production builds | `npm run build --workspace pts-web`, `npm run build --workspace scribeswell-web` | Both final exit0; `pts-build-final.log` (8.82s), `scribeswell-build-final.log` (5.51s); existing large-chunk warnings |
| Native real current discovery | `P services/app-directory/tests/qualify_launcher.py --output platform/deployment/.local/e1-launcher/native-10 --bundle "$B"` | 33 checks passed; `native-proof-final.log` and `native-10/result.json` |
| Frozen nonroot image | `D services/app-directory/deployment/prove_image.py --bundle "$B"` | 8 checks passed; `image-proof-final.log` and `e1-launcher-image/proof-hpf5agev/result.json` |
| Affected gateway/host/TLS/frontend/production unit tests | `P -m pytest platform/deployment/tests/test_gateway.py platform/deployment/tests/test_host.py platform/deployment/tests/test_tls_renewal.py platform/deployment/tests/test_frontend_selection.py platform/deployment/tests/test_production_record.py -q` | Coordinator final:67 passed/96 subtests,15.71s; `deployment-units-after-key-gate.log` (supersedes65/91 in `deployment-units.log`) |
| Access packaging regression after release configuration repair | `P -m pytest services/access/tests/test_deployment_package.py -q` | Coordinator:11 passed,0.06s; `access-package-tests.log` |
| Actual local gateway/TLS/recovery | `GATEWAY_SMOKE_IPV4_SUBNET=10.254.27.0/24 GATEWAY_SMOKE_IPV6_SUBNET=fd88:28:1::/64 P platform/deployment/tests/gateway_smoke.py` | Exit0; `gateway-smoke.log`. The fixture checks both ranges are private and non-overlapping before creation. |
| Two installed/generated/rendered targets | `SCAFFOLD_NPM="$M" SCAFFOLD_PYTHON="$P" SCAFFOLD_NPM_CACHE="$PWD/platform/deployment/.local/web-baseline-qualification/network-cache" N platform/builder-cli/scripts/prove-launcher.mjs` | Final `proof-nzj8mb` passed2targets/six viewport runs with all146input hashes current; `generated-proof-final.log`. Earlier `proof-FOSZWO` predates the final focus repair |

The original worker reported14 acceptance RED failures before runtime edits. Its lost
`/tmp` logs and original input hashes cannot be reconstructed and are credited only as
reported history. The durable resume checkpoint is `resume-source-hashes.json`, explicitly
not the inherited preimplementation baseline. No initial RED is invented on resume.

A focused additional failure was observed before repairing zero-control menu focus:
`N --test --test-name-pattern='anonymous and expired' platform/ui-business/tests/launcher.test.mjs`
failed because the expired status without a host sign-in callback could not receive
focus (`status-focus-red.log`). Conditional status tabindex fixes that case; all five
shared browser cases now pass. The generated proof additionally asserts anonymous and
expired status focus. The valid POST caller-isolation oracle now requires both403 and
`service_access_denied`; a method-mismatch405 cannot satisfy it.

The final PtS suite also reproduced an immediate reopen/Shift+Tab timing defect in both
viewports. A ten-cycle shared regression failed before repair (`rapid-tab-red.log`).
Moving menu focus to the layout phase lets opening focus settle before keyboard input;
the focused regression passed (`rapid-tab-layout.log`), then all five shared cases and
all eight PtS cases passed. No assertion outcome or timeout was weakened. PtS also proves
its own expired-session sign-in callback and unavailable Retry/empty/reopen wiring.

Initial sandbox attempts could not open loopback sockets. Those logs remain with
`-sandbox` suffix; the stalled Directory run was interrupted normally (exit130).
Local-only escalated reruns resolved the sandbox restriction. Early overlapping
Scribeswell/session runs were interrupted after initial-page timeouts; their
`-overlap.log` output is retained. Native-8 reached its existing six-second fixture
startup bound under that load and shut down normally. The first resumed image built
successfully but failed its existing startup/probe phase (`proof-5i9zamyq`). The isolated
native-9 and image-hpf5agev reruns passed without relaxing any runtime or fixture budget.
A later independent custody check found a concurrent Access entrypoint edit. It was
inspected and preserved; native-10 then requalified its actual current bytes with all33
checks passing. No source change was made to that owner to restore the earlier hash.

Coordinator additionally observed four invalid Directory/Access key configurations
accepted before the host-preflight repair (`directory-key-preflight-red.log`). The
focused green check passed2tests/5subtests, followed by67affected release tests/96subtests
and11Access packaging tests. When Directory is included, host preflight now requires
matching dedicated printable nonempty keys on both owners before migrations/activation,
rejecting missing, blank, mismatched or reused keys. Anonymous probe success alone is
insufficient. Access standalone requirements and runtime authority remain unchanged.

## Requirement-to-test traceability

| Matrix requirement | Exercised evidence |
| --- | --- |
| No bearer, no catalogue fallback | Directory `test_anonymous_is_explicit_and_private`, removed-catalogue test; native `anonymous`/`catalogue-not-http-exposed`; Scribeswell anonymous launcher/public-reader tests |
| Current published intersection; account PtS/Scribeswell; mixed deduplication | Directory parametrized current-admission tests; native `account-only-pts-and-scribeswell`, `publication-filters-leave`, `organization-pts-does-not-add-scribeswell`, `mixed-canonical-scopes`/`mixed-deduplicated` |
| Empty success distinct from unavailable | Directory failure classifications; native revoke/disable/re-enable and Access outage; shared Retry/empty keyboard case; both consumer state fixtures/generated journeys |
| Supplied invalid/expired authentication | Directory malformed/duplicate auth and typed errors; native `invalid-token-401`/`account-denial-403`; client identifier/redaction test; consumer/generated expired/denied states and existing host sign-in surfaces |
| Dependency/schema/transport failure and bounded budgets | Adapter canonical rows/UTC/duplicates/body/deadline tests; client deadline/cancellation/unsafe-URL cases; native service isolation/outage/budget; public reader remains usable in Scribeswell failure fixtures |
| Sign-out/account/token change; superseded replies | Shared account and same-account token race test; PtS and Scribeswell late-account tests; existing cross-app session harness; both generated targets reject old replies and refresh current tokens |
| Revoke/disable next check, no positive cache | Native protected owner commands verify revoked/retained valid grants and current next listing; shared reopen/focus rechecks. Destination authority remains independently checked by its owner; PtS account/resource API cutover is a separate story. |
| Keyboard, mobile, zero controls, Retry and new tabs | Shared roving Retry/empty/loading/anonymous/expired tests; PtS labelled and Scribeswell icon-only cases;320px/390px,44px targets,200% zoom and new-tab URLs in generated/consumer fixtures |
| Safe release routes and restricted callers | Native valid POST403/service_access_denied; anonymous exact probe body in image and host/production/TLS tests; actual gateway denies `/directory/api/apps`, private Access/Content/admin/control routes and verifies TLS recovery |
| Current generator, exact composition and preservation | Launcher generation/schema/public dispatch negative tests; two targets install offline, regenerate preserving session/App seeds and extension, build and render six viewport runs with explicit fixture sessions |

## Source custody and retained fixtures

The approved run remains `88a737dd-ad7b-429a-a83c-5d103716d659`, local Auth55581/DB55582,
through the existing target guard and `leave-local.json`. Native-10 cloned a fresh
`lnc_88a737ddad7b_8b748c75` database from the approved positive People fixture. It checks
the synthetic account has zero memberships, two source organizations include an explicit
for-profit fixture, and actual restricted Directory/Access callers use current Auth and
PostgreSQL. Setup and mutations use explicit fixture-only owner commands/receipts in
the new database. No employment is required or copied into Directory. Secret inputs
and receipts remain private0600 files; this document contains only safe identifiers.
Every spawned native runtime stopped normally; `native-10/cleanup.json` records no forced
termination. The underlying approved Leave topology is still running for subsequent E1
work; no stop/reset/reprepare or retained-network removal was performed here.

`native-10/result.json` binds selected Directory runtime, Access runtime, qualifier/guard
and target configuration before/after the proof. Revision5 bundle's source/lock/file
inventory is verified before/after native execution and by the Docker build. The final
image result binds the same packaged input hashes. Earlier native-5/native-6/native-9,
image-x8lwjsaa and generated-fbsfx2/FOSZWO records had stale runtime/UI hashes and are retained
as superseded history. Failed attempts remain intact. No prohibited KDG schema fixture
was read, executed, copied or hashed in this work.

## Impact decisions and limits

Scaffold: promote only optional neutral launcher composition, explicit host adapter,
schema/dispatch validation and proven preservation behavior. Shared UI: promote states,
bounded current-session observations and accessible controls exercised by both consumers.
Agent context: existing root/builder ownership rules suffice; generated guidance names
the anonymous seed and unresolved production Auth binding. Documentation: update owner
READMEs/changelogs, safe release probes and this evidence/handoff/tracker together.
ADR: apply existing0031/0032/0046/0047/0053/0065; no accepted ADR edit or new decision.
Saving is none; no draft or consequential application action is introduced.

The generated fixture adapter is explicit synthetic host state, not provider/Auth
acceptance or E1-REF. Browser proof uses loopback Chromium, not real-device or Entra
qualification. Existing chunk warnings and the upstream TestClient warning remain;
there is no root test/lint/type-check/CI command. The historical broad builder timeout
is not relabelled as a pass; only the affected suites above are credited. No production
activation, real-user access change, DNS/provider operation or new migration was run.

The source checkpoint `final-source-snapshot.json` binds95selected delivery inputs and
three selected executable hashes, separate from the native/image/generated inventories.
The final `final-source-reconciliation.json` independently confirms all38native,
15image,146generated and95checkpoint source hashes match current bytes, plus all three
selected tool hashes. Its safe summary is retained in
[e1-launcher-20261028.json](evidence/e1-launcher-20261028.json). Native-10 binds the
concurrent Access entrypoint change discovered after native-9; that owner edit is preserved.
Generated screenshots remain with `proof-nzj8mb`; four consumer screenshots are retained
under the coordinator's `consumer-screenshots/` directory.

Independent review closure is recorded above; no findings deferred.
