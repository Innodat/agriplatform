# E1-CONTENT-READ checkpoint — 2026-10-27, review closed

**CONTENT-READ is done and verified; its delivery tracker remains review for the
approved epic gate. Continue with DISCOVERY in the approved sequence.** Model/BMAD
research is complete and current overrides were used; do not repeat research.
Existing Content no-commit, production-activation and live-adoption restrictions remain.
No commit or activation occurred. Preserve unrelated changes and all fixture state.

Read the [completed spec](spec-1-8-e1-content-read-owned-private-streams.md),
[verification](../../apps/leave/docs/testing/e1-content-read-evidence.md),
[final machine evidence](../../apps/leave/docs/testing/evidence/e1-content-read-review-loop-2-patches-20261027.json)
and current source. Earlier proof is historical or explicitly retained as unchanged-source
evidence. No source/image claim should be silently carried across runtime changes.

## DISCOVERY continuation

Investigation is complete. The implementation spec is drafted at
[spec-1-9-e1-discovery-current-organizations-and-apps.md](spec-1-9-e1-discovery-current-organizations-and-apps.md).
No product questions remain; no DISCOVERY runtime/schema/fixture change has occurred.
User approved and continued on 2026-10-27. The spec was re-read and is now in-progress,
tracker in-progress; Sol High implementation is delegated under the existing step03.
Root owns guarded native/image verification. Do not rerender/research.
Continue preserving this dirty tree, including concurrent unrelated commits/changes.

## Review closure and exact next action

B1/B5/B8 engineering loop1 and all original patches completed. All three loop1 layers
reported, including the user's supplied attribution/capacity findings. Six findings were
individually triaged; bodyless HEAD error contract triggered engineering loop2. Its
three independent layers all completed before triage: blind no supported finding,
edge two defects, verification one gap. All three were individually medium/patch,
fixed and verified. No findings deferred. review_loop_iteration remains2.

Raw loop2 findings: [blind](e1-content-read-loop-2-blind-findings.md),
[edge](e1-content-read-loop-2-edge-findings.json),
[verification](e1-content-read-loop-2-verification-findings.md).
Runtime patch: existing deadline covers GET/HEAD terminal sends; bounded cleanup/audit
is shielded against middleware cancellation. Provider mismatch tests now reject removal
of ETag, selected-version or Content-Range guards. Root read actual source/test deltas.

Focused red3/green7; full affected159tests/49subtests in9.56s; both composers, manifest
check, frozen offline packaging/archive/in-image verification and network-disabled
Content smoke pass. Host and hardened-image HTTP/SQL proves exact read attribution.
Final image `sha256:2d65363ab546534f9d4407ab7cb833fa826be1098830050c6306161611d60518`:
128MiB in131.572s, correct digest,7,528,448-byte RSS growth. Full native recovery proves
both original account slots and all16global slots using the same eight affected accounts;
36streams closed and excess stayed429. The earlier one-HEAD oracle is superseded.

Current runtime/evidence custody: `.local/leave-content-read-20261027/review-loop-2-patches/`.
Bound API/container/isolated Storage and Leave run88a737dd-ad7b-429a-a83c-5d103716d659
stopped normally with exit0. Volumes, scratch databases, images, old/new containers,
private credentials and failed/passing journals remain. KDG untouched. No resets/stashes
or whole-file reverts. Restart only explicitly bound fixtures when needed.

Current rendered workflow (already rendered once):
`_bmad/render/bmad-build/agriplatform-cc7e2d5786a0/bb796ada00c906bb038e/`.
Baseline02ffd98c7568158be50b8ed3c2f86d0488ef0c52. Final patched review diff is regenerated
at `/tmp/e1-content-read-review-loop-2-20261027.diff`; no git staging/commit occurred.
Approved product scope unchanged; owner docs/generated contracts updated. No new
accepted ADR, scaffold, shared UI or agent-context change. Shared CI owner-packaging
handoff and coordinated PtS/browser/session cutover remain explicit PTS-ADOPT gates.

Everything below is historical checkpoint material; its pending instructions are
superseded by this closure. Next: DISCOVERY through the existing BMAD workflow/gates.

## Loop 1 repairs and actual verification

B1 now blocks current Content/PtS host release before any effects; PtS has no unearned
v2 declaration. B5 adds strict stopped-executor exact-claim migration-only publish/fail
recovery, operation/evidence-bound immutable events, atomic failure/retry and replacement.
B8 adds selected safe operation-linked diagnostic events even if business audit fails.
B2/B3/B4/B6/B7/E1/E2/V1/V2 patches and root B9 public transport/native guard repairs landed.

Root read actual results:135tests/49subtests in3.68s; final root guard suite11passed
(overlapping counts). Both composers, manifest check, new offline package/image and
network-disabled Content smoke pass. Fresh clean/previous/repeat/failure/retry PostgreSQL,
restricted SQL, synthetic adoption/mismatch/retry, actual HTTP/range/If-Range/HEAD/denials,
eight-way finalizer race and atomic recovery, terminal failure/retry/dedup replacement,
and two retained legacy upload/finalize characterization proofs pass.

New frozen image:
`sha256:961772a59cc28734b6774af10e8cfc5a80cbef6491c84952af54215a843b5d18`.
Actual128MiB proof:129.358seconds,7,639,040-byte RSS growth, exact digest,2/account and
16/global capacity plus18disconnect recoveries. Source changes after triage must invalidate
or requalify affected evidence; do not reuse this image claim for new runtime code.

