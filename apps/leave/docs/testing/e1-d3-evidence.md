# E1-D3 organization switching evidence

- [BMAD delivery record](../../../../_bmad-output/implementation-artifacts/spec-1-22-e1-d3-switch-organizations.md)
- [Requirement traceability](e1-acceptance-map.md)
- [Owning draft contract](../architecture/contracts/e1-draft-persistence-and-recovery.md)

## Acceptance approach

| Requirement | Browser exercise | Real-stack witness |
| --- | --- | --- |
| E1-AC-06, E1-AC-07, E1-AC-09 | Wait for both source acknowledgements when more typing arrives during the first Save. With an unresolved save, Stay restores the input and Retry. Switch anyway keeps the last server revision, including a commit whose response was lost. | Select the matching operations and exact revisions in the source organization and compare the saved note hashes. |
| E1-AC-09, E1-AC-13, E1-AC-17 | Target Retry recovers the same operation. Distinguish authorization denial from an unavailable selection service. Stay invalidates a late acknowledgement and freshly checks source access. | Force a target audit insert failure, observe absence of the event, then verify one committed event after retry. Disable target or source access through the restricted Access operator. |
| E1-AC-12, E1-AC-13, E1-AC-15 | Account replacement and independent tabs preserve isolation. A rejected return stays at the safe destination. | Verify the scoped outcome and cross-organization direct read and confirm the target creates no draft. |
| E1-AC-16 | Reach the chooser by keyboard and at narrow width. Restore focus after Stay and preserve the ordinary Close action. | Run the maintained arm at desktop width and the fresh arm at phone width in Chromium. |
| E1-AC-18 | Run the same behavior against maintained and fresh generated Leave. | Bind exact source and contract bytes and verify all owned resources before removal. |

## Commands and records

The first selected-Node browser run opened the source draft and failed because the
editor had no reachable organization picker.
[Initial red](../../../../.local/e1-d3-20261125/browser-red.log).

The coordinator also ran the four relevant Leave API modules with selected Python
3.15.0. All 135 tests passed.
[API regression output](../../../../.local/e1-d3-20261125/api-regressions.log).

```sh
cd apps/leave/api
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_leave_entry.py tests/test_draft_input.py tests/test_editor_opening.py tests/test_draft_context.py
```

Selected Node 26.11.1 passed all 16 organization-switch cases against both
the maintained app and a fresh scaffold. The browser controls use real React
and Chromium with controlled session and business responses. The selected
Leave suites passed 207 tests. All 49 affected generation, recipe and scaffold tests passed.
The controlled SDK browser suite passed 11 tests, the shared task suite
passed three, and the existing StrictMode opening check passed. Four
browser Back checks passed with the available full Chromium revision 1243.
The maintained production build completed with a Vite bundle-size warning.
The fresh native peer independently exported the same OpenAPI bytes,
regenerated its browser types and passed type-check.

- [Maintained Chromium](../../../../.local/e1-d3-20261125/implementer/browser-maintained.log)
- [Fresh Chromium](../../../../.local/e1-d3-20261125/implementer/browser-fresh.log)
- [Leave frontend suites](../../../../.local/e1-d3-20261125/implementer/leave-web-tests.log)
- [Generation, recipe and scaffold](../../../../.local/e1-d3-20261125/implementer/generation-final.log)
- [SDK browser](../../../../.local/e1-d3-20261125/implementer/browser-session.log)
- [Shared task browser](../../../../.local/e1-d3-20261125/implementer/browser-shared-task.log)
- [StrictMode opening](../../../../.local/e1-d3-20261125/implementer/browser-opening.log)
- [Browser Back](../../../../.local/e1-d3-20261125/coordinator-back-cache.log)
- [Maintained build](../../../../.local/e1-d3-20261125/coordinator-build-final.log)
- [Independent findings and resolutions](../../../../.local/e1-d3-20261125/review-findings.md)

The affected browser and generator entry points run under the retained Node:

```sh
d3_node="$PWD/platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node"
"$d3_node" --test --test-isolation=none platform/builder-cli/tests/leave-organization-switch-browser.test.mjs
"$d3_node" --test --test-isolation=none platform/builder-cli/tests/recipe.test.mjs platform/builder-cli/tests/leave-organization-switch-generation.test.mjs
```

## Delivery impact

- The maintained app and the optional `web.leave-organization-switch.v1` scaffold
  use the same Leave flow. The existing editor-opening profile remains available.
