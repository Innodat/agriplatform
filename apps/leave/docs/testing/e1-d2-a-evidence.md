# E1-D2-A save/read delivery evidence

D2-A implements the approved complete draft-input preservation API independently of
D2-B's editor, autosave and Close presentation. The owning
[persistence contract](../architecture/contracts/e1-draft-persistence-and-recovery.md)
and [choice contract](../architecture/contracts/e1-draft-choice-resolution.md) govern
behavior. Full E1, hosted VERIFY, Microsoft/provider/device and browser autosave
acceptance remain open.

PUT `/v1/organizations/{org_id}/drafts/{draft_id}/input` accepts only `operation_id`,
positive decimal-string `expected_revision` and complete `input` version1. It preserves
exact decoded Unicode/whitespace, all inactive-mode input, incomplete/invalid dates and
hours, and null selections. It never normalizes, calculates, consults choices per save,
creates a missing draft or changes a guard on retry. GET remains observational.

Each fresh execution checks actual Access/People authority and ownership outside write
locks. The original ten-second budget spans preparation, local coordination, mutation,
commit and response. Dated preparation uses the existing configuration/date guard and
explicit READ COMMITTED; undated preservation retains nonblocking timezone notices.
The local transaction locks scope, operation and target in that order, verifies a
matching compact receipt before new-write guards, and commits complete input/revision/
server attribution/receipt together. Original committed results may replay after closure
under current readable authority, without implying current editability.

Save fingerprints use the existing versioned SHA256-JCS canonical full command,
including draft, expected revision and every raw input field. Observation timestamps
and source revisions remain private receipt evidence, outside the stable fingerprint.
Receipts contain no note/input copy. Save/start result discrimination and declared
field/rule errors are synchronized through owner OpenAPI and generated types. The
browser adapter bounds PUT and POST mutations to twelve seconds; this does not claim
client cancellation proves rollback or add a D2-B recovery controller.

Migration0005 is preserved. Actual restricted-role characterization in a newly created
and dropped D1 clone proved its JSONB numeric equality accepts `input_version:1.0`.
Receipt: `.local/e1-d2-a/version-native-characterization.json`. Compatible migration0006
adds `draft_input_version_exact`, requiring JSON number text `1` on active input.
The supported previous D1 writer already writes integer1; ordinary validation blocks
activation if incompatible existing data is discovered. There is no startup migration,
automatic reversal, history rewrite or extra migration framework.

| Requirement / acceptance contribution | Focused implementation evidence | Required native evidence |
| --- | --- | --- |
| E1-AC-03/04 exact complete preservation | `api/tests/test_draft_input.py`, `web/scripts/test-draft-input.mjs` | Maintained/fresh exact Unicode/whitespace, invalid/incomplete/reversed and inactive fields, unchanged intentional save |
| E1-AC-03/04 bounds and structural safety | Exact integer version; declared closed paths/rules; UTF8 body bound and codepoint limits | Actual safe malformed/duplicate/unknown/missing/scalar/boundary denials, previous input/revision/receipt counts unchanged |
| E1-AC-05/06 idempotency and concurrency | Stable full fingerprint; compact command union; command/target-bound client validation | Concurrent matching operations once, distinct operations one winner, actual committed-response loss and original recovery |
| E1-AC-05/06/15 delayed-save ordering | Coherent current read and revision guard | Original delayed write before/after reopened editor commit; loser409 with only current_revision |
| E1-AC-06/10/11/15 lifecycle isolation | Owned target and closed lifecycle before fresh write | Original receipt after closure/replacement, new late write refusal, missing/foreign scope nondisclosure, no resurrection/transfer |
| E1-AC-13/14/15/17 current authority/setup | Existing protected preparation and tagged evidence | Actual grant revoke/restore, no-period/ended restrictions, nonblocking missing timezone, Access/People unavailable |
| E1-AC-05/06/15/17 atomicity and bounds | Original budget, existing commit window and connection cleanup | Required receipt failure, post-update timeout/cancellation/SIGKILL, source/date/next-boundary races, no partial successful save |
| E1-AC-13/15/17 owner/database safety | Additive0006; restricted runtime and transaction-local scope | Actual alternate version denials, pooled state after rollback, immutable evidence/DDL/ledger/cross-owner denials |

Initial API RED: `apps/leave/api/.venv/bin/python -m pytest apps/leave/api/tests/test_draft_input.py -q`
returned17failed/4passed: PUT and save fingerprint absent, boolean true and float1.0
accepted as version1. Focused GREEN returned21passed. Initial selected-Node client RED
returned4failed for the absent save adapter and save-unaware outcome validator; after
implementation, D1 plus D2-A focused clients returned11passed. Initial D2 scaffold RED
returned3failed for the unknown pattern/adoption transition. Public adoption plus
caught/killed recovery now pass3/3, retaining exact original owner seed bytes.