Private current frame: `.local/leave-content-read-20261027/review-loop-1/`.
`owned-fixture.json` is the fresh SQL/adoption/HTTP/recovery frame. `legacy-fixture.json`
is a separate fresh frame for the successful retained characterization; interrupted
attempts/databases were preserved. Each proof reserves an incomplete result and fsynced
journal before mutation. Public drivers: `services/content-service/tests/qualify_owned.py`,
`qualify_transport.py`, `native_evidence.py` and `NATIVE-PROOFS.md`.

The earlier qualifier root observations were repaired: admin host/port validation now
precedes any connection/mutation, and durable output/journal reservation precedes writes.
Shared CI still lacks clean-checkout owner runtime-packaging preparation (also preceding
Access). This is an explicit coordinated PTS-ADOPT activation prerequisite; manual frozen
image qualification does not claim automated production builds. The Content consumer
activation gate currently blocks that mixed release. No production activation is authorized.

Model observation: implementation selected gpt-6.1-sol/high; actual model/usage and
coordinator client selection unavailable. One model-capacity interruption, one retry on
the same configuration. Reviews retain inherited coordinator capability. Model time versus
build/provider wait totals not available. No separate telemetry or CLI lifecycle added.

## Fixture custody at the review gate

New Content container `content-read-api-88a737ddad7b-review1`, host API55686 and isolated
Storage were normally stopped. Both stopped containers exited0; all images, old/new
containers, provider volume, scratch databases, private credentials and proof journals
remain. Leave acceptance run88a737dd-ad7b-429a-a83c-5d103716d659 stop exited0 with volumes
retained. KDG was untouched. `review-loop-1/stop-evidence.json` retains exact stop evidence.
Restart only the explicitly bound Leave fixtures if affected native tests are needed.

## Historical original review triage

The following rows retain the original review decisions. Their repairs are implemented,
and loop1 review led to the six separately recorded loop2 repairs. B10/B11 had already resolved at
the original checkpoint; no rows were silently discarded.

## Findings, individually triaged

| ID | Layer | Verdict / route | Evidence and required work |
| --- | --- | --- | --- |
| B1 | Blind | high / bad_spec | Unchanged PtS ContentClient still calls v1 signed-read; Content now returns410. Current Access already gates that journey, but host activation has no enforced coordinated Content/PtS cutover gate once the new policy is configured. Add an explicit release activation gate/maintenance contract before allowing this combination. Preserve fail-closed v1 and later PTS-ADOPT scope. |
| B2 | Blind | medium / patch | `ServicePolicy.authorize` compares arbitrary header strings with `compare_digest`; non-ASCII input raises TypeError. Return canonical403 and test malformed headers. |
| B3 | Blind | medium / patch | Runtime and host policy loaders open blocking before fstat. A FIFO can hang request/preflight. Use nonblocking descriptor open and reject special files; retain0600/UID/nonlink checks. |
| B4 | Blind | medium / patch | `provider()` executes outside streaming.prepare's protected block. Construction/config failures bypass canonical503. Catch initialization failure at the owning route and test it. |
| B5 | Blind | medium / bad_spec | A missing/bad candidate leaves finalizing forever; reconcile only publishes valid candidates. Schema permits migration-owner terminal failed, but no controlled operation documents/records this path, so scoped dedup blocks replacement. Define stopped-executor terminal-failure recovery with retained evidence, then implement/prove it. |
| B6 | Blind | medium / patch | Owning OpenAPI declares response DTOs/errors but request-accessed key/initiator/operation/Range/If-Range headers are absent. Declare existing authentication/header inputs and regenerate; no new browser authority. |
| B7 | Blind | medium / patch | Host parser rejects duplicate JSON keys and >1MiB; runtime parser does neither. Match closed bounded parsing and test both against shared malformed cases. |
| B8 | Blind | medium / bad_spec | Critical-only Uvicorn plus swallowed transfer/audit exceptions can lose operational diagnostics, especially when audit writes fail. Define minimal selected diagnostic IDs/operation references per ADR0023; never log provider URLs, credentials, payloads or raw exceptions. |
| B9 | Blind | medium / patch | Only SQL/adoption qualifier is retained publicly. Actual HTTP/race/large/container drivers are private. Retain credential-free repeatable proof drivers with explicit bound inputs and durable inventories. |
| B10 | Blind | low / patch, resolved | Review-time documentation promised a final result still pending. Checkpoint combined run is now recorded; do not claim acceptance while substantive findings remain. |
| B11 | Blind | medium / patch, resolved | Review capture's large proof predated explicit deadline check. Final frozen image subsequently passed128MiB in129.285s with8,556,544-byte RSS growth, both limits and18 cancellation recoveries. Updated machine evidence binds that image. |
| E1 | Edge | medium / patch | Same reachable non-ASCII header defect as B2. Keep this row separately; one root-cause fix covers both. |
| E2 | Edge | medium / patch | ASGI2.3 disconnect may make StreamingResponse return normally after verified final chunk is cancelled; ManagedStream sets completed=True. Observe successful terminal body send rather than normal return; add actual ASGI2.3 disconnect regression. |
| V1 | Verification | medium / patch | Retained range tests call parser; every prepare execution is headerless GET. Add matching/mismatching If-Range and exact bytes/status/length/Content-Range through prepare. Native private proof passed, but normal-suite regression protection is missing. |
| V2 | Verification | medium / patch | Production uses open_fixed_async; retained provider tests only call synchronous open_fixed and fake async adapter. Execute actual async signing/request path with intercepted HTTP transport, checking If-Match, Range and selected VersionId. |

No findings are silently dismissed or deferred. B1/B5/B8 need the BMAD non-frozen
engineering-spec loopback before lower patches; preserve the positive implementation
and native evidence described above. The frozen approved product scope is unchanged.
Increment review_loop_iteration only when actually starting that loopback, not at pause.