- Shared UI supplies task-header content, focus handoff and the exit dialog. Leave
  owns source preservation, destination selection and recovery.
- The generator updates the generated owner guidance. This evidence and the existing
  handoff carry the local proof commands and current state.
- Existing ADRs and HTTP, migration and release contracts cover the change.

## Native execution scope

One bounded run uses the guarded local PostgreSQL source to create one disposable
clone, one image-pinned Auth provider and its dedicated role, and clone-scoped
restricted owner services. It creates three synthetic provider accounts and grants
Leave to two for the maintained and fresh browser arms. The two organizations,
temporary fault triggers and Access changes are confined to the clone. The packet
binds the source, browser and toolchain, Auth image, local Docker and PostgreSQL
identities, bounds, and an exclusive one-use nonce. Successful disposal follows
an independent receipt check.

The earlier editor-opening workload used separate standing authority. D3 native
acceptance has its own authorization and terminal evidence. Hosted, human assistive
technology, device and full E1 qualification remain separate.

## Authorized packet and terminal result

- Nonce `2fe215910ee44d478b3348c3`
- SHA-256 `9d230a81b27def7ce45fa5e68782b7b2d6fee7fef7e239d481273183a45b6f66`
- [Packet](../../../../platform/deployment/.local/e1-d3/proof-uio688va/packet.json)
- [Offline admission controls](../../../../.local/e1-d3-20261125/final-packet-controls.json)
- [Selected Chromium shutdown smoke](../../../../.local/e1-d3-20261125/browser-custody-smoke.log)

This packet superseded the earlier uninvoked packet after the source read-only
restoration repair. The offline controls refused a changed digest or nonce
and refused execution without authority before live preflight. On 2026-11-25,
the coordinator verified all 1,577 bindings and recorded explicit user authority
against this digest and nonce. The launcher consumed the nonce in a single invocation.

- [Approval](../../../../platform/deployment/.local/e1-d3/proof-uio688va/approval.json)
- [Invocation](../../../../platform/deployment/.local/e1-d3/proof-uio688va/invocation.json)
- [Terminal receipt](../../../../platform/deployment/.local/e1-d3/proof-uio688va/terminal.json)

The invocation exited 1 after 27.516 seconds between its UTC receipts. The provider
and Identity 0030 clone setup completed. The maintained Chromium arm timed out
at `bootstrap:0` waiting for **Sign in with Microsoft**. Both Vite servers logged
`TSCONFIG_ERROR` for the missing `apps/receipts-web` reference in the root
`tsconfig.json` while transforming optimized React dependencies in their external
proof caches. An offline transform of the retained `react.js` and
`react_jsx-dev-runtime.js` reproduced that error in each arm. All four transformed
when given the applicable Leave `tsconfig.json` explicitly. This establishes the
configuration failure and a candidate correction at the transform boundary.
The packet inventory omitted the root TypeScript configuration that Vite loaded.
Browser startup with the launcher correction remains to be verified.

The run completed zero organization-switch checks and recorded zero switch
database observations. A separate read-only custody check reverified the packet,
all 1,577 current bindings and 200 native source preimages. It confirmed the
stopped provider exited 0 without OOM or forced shutdown, and all recorded owner
processes and Chromium process groups were gone. The retained clone has three
synthetic Auth accounts and zero Leave drafts, selection events or operation
receipts. The source still reports Identity 0027 and has none of those accounts.
The dedicated role has no dependencies outside the clone and the clone has no
remaining sessions. The provider, clone, role, source preimages and logs are
retained for diagnosis.

- [Native result](../../../../platform/deployment/.local/e1-d3/proof-uio688va/native/result.json)
- [Browser failure](../../../../platform/deployment/.local/e1-d3/proof-uio688va/native/switch-browser-result.json)
- [Maintained startup log](../../../../platform/deployment/.local/e1-d3/proof-uio688va/native/switch-vite-0.log)
- [Fresh startup log](../../../../platform/deployment/.local/e1-d3/proof-uio688va/native/switch-vite-1.log)
- [Offline transform comparison](../../../../platform/deployment/.local/e1-d3/proof-uio688va/oxc-cache-diagnosis.json)
- [Independent failure custody](../../../../platform/deployment/.local/e1-d3/proof-uio688va/failed-run-custody.json)