Independent coordinator current checks:175API passes including all three actual socket
fixtures (`.local/e1-d2-a/20261108T073619Z/coordinator-api-current-01.json`),176web passes
(`coordinator-web-current-01.json`). Initial sandbox runs retained three socket errors;
they were environmental nonpasses, not relabeled successes. The broader builder run
retained43passes/1failure while the new pattern was still candidacy; final catalogue
qualification remains contingent on actual new consuming evidence.

Optional `api.leave-draft-input.v1` requires D1 and exact
`--regenerate --adopt-leave-draft-input`. It seeds the API/client additions separately
from the qualified D1-only layer, retaining predecessor scope and owner customization.
The installer validates the same exact transition during caught/killed journal recovery.
Maintained adoption was rerun after0006 became necessary by restoring exact retained
pre-adoption generated bytes/metadata, preserving modified owner seeds and archiving
intermediate generated output under `.local/e1-d2-a/adoption-before-0006/`.

Five impact decisions: scaffold gains this bounded opt-in layer, adoption and native
proof; shared UI has no new surface and Leave input/lifecycle remain owner code;
generated agent guidance records actual commands and deadlines; documentation maps
owner contracts, exact results and remaining gates; existing accepted ADRs suffice,
with no accepted decision edited. This increment adds no runtime service or duplicated
feature specification.

The new runner is `platform/builder-cli/scripts/prove-leave-draft-input.mjs` with native
helper `leave_draft_input_native_fixture.py` and race helper
`leave_draft_input_races.py`. It uses disposable synthetic provider/service/database
startup and existing custody helpers; it does not replay completed D1 acceptance.
It retains source hashes, exact commands/logs, separate maintained/fresh owners, controlled
previous0005 migration compatibility, failure/activation recovery, production bundles,
runtime/migration images, and actual shutdown/supervision. Native completion and final
review status are recorded below when verified.

Initial consuming proof `platform/deployment/.local/e1-d2-a/proof-ToYR9L/proof.json`
passed20commands with681source hashes equal before/after. Both maintained/fresh owners
passed their API/client/OpenAPI/type/build checks. Native result passed18groups and
its separate races result passed8groups, including a10.035-second original-deadline
exhaustion. Both runtime and migration images/bundles passed. Ten ordinary shutdown
observations were unforced, all three retained containers exited0 and provider attachment
exited0. The deliberate post-update SIGKILL is separately recorded in
`native/intentional-interruption.json`, with rollback and original retry verified;
it is not classified as ordinary unforced shutdown.

That initial proof is retained unchanged. Final source adds actual inclusive/exclusive
64-date/32-duration and4000-note codepoint cases, a save-specific nondefault-isolation
source race, and a command guard in start recovery. The new negative client test first
failed because a save lookup result caused one current read during start recovery;
after the guard it passes with zero reads and terminal mismatch handling. The D2 layer
alone overrides the controller/template; D1-only source remains unchanged. Focused
results after these additions:26input API tests and12D1/D2 client tests pass. Final
consuming verification and independent review follow this source freeze.

Independent final attempt `proof-mRwQ2w` is a retained nonpass: both owners' focused
checks and18native groups passed, then the cancellation observer expired before it
observed receipt insertion. The old helper did not record whether the task was still
preparing or had returned an error. A read-only inspection of that retained synthetic
database found revision7 and exactly6successful prior save receipts, with no additional
cancellation-phase commit (`.local/e1-d2-a/interruption-original-state-inspection.json`).
Its precise historical task phase remains unrecorded; elapsed time is not rollback proof.

The fixture had started a two-second observer before current Access/People preparation,
although the product allows ten seconds total, and it synchronously queried PostgreSQL
on the same event loop as the in-process API. A failed observer also left its request
task unawaited during trigger removal. These fixture defects are repaired without any
product API/client/schema/deadline changes. Polling is asynchronous, the observer retains
the original request window, safe task/phase/error identifiers are recorded, and both
cancellation and process-fault paths cancel and await outstanding requests before cleanup.

Focused actual-owner RED under `platform/deployment/.local/e1-d2-a/interruption-poll-red/`
uses a valid2.25-second preparation delay with the legacy two-second observer. It fails
at2.001seconds with phase `preparing`, task `pending`, and no receipt wait. Its cleanup
receipt confirms task cancellation/await, unchanged draft and absent receipt. This
reproduces the premature-observer failure class; it does not invent the missing state
of the original attempt.