E1-D3 stays in progress. Verify a fixture-only TypeScript configuration repair
with a bounded startup check in both browser arms before preparing a corrected
packet with a fresh nonce and explicit authorization. The successful-disposal path
still requires independent passing custody. Epic-end human review and hosted,
device, full E1 and release gates still apply.

Historical invocation, executed once:

```sh
apps/leave/api/.venv/bin/python -B platform/builder-cli/scripts/prove_leave_organization_switch.py run \
  --packet platform/deployment/.local/e1-d3/proof-uio688va/packet.json \
  --sha256 9d230a81b27def7ce45fa5e68782b7b2d6fee7fef7e239d481273183a45b6f66 \
  --nonce 2fe215910ee44d478b3348c3
```

## Corrected successor ready for authorization

Preparation record. The user subsequently authorized this packet, which was
then consumed once. See the [successor terminal result](#successor-terminal-result).

The fixture now sets Oxc's TypeScript configuration to the absolute path of
each arm's Leave web `tsconfig.json`. Vite still uses separate external caches.
The packet also binds the root `tsconfig.json` that contributed to the failure.
The change is confined to proof startup and binding.

The signed-out Chromium startup check used the actual fixture Vite configuration,
fresh external caches and placeholder loopback Auth configuration. The original
configuration failed in both arms with `TSCONFIG_ERROR`. With the correction,
both arms displayed **Sign in with Microsoft** and dynamically imported the Auth
SDK. The same checks passed again on the maintained app and the exact successor
peer at 1280 px and 390 px in Chromium 156.0.8078.4. The checks made no provider,
database or business calls. Both Vite servers stopped after requested termination
without a forced kill. The successful smoke caches were removed after verification.
The failed native resources and their evidence remain in custody.

- [Before correction](../../../../platform/deployment/.local/e1-d3/startup-red-MsBG0WtX/smoke/result.json)
- [After correction](../../../../platform/deployment/.local/e1-d3/startup-red-MsBG0WtX/corrected-smoke/result.json)
- [Exact successor startup](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/startup-smoke/result.json)
- [Smoke cache disposal](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/startup-smoke/cleanup.json)

Independent review matched the two original launcher files to the consumed
packet and checked the scope of the changes, the smoke results, and the
authorization and custody code. Fresh generation, OpenAPI parity, browser
types and type-check passed. One preparation attempt stopped at client
generation under the sandbox. Node's interface enumeration failed in the
sandbox and passed with the local generation permission used for the
successful attempt. The stopped preparation log is retained.

- [Preparation nonpass](../../../../platform/deployment/.local/e1-d3/proof-xmz35doh/fresh-client-types.log)
- [Fresh generation](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/generate-fresh.json)
- [Fresh OpenAPI](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/fresh-openapi.json)
- [Fresh browser types](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/fresh-client-types.json)
- [Fresh type-check](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/fresh-frontend-type-check.json)

At preparation the unused successor carried 1,578 verified bindings. It changes only the two
fixture scripts and adds the root TypeScript configuration binding. The fresh peer
matches the prior packet's peer byte for byte within the inventory. The resource
scope and 540-second launch limit match the consumed packet. The offline controls
refused a wrong digest or nonce and refused missing approval before the mocked
native preflight.

- [Successor packet](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/packet.json)
- Nonce `e92578546bdf410aa0de59e1`
- SHA-256 `7f91a791129c8ce8f79e5ee1af180123f96189316d4f97e84dc99d8160fb9b01`
- [Offline controls](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/offline-controls.json)

Historical invocation, executed once after authorization:

```sh
apps/leave/api/.venv/bin/python -B platform/builder-cli/scripts/prove_leave_organization_switch.py run \
  --packet platform/deployment/.local/e1-d3/proof-vacbkqz8/packet.json \
  --sha256 7f91a791129c8ce8f79e5ee1af180123f96189316d4f97e84dc99d8160fb9b01 \
  --nonce e92578546bdf410aa0de59e1
```

## Successor terminal result

On 2026-11-25 the user approved the successor. The coordinator verified all
1,578 bindings, recorded authority for the exact digest and nonce, and invoked
it once. It exited 1 after 72.536 seconds between UTC receipts. Browser startup
passed. The maintained arm then passed three checks:

- Both source Saves committed before target selection, including the newer
  typing. The target entry required its audit event. The other tab and
  cross-organization reads stayed isolated.
- The real precommit Save fault preserved the server draft. Stay kept the local
  input and inline Retry. Switch anyway reached the target.
- The real commit with a lost browser response recovered the same operation
  without an extra Save or a late switch.

The maintained arm then stopped at `target-audit-fault:0`. The real audit
fault returned 503, the attempted target operation had no event, and the UI
showed Retry selection. The fixture expected the source workspace path at this
point. The browser still had the source draft path while selection was
unresolved. The story requires withholding target entry until acknowledgement
and checks current source authority on Stay. Independent review confirmed that
the existing source draft path is valid while Retry selection is available.
The URL assertion fired before the retry. The fresh browser arm and the
remaining native cases were unreached.

A separate fixture defect surfaced during teardown. The control server had
already called `shutdown()`, joined its worker and removed its injected faults.
The outer `contextlib.closing` then called `close()` on a
`ThreadingHTTPServer`, which exposes `server_close()` and context-manager
cleanup. This `AttributeError` is the launcher's terminal exception. The browser
receipt and log retain the earlier assertion.

An independent read-only pass verified the packet bindings and all 200 native
source preimages. It reconciled the 17 observations with live clone data.
Three observed Save receipts matched their revisions and note hashes. One
observed target selection event matched its operation. The rejected audit
operation had no event, the clone held one saved source draft and zero target
drafts, and both injected triggers were absent. The three synthetic accounts
and all observed operations were absent from the source. The provider exited 0
without OOM or a forced stop. The browser and owner processes stopped, the clone
had no sessions, and the dedicated role had no dependencies outside the clone.
The stopped provider, clone, role and evidence remain in custody.

- [Approval](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/approval.json)
- [Invocation](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/invocation.json)
- [Terminal receipt](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/terminal.json)
- [Browser result](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/native/switch-browser-result.json)
- [Browser assertion log](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/native/switch-browser.log)
- [Launcher exception](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/launch.log)
- [Read-only failure custody](../../../../platform/deployment/.local/e1-d3/proof-vacbkqz8/failed-run-custody.json)

E1-D3 remains in progress. Verify a fixture-only oracle that checks the
pending view and unchanged source draft path before testing same-operation
retry. Verify correct control-server cleanup on both successful and failed
paths. Then prepare a fresh packet for explicit authorization. Keep both failed
fixtures and preserve epic-end review and existing release gates.

## Selection and teardown repair ready for authorization

Preparation record. The user subsequently authorized the packet and the run
passed. See the [native acceptance and disposal result](#native-acceptance-and-verified-disposal).

The native browser fixture now checks the source draft URL and hidden workspaces
while target selection is unresolved. Stay and Retry selection remain visible.
After Retry, the fixture requires two identical selection commands for the failed
operation, a committed target event, and no extra source Save or target draft.
The control server now uses its own context manager to close the socket after
shutdown, worker join and witness publication.

The new controlled Chromium case returned the selection API's 503
`outcome_unresolved`, then a 202 unresolved lookup, then a committed receipt
for the same operation. It verified the pending URL, hidden source editor and
both workspaces, no early target context read, no extra Save and no target draft
start. The focused case passed. The full controlled matrix passed 17 cases
each on maintained Leave and the exact freshly generated successor peer.

The loopback teardown regression used the actual consumer and a synthetic
browser outcome with database access disabled. The archived fixture reported
`AttributeError` and left the socket open on both paths. The corrected fixture
closed the socket and stopped the worker on both paths, published the witness,
and preserved either the passing result or the original failure. Independent
review checked the fixes against the owner contract and prior packet bindings.
Both earlier native failures and their custody receipts are retained.

The later native abandoned-selection case checks the committed target event
and safe source behavior. An aborted browser request can end that route
handler before delivery. Late-result handling also has separate controlled
coverage.

- [Focused Chromium case](../../../../.local/e1-d3-20261125/selection-teardown-repair/browser-focused.log)
- [Maintained Chromium matrix](../../../../.local/e1-d3-20261125/selection-teardown-repair/browser-maintained.log)
- [Exact fresh Chromium matrix](../../../../.local/e1-d3-20261125/selection-teardown-repair/browser-fresh.log)
- [Archived server teardown](../../../../.local/e1-d3-20261125/selection-teardown-repair/red-confirmed-u56420ce/result.json)
- [Corrected server teardown](../../../../.local/e1-d3-20261125/selection-teardown-repair/green-confirmed-j15w29ij/result.json)

Fresh generation, OpenAPI byte parity, client type generation and frontend
type-check passed. The packet verified 1,578 bindings before authorization. Only the two
fixture scripts differ from the consumed successor within those bindings.
The offline controls refused a wrong digest or nonce and refused missing
approval before the mocked preflight. Resource scope and the 540-second
launch limit match the consumed successor.

- [New packet](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/packet.json)
- Nonce `c6201824ccc94419aeacc33e`
- SHA-256 `84a4b6de7ef20c2f2148d7d340f9fa5610e52c7c16f518868b7d1ff61808a23f`
- [Offline controls](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/offline-controls.json)

Historical invocation, executed once after explicit approval:

```sh
apps/leave/api/.venv/bin/python -B platform/builder-cli/scripts/prove_leave_organization_switch.py run \
  --packet platform/deployment/.local/e1-d3/proof-yihf1g86/packet.json \
  --sha256 84a4b6de7ef20c2f2148d7d340f9fa5610e52c7c16f518868b7d1ff61808a23f \
  --nonce c6201824ccc94419aeacc33e
```

## Native acceptance and verified disposal

The coordinator recorded the user's approval against the exact digest and
nonce, then invoked `proof-yihf1g86` once on 2026-11-25. The launcher exited 0
after 103.610 seconds between UTC receipts. Maintained Leave at desktop width
and freshly generated Leave at phone width passed six Chromium checks each:

| Evidence | Both arms |
| --- | --- |
| Save ordering and isolation | Two source Save acknowledgements preceded target selection. Target entry had a current audit event and no target draft. The other tab and cross-organization reads stayed isolated. |
| Precommit Save failure | Stay kept local input and focus with inline Retry. Switch anyway preserved the latest server draft. |
| Lost Save response | Recovery found the same committed operation and exact saved input without an extra Save or a late switch. |
| Target audit failure | The 503 left no selection event. The pending view kept the source draft URL without showing either workspace. Retry reused the same operation and its committed event opened the target without an extra Save or target draft. |
| Target denial | The UI distinguished access denial from temporary failure and returned to My Leave after a fresh source check. |
| Source revocation and abandonment | The source reached the safe destination and remained there after abandoning a target operation that had already committed. Controlled Chromium separately covers delivery of late results. |

The browser bootstrapped through the genuine local Auth provider with synthetic
credentials. Live Microsoft sign-in and device qualification remain separate.

An independent reviewer rehashed all 1,578 packet bindings, both 200-entry
native source inventories and the terminal evidence. A separate read-only
reconciliation matched all 52 observations with live custody, including six
observed Save receipts, six specifically witnessed selection events and
the latest note hashes for two active source drafts. Both injected triggers
were absent. The three synthetic accounts and all observed operations were
absent from the guarded source. Chromium, the owner processes and the attached
provider stopped without a forced termination. The provider exited 0 with
no OOM, and the clone had no live sessions or outside role dependencies.

The bound `custody` command exited 0. The bound `cleanup` command reverified
the receipt and exited 0 after deleting the stopped provider container,
exclusive PostgreSQL clone and dedicated role. A separate inventory confirmed
their absence, verified the guarded source was still present, and confirmed
both earlier failed fixtures were retained. The passing browser scratch and
two Vite caches were also removed. Source preimages, logs and receipts remain.
Linux free space increased by 28,528,640 bytes across resource removal and
16,007,168 bytes across scratch removal. Windows C: free space increased by
16,777,216 bytes during resource removal and stayed level through scratch
removal. The observed host change cannot be attributed solely to the fixture.

- [Approval](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/approval.json)
- [Invocation](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/invocation.json)
- [Terminal receipt](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/terminal.json)
- [Native result](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/native/result.json)
- [Chromium matrix](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/native/switch-browser-result.json)
- [Independent result reconciliation](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/independent-terminal.json)
- [Guarded terminal custody](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/terminal-custody.json)
- [Guarded cleanup](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/terminal-cleanup.json)
- [Independent inventory after cleanup](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/post-cleanup-inventory.json)
- [Scratch disposal](../../../../platform/deployment/.local/e1-d3/proof-yihf1g86/scratch-cleanup.json)

E1-D3 local acceptance is complete and the sprint tracker is at review.
Continue with E1-D4 readiness. Epic-end human review, hosted/device evidence
and existing release gates still apply.