Focused actual-owner GREEN under `interruption-poll-green/` uses the same2.25-second
preparation delay and corrected observer. It observes actual post-update receipt waiting
at2.946seconds with7.088seconds of the original budget remaining, cancels/awaits the
request, verifies rollback and original retry, then verifies actual SIGKILL rollback/
original retry separately. Six focused/startup groups pass; all8ordinary shutdown
observations are unforced and provider/container exit0. The explicit SIGKILL receipt
remains forced with returncode-9 and verified rollback/retry. The full consuming runner
retains its normal9source/date/deadline/interruption cases; focused mode avoids rerunning
the broad matrix/images during this repair.

Independent frozen affected suites pass180API/177web/44builder, recorded in
`coordinator-{api,web,builder}-frozen-02.json` under the original local frame. Product
source hashes remain identical to the first implementation freeze. Final consuming
proof and review remain pending after this fixture repair; previous passes/nonpasses
and preimages are preserved.

Independent complete pre-review proof `proof-hFkB7L` passes20commands with682source
hashes equal before/after/current. Maintained/fresh each pass82API and12client tests,
type generation/check/build,20native groups including14save matrix and9race groups,
both runtime/migration image compositions and source/target/template custody. All7frozen
matrix rows have executed passing cases. Ten ordinary shutdown observations are unforced;
the3retained containers are independently inspected stopped/exit0/noOOM/noDead and provider
attachment exits0. The supervisor records no timeout. The original-deadline case takes
10.050seconds; cancellation confirms post-update waiting then awaited rollback, and
intentional SIGKILL remains separately marked forced with rollback/original retry proved.
Exact independent receipts are `coordinator-consuming-terminal-02.json` and
`coordinator-matrix-audit-02.json` under `.local/e1-d2-a/20261108T073619Z/`.
This closes construction verification; three independent reviews follow. D2-B and actual
hosted/provider/device acceptance remain open. No publication, commit or push occurred.

## Final post-review local closure — 2026-11-08

Three independent review layers completed: blind and edge returned no findings;
verification found one medium coverage gap. The fixture had upgraded an empty0005
database, so it could miss incompatible pre-existing inputs. The patch adds two
actual populated0005→0006 cases to the existing native fixture. Focused NOT VALID
mutation RED shows the missing guard is detected; actual0006 GREEN proves valid
integer1 input, revision and attribution survive, while float1.0 input blocks release
activation without changing data or advancing the predecessor revision. V1 is closed;
no product API/client/migration/deadline change or deferred finding follows this repair.

The user-reported disk/EROFS interruption left `proof-DVEMDx` incomplete at
`image-build-0`. Its19completed top-level command records and partial native receipts
remain unchanged. Resume source verification matched all682captured hashes and the
review-patch hash; only the native fixture differs from the completed pre-review proof.

Final command, using the retained selected Node26.11.1, exits0:

```sh
platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node platform/builder-cli/scripts/prove-leave-draft-input.mjs
```

Final evidence: `platform/deployment/.local/e1-d2-a/proof-1C1m0r/proof.json`.
It passes20commands with682source hashes equal before/after/current,82API/12client
per maintained/fresh target,22native groups including14save-matrix and9race groups,
both runtime/migration image compositions,8D2template pairs and all14unchanged D1
templates. Migration0005 remains unchanged. Ten ordinary shutdown observations are
unforced, provider attachment exits0 and three stopped containers independently show
exit0/noOOM/noDead. The supervisor reports no timeout. The original deadline case takes
10.037seconds; deliberate SIGKILL is separately forced with verified rollback/retry.

Independent consuming verification exits0 with the exact command:

```sh
apps/leave/api/.venv/bin/python .local/e1-d2-a/20261108T073619Z/verify_consuming_post_review.py platform/deployment/.local/e1-d2-a/proof-1C1m0r/proof.json .local/e1-d2-a/20261108T073619Z/coordinator-post-review-consuming-terminal.json 67342
```

Existing broader180API/177web/44builder receipts remain applicable to unchanged product
source; they were not replayed for freshness. The changed native fixture is exercised
by the final consuming proof. No new review round was substituted for the already
completed three layers and their verified patch closure.

After independent verification, `coordinator-success-cleanup-result.json` records
removal of this run's3stopped containers, inactive nonce database and custody-verified
provider role, plus2duplicate runtime bundles. Source template/shared-role custody,
images, all682source hashes, generated sources and all logs/receipts remain. The earlier
consuming receipt's stopped/retained state is historical; the later cleanup result
describes current resources. Failed/interrupted attempts were preserved.

Spec is done and Leave tracker is review. D2-B owns integrated editing/autosave/Close/
reopen and its browser/accessibility/performance evidence. Hosted A1/provider/device
and full-E1 acceptance remain open. No publication, commit or push occurred.
